@echo off
TITLE Servidor de Gestão de Alunos (Produção)
COLOR 0B
echo ===================================================
echo  INICIANDO SERVIDOR DE PRODUCAO (WAITRESS)
echo  Acesse em: http://localhost:5000
echo ===================================================
echo.
echo Pressione Ctrl+C nesta janela para parar o servidor.
echo.

:: Antes de rodar, garanta que o DB existe rodando
:: 'iniciar_servidor.bat' pelo menos uma vez.

:: 'app:app' significa "procure no arquivo app.py pela variável app"
waitress-serve --host=0.0.0.0 --port=5001 app:app

echo Servidor encerrado.
pause > nul
