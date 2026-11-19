@echo off
python "%~dp0ledger.py" check %*
exit /b %ERRORLEVEL%
