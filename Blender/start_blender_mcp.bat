@echo off
REM ================================================================================
REM Blender MCP Server 启动脚本
REM ================================================================================
REM
REM 功能：启动 Blender 并加载高品质下雪场景
REM 作者：Claude AI
REM 版本：1.0
REM
REM ================================================================================

setlocal enabledelayedexpansion

REM 配置路径
set BLENDER_PATH=E:\blender-5.0.1\blender.exe
set WORK_DIR=E:\ProgramCodes\ClaudeCodes\Blender
set SCENE_SCRIPT=%WORK_DIR%\high_quality_snow_scene.py

echo ================================================================================
echo Blender MCP Server - 启动脚本
echo ================================================================================
echo.
echo Blender 路径：%BLENDER_PATH%
echo 工作目录：%WORK_DIR%
echo 场景脚本：%SCENE_SCRIPT%
echo.
echo ================================================================================
echo.

REM 检查 Blender 是否存在
if not exist "%BLENDER_PATH%" (
    echo [错误] Blender 未找到：%BLENDER_PATH%
    echo 请确认 Blender 安装路径正确！
    pause
    exit /b 1
)

REM 检查场景脚本是否存在
if not exist "%SCENE_SCRIPT%" (
    echo [错误] 场景脚本未找到：%SCENE_SCRIPT%
    echo 请确保 high_quality_snow_scene.py 文件存在！
    pause
    exit /b 1
)

echo [信息] 正在启动 Blender 后台模式...
echo.

REM 启动 Blender 后台模式并执行脚本
REM -b: 后台模式（无GUI）
REM -P: 执行Python脚本
REM 不需要指定 .blend 文件，Blender 会使用默认场景
"%BLENDER_PATH%" -b -P "%SCENE_SCRIPT%"

if %ERRORLEVEL% EQU 0 (
    echo.
    echo ================================================================================
    echo [成功] Blender 场景创建完成！
    echo ================================================================================
    echo.
    echo 现在你可以：
    echo   1. 使用 Blender MCP 通过 Claude 控制 Blender
    echo   2. 在 Blender 中打开生成的场景进行预览
    echo.
) else (
    echo.
    echo ================================================================================
    echo [错误] Blender 执行失败！错误代码：%ERRORLEVEL%
    echo ================================================================================
    echo.
)

pause
