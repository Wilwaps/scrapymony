@echo off
echo.
echo ======================================
echo    INICIANDO PRUEBA DE VIGOR
echo ======================================
echo.

call .\venv\Scripts\activate

python binance_scraper.py

echo.
echo ======================================
echo      PRUEBA DE VIGOR FINALIZADA
echo ======================================
echo.
pause
