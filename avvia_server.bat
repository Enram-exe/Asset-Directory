@echo off
cd /d "C:\Users\terminee\Desktop\Gestione-cespiti"
py -m uvicorn app:app --host 0.0.0.0 --port 8000
pause