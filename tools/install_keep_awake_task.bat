@echo off
rem Creates the Windows task "ROBERT TV keep awake":
rem every 10 minutes, Monday-Friday 07:00-17:00, runs keep_tv_awake.py without a window.
rem Run this once (double-click). Pair with the TV first: py -3.12 keep_tv_awake.py --pair
setlocal
set PYW=
rem Prefer Python 3.12 (needed by the LG library); fall back to any pythonw on PATH.
for /f "delims=" %%i in ('py -3.12 -c "import sys,os;print(os.path.join(os.path.dirname(sys.executable),'pythonw.exe'))" 2^>nul') do set "PYW=%%i"
if not defined PYW for /f "delims=" %%i in ('where pythonw 2^>nul') do if not defined PYW set "PYW=%%i"
if not defined PYW (
  echo Could not find Python. Install Python 3.12 from python.org, then run this again.
  pause & exit /b 1
)
echo Using %PYW%
set "SCRIPT=%~dp0keep_tv_awake.py"
schtasks /Create /F /TN "ROBERT TV keep awake" /SC WEEKLY /D MON,TUE,WED,THU,FRI /ST 07:00 /RI 10 /DU 10:00 /TR "\"%PYW%\" \"%SCRIPT%\""
if errorlevel 1 ( echo Could not create the task. & pause & exit /b 1 )
echo.
echo Done. The task runs every 10 minutes, Mon-Fri 07:00-17:00.
echo Change the times in Task Scheduler (task "ROBERT TV keep awake") if needed.
pause
