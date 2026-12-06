@echo off
rem Uruchamia recenzenta (Gemini w Antigravity CLI) na platnym koncie Google AI Pro/Plus.
rem Uzycie: dwuklik albo z folderu projektu:  tools\start_reviewer.cmd
rem Model: wybierz raz w agy poleceniem /model (wybor jest zapamietywany).
rem Opcjonalnie wymus: setx GEMINI_REVIEW_MODEL "identyfikator-z-agy-models"
cd /d "%~dp0\.."
if not exist review\NEXT_PROMPT.txt (
  echo Brak review\NEXT_PROMPT.txt. Najpierw niech Claude zbuduje paczke: /pcb-loop sch B
  pause
  exit /b 1
)
clip < review\NEXT_PROMPT.txt
echo.
echo Prompt skopiowany do schowka. Po starcie agy:
echo   1. sprawdz model (/model) i ustaw najmocniejszy z poziomem rozumowania Extra
echo   2. wklej prompt (Ctrl+V) i zatwierdz
echo Zatwierdzaj tylko odczyt plikow i zapis review\findings_round*.json. Nic wiecej.
echo.
if "%GEMINI_REVIEW_MODEL%"=="" (
  agy
) else (
  agy --model %GEMINI_REVIEW_MODEL%
)
