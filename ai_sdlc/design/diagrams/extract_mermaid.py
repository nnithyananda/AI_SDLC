"""Extract fenced ```mermaid blocks from a markdown file into numbered .mmd files."""
import re
import sys
from pathlib import Path

src = Path(sys.argv[1])
out_dir = Path(sys.argv[2])
out_dir.mkdir(parents=True, exist_ok=True)

text = src.read_text(encoding="utf-8")
blocks = re.findall(r"```mermaid\n(.*?)```", text, re.DOTALL)

names = ["01-sdlc-tlc-pipeline", "02-platform-architecture",
         "03-spine-sequence", "04-data-classification"]

for i, block in enumerate(blocks):
    name = names[i] if i < len(names) else f"{i+1:02d}-diagram"
    path = out_dir / f"{name}.mmd"
    path.write_text(block.rstrip() + "\n", encoding="utf-8")
    print(f"wrote {path} ({len(block)} chars)")

print(f"total: {len(blocks)} diagrams")
