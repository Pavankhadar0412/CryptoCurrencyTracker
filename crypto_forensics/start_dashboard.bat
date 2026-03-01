@echo off
echo Starting Cryptocurrency Forensic Investigation System...
echo.

echo Starting FastAPI Backend...
start "FastAPI Backend" cmd /k "python app.py"

echo Waiting for backend to start...
timeout /t 3 /nobreak >nul

echo Starting Streamlit Dashboard...
start "Streamlit Dashboard" cmd /k "python -m streamlit run dashboard.py --server.headless true --browser.gatherUsageStats false"

echo.
echo System is starting up...
echo Dashboard: http://localhost:8501
echo API Docs: http://localhost:8000/docs
echo.
pause
