@echo off
cd /d "%~dp0"
where node >nul 2>nul || (echo Install Node.js 22 or newer first. & pause & exit /b 1)
if not exist .env (
  copy .env.example .env >nul
  echo Enter your API key and password, then save and close Notepad.
  notepad .env
)
start "" http://127.0.0.1:3000/
npm start
pause
