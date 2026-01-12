# Blender MCP + 高品质下雪场景

本项目配置了 Blender MCP (Model Context Protocol) 服务器，允许通过 Claude AI 控制 Blender 生成高品质 3D 场景。

## 🌟 特色功能

### 高品质下雪场景生成器
- ✅ **15000 个雪花粒子** - 物理真实的飘落效果
- ✅ **多层风力系统** - 主风 + 湍流 + 旋涡 + 次级风
- ✅ **照片级材质** - 次表面散射、透明度、折射
- ✅ **电影级光照** - 太阳光 + 天空光 + 边缘光 + 柔光
- ✅ **体积雾效果** - 大气透视感
- ✅ **山脉地形** - 程序化生成的雪山

## 环境信息

- **Blender 安装路径**: `E:\blender-5.0.1\blender.exe`
- **Python 版本**: 3.12+
- **MCP 包**: blender-mcp 1.5+

## 文件说明

### 高品质下雪场景

| 文件 | 说明 |
|------|------|
| `high_quality_snow_scene.py` | **高品质下雪场景生成器（推荐）** |
| `winter_scene.py` | 基础下雪场景脚本 |
| `test_snow_scene.py` | 场景测试脚本 |

### MCP 配置和启动

| 文件 | 说明 |
|------|------|
| `.mcp.json` | MCP 服务器配置文件（新版） |
| `start_blender_mcp.bat` | 后台启动脚本 |
| `start_blender_gui.bat` | GUI 启动脚本 |
| `addon.py` | Blender 插件（Socket 服务器） |
| `mcp_config.json` | 旧版 MCP 配置（参考） |

## 安装步骤

### 1. 安装 Blender MCP 包

```bash
pip install blender-mcp
```

### 2. 验证安装

```bash
python -m blender_mcp.cli --help
```

### 3. 配置 Claude Code

项目已包含 `.mcp.json` 配置文件，Claude Code 会自动识别。

---

## 🚀 快速开始

### 方法一：直接运行场景脚本（最简单）

1. **启动 Blender**

   双击 `start_blender_gui.bat`

2. **运行场景脚本**

   - 在 Blender 中切换到 `Scripting` 工作区
   - 打开 `high_quality_snow_scene.py`
   - 点击 `Run Script`

3. **查看效果**

   - 按 `Space` 播放动画
   - 按 `F12` 渲染当前帧

### 方法二：后台生成场景

```bash
start_blender_mcp.bat
```

### 方法三：通过 Claude MCP 控制（推荐）

1. 启动 Blender GUI（`start_blender_gui.bat`）
2. 在 Claude Code 中通过对话控制 Blender

---

## 🎬 高品质场景技术规格

### 场景组成

| 组件 | 数量 | 说明 |
|------|------|------|
| 雪花粒子 | 15000 | 物理模拟飘落 |
| 风力场 | 4 | 主风 + 湍流 + 旋涡 + 次级风 |
| 灯光 | 4 | 太阳 + 天空 + 边缘 + 柔光 |
| 山体 | 3 | 远景山脉 |
| 材质 | 3 | 雪花 + 雪地 + 山体 |

### 渲染设置

- **渲染引擎**: Cycles
- **设备**: GPU 优先
- **采样**: 256（高质量）
- **光线反弹**: 12 次
- **去噪**: OPTIX
- **帧率**: 24 fps
- **动画**: 300 帧（12.5 秒）

---

## 📝 命令行使用

### 后台运行场景脚本

```bash
"E:\blender-5.0.1\blender.exe" -b -P high_quality_snow_scene.py
```

### 运行测试脚本

```bash
"E:\blender-5.0.1\blender.exe" -b -P test_snow_scene.py
```

### 渲染动画

```bash
"E:\blender-5.0.1\blender.exe" -b -E CYCLES -o //render_ -F PNG -a
```

参数说明：
- `-b`: 后台模式
- `-P`: 执行 Python 脚本
- `-E`: 渲染引擎
- `-o`: 输出路径
- `-F`: 输出格式
- `-a`: 渲染动画

---

## 🔧 高级配置

### 修改粒子数量

编辑 `high_quality_snow_scene.py`：

```python
settings.count = 15000  # 改为你想要的数量
```

### 调整风力强度

```python
wind1.force_field.strength = 0.32  # 主风力
turb.force_field.strength = 0.28   # 湍流强度
```

### 改变渲染质量

```python
scene.cycles.samples = 256  # 降低到 128 可加快渲染
```

---

## 🐛 故障排除

### 问题 1：MCP 连接失败

**症状**: Claude Code 无法连接到 Blender

**解决方案**:
1. 确认 Blender 正在运行（使用 `start_blender_gui.bat` 启动）
2. 检查 `.mcp.json` 中的路径是否正确
3. 重启 Blender 和 Claude Code

### 问题 2：粒子不显示

**症状**: 运行脚本后看不到雪花

**解决方案**:
1. 检查帧数是否超过 1（粒子需要时间生成）
2. 按 `Space` 播放动画查看动态效果
3. 运行 `test_snow_scene.py` 诊断问题

### 问题 3：渲染太慢

**症状**: 渲染时间过长

**解决方案**:
1. 降低采样数：`scene.cycles.samples = 128`
2. 减少粒子数量：`settings.count = 8000`
3. 使用 Eevee 引擎预览：`scene.render.engine = 'BLENDER_EEVEE'`

### 问题 4：blender-mcp 安装失败

**症状**: `pip install` 报错

**解决方案**:
```bash
# 升级 pip
python -m pip install --upgrade pip

# 使用国内镜像
pip install blender-mcp -i https://pypi.tuna.tsinghua.edu.cn/simple
```

### 问题 5：雪花飘动不自然

**症状**: 雪花直直下落，没有飘动感

**解决方案**:
1. 增加风力强度：`wind.force_field.strength = 0.5`
2. 降低重力：`effector_weights.gravity = 0.01`
3. 增加湍流：`turb.force_field.strength = 0.4`

---

## 📚 参考资源

- [Blender MCP GitHub](https://github.com/ahujasid/blender-mcp) - 官方 MCP 服务器实现
- [Blender Python API](https://docs.blender.org/api/current/) - 完整 API 文档
- [MCP 规范](https://modelcontextprotocol.io/) - 协议规范
- [Blender 5.0 文档](https://docs.blender.org/) - 官方文档

---

## 📄 许可证

MIT License

---

**祝你使用愉快！创建美丽的下雪场景吧！** ❄️✨

---

## 版本历史

### v1.0 (2025-01-10)
- ✨ 高品质下雪场景生成器
- ✅ MCP 配置和启动脚本
- 📝 完整文档和测试脚本
