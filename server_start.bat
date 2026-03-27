@echo off
echo Installing dependencies...
pip install --force-reinstall pydantic==2.6.0 pydantic-core==2.16.1 fastapi==0.109.0 uvicorn==0.27.0 openai==1.10.0 python-dotenv
echo.
echo Starting Backend Server...
cd backend
python -m uvicorn main:app --reload
pause
