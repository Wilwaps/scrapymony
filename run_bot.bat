@echo off
echo.
echo ====================================================
echo    INICIANDO BOT DE INTELIGENCIA DE MERCADO
echo ====================================================
echo.

call .\venv\Scripts\activate

python -m src.analicer_telegram.standalone_bot

echo.
echo ====================================================
echo      EL BOT SE HA DETENIDO
echo ====================================================
echo.
pause
