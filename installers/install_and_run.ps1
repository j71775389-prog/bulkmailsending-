<#
install_and_run.ps1

One-step installer & runner for the Streamlit dashboard on Windows (RDP).

Usage examples:
  - Run the full installer and then start the dashboard:
      .\install_and_run.ps1 -Run
  - Only install dependencies (do NOT start dashboard):
      .\install_and_run.ps1
  - Install and open wkhtmltopdf download page:
      .\install_and_run.ps1 -InstallWkhtmltopdf

Notes:
  - This script requires PowerShell and Python (3.8+ recommended, 3.11 preferred) to be available in PATH.
  - It will create a virtual environment in the current directory: .venv
  - It will (temporarily) set ExecutionPolicy for the current process so Activate.ps1 can run.
  - Do NOT commit credentials/client_secrets.json/.env to a public repo. Those files are ignored by .gitignore.
#>

param(
    [switch]$Run,
    [switch]$InstallWkhtmltopdf
)

function Write-Info($m){ Write-Host "[INFO] $m" -ForegroundColor Cyan }
function Write-Err($m){ Write-Host "[ERROR] $m" -ForegroundColor Red }
function Write-Succ($m){ Write-Host "[OK] $m" -ForegroundColor Green }

Write-Info "Starting installer..."

# 1) Ensure python is available
$python = Get-Command python -ErrorAction SilentlyContinue
if (-not $python) {
    Write-Err "Python not found in PATH. Please install Python 3.8+ (3.11 recommended) and ensure 'python' is on PATH."
    Write-Host "Download: https://www.python.org/downloads/windows/"
    exit 1
}

# 2) Ensure PowerShell will allow Activate.ps1 to run in this process
Write-Info "Setting temporary ExecutionPolicy for this process..."
Set-ExecutionPolicy -Scope Process -ExecutionPolicy RemoteSigned -Force

# 3) Create venv if it does not exist
if (-not (Test-Path ".venv")) {
    Write-Info "Creating virtual environment (.venv) ..."
    python -m venv .venv
    if ($LASTEXITCODE -ne 0) {
        Write-Err "Failed to create virtual environment."
        exit 1
    }
} else {
    Write-Info "Virtual environment already exists: .venv"
}

# 4) Activate venv in this script/session
$activate = Join-Path -Path (Get-Location) -ChildPath ".venv\Scripts\Activate.ps1"
if (Test-Path $activate) {
    Write-Info "Activating virtual environment..."
    . $activate
} else {
    Write-Err "Activate.ps1 not found at $activate"
    exit 1
}

# 5) Upgrade pip and install requirements (if requirements.txt exists)
Write-Info "Upgrading pip..."
python -m pip install --upgrade pip

if (Test-Path "requirements.txt") {
    Write-Info "Installing Python dependencies from requirements.txt ..."
    pip install -r requirements.txt
    if ($LASTEXITCODE -ne 0) {
        Write-Err "pip install returned an error. Check the output above for details."
        exit 1
    }
} else {
    Write-Info "requirements.txt not found in this folder. Skipping pip install."
}

# 6) Optional: help user install wkhtmltopdf
if ($InstallWkhtmltopdf) {
    Write-Info "Opening wkhtmltopdf download page in browser..."
    Start-Process "https://wkhtmltopdf.org/downloads.html"
    Write-Succ "Please download the appropriate Windows package and install it. Then add the wkhtmltopdf.exe folder to your PATH or note its path for Settings."
}

Write-Succ "Environment prepared."

# 7) If -Run switch provided, start the dashboard with Streamlit
if ($Run) {
    Write-Info "Starting Streamlit dashboard... (this will block the current shell)"
    Write-Info "If you want to run it in background, run: Start-Process -NoNewWindow -FilePath 'streamlit' -ArgumentList 'run dashboard_streamlit.py'"
    try {
        streamlit run dashboard_streamlit.py
    } catch {
        Write-Err "Failed to start Streamlit. Ensure 'streamlit' is installed in the virtual environment and PATH is set for the activated venv."
        exit 1
    }
} else {
    Write-Info "Installer finished. To start the dashboard now run:\n    . .\.venv\Scripts\Activate.ps1\n    streamlit run dashboard_streamlit.py"
}

Write-Succ "Done."