@echo off
set "PATH=%~dp0..\.venv\Scripts;%PATH%"
set "MLFLOW_TRACKING_URI=http://127.0.0.1:5000"
mlflow models serve -m "models:/fraude-flaml@production" -p 8101 --env-manager local
