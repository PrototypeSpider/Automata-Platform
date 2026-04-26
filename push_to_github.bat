@echo off
echo 🚀 Preparing to upload Automata-Platform to GitHub...
cd /d "j:\ToC Project\Automata-Platform"

:: Initialize Git if not already done
if not exist .git (
    echo Initializing local repository...
    git init
)

:: Add and Commit
echo Adding files...
git add .
echo Committing changes...
git commit -m "Initial Release: Automata IDE Platform v2.0"

:: Set Branch and Remote
echo Setting main branch...
git branch -M main

:: Remove origin if it exists to avoid error, then add new one
git remote remove origin >nul 2>&1
echo Adding remote: https://github.com/PrototypeSpider/Automata-Platform.git
git remote add origin https://github.com/PrototypeSpider/Automata-Platform.git

:: Push (Force push for initial release to overwrite GitHub boilerplates)
echo ⬆️ Pushing to GitHub (Force mode)...
echo (You may be prompted for credentials)
git push -f -u origin main

echo.
if %ERRORLEVEL% EQU 0 (
    echo ✅ SUCCESS! Your project is now on GitHub.
) else (
    echo ❌ FAILED! Please check if the repository exists and your internet connection.
)
pause
