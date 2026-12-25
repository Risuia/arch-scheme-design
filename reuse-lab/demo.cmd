@echo off
setlocal
cd /d "%~dp0"
set "PY=python"
where py >nul 2>nul && set "PY=py -3"
%PY% check_flow.py || goto done
if not exist ".reuse-local\demo\request.json" %PY% flow.py init ".reuse-local\demo"
%PY% flow.py run ".reuse-local\demo"
%PY% -c "import json,pathlib,os;p=pathlib.Path('.reuse-local/demo/out');os.startfile(str(p/json.loads((p/'current.json').read_text())['run_id']))"
:done
pause
