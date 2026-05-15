@echo off
echo =========================================
echo   Job Agent - Install Dependencies
echo =========================================
echo.

python -m pip install "numpy>=1.26" requests beautifulsoup4 lxml markdownify pydantic regex tls-client pandas
python -m pip install python-jobspy --no-deps

echo.
echo =========================================
echo   Done! Now:
echo   1. Edit config.json with your API keys
echo   2. Run:  python main.py
echo =========================================
pause
