@echo off
chcp 936 >nul 2>nul
setlocal
title 卜 Divination - 一键烧录
echo ============================================
echo   卜 · 3D 卜卦台  一键烧录
echo   ESP32-S3-N16R8 + ST7789 240x240
echo ============================================
echo.
set "PORT=COM3"
set /p "PORT=请输入板子的 COM 口（直接回车用 COM3）："
echo.
echo [1/1] 正在烧录整片 16MB 镜像到 %PORT%，约 1 分钟……
"%~dp0esptool.exe" --chip esp32s3 --port %PORT% --baud 460800 --before default_reset --after hard_reset write_flash --flash_mode dio --flash_size 16MB --flash_freq 80m 0x0 "%~dp0divination-merged-16MB.bin"
if errorlevel 1 (
  echo.
  echo [失败] 烧录没成功：确认板子插好、用的是能传数据的 Type-C 线、COM 口填对了。
  pause
  exit /b 1
)
echo.
echo 完成！板子重启后：
echo   手机连 WiFi 热点 Divination（无密码）
echo   浏览器打开 http://192.168.4.1
echo   选 掷杯筊 / 六爻金钱卦 / 梅花易数 / 蓍草大衍筮法 / 答案之书
echo   点「抽」看 3D 动作、结果与卦象；手机另有卦辞详解与经典出处
echo   默认整帧水平镜像补偿，字在分棱镜里看是正的
echo   BOOT 键：短按直接起一卦，长按换下一种起卦法
echo.
pause
