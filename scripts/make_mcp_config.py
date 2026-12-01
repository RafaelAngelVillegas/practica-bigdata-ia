"""
Crea .mcp.json (no se sube a GitHub) a partir de .mcp.json.example,
cambiando la ruta relativa de la base por la ruta absoluta de ESTE ordenador.
Solo hace falta si tu Claude Code no abre el MCP con la ruta relativa.

    uv run scripts/make_mcp_config.py
"""

import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from common import DATABASE_PATH, ROOT


def main():
    config = json.loads((ROOT / ".mcp.json.example").read_text(encoding="utf-8"))
    args = config["mcpServers"]["duckdb"]["args"]
    args[args.index("--db-path") + 1] = DATABASE_PATH.resolve().as_posix()
    (ROOT / ".mcp.json").write_text(json.dumps(config, indent=2) + "\n", encoding="utf-8")
    print("  .mcp.json creado (está en .gitignore). Reinicia Claude Code para que lo lea.")


if __name__ == "__main__":
    main()
