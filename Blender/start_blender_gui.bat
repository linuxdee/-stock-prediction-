@echo off
REM ================================================================================
REM Blender GUI 模式启动脚本（带 MCP 插件）
REM ================================================================================

setlocal enabledelayedexpansion

REM 配置路径
set BLENDER_PATH=E:\blender-5.0.1\blender.exe
set WORK_DIR=E:\ProgramCodes\ClaudeCodes\Blender

echo ================================================================================
echo Blender GUI 启动脚本（带 MCP）
echo ================================================================================
echo.
echo Blender 路径：%BLENDER_PATH%
echo 工作目录：%WORK_DIR%
echo.
echo ================================================================================
echo.

REM 检查 Blender 是否存在
if not exist "%BLENDER_PATH%" (
    echo [错误] Blender 未找到：%BLENDER_PATH%
    pause
    exit /b 1
)

echo [信息] 正在启动 Blender GUI 模式...
echo [提示] Blender 窗口将打开，请保持运行以维持 MCP 连接
echo.

REM 启动 Blender GUI 模式
REM 不使用 -b 参数，让 Blender 在前台运行
REM 不需要指定 .blend 文件，Blender 会使用默认场景
start "" "%BLENDER_PATH%"

echo [成功] Blender GUI 已启动！
echo.
echo 现在你可以：
echo   1. 在 Blender 中运行脚本：Scripting 工作区 → 打开脚本 → 运行
echo   2. 通过 Claude 使用 MCP 控制 Blender
echo.

timeout /t 3 /nobreak >nul
