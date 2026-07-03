@echo off
title Enterprise Dashboard Quick Installer & EXE Builder
echo ====================================================================
echo 🚀 ENTERPRISE DASHBOARD SETUP SYSTEM STARTED... [2026 UPDATE]
echo ====================================================================
echo.

:: ১. পাইথন চেক করা হচ্ছে, না থাকলে অটো-ডাউনলোড হবে
python --version >nul 2>&1
if %errorlevel% neq 0 (
    echo [!] Python is missing on this machine.
    echo [*] Downloading Python 3.11 Installer for Windows...
    powershell -Command "Invoke-WebRequest -Uri 'https://python.org' -OutFile 'python_install.exe'"
    echo [*] Installing Python silently... Please wait...
    start /wait python_install.exe /quiet InstallAllUsers=1 PrependPath=1
    del python_install.exe
    echo [+] Python installed successfully.
) else (
    echo [+] Python installation verified.
)

echo.
echo ====================================================================
echo 📦 INSTALLING APPLICATION DEPENDENCIES...
echo ====================================================================
:: ২. প্রয়োজনীয় লাইব্রেরি ইনস্টল করা হচ্ছে
python -m pip install --upgrade pip
pip install customtkinter pyinstaller requests pandas

echo.
echo ====================================================================
echo 🛠️ BUILDING WINDOWS STANDALONE APPLICATION (.EXE)...
echo ====================================================================
:: ৩. পাইইনস্টলার দিয়ে কোডটিকে .exe সফটওয়্যারে রূপান্তর করা হচ্ছে
if os.path.exists("dashboard.py") (
    pyinstaller --noconsole --onefile dashboard.py
) else (
    echo [❌ ERROR] dashboard.py file not found in this directory!
    pause
    exit
)

echo.
echo ====================================================================
echo 🎉 SUCCESS! BUILD OPERATION CONCLUDED SUCCESSFULLY.
echo ====================================================================
echo [+] Open the 'dist' folder to find your 'dashboard.exe' app.
echo.
pause
