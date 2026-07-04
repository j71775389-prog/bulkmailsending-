# RDP setup (Windows) - installers/rdp_setup.bat
@echo off
echo Setting up Python virtual environment and installing requirements...
python -V
if %errorlevel% neq 0 (
  echo Python not found. Please install Python 3.11 manually from https://www.python.org/downloads/windows/
  pause
  exit /b 1
)
python -m venv .venv
.venv\Scripts\activate
pip install --upgrade pip
pip install -r requirements.txt
echo Setup complete. To run the dashboard:
echo .venv\Scripts\activate
echo streamlit run dashboard_streamlit.py
pause
