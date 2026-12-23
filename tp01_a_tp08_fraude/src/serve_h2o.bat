@echo off
set "PATH=%~dp0..\.venv\Scripts;%PATH%"
set "MLFLOW_TRACKING_URI=http://127.0.0.1:5000"
mlflow models serve -m "models:/fraude-h2o@production" -p 8100 --env-manager local
