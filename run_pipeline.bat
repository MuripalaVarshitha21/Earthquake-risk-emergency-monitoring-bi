@echo off

cd /d "%~dp0"

if not exist logs (
    mkdir logs
)

call .venv\Scripts\activate.bat

python scripts\run_pipeline.py >> logs\task_scheduler.log 2>&1

call deactivate