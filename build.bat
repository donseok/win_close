@echo off
echo ========================================
echo   Windows 자동 종료 프로그램 빌드
echo ========================================
echo.

REM PyInstaller 설치 확인 및 설치
pip show pyinstaller >nul 2>&1
if errorlevel 1 (
    echo PyInstaller 설치 중...
    pip install pyinstaller
)

echo.
echo 빌드 시작...
echo.

REM 단일 exe 파일로 빌드 (콘솔 창 없이)
pyinstaller --onefile --windowed --name "WinShutdown" --clean win_shutdown.py

echo.
echo ========================================
if exist "dist\WinShutdown.exe" (
    echo 빌드 완료!
    echo 실행 파일: dist\WinShutdown.exe
) else (
    echo 빌드 실패. 오류를 확인하세요.
)
echo ========================================
pause
