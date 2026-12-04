@echo off
setlocal
title HEDU LAB - Gerar a voz do Google (Zubenelgenubi)
cd /d "%~dp0_fonte"
echo.
echo  HEDU LAB - VOZ DEFINITIVA DO GOOGLE (Zubenelgenubi)
echo  ---------------------------------------------------
echo  1. Abra https://aistudio.google.com/apikey , entre com a sua conta Google e clique em "Criar chave de API" (e gratuito).
echo  2. Copie a chave e cole aqui embaixo. Ela fica guardada so na variavel de ambiente do seu usuario do Windows, nunca em arquivo.
echo.
if not "%GEMINI_API_KEY%"=="" (
  echo  Ja existe uma chave guardada neste computador. Aperte ENTER para usar a mesma, ou cole uma nova.
)
set "CHAVE="
set /p "CHAVE=  Cole a chave e aperte ENTER: "
if not "%CHAVE%"=="" (
  setx GEMINI_API_KEY "%CHAVE%" >nul
  set "GEMINI_API_KEY=%CHAVE%"
)
if "%GEMINI_API_KEY%"=="" (
  echo.
  echo  Nenhuma chave informada. Nada foi feito.
  pause
  exit /b 1
)
where python >nul 2>nul
if errorlevel 1 (
  echo.
  echo  Nao encontrei o Python neste computador. Instale em https://www.python.org/downloads/ ^(marque "Add python.exe to PATH"^) e rode este arquivo de novo.
  pause
  exit /b 1
)
echo.
echo  [1/3] Gravando a narracao das aulas com a voz do Google. Pode demorar. Se o limite gratuito do dia acabar,
echo        o programa avisa e para: rode este arquivo de novo amanha e ele continua de onde parou.
echo.
python -X utf8 motor\narrar_aulas.py --motor gemini
if errorlevel 1 goto montar
echo.
echo  [2/3] Regravando os videos de demonstracao com a voz do Google ^(precisa de internet^).
echo.
python -m pip install --quiet playwright >nul 2>nul
python -X utf8 motor\baixar_sims.py
python -X utf8 motor\gravar_demo.py --motor gemini
:montar
echo.
echo  [3/3] Atualizando o site.
python -X utf8 motor\montar.py
echo.
echo  Terminado. Abra o arquivo "ABRIR HEDU LAB.html". Se o programa parou por causa do limite do dia,
echo  rode este arquivo de novo amanha: o que ja foi gravado e aproveitado.
echo.
pause
