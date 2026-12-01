# Tu analista de Big Data con IA: reseñas de Yelp

¿Qué rasgos del texto de una reseña de Yelp distinguen a las de 1 estrella de las de 5? Análisis de
700.000 reseñas ([Yelp/yelp_review_full](https://huggingface.co/datasets/Yelp/yelp_review_full)) con
DuckDB y Claude Code. Pregunta y subpreguntas en [question.md](question.md); resultados en
[report.md](report.md).

## Requisitos
- [Git](https://git-scm.com/downloads), [uv](https://docs.astral.sh/uv/getting-started/installation/)
  y [Claude Code](https://code.claude.com/docs/en/setup), como en el
  [repositorio del seminario](https://github.com/jgargal98/Seminario-BIGDATA-IA).
- Unos 2 GB libres y conexión a Hugging Face.

## Repetir el análisis paso a paso
Todos los comandos, desde la raíz del repositorio (funcionan igual en PowerShell, macOS y Linux).
En Windows, los pasos 1-5 también se pueden lanzar con doble clic en `scripts/preparar_windows.bat`
(deja la salida en `ejecucion.log`).

```bash
git clone <url-de-este-repositorio> practica-bigdata-ia
cd practica-bigdata-ia
```

1. **Instalar** Python 3.12 y las librerías exactas de `uv.lock`:
   ```bash
   uv sync
   ```
2. **Descargar los datos y crear la base** `data/analysis.duckdb` (tabla `reviews`, vista
   `reviews_clean`). La primera vez descarga unos 300 MB:
   ```bash
   uv run scripts/download_data.py
   ```
   Para desarrollar con poca cuota o poca memoria: `uv run scripts/download_data.py --sample 20000`
   (20.000 reseñas por split, siempre las mismas). **El informe usa el dataset completo.**
3. **Ejecutar todas las consultas** de `queries/` y guardar sus resultados en `results/`:
   ```bash
   uv run scripts/run_queries.py
   ```
4. **Comprobar los resultados** (totales que cuadran, recálculo en Python, LIKE frente a límites de
   palabra). Tiene que terminar con «0 fallos»:
   ```bash
   uv run scripts/checks.py
   ```
5. **Revisión manual.** Ya está hecha y guardada en `results/manual_review.csv` (columna
   `correcto`). Para resumirla de nuevo:
   ```bash
   uv run scripts/summarize_manual_review.py
   ```
   Para hacer tu propia revisión, borra `results/manual_review.csv`, ejecuta
   `uv run scripts/sample_manual_review.py`, rellena la columna `correcto` (s/n) y vuelve a resumir.

Para saber si has obtenido exactamente lo mismo, compara tu `results/manifest.csv` con el del
repositorio: las huellas SHA-256 de cada resultado deben coincidir.

## Usar Claude Code con el MCP de DuckDB
El fichero `.mcp.json.example` configura el servidor DuckDB (`mcp-server-motherduck` 1.1.0, que abre la
base **en solo lectura** por defecto) con una ruta relativa, sin rutas de ningún ordenador:

```bash
cp .mcp.json.example .mcp.json      # en PowerShell: Copy-Item .mcp.json.example .mcp.json
claude
```

Si tu Claude Code no encuentra la base con la ruta relativa, genera un `.mcp.json` con la ruta
absoluta de tu ordenador (está en `.gitignore`, no se sube):

```bash
uv run scripts/make_mcp_config.py
```

Abre Claude Code siempre en la raíz del repositorio para que lea `CLAUDE.md` y las skills.

## Estructura

| Ruta | Contenido |
|---|---|
| `question.md` | Pregunta de investigación y subpreguntas |
| `CLAUDE.md` | Reglas de trabajo para Claude, cada una con su motivo |
| `.claude/skills/yelp-reviews-data/` | Skill del dataset: columnas, cifras, trampas, limitaciones |
| `.claude/skills/text-feature-analysis/` | Skill de método: medir rasgos de texto por grupo y comprobarlos |
| `.mcp.json.example` | Servidor MCP de DuckDB, solo lectura, ruta relativa |
| `scripts/download_data.py` | Descarga y crea `data/analysis.duckdb` |
| `scripts/run_queries.py` | Ejecuta `queries/*.sql` → `results/*.csv` + `results/manifest.csv` |
| `scripts/checks.py` | Comprobaciones independientes → `results/checks.csv` |
| `scripts/sample_manual_review.py` | Muestra para revisión manual → `results/manual_review.csv` |
| `scripts/summarize_manual_review.py` | Aciertos por tema y estrella → `results/manual_review_resumen.csv` |
| `scripts/preparar_windows.bat` | Pasos 1-5 con doble clic en Windows |
| `scripts/make_mcp_config.py` | Crea `.mcp.json` con la ruta absoluta (opcional) |
| `queries/` | Una consulta SQL por resultado, numeradas |
| `results/` | Resultados que respaldan cada cifra del informe |
| `report.md` | Informe final |

Los datos (`data/`) no se suben: se recrean con el paso 2.
