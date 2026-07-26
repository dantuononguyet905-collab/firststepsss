@echo off
echo Installing dependencies...
pip install -r requirements.txt

echo.
echo Building OzonAnalytics.exe...
pyinstaller --onefile --windowed --name OzonAnalytics gui.py

echo.
echo Build complete. The executable can be found in the dist/ folder.
pause
