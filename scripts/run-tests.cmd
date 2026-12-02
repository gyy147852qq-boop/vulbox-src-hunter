@echo off
pushd "%~dp0.."
python -m unittest discover -s tests -v
set RC=%ERRORLEVEL%
popd
exit /b %RC%
