#!/usr/bin/env bash
set -euo pipefail
KC=http://localhost:8080
API=http://localhost:8000

# wait for keycloak realm to be importable/ready (up to ~90s)
for i in $(seq 1 45); do
  if curl -fsS "$KC/realms/ai-sdlc/.well-known/openid-configuration" >/dev/null 2>&1; then break; fi
  sleep 2
done

get_token() {
  curl -fsS -X POST "$KC/realms/ai-sdlc/protocol/openid-connect/token" \
    -d "grant_type=password" -d "client_id=cli" -d "username=$1" -d "password=$2" \
    | python -c "import sys,json;print(json.load(sys.stdin)['access_token'])"
}

ALICE=$(get_token alice alice)   # tenant-a
BOB=$(get_token bob bob)         # tenant-b

echo "alice -> tenant-a (expect 200):"
code_a=$(curl -s -o /dev/null -w "%{http_code}" -H "Authorization: Bearer $ALICE" "$API/v1/tenants/tenant-a")
echo "$code_a"; test "$code_a" = "200"

echo "bob -> tenant-a (expect 403):"
code_b=$(curl -s -o /dev/null -w "%{http_code}" -H "Authorization: Bearer $BOB" "$API/v1/tenants/tenant-a")
echo "$code_b"; test "$code_b" = "403"

echo "SMOKE OK"
