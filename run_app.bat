@echo off
cd /d "%~dp0"
py -3.13 -m venv .venv
if errorlevel 1 (
  echo Python 3.13 was not found. Install Python 3.13 and try again.
  pause
  exit /b 1
)
call .venv\Scripts\activate
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
python -m streamlit run app.py
pause
