@echo off
REM Waterfall Interpreter Launcher
REM Uso: waterfall.bat arquivo.wt

if "%1"=="" (
    echo Uso: waterfall.bat ^<arquivo.wt^>
    echo Exemplo: waterfall.bat scripts\exemplo.wt
    exit /b 1
)

if not exist "%1" (
    echo Erro: Arquivo '%1' nao encontrado
    exit /b 1
)

REM Executa o interpretador Waterfall
python waterfall.py "%1"
