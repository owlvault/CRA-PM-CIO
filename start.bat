@echo off
echo Iniciando CIO Dashboard...

echo Seleccionando entorno...
cd /d "%~dp0backend"

echo Iniciando Backend de Analitica en FastAPI...
start cmd /k "python main.py"

echo Esperando 3 segundos...
timeout /t 3 /nobreak >nul

cd /d "%~dp0frontend"
echo Validando dependencias del Frontend...
if not exist node_modules (
    echo Instalando node_modules de Vite...
    call npm install
)

echo Iniciando Frontend Interactivo de Vite...
start cmd /k "npm run dev"

echo CIO Dashboard Inicializado Correctamente.
echo El entorno abrira su navegador pronto si soporta apertura automatica, sino visite http://localhost:5173
pause
