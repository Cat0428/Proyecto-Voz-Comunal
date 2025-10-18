@echo off
echo ========================================
echo Voz Comunal - Instalacion
echo ========================================
echo.

echo Verificando Python...
python --version >nul 2>&1
if errorlevel 1 (
    echo ERROR: Python no esta instalado o no esta en el PATH
    echo Por favor instala Python 3.8 o superior
    pause
    exit /b 1
)

echo Python encontrado!
echo.

echo Instalando dependencias...
pip install -r requirements.txt
if errorlevel 1 (
    echo ERROR: No se pudieron instalar las dependencias
    pause
    exit /b 1
)

echo.
echo Configurando base de datos...
python setup.py
if errorlevel 1 (
    echo ERROR: No se pudo configurar la base de datos
    pause
    exit /b 1
)

echo.
echo ========================================
echo Instalacion completada!
echo ========================================
echo.
echo Para iniciar la aplicacion:
echo   python app.py
echo.
echo Luego visita: http://localhost:5000
echo Usuario admin: admin
echo Contrasena: admin123
echo.
pause


