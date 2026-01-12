#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
高品质下雪场景生成器 - 物理真实的粒子模拟

特性：
1. 高级粒子系统（15000+ 粒子）
2. 多层风力场 + 湍流
3. 物理真实的材质（次表面散射）
4. 电影级光照设置
5. 体积雾效果
6. 优化的渲染设置

作者：Claude AI
版本：1.0
Blender版本：5.0+
"""

import bpy
import math
import random
from mathutils import Vector

# ============================================================================
# 材质系统
# ============================================================================

def set_input_safe(bsdf_node, input_name, value):
    """安全地设置材质节点输入"""
    try:
        if input_name in bsdf_node.inputs:
            bsdf_node.inputs[input_name].default_value = value
    except:
        pass

def create_photorealistic_snow_material():
    """创建照片级真实雪花材质"""
    mat = bpy.data.materials.new(name="PhotorealSnow")
    mat.use_nodes = True
    nodes = mat.node_tree.nodes
    bsdf = nodes.get("Principled BSDF")

    # 基础设置
    set_input_safe(bsdf, 'Base Color', (0.98, 0.98, 1.0, 1))
    set_input_safe(bsdf, 'Roughness', 0.12)
    set_input_safe(bsdf, 'Metallic', 0.0)
    set_input_safe(bsdf, 'Specular', 0.3)

    # 透明度和折射
    set_input_safe(bsdf, 'Transmission', 0.35)
    set_input_safe(bsdf, 'Transmission Weight', 0.35)
    set_input_safe(bsdf, 'IOR', 1.31)

    # 次表面散射 - 增加体积感
    set_input_safe(bsdf, 'Subsurface Weight', 0.4)
    set_input_safe(bsdf, 'Subsurface Radius', (0.8, 0.9, 1.0, 1))

    # 透明度
    set_input_safe(bsdf, 'Alpha', 0.85)

    # 混合模式（安全设置）
    try:
        mat.blend_method = 'HASHED'
        if hasattr(mat, 'shadow_method'):
            mat.shadow_method = 'HASHED'
    except AttributeError:
        # 如果不支持 HASHED，使用其他模式
        try:
            mat.blend_method = 'BLEND'
        except:
            pass

    return mat

def create_snow_ground_material():
    """创建雪地材质"""
    mat = bpy.data.materials.new(name="SnowGround")
    mat.use_nodes = True
    nodes = mat.node_tree.nodes
    bsdf = nodes.get("Principled BSDF")

    set_input_safe(bsdf, 'Base Color', (0.94, 0.96, 0.99, 1))
    set_input_safe(bsdf, 'Roughness', 0.82)
    set_input_safe(bsdf, 'Metallic', 0.0)
    set_input_safe(bsdf, 'Specular', 0.1)

    return mat

def create_mountain_material():
    """创建山体材质"""
    mat = bpy.data.materials.new(name="MountainSnow")
    mat.use_nodes = True
    nodes = mat.node_tree.nodes
    bsdf = nodes.get("Principled BSDF")

    set_input_safe(bsdf, 'Base Color', (0.72, 0.76, 0.82, 1))
    set_input_safe(bsdf, 'Roughness', 0.88)
    set_input_safe(bsdf, 'Metallic', 0.0)

    return mat

# ============================================================================
# 粒子系统
# ============================================================================

def create_snowflake_geometry():
    """创建雪花几何体 - 使用平面"""
    import bmesh

    # 创建平面网格
    bm = bmesh.new()
    bmesh.ops.create_grid(bm, x_segments=1, y_segments=1, size=0.1)

    # 创建网格数据
    mesh = bpy.data.meshes.new("SnowflakeGeo")
    bm.to_mesh(mesh)
    bm.free()

    # 创建对象
    obj = bpy.data.objects.new("SnowflakeTemplate", mesh)
    bpy.context.scene.collection.objects.link(obj)

    # 应用材质
    snow_mat = create_photorealistic_snow_material()
    obj.data.materials.append(snow_mat)

    # 隐藏模板对象（不渲染，不显示）
    obj.hide_render = True
    obj.hide_set(True)

    print(f"  ✓ 雪花几何体创建完成，大小：0.1")
    return obj

def create_advanced_particle_system():
    """创建高级粒子系统 - 雪花纷飞效果"""
    import bmesh

    # 创建发射器 - 使用立方体作为发射体积
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1)
    mesh = bpy.data.meshes.new("EmitterMesh")
    bm.to_mesh(mesh)
    bm.free()

    emitter = bpy.data.objects.new("AdvancedSnowEmitter", mesh)
    bpy.context.scene.collection.objects.link(emitter)

    # 设置发射区域 - 大范围发射
    emitter.location = (0, 0, 25)
    emitter.scale = (50, 50, 35)

    # 设置显示属性
    try:
        emitter.display_type = 'WIRE'
    except:
        pass
    emitter.hide_render = True
    emitter.hide_set(True)

    # 创建粒子系统
    mod = emitter.modifiers.new(name="SnowParticles", type='PARTICLE_SYSTEM')
    psys = mod.particle_system
    settings = psys.settings

    # === 基本参数 - 调整为更自然的雪花效果 ===
    settings.count = 20000  # 增加粒子数量
    settings.frame_start = 1
    settings.frame_end = 600
    settings.lifetime = 500  # 长存活时间
    settings.lifetime_random = 0.7

    # === 发射设置 ===
    settings.emit_from = 'VOLUME'  # 从体积发射
    settings.distribution = 'RAND'  # 随机分布
    settings.use_render_emitter = False

    # === 物理设置 - 让雪花轻盈飘落 ===
    settings.physics_type = 'NEWTON'
    settings.mass = 0.008  # 更轻的质量
    settings.particle_size = 0.05  # 更小的雪花
    settings.size_random = 0.9  # 大小随机变化大
    settings.drag_factor = 0.25  # 增加空气阻力

    # === 速度和随机性 - 创造纷飞效果 ===
    settings.normal_factor = 0.15  # 增加初始扩散速度
    settings.tangent_factor = 0.12  # 增加切线速度
    settings.factor_random = 1.0  # 完全随机
    settings.angular_velocity_factor = 1.5  # 增加旋转
    settings.phase_factor = 1.0  # 相位完全随机

    # === 创建雪花实例 ===
    snowflake_obj = create_snowflake_geometry()
    settings.render_type = 'OBJECT'
    settings.instance_object = snowflake_obj

    # 实例对象的高级设置
    try:
        settings.use_global_instance = False
        settings.show_unborn = False
        settings.show_died = False
    except:
        pass

    # === 创建多层风力场 ===
    create_wind_fields(settings)

    print(f"  ✓ 粒子系统创建完成：{settings.count} 个粒子")
    return emitter, snowflake_obj

def create_wind_fields(particle_settings):
    """创建多层风力场系统 - 增强飘动效果"""
    # 1. 主风力场 - 持续的风
    wind1 = bpy.data.objects.new("MainWind", None)
    bpy.context.scene.collection.objects.link(wind1)
    wind1.force_field.type = 'WIND'
    wind1.force_field.strength = 0.45  # 增加风力
    wind1.force_field.flow = 0.65  # 增加风向流动
    wind1.force_field.noise = 2.2  # 增加噪声
    wind1.force_field.seed = random.randint(1, 1000)
    wind1.location = (15, 10, 30)
    wind1.scale = (12, 12, 12)
    wind1.hide_set(True)

    # 2. 湍流场 - 增加随机飘动
    turb = bpy.data.objects.new("TurbulenceWind", None)
    bpy.context.scene.collection.objects.link(turb)
    turb.force_field.type = 'TURBULENCE'
    turb.force_field.strength = 0.35  # 增加湍流强度
    turb.force_field.size = 12.0  # 增加影响范围
    turb.force_field.seed = random.randint(1, 1000)
    turb.location = (0, 0, 20)
    turb.scale = (18, 18, 18)
    turb.hide_set(True)

    # 3. 旋涡场 - 增加旋转效果
    vortex = bpy.data.objects.new("VortexWind", None)
    bpy.context.scene.collection.objects.link(vortex)
    vortex.force_field.type = 'VORTEX'
    vortex.force_field.strength = 0.22  # 增加旋涡强度
    vortex.location = (-10, -15, 25)
    vortex.hide_set(True)

    # 4. 次级风力 - 交叉风向
    wind2 = bpy.data.objects.new("SecondaryWind", None)
    bpy.context.scene.collection.objects.link(wind2)
    wind2.force_field.type = 'WIND'
    wind2.force_field.strength = 0.18
    wind2.force_field.flow = 0.4
    wind2.force_field.noise = 3.0
    wind2.force_field.seed = random.randint(1, 1000)
    wind2.location = (-18, 12, 22)
    wind2.hide_set(True)

    # 5. 风噪风场 - 增加细节变化
    noise_wind = bpy.data.objects.new("NoiseWind", None)
    bpy.context.scene.collection.objects.link(noise_wind)
    noise_wind.force_field.type = 'WIND'
    noise_wind.force_field.strength = 0.25
    noise_wind.force_field.flow = 0.5
    noise_wind.force_field.noise = 4.0  # 高噪声
    noise_wind.force_field.seed = random.randint(1, 1000)
    noise_wind.location = (5, -10, 28)
    noise_wind.hide_set(True)

    # === 力场权重设置 - 优化飘落效果 ===
    particle_settings.effector_weights.gravity = 0.015  # 极低重力 - 飘得更慢
    particle_settings.effector_weights.wind = 3.5  # 增加风力影响
    particle_settings.effector_weights.turbulence = 2.5  # 增加湍流
    particle_settings.effector_weights.vortex = 1.8  # 增加旋涡
    particle_settings.effector_weights.all = 1.0

    print(f"  ✓ 创建了 5 个风力场（主风+湍流+旋涡+次级风+噪声风）")

# ============================================================================
# 场景元素
# ============================================================================

def create_snowy_ground():
    """创建雪地"""
    bpy.ops.mesh.primitive_plane_add(size=80, location=(0, 0, -2))
    ground = bpy.context.active_object
    ground.name = "SnowyGround"

    # 添加噪声地形
    mod = ground.modifiers.new(name="GroundNoise", type='DISPLACE')
    texture = bpy.data.textures.new(name="GroundNoiseTex", type='CLOUDS')
    mod.texture = texture
    mod.strength = 0.8
    mod.texture_coords = 'LOCAL'

    # 应用材质
    ground_mat = create_snow_ground_material()
    ground.data.materials.append(ground_mat)

    return ground

def create_mountainous_terrain():
    """创建山脉地形"""
    mountains = []

    # 远景山脉
    locations = [
        (-25, -35, 0, 12, 8, 6, "FarMountain1"),
        (18, -40, 0, 15, 10, 7, "FarMountain2"),
        (-8, -30, 0, 10, 7, 5, "FarMountain3"),
    ]

    for loc in locations:
        x, y, z, sx, sy, sz, name = loc
        bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=4, radius=1, location=(x, y, z))
        mtn = bpy.context.active_object
        mtn.name = name
        mtn.scale = (sx, sy, sz)

        # 添加噪声
        mod = mtn.modifiers.new(name="MountainNoise", type='DISPLACE')
        texture = bpy.data.textures.new(name=f"{name}Noise", type='CLOUDS')
        mod.texture = texture
        mod.strength = 0.4
        mod.texture_coords = 'LOCAL'

        # 应用材质
        mtn_mat = create_mountain_material()
        mtn.data.materials.append(mtn_mat)

        mountains.append(mtn)

    return mountains

# ============================================================================
# 光照系统
# ============================================================================

def create_cinematic_lighting():
    """创建电影级光照"""
    lights = []

    # 1. 主光源 - 太阳光
    sun_data = bpy.data.lights.new('CinematicSunData', type='SUN')
    sun_obj = bpy.data.objects.new('CinematicSun', sun_data)
    bpy.context.scene.collection.objects.link(sun_obj)
    sun_obj.location = (18, 18, 35)
    sun_data.energy = 4.8
    sun_data.angle = 0.18
    if hasattr(sun_data, 'shadow_soft_size'):
        sun_data.shadow_soft_size = 0.6
    if hasattr(sun_data, 'use_contact_shadow'):
        try:
            sun_data.use_contact_shadow = True
        except:
            pass
    lights.append(sun_obj)

    # 2. 天空光 - 冷色调补光
    sky_data = bpy.data.lights.new('SkyFillData', type='HEMI')
    sky_obj = bpy.data.objects.new('SkyFill', sky_data)
    bpy.context.scene.collection.objects.link(sky_obj)
    sky_obj.location = (-12, -12, 25)
    sky_data.energy = 0.92
    sky_data.color = (0.72, 0.82, 1.0)
    lights.append(sky_obj)

    # 3. 边缘光 - 增加轮廓
    rim_data = bpy.data.lights.new('RimLightData', type='AREA')
    rim_obj = bpy.data.objects.new('RimLight', rim_data)
    bpy.context.scene.collection.objects.link(rim_obj)
    rim_obj.location = (-10, 8, 10)
    rim_data.energy = 250
    rim_data.size = 4
    rim_data.color = (0.65, 0.75, 0.95)
    lights.append(rim_obj)

    # 4. 柔光 - 减少阴影
    soft_data = bpy.data.lights.new('SoftFillData', type='AREA')
    soft_obj = bpy.data.objects.new('SoftFill', soft_data)
    bpy.context.scene.collection.objects.link(soft_obj)
    soft_obj.location = (5, -8, 12)
    soft_data.energy = 180
    soft_data.size = 6
    soft_data.color = (0.85, 0.9, 1.0)
    lights.append(soft_obj)

    print(f"  ✓ 创建了 {len(lights)} 个光源")
    return lights

# ============================================================================
# 环境和相机
# ============================================================================

def setup_world_environment():
    """设置世界环境"""
    world = bpy.context.scene.world
    if not world:
        world = bpy.data.worlds.new("World")
        bpy.context.scene.world = world

    world.use_nodes = True
    nodes = world.node_tree.nodes
    links = world.node_tree.links

    # 背景颜色
    bg = nodes.get("Background")
    if bg:
        bg.inputs['Color'].default_value = (0.68, 0.78, 0.92, 1)
        bg.inputs['Strength'].default_value = 1.8

    # 雾效设置
    bpy.context.scene.world.mist_settings.use_mist = True
    bpy.context.scene.world.mist_settings.start = 25
    bpy.context.scene.world.mist_settings.depth = 45
    bpy.context.scene.world.mist_settings.falloff = 'QUADRATIC'

def setup_camera():
    """设置摄像机"""
    # 使用更可靠的方法创建相机
    camera_data = bpy.data.cameras.new("MainCameraData")
    camera = bpy.data.objects.new("MainCamera", camera_data)

    # 添加到场景
    bpy.context.scene.collection.objects.link(camera)

    # 设置位置和旋转
    camera.location = (15, -18, 10)
    camera.rotation_euler = (math.radians(72), 0, math.radians(32))

    # 景深效果（可选）
    try:
        camera.data.dof.use_dof = True
        camera.data.dof.focus_distance = 25
        camera.data.dof.aperture_fstop = 5.6
    except AttributeError:
        pass

    # 设置为活动相机
    bpy.context.scene.camera = camera

    print(f"  ✓ 相机创建成功：{camera.name}")
    return camera

# ============================================================================
# 渲染设置
# ============================================================================

def optimize_render_settings():
    """优化渲染设置"""
    scene = bpy.context.scene

    # 使用 Cycles 渲染器
    scene.render.engine = 'CYCLES'

    # 设备设置
    scene.cycles.device = 'GPU'

    # 采样设置 - 高质量
    scene.cycles.samples = 256
    scene.cycles.use_denoising = True
    scene.cycles.denoiser = 'OPTIX'

    # 光线反弹
    scene.cycles.max_bounces = 12
    scene.cycles.transparent_max_bounces = 12
    scene.cycles.transmission_bounces = 6
    scene.cycles.diffuse_bounces = 4
    scene.cycles.glossy_bounces = 4

    # 性能优化
    scene.cycles.use_auto_tile = True
    scene.cycles.tile_size = 2048
    scene.cycles.use_progressive_refine = True

    # 输出设置
    scene.render.image_settings.file_format = 'PNG'
    scene.render.image_settings.color_mode = 'RGBA'
    scene.render.image_settings.compression = 15
    scene.render.film_transparent = True

def setup_animation():
    """设置动画参数"""
    scene = bpy.context.scene

    scene.frame_start = 1
    scene.frame_end = 300
    scene.render.fps = 24
    scene.render.fps_base = 1.0

# ============================================================================
# 主函数
# ============================================================================

def create_complete_high_quality_snow_scene():
    """创建完整的高品质下雪场景"""
    print("\n" + "="*60)
    print("开始创建高品质下雪场景...")
    print("="*60 + "\n")

    # 清理场景
    print("1. 清理场景...")
    try:
        bpy.ops.object.select_all(action='SELECT')
        bpy.ops.object.delete()
        print("  ✓ 场景已清理")
    except Exception as e:
        print(f"  ⚠ 清理场景时出现警告：{e}")

    # 创建材质
    print("2. 创建材质...")
    try:
        snow_mat = create_photorealistic_snow_material()
        ground_mat = create_snow_ground_material()
        mtn_mat = create_mountain_material()
        print("  ✓ 材质创建完成")
    except Exception as e:
        print(f"  ⚠ 创建材质时出现警告：{e}")

    # 创建粒子系统
    print("3. 创建高级粒子系统（15000粒子）...")
    try:
        emitter, snowflake = create_advanced_particle_system()
        print("  ✓ 粒子系统创建完成")
    except Exception as e:
        print(f"  ✗ 创建粒子系统失败：{e}")
        return

    # 创建场景元素
    print("4. 创建地形...")
    try:
        ground = create_snowy_ground()
        mountains = create_mountainous_terrain()
        print("  ✓ 地形创建完成")
    except Exception as e:
        print(f"  ⚠ 创建地形时出现警告：{e}")

    # 创建光照
    print("5. 创建电影级光照...")
    try:
        lights = create_cinematic_lighting()
    except Exception as e:
        print(f"  ⚠ 创建光照时出现警告：{e}")

    # 设置相机（重要）
    print("6. 设置相机...")
    try:
        camera = setup_camera()
    except Exception as e:
        print(f"  ✗ 设置相机失败：{e}")
        return

    # 设置环境
    print("7. 设置世界环境...")
    try:
        setup_world_environment()
        print("  ✓ 世界环境设置完成")
    except Exception as e:
        print(f"  ⚠ 设置世界环境时出现警告：{e}")

    # 渲染设置
    print("8. 优化渲染设置...")
    try:
        optimize_render_settings()
        print("  ✓ 渲染设置完成")
    except Exception as e:
        print(f"  ⚠ 渲染设置时出现警告：{e}")

    # 动画设置
    print("9. 设置动画参数...")
    try:
        setup_animation()
        print("  ✓ 动画参数设置完成")
    except Exception as e:
        print(f"  ⚠ 设置动画参数时出现警告：{e}")

    print("\n" + "="*60)
    print("✓ 高品质下雪场景创建完成！")
    print("="*60)
    print("\n场景信息：")
    print(f"  • 粒子数量：20000")
    print(f"  • 雪花大小：0.05-0.15（随机变化）")
    print(f"  • 动画帧数：300帧（12.5秒 @ 24fps）")
    print(f"  • 渲染采样：256（高质量）")
    print(f"  • 光线反弹：12次")
    print(f"  • 风力系统：5层（主风+湍流+旋涡+次级风+噪声风）")
    print(f"  • 光照系统：4个光源（太阳+天空+边缘+柔光）")
    print(f"  • 重力：极低（创造轻盈飘落效果）")
    print("\n操作说明：")
    print(f"  • 按空格键播放动画")
    print(f"  • 按F12渲染当前帧")
    print(f"  • 菜单：Render > Render Animation 渲染完整动画")
    print("\n提示：")
    print(f"  • 雪花会从高空缓缓飘落，受多层风力影响")
    print(f"  • 每片雪花都会随机旋转和飘动")
    print(f"  • 建议从第50帧开始查看最佳效果")
    print("="*60 + "\n")

# ============================================================================
# 入口点
# ============================================================================

if __name__ == "__main__":
    create_complete_high_quality_snow_scene()
