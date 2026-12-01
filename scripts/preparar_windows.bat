@echo off
chcp 65001 >nul
cd /d "%~dp0.."
echo Repitiendo el analisis completo. La descarga y las comprobaciones pueden tardar varios minutos...
(
  uv sync
  uv run scripts/download_data.py
  uv run scripts/run_queries.py
  uv run scripts/checks.py
  uv run scripts/summarize_manual_review.py
) > ejecucion.log 2>&1
type ejecucion.log
echo.
echo Terminado.
pause
