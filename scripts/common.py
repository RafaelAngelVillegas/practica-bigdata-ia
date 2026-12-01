"""Rutas y ajustes compartidos por todos los scripts."""

import os
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATA_DIR = ROOT / "data"
DOWNLOAD_DIR = DATA_DIR / "download"
PARQUET_PATH = DATA_DIR / "reviews.parquet"
DATABASE_PATH = DATA_DIR / "analysis.duckdb"
QUERIES_DIR = ROOT / "queries"
RESULTS_DIR = ROOT / "results"

DATASET = "Yelp/yelp_review_full"
TABLE = "reviews"            # datos tal como vienen + review_id, split y stars
CLEAN_VIEW = "reviews_clean"  # vista con el texto limpio y el número de palabras

SEED = 42

# Igual que en el seminario: mismo servidor MCP para todos, que fija duckdb==1.5.6.
DUCKDB_MCP_UVX_ARGS = ["--python", "3.12", "mcp-server-motherduck@1.1.0"]

os.environ.setdefault("HF_HUB_DISABLE_SYMLINKS_WARNING", "1")
try:
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
except Exception:
    pass


def format_int(number):
    """Separador de miles en español: 650.000."""
    return f"{number:,}".replace(",", ".")
