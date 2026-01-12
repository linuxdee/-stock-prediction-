#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""测试 Blender 是否能正常运行"""

import bpy
import sys

# 写入日志文件
log_path = "E:/ProgramCodes/ClaudeCodes/Blender/blender_test_log.txt"
with open(log_path, "w", encoding="utf-8") as f:
    f.write("Blender Python 执行成功！\n")
    f.write(f"Blender 版本: {bpy.app.version_string}\n")
    f.write(f"Python 版本: {sys.version}\n")

print("测试脚本执行成功！")
print(f"日志已保存到: {log_path}")
