#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
真实的下雪场景 - 雪花纷飞 + 远山 + 河川
雪花轻盈飘落，不是像雨一样掉下来
"""

import bpy
import math
import random

def clear_scene():
    """清理场景"""
    bpy.ops.object.select_all(action='SELECT')
    bpy.ops.object.delete()

def setup_renderer():
    """设置渲染器"""
    scene = bpy.context.scene
    scene.render.engine = 'BLENDER_EEVEE'
    scene.eevee.taa_render_samples = 64

    # 设置背景颜色为冷色调
    world = bpy.data.worlds.new("World")
    scene.world = world
    world.use_nodes = True
    bg = world.node_tree.nodes.get("Background")
    if bg:
        bg.inputs['Color'].default_value = (0.65, 0.75, 0.88, 1)

    # 雾效
    scene.world.mist_settings.use_mist = True
    scene.world.mist_settings.start = 20
    scene.world.mist_settings.depth = 50
    scene.world.mist_settings.falloff = 'QUADRATIC'

    print("  ✓ 渲染器设置完成")

def create_snowy_ground():
    """创建雪地"""
    bpy.ops.mesh.primitive_plane_add(size=100, location=(0, 0, -1))
    ground = bpy.context.active_object
    ground.name = "SnowyGround"

    # 添加地面起伏
    mod = ground.modifiers.new(name="GroundDisplace", type='DISPLACE')
    texture = bpy.data.textures.new(name="GroundNoise", type='CLOUDS')
    mod.texture = texture
    mod.strength = 1.5

    # 材质
    mat = bpy.data.materials.new(name="SnowGroundMat")
    mat.use_nodes = True
    bsdf = mat.node_tree.nodes.get("Principled BSDF")
    bsdf.inputs['Base Color'].default_value = (0.94, 0.96, 0.98, 1)
    bsdf.inputs['Roughness'].default_value = 0.85

    ground.data.materials.append(mat)
    return ground

def create_frozen_river():
    """创建冰封河川"""
    # 创建河流平面
    bpy.ops.mesh.primitive_plane_add(size=80, location=(0, -15, -0.9))
    river = bpy.context.active_object
    river.name = "FrozenRiver"

    # 设置河流形状（弯曲）
    mod = river.modifiers.new(name="RiverCurve", type='SIMPLE_DEFORM')
    if hasattr(mod, 'deform_mode'):
        mod.deform_mode = 'BEND'
        mod.factor = 0.15

    # 冰材质
    mat = bpy.data.materials.new(name="IceMat")
    mat.use_nodes = True
    bsdf = mat.node_tree.nodes.get("Principled BSDF")
    bsdf.inputs['Base Color'].default_value = (0.7, 0.85, 0.95, 1)
    bsdf.inputs['Roughness'].default_value = 0.15
    bsdf.inputs['Metallic'].default_value = 0.3
    bsdf.inputs['Transmission'].default_value = 0.4
    bsdf.inputs['IOR'].default_value = 1.31

    # 混合模式
    try:
        mat.blend_method = 'BLEND'
    except:
        pass

    river.data.materials.append(mat)
    return river

def create_mountains():
    """创建远山"""
    mountains = []

    # 创建多座山峰
    mountain_locations = [
        (-30, -60, 0, 20, 12, 8, "FarLeft"),
        (-10, -70, 0, 25, 15, 10, "FarCenter"),
        (20, -65, 0, 22, 14, 9, "FarRight"),
        (0, -55, 0, 18, 10, 7, "Near"),
    ]

    for i, (x, y, z, sx, sy, sz, name) in enumerate(mountain_locations):
        # 使用二十面体创建山峰
        bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=3, radius=1, location=(x, y, z))
        mountain = bpy.context.active_object
        mountain.name = f"Mountain_{name}"

        # 缩放成山峰形状
        mountain.scale = (sx, sy, sz)

        # 添加噪声变形
        mod = mountain.modifiers.new(name="MountainNoise", type='DISPLACE')
        texture = bpy.data.textures.new(name=f"MtnNoise_{i}", type='CLOUDS')
        mod.texture = texture
        mod.strength = 0.8
        mod.texture_coords = 'LOCAL'

        # 山体材质
        mat = bpy.data.materials.new(name=f"MountainMat_{i}")
        mat.use_nodes = True
        bsdf = mat.node_tree.nodes.get("Principled BSDF")

        # 渐变色（远处的山更淡）
        color_factor = 1.0 - (i * 0.1)
        bsdf.inputs['Base Color'].default_value = (
            0.7 * color_factor, 0.75 * color_factor, 0.82 * color_factor, 1
        )
        bsdf.inputs['Roughness'].default_value = 0.9

        mountain.data.materials.append(mat)
        mountains.append(mountain)

    return mountains

def create_snow_particles():
    """创建雪花粒子系统 - 轻盈飘落"""
    # 创建发射器
    bpy.ops.mesh.primitive_cube_add(size=1, location=(0, 0, 25))
    emitter = bpy.context.active_object
    emitter.name = "SnowEmitter"
    emitter.scale = (60, 60, 40)
    emitter.hide_render = True
    emitter.hide_set(True)

    # 创建粒子系统
    mod = emitter.modifiers.new(name="SnowParticles", type='PARTICLE_SYSTEM')
    psys = mod.particle_system
    settings = psys.settings

    # 基本参数
    settings.count = 12000  # 粒子数量
    settings.frame_start = 1
    settings.frame_end = 400
    settings.lifetime = 400
    settings.lifetime_random = 0.6

    # 发射设置
    settings.emit_from = 'VOLUME'
    settings.distribution = 'RAND'
    settings.use_render_emitter = False

    # === 关键：物理设置让雪花轻盈飘落 ===
    settings.physics_type = 'NEWTON'
    settings.mass = 0.002  # 非常轻的质量！
    settings.particle_size = 0.25  # HALO 大小
    settings.size_random = 0.7
    settings.drag_factor = 0.4  # 高空气阻力

    # === 速度设置 - 让雪花横向飘动 ===
    settings.normal_factor = 0.2  # 增加初始扩散
    settings.tangent_factor = 0.15  # 增加横向速度
    settings.factor_random = 1.0  # 完全随机
    settings.angular_velocity_factor = 2.0  # 大幅增加旋转

    # === HALO 渲染 ===
    settings.render_type = 'HALO'
    settings.halo_step = 6

    return emitter

def create_wind_systems(emitter):
    """创建多层风力系统 - 让雪花飘起来"""
    mod = emitter.modifiers.get("SnowParticles")
    settings = mod.particle_system.settings

    # 1. 强主风 - 横向吹
    wind1 = bpy.data.objects.new("MainWind", None)
    bpy.context.scene.collection.objects.link(wind1)
    wind1.force_field.type = 'WIND'
    wind1.force_field.strength = 0.6  # 强风力
    wind1.force_field.flow = 0.8  # 横向流动
    wind1.force_field.noise = 2.0
    wind1.location = (20, 0, 30)
    wind1.scale = (20, 10, 10)
    wind1.hide_set(True)

    # 2. 湍流 - 让雪花随机飘动
    turb = bpy.data.objects.new("Turbulence", None)
    bpy.context.scene.collection.objects.link(turb)
    turb.force_field.type = 'TURBULENCE'
    turb.force_field.strength = 0.4
    turb.force_field.size = 15.0
    turb.location = (0, 0, 20)
    turb.scale = (30, 30, 20)
    turb.hide_set(True)

    # 3. 旋涡风 - 增加旋转感
    vortex = bpy.data.objects.new("Vortex", None)
    bpy.context.scene.collection.objects.link(vortex)
    vortex.force_field.type = 'VORTEX'
    vortex.force_field.strength = 0.3
    vortex.location = (-10, -10, 25)
    vortex.hide_set(True)

    # 4. 侧向阵风
    cross_wind = bpy.data.objects.new("CrossWind", None)
    bpy.context.scene.collection.objects.link(cross_wind)
    cross_wind.force_field.type = 'WIND'
    cross_wind.force_field.strength = 0.35
    cross_wind.force_field.flow = 0.6
    cross_wind.force_field.noise = 3.0
    cross_wind.location = (-15, 15, 28)
    cross_wind.hide_set(True)

    # === 关键：力场权重 - 降低重力，增加风力 ===
    settings.effector_weights.gravity = 0.005  # 极低重力！
    settings.effector_weights.wind = 4.0  # 强风力影响
    settings.effector_weights.turbulence = 3.0  # 强湍流
    settings.effector_weights.vortex = 2.0  # 强旋涡

    print("  ✓ 风力系统创建完成（4层风力）")

def create_icy_branches():
    """添加冰枝装饰"""
    # 创建简单的树枝形状
    for i in range(5):
        x = random.uniform(-8, 8)
        z = random.uniform(0, 3)
        rotation_z = random.uniform(0, math.pi)

        # 创建圆柱体作为树枝
        bpy.ops.mesh.primitive_cylinder_add(
            radius=0.08,
            depth=3,
            location=(x, 8, z),
            rotation=(math.radians(80), 0, rotation_z)
        )
        branch = bpy.context.active_object
        branch.name = f"IcyBranch_{i}"

        # 树枝材质
        mat = bpy.data.materials.new(name=f"BranchMat_{i}")
        mat.use_nodes = True
        bsdf = mat.node_tree.nodes.get("Principled BSDF")
        bsdf.inputs['Base Color'].default_value = (0.3, 0.25, 0.2, 1)
        bsdf.inputs['Roughness'].default_value = 0.9

        branch.data.materials.append(mat)

def create_lighting():
    """创建光照系统"""
    # 主光源 - 冷色调太阳
    sun_data = bpy.data.lights.new('SunLight', type='SUN')
    sun_obj = bpy.data.objects.new('SunLight', sun_data)
    bpy.context.scene.collection.objects.link(sun_obj)
    sun_obj.location = (15, 20, 35)
    sun_data.energy = 4
    sun_data.angle = 0.4
    sun_data.color = (0.85, 0.9, 1.0, 1)

    # 环境光
    hemi_data = bpy.data.lights.new('AmbientLight', type='HEMI')
    hemi_obj = bpy.data.objects.new('AmbientLight', hemi_data)
    bpy.context.scene.collection.objects.link(hemi_obj)
    hemi_obj.location = (0, 0, 20)
    hemi_data.energy = 0.6
    hemi_data.color = (0.6, 0.7, 0.85, 1)

    # 边缘光 - 增加轮廓
    area_data = bpy.data.lights.new('RimLight', type='AREA')
    area_obj = bpy.data.objects.new('RimLight', area_data)
    bpy.context.scene.collection.objects.link(area_obj)
    area_obj.location = (-8, 5, 10)
    area_data.energy = 150
    area_data.size = 5
    area_data.color = (0.7, 0.8, 1.0, 1)

    print("  ✓ 光照系统创建完成")

def setup_camera():
    """设置相机"""
    camera_data = bpy.data.cameras.new("CameraData")
    camera = bpy.data.objects.new("Camera", camera_data)

    bpy.context.scene.collection.objects.link(camera)
    camera.location = (18, -20, 10)
    camera.rotation_euler = (math.radians(75), 0, math.radians(25))

    bpy.context.scene.camera = camera
    return camera

def create_winter_scene():
    """创建完整的冬天场景"""
    print("\n" + "="*55)
    print("创建真实的冬天场景 - 雪花纷飞 + 远山 + 河川")
    print("="*55 + "\n")

    # 清理
    print("1. 清理场景...")
    clear_scene()

    # 设置渲染器
    print("2. 设置渲染器和环境...")
    setup_renderer()

    # 创建雪地
    print("3. 创建雪地...")
    create_snowy_ground()

    # 创建冰封河川
    print("4. 创建冰封河川...")
    create_frozen_river()

    # 创建远山
    print("5. 创建远山...")
    mountains = create_mountains()
    print(f"  ✓ 创建了 {len(mountains)} 座山峰")

    # 创建冰枝
    print("6. 创建冰枝装饰...")
    create_icy_branches()

    # 创建粒子系统
    print("7. 创建雪花粒子（轻盈飘落）...")
    emitter = create_snow_particles()

    # 创建风力系统
    print("8. 创建多层风力系统...")
    create_wind_systems(emitter)

    # 创建光照
    print("9. 创建光照...")
    create_lighting()

    # 设置相机
    print("10. 设置相机...")
    camera = setup_camera()

    # 动画设置
    scene = bpy.context.scene
    scene.frame_start = 1
    scene.frame_end = 300
    scene.render.fps = 24

    print("\n" + "="*55)
    print("✓ 冬天场景创建完成！")
    print("="*55)
    print("\n场景特点：")
    print(f"  • ❄️ 12000片雪花轻盈飘落（不是下雨！）")
    print(f"  • ⛰️  4座远山作为背景")
    print(f"  • 🏔️  冰封河川横贯场景")
    print(f"  • 🌫️  体积雾营造深度")
    print(f"  • 💨  4层风力让雪花横向飘动")
    print(f"  • 🌲️  5根冰枝作为前景装饰")
    print("\n物理参数：")
    print(f"  • 质量：0.002（极轻）")
    print(f"  • 重力：0.005（极低）")
    print(f"  • 空气阻力：0.4（高阻力）")
    print(f"  • 侧向风力：4.0（强风力）")
    print("\n操作说明：")
    print(f"  • 按空格键播放动画")
    print(f"  • 按F12渲染当前帧")
    print(f"  • 按Z键切换显示模式")
    print(f"\n提示：")
    print(f"  • 雪花会从左向右缓缓飘落")
    print(f"  • 建议从第60帧开始查看最佳效果")
    print(f"  • 可以按小键盘3查看侧视效果")
    print("="*55 + "\n")

if __name__ == "__main__":
    create_winter_scene()
