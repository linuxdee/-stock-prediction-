#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
真实的冬天场景 - 雪花飘落动画 + 真实山形
"""

import bpy
import math
import random
from mathutils import Vector

def clear_scene():
    """清理场景"""
    bpy.ops.object.select_all(action='SELECT')
    bpy.ops.object.delete()

def setup_scene():
    """设置场景"""
    scene = bpy.context.scene
    scene.render.engine = 'BLENDER_EEVEE'
    scene.eevee.taa_render_samples = 64

    # 世界环境
    world = bpy.data.worlds.new("World")
    scene.world = world
    world.use_nodes = True
    nodes = world.node_tree.nodes
    bg = nodes.get("Background")
    if bg:
        bg.inputs['Color'].default_value = (0.65, 0.75, 0.9, 1)

    print("  ✓ 场景设置完成")

def create_realistic_mountain(name, location, scale):
    """创建真实的山形"""
    # 使用 icosphere 作为基础
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=5, radius=1, location=location)
    mountain = bpy.context.active_object
    mountain.name = name
    mountain.scale = scale

    # 添加 displacement modifier 创建真实地形
    disp = mountain.modifiers.new(name="Displacement", type='DISPLACE')

    # 创建纹理
    texture = bpy.data.textures.new(name=f"{name}_texture", type='CLOUDS')
    disp.texture = texture
    disp.strength = 0.6  # 地形起伏高度
    disp.texture_coords = 'LOCAL'

    # 添加细分增加细节
    subsurf = mountain.modifiers.new(name="Subsurf", type='SUBSURF')
    subsurf.levels = 2
    subsurf.render_levels = 2

    # 山体材质
    mat = bpy.data.materials.new(name=f"{name}_mat")
    mat.use_nodes = True
    nodes = mat.node_tree.nodes
    bsdf = nodes.get("Principled BSDF")

    # 根据距离调整颜色（大气透视）
    dist_factor = 1.0 - (abs(location[1]) / 100.0)
    base_color = (0.6 * dist_factor, 0.65 * dist_factor, 0.7 * dist_factor, 1)
    bsdf.inputs['Base Color'].default_value = base_color
    bsdf.inputs['Roughness'].default_value = 0.85

    mountain.data.materials.append(mat)

    return mountain

def create_mountains():
    """创建山脉系统"""
    mountains = []

    # 远山（更大、更淡、更远）
    far_mountains = [
        ("FarMtn_Left", (-35, -70, 0), (30, 20, 12)),
        ("FarMtn_Center", (-5, -80, 0), (35, 22, 14)),
        ("FarMtn_Right", (30, -75, 0), (28, 18, 11)),
    ]

    for name, loc, scale in far_mountains:
        mtn = create_realistic_mountain(name, loc, scale)
        mountains.append(mtn)

    # 中景山脉
    mid_mountains = [
        ("MidMtn_1", (-20, -45, 0), (15, 12, 8)),
        ("MidMtn_2", (8, -50, 0), (18, 14, 9)),
    ]

    for name, loc, scale in mid_mountains:
        mtn = create_realistic_mountain(name, loc, scale)
        mountains.append(mtn)

    print(f"  ✓ 创建了 {len(mountains)} 座真实的山")
    return mountains

def create_snowy_ground():
    """创建雪地"""
    bpy.ops.mesh.primitive_plane_add(size=120, location=(0, 0, -0.5))
    ground = bpy.context.active_object
    ground.name = "SnowGround"

    # 地形起伏
    disp = ground.modifiers.new(name="GroundDisp", type='DISPLACE')
    texture = bpy.data.textures.new(name="GroundTex", type='CLOUDS')
    disp.texture = texture
    disp.strength = 1.2

    # 雪地材质
    mat = bpy.data.materials.new(name="SnowGroundMat")
    mat.use_nodes = True
    bsdf = mat.node_tree.nodes.get("Principled BSDF")
    bsdf.inputs['Base Color'].default_value = (0.92, 0.94, 0.97, 1)
    bsdf.inputs['Roughness'].default_value = 0.88

    ground.data.materials.append(mat)
    return ground

def create_frozen_river():
    """创建冰封河流"""
    # 使用曲线创建弯曲的河流
    curve = bpy.data.curves.new(name="RiverCurve", type='CURVE')
    polyline = curve.splines.new('POLY')

    # 添加曲线点
    points = [
        (-40, 10, 0),
        (-20, 5, 0),
        (0, 8, 0),
        (20, 3, 0),
        (40, 7, 0)
    ]

    polyline.points.add(len(points) - 1)

    for i, point in enumerate(points):
        polyline.points[i].co = point + (1,)

    # 创建曲线对象
    river_obj = bpy.data.objects.new("FrozenRiver", curve)
    bpy.context.scene.collection.objects.link(river_obj)

    # 添加几何数据和宽度
    bevel = curve.bevel_object_set(bpy.data.objects.new("RiverBevel", bpy.data.meshes.new("BevelMesh")))
    bevel.scale = (1, 1, 1)

    # 为河流创建几何体
    curve.dimensions = '3D'
    curve.bevel_depth = 3
    curve.bevel_resolution = 4

    # 冰材质
    mat = bpy.data.materials.new(name="IceMat")
    mat.use_nodes = True
    bsdf = mat.node_tree.nodes.get("Principled BSDF")
    bsdf.inputs['Base Color'].default_value = (0.75, 0.85, 0.95, 1)
    bsdf.inputs['Roughness'].default_value = 0.2
    bsdf.inputs['Metallic'].default_value = 0.1

    river_obj.data.materials.append(mat)
    river_obj.location = (0, 0, -0.4)

    return river_obj

def create_icy_tree(location):
    """创建冰树"""
    # 树干
    bpy.ops.mesh.primitive_cylinder_add(
        radius=0.3,
        depth=5,
        location=(location[0], location[1], location[2] + 2.5),
        rotation=(0, 0, 0)
    )
    trunk = bpy.context.active_object
    trunk.name = f"Tree_Trunk_{int(location[0])}"

    mat = bpy.data.materials.new(name=f"TrunkMat_{int(location[0])}")
    mat.use_nodes = True
    bsdf = mat.node_tree.nodes.get("Principled BSDF")
    bsdf.inputs['Base Color'].default_value = (0.25, 0.2, 0.15, 1)
    bsdf.inputs['Roughness'].default_value = 0.9
    trunk.data.materials.append(mat)

    # 树冠（被雪覆盖）
    bpy.ops.mesh.primitive_ico_sphere_add(
        subdivisions=2,
        radius=2,
        location=(location[0], location[1], location[2] + 5)
    )
    foliage = bpy.context.active_object
    foliage.name = f"Tree_Foliage_{int(location[0])}"

    mat = bpy.data.materials.new(name=f"FoliageMat_{int(location[0])}")
    mat.use_nodes = True
    bsdf = mat.node_tree.nodes.get("Principled BSDF")
    bsdf.inputs['Base Color'].default_value = (0.85, 0.88, 0.92, 1)
    bsdf.inputs['Roughness'].default_value = 0.95
    foliage.data.materials.append(mat)

    return trunk, foliage

def create_trees():
    """创建多棵树"""
    trees = []
    locations = [
        (-8, 5, 0),
        (12, -2, 0),
        (-5, 12, 0),
        (8, 8, 0),
    ]

    for loc in locations:
        trunk, foliage = create_icy_tree(loc)
        trees.append((trunk, foliage))

    print(f"  ✓ 创建了 {len(trees)} 棵冰树")
    return trees

def create_snow_particles():
    """创建雪花粒子系统"""
    # 发射器
    bpy.ops.mesh.primitive_cube_add(size=1, location=(0, 0, 30))
    emitter = bpy.context.active_object
    emitter.name = "SnowEmitter"
    emitter.scale = (80, 80, 50)
    emitter.hide_render = True
    emitter.hide_set(True)

    # 粒子系统
    mod = emitter.modifiers.new(name="SnowParticles", type='PARTICLE_SYSTEM')
    psys = mod.particle_system
    settings = psys.settings

    # 参数
    settings.count = 15000
    settings.frame_start = 1
    settings.frame_end = 300
    settings.lifetime = 280
    settings.lifetime_random = 0.5

    settings.emit_from = 'VOLUME'
    settings.distribution = 'RAND'
    settings.use_render_emitter = False

    # 物理
    settings.physics_type = 'NEWTON'
    settings.mass = 0.01
    settings.particle_size = 0.2
    settings.size_random = 0.6

    # 速度
    settings.normal_factor = 0.1
    settings.tangent_factor = 0.08
    settings.factor_random = 0.8
    settings.angular_velocity_factor = 1.0

    # HALO 渲染
    settings.render_type = 'HALO'
    settings.halo_step = 8

    print(f"  ✓ 粒子系统创建完成：{settings.count} 个雪花")
    return emitter

def create_wind_forces(emitter):
    """创建风力场"""
    mod = emitter.modifiers.get("SnowParticles")
    settings = mod.particle_system.settings

    # 主风
    wind = bpy.data.objects.new("Wind", None)
    bpy.context.scene.collection.objects.link(wind)
    wind.force_field.type = 'WIND'
    wind.force_field.strength = 0.35
    wind.force_field.flow = 0.6
    wind.force_field.noise = 1.5
    wind.location = (20, 0, 35)
    wind.hide_set(True)

    # 湍流
    turb = bpy.data.objects.new("Turbulence", None)
    bpy.context.scene.collection.objects.link(turb)
    turb.force_field.type = 'TURBULENCE'
    turb.force_field.strength = 0.25
    turb.force_field.size = 12
    turb.location = (0, 0, 25)
    turb.hide_set(True)

    # 力场权重
    settings.effector_weights.gravity = 0.03
    settings.effector_weights.wind = 2.5
    settings.effector_weights.turbulence = 2.0

    print("  ✓ 风力场创建完成")

def create_lighting():
    """创建光照"""
    # 太阳
    sun_data = bpy.data.lights.new('Sun', type='SUN')
    sun_obj = bpy.data.objects.new('Sun', sun_data)
    bpy.context.scene.collection.objects.link(sun_obj)
    sun_obj.location = (15, 20, 40)
    sun_data.energy = 4.5
    sun_data.angle = 0.4

    # 环境光
    hemi_data = bpy.data.lights.new('Ambient', type='HEMI')
    hemi_obj = bpy.data.objects.new('Ambient', hemi_data)
    bpy.context.scene.collection.objects.link(hemi_obj)
    hemi_obj.location = (0, 0, 25)
    hemi_data.energy = 0.6

    print("  ✓ 光照创建完成")

def setup_camera():
    """设置相机"""
    camera_data = bpy.data.cameras.new("Camera")
    camera_obj = bpy.data.objects.new("Camera", camera_data)
    bpy.context.scene.collection.objects.link(camera_obj)

    camera_obj.location = (25, -35, 12)

    # 计算朝向
    direction = Vector((0, 0, 2)) - camera_obj.location
    rot_quat = direction.to_track_quat('-Z', 'Y')
    camera_obj.rotation_euler = rot_quat.to_euler()

    bpy.context.scene.camera = camera_obj

    print("  ✓ 相机创建完成")
    return camera_obj

def create_real_winter_scene():
    """创建真实的冬天场景"""
    print("\n" + "="*55)
    print("创建真实的冬天场景")
    print("="*55 + "\n")

    print("1. 清理场景...")
    clear_scene()

    print("2. 设置场景...")
    setup_scene()

    print("3. 创建雪地...")
    create_snowy_ground()

    print("4. 创建真实的山脉...")
    mountains = create_mountains()

    print("5. 创建冰封河流...")
    river = create_frozen_river()

    print("6. 创建冰树...")
    trees = create_trees()

    print("7. 创建雪花粒子...")
    emitter = create_snow_particles()

    print("8. 创建风力场...")
    create_wind_forces(emitter)

    print("9. 创建光照...")
    create_lighting()

    print("10. 设置相机...")
    camera = setup_camera()

    # 动画设置
    scene = bpy.context.scene
    scene.frame_start = 1
    scene.frame_end = 200
    scene.render.fps = 24

    # 设置当前帧到中间位置，让粒子开始飘落
    scene.frame_set(50)

    print("\n" + "="*55)
    print("✓ 真实冬天场景创建完成！")
    print("="*55)
    print("\n场景特点：")
    print(f"  • ⛰️  {len(mountains)} 座真实的山（displacement 建模）")
    print(f"  • ❄️  15000 片雪花（HALO 渲染）")
    print(f"  • 🏔️  冰封河流（曲线创建）")
    print(f"  • 🌲️  {len(trees)} 棵冰树")
    print(f"  • 💨  风力场系统")
    print(f"  • ☀️  电影级光照")
    print("\n操作说明：")
    print(f"  • 按空格键播放动画（雪花会飘落）")
    print(f"  • 当前帧：{scene.frame_current}（可以看到更多雪花）")
    print(f"  • 按F12渲染场景")
    print(f"  • 按Home键聚焦所有对象")
    print(f"\n提示：")
    print(f"  • 山体使用 displacement modifier 创建真实地形")
    print(f"  • 雪花会从左向右缓缓飘落")
    print(f"  • 按M键切换到材质视图查看山形细节")
    print("="*55 + "\n")

if __name__ == "__main__":
    create_real_winter_scene()
