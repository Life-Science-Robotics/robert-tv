@echo off
rem Weekly data push: commits and pushes ONLY robert-data.locked.json, when it has changed.
rem Page changes (index.html etc.) are pushed by hand with GitHub Desktop, never by this file.
rem Run by Windows Task Scheduler every Monday at 09:30, after the weekly update; or double-click it.
cd /d "%~dp0.." || exit /b 1
git pull --quiet
git add robert-data.locked.json
git diff --cached --quiet && (echo No change to push. & exit /b 0)
git commit -m "Weekly map data update %date%" -- robert-data.locked.json
git push
