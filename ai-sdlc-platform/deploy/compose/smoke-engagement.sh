#!/usr/bin/env bash
# End-to-end M3 smoke: create engagement -> provision Gitea repo -> run Intake
# Analyst agent (writes spec.yaml) -> awaiting_approval -> approve -> spec_approved.
# If ANTHROPIC_API_KEY is set it is seeded into Vault and the agent makes a real
# Haiku call; otherwise the agent runs in fake mode.
set -euo pipefail
cd "$(dirname "$0")/../.."   # -> ai-sdlc-platform
COMPOSE="docker compose -f deploy/compose/docker-compose.yml --env-file deploy/compose/.env"
KC=http://localhost:8080
API=http://localhost:8000
GT=http://localhost:3000

cp -n deploy/compose/.env.example deploy/compose/.env 2>/dev/null || true

echo "== bring up infra (worker started later, after we mint a Gitea token) =="
$COMPOSE up -d --build postgres keycloak gitea temporal vault control-api

echo "== wait for Gitea =="
for _ in $(seq 1 60); do curl -fsS "$GT/api/v1/version" >/dev/null 2>&1 && break; sleep 2; done

echo "== create Gitea admin + access token =="
$COMPOSE exec -T -u git gitea gitea admin user create --admin --username smokeadmin \
  --password smokepass123 --email s@example.com --must-change-password=false 2>/dev/null || true
TOKEN=$($COMPOSE exec -T -u git gitea gitea admin user generate-access-token --username smokeadmin \
  --raw --scopes write:organization,write:repository --token-name "smoke-$RANDOM" | tr -d '\r')
echo "   token: ${TOKEN:0:6}..."

echo "== build the agent image (worker spawns it via the host Docker socket) =="
docker build -f services/agent-runtime/Dockerfile -t ai-sdlc/agent-runtime:dev . >/dev/null

echo "== seed tenant Anthropic key into Vault (or fall back to fake mode) =="
if [ -n "${ANTHROPIC_API_KEY:-}" ]; then
  $COMPOSE exec -T -e VAULT_ADDR=http://localhost:8200 -e VAULT_TOKEN="${VAULT_TOKEN:-root}" vault \
    vault kv put secret/tenants/tenant-a/anthropic api_key="$ANTHROPIC_API_KEY" >/dev/null
  echo "   real key seeded -> agent will make a real Haiku call"
else
  echo "   no ANTHROPIC_API_KEY -> agent runs in fake mode"
fi

echo "== start worker with the Gitea token =="
GITEA_ADMIN_TOKEN="$TOKEN" $COMPOSE up -d --build workflow-worker

echo "== wait for Keycloak realm + control-api =="
for _ in $(seq 1 90); do curl -fsS "$KC/realms/ai-sdlc/.well-known/openid-configuration" >/dev/null 2>&1 && break; sleep 2; done
for _ in $(seq 1 40); do curl -fsS "$API/readyz" >/dev/null 2>&1 && break; sleep 2; done

echo "== seed tenant-a (provisioning is a later sub-project) =="
$COMPOSE exec -T postgres psql -U aisdlc -d aisdlc -c \
  "INSERT INTO tenants (tenant_id,display_name,gitea_org,vault_path,pg_schema,minio_prefix) VALUES ('tenant-a','Tenant A','tenant-a','tenants/tenant-a','tenant_a','tenant-a/') ON CONFLICT DO NOTHING;"

echo "== get alice token (tenant-a; roles tm + principal-architect) =="
ALICE=$(curl -fsS -X POST "$KC/realms/ai-sdlc/protocol/openid-connect/token" \
  -d grant_type=password -d client_id=cli -d username=alice -d password=alice \
  | python -c "import sys,json;print(json.load(sys.stdin)['access_token'])")

echo "== create engagement =="
EID=$(curl -fsS -X POST "$API/v1/engagements" -H "Authorization: Bearer $ALICE" \
  -H "Content-Type: application/json" -d '{"name":"demo","tenant":"tenant-a"}' \
  | python -c "import sys,json;print(json.load(sys.stdin)['engagement_id'])")
echo "   engagement_id=$EID"

echo "== poll until awaiting_approval with a provisioned repo =="
ok=""
for _ in $(seq 1 40); do
  ST=$(curl -fsS "$API/v1/engagements/$EID" -H "Authorization: Bearer $ALICE")
  echo "   $ST"
  if echo "$ST" | grep -q '"status":"awaiting_approval"' && echo "$ST" | grep -q '"gitea_repo_url":"http'; then ok=1; break; fi
  sleep 2
done
test -n "$ok" || { echo "FAIL: never reached awaiting_approval with a repo"; exit 1; }

echo "== assert the Intake Analyst committed spec.yaml =="
code=$(curl -s -o /dev/null -w "%{http_code}" \
  -H "Authorization: token $TOKEN" "$GT/api/v1/repos/tenant-a/engagement-${EID:0:8}/contents/spec.yaml")
echo "   spec.yaml HTTP $code"; test "$code" = "200"

echo "== approve (principal-architect) =="
code=$(curl -s -o /dev/null -w "%{http_code}" -X POST "$API/v1/engagements/$EID/spec/approve" \
  -H "Authorization: Bearer $ALICE")
echo "   approve HTTP $code"; test "$code" = "202"

echo "== poll until spec_approved =="
ok=""
for _ in $(seq 1 30); do
  ST=$(curl -fsS "$API/v1/engagements/$EID" -H "Authorization: Bearer $ALICE")
  echo "   $ST"
  echo "$ST" | grep -q '"status":"spec_approved"' && { ok=1; break; }
  sleep 2
done
test -n "$ok" || { echo "FAIL: never reached spec_approved"; exit 1; }

echo "SMOKE OK"
