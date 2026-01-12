#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Blender冬天场景生成器
包含：飘动雪花、山川、冰枝
"""

import bpy
import random
import math
from mathutils import Vector

def clear_scene():
    """清除场景中的所有对象"""
    bpy.ops.object.select_all(action='SELECT')
    bpy.ops.object.delete()

def set_input_safe(bsdf_node, input_name, value):
    """安全地设置材质节点输入"""
    try:
        if input_name in bsdf_node.inputs:
            bsdf_node.inputs[input_name].default_value = value
    except:
        pass

def setup_materials():
    """创建材质"""
    materials = {}

    # 雪花材质
    snow_mat = bpy.data.materials.new(name="SnowMaterial")
    snow_mat.use_nodes = True
    nodes = snow_mat.node_tree.nodes
    bsdf = nodes.get("Principled BSDF")
    set_input_safe(bsdf, 'Base Color', (1, 1, 1, 1))
    set_input_safe(bsdf, 'Metallic', 0.0)
    set_input_safe(bsdf, 'Roughness', 0.1)
    set_input_safe(bsdf, 'Transmission', 0.3)
    set_input_safe(bsdf, 'Transmission Weight', 0.3)
    set_input_safe(bsdf, 'Alpha', 0.9)
    materials['snow'] = snow_mat

    # 冰材质
    ice_mat = bpy.data.materials.new(name="IceMaterial")
    ice_mat.use_nodes = True
    nodes = ice_mat.node_tree.nodes
    bsdf = nodes.get("Principled BSDF")
    set_input_safe(bsdf, 'Base Color', (0.8, 0.9, 1, 1))
    set_input_safe(bsdf, 'Metallic', 0.2)
    set_input_safe(bsdf, 'Roughness', 0.05)
    set_input_safe(bsdf, 'Transmission', 0.8)
    set_input_safe(bsdf, 'Transmission Weight', 0.8)
    set_input_safe(bsdf, 'IOR', 1.31)
    set_input_safe(bsdf, 'Alpha', 0.7)
    materials['ice'] = ice_mat

    # 树枝材质
    branch_mat = bpy.data.materials.new(name="BranchMaterial")
    branch_mat.use_nodes = True
    nodes = branch_mat.node_tree.nodes
    bsdf = nodes.get("Principled BSDF")
    set_input_safe(bsdf, 'Base Color', (0.3, 0.2, 0.15, 1))
    set_input_safe(bsdf, 'Roughness', 0.8)
    materials['branch'] = branch_mat

    # 雪地材质
    snow_ground_mat = bpy.data.materials.new(name="SnowGroundMaterial")
    snow_ground_mat.use_nodes = True
    nodes = snow_ground_mat.node_tree.nodes
    bsdf = nodes.get("Principled BSDF")
    set_input_safe(bsdf, 'Base Color', (0.95, 0.97, 1, 1))
    set_input_safe(bsdf, 'Roughness', 0.9)
    materials['snow_ground'] = snow_ground_mat

    # 山体材质
    mountain_mat = bpy.data.materials.new(name="MountainMaterial")
    mountain_mat.use_nodes = True
    nodes = mountain_mat.node_tree.nodes
    bsdf = nodes.get("Principled BSDF")
    set_input_safe(bsdf, 'Base Color', (0.7, 0.75, 0.8, 1))
    set_input_safe(bsdf, 'Roughness', 0.85)
    materials['mountain'] = mountain_mat

    return materials

def create_snowflake_particles():
    """创建飘动的雪花粒子系统"""
    # 创建雪花发射器 - 使用立方体作为发射区域
    bpy.ops.mesh.primitive_cube_add(size=1, location=(0, 0, 15))
    emitter = bpy.context.active_object
    emitter.name = "SnowEmitter"
    emitter.scale = (30, 30, 20)  # 设置大的发射区域
    emitter.display_type = 'WIRE'  # 线框显示，不渲染
    emitter.hide_render = True

    # 创建雪花粒子系统
    modifier = emitter.modifiers.new(name="SnowParticles", type='PARTICLE_SYSTEM')
    particle_system = modifier.particle_system

    # 粒子设置
    settings = particle_system.settings
    settings.count = 8000  # 增加粒子数量
    settings.frame_start = 1
    settings.frame_end = 500
    settings.lifetime = 400  # 粒子存活时间
    settings.lifetime_random = 0.5
    settings.emit_from = 'VOLUME'  # 从体积发射
    settings.distribution = 'RAND'  # 随机分布
    settings.use_render_emitter = False

    # 粒子物理 - 使用更简单的物理
    settings.physics_type = 'NEWTON'
    settings.mass = 0.05
    settings.particle_size = 0.05
    settings.size_random = 0.7

    # 初始速度和随机性
    settings.normal_factor = 0.1  # 表面法线方向的初始速度
    settings.tangent_factor = 0.1  # 切线方向的初始速度
    settings.factor_random = 1.0  # 随机性
    settings.angular_velocity_factor = 0.5  # 旋转速度
    settings.phase_factor = 1.0  # 相位随机

    # 创建雪花对象作为粒子实例
    snowflake_mesh = bpy.data.meshes.new("SnowflakeMesh")
    snowflake_obj = bpy.data.objects.new("Snowflake", snowflake_mesh)
    bpy.context.scene.collection.objects.link(snowflake_obj)
    bpy.context.view_layer.objects.active = snowflake_obj
    bpy.ops.object.mode_set(mode='EDIT')
    bpy.ops.mesh.primitive_plane_add(size=0.15)  # 增大雪花尺寸
    bpy.ops.object.mode_set(mode='OBJECT')

    # 创建雪花材质
    snow_mat = bpy.data.materials.get("SnowMaterial")
    if snow_mat:
        # 使用混合模式使雪花有透明度
        snow_mat.blend_method = 'BLEND'
        snowflake_obj.data.materials.append(snow_mat)

    # 设置粒子渲染为对象
    settings.render_type = 'OBJECT'
    settings.instance_object = snowflake_obj

    # 添加风效 - 创建多个风力场
    wind_force = bpy.data.objects.new("WindForce", None)
    bpy.context.scene.collection.objects.link(wind_force)
    wind_force.force_field.type = 'WIND'
    wind_force.force_field.strength = 0.25  # 增加风力
    wind_force.force_field.flow = 0.5
    wind_force.force_field.noise = 1.0  # 增加噪声
    wind_force.force_field.seed = random.randint(1, 1000)
    wind_force.location = (10, 10, 20)
    wind_force.scale = (5, 5, 5)

    # 添加湍流风
    turb_force = bpy.data.objects.new("TurbulenceForce", None)
    bpy.context.scene.collection.objects.link(turb_force)
    turb_force.force_field.type = 'TURBULENCE'
    turb_force.force_field.strength = 0.15
    turb_force.force_field.size = 5.0
    turb_force.force_field.seed = random.randint(1, 1000)
    turb_force.location = (0, 0, 10)
    turb_force.scale = (10, 10, 10)

    # 设置粒子系统的力场
    settings.effector_weights.gravity = 0.05  # 降低重力，让雪花飘得更慢
    settings.effector_weights.wind = 2.0  # 增加风力影响
    settings.effector_weights.all = 1.0

    # 隐藏发射器和力场对象
    emitter.hide_set(True)
    wind_force.hide_set(True)
    turb_force.hide_set(True)

    return emitter, snowflake_obj

def create_mountain(location, scale, name="Mountain"):
    """创建山体"""
    # 创建山体基础
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=5, radius=1)
    mountain = bpy.context.active_object
    mountain.name = name
    mountain.location = location
    mountain.scale = scale

    # 添加噪声修改器使山体更自然
    mod = mountain.modifiers.new(name="MountainNoise", type='DISPLACE')

    # 创建简单的噪声纹理
    texture = bpy.data.textures.new(name="MountainNoiseTex", type='CLOUDS')

    mod.texture = texture
    mod.strength = 0.3
    mod.texture_coords = 'LOCAL'

    # 应用材质
    mountain_mat = bpy.data.materials.get("MountainMaterial")
    if mountain_mat:
        mountain.data.materials.append(mountain_mat)

    return mountain

def create_icy_branch(location, rotation=(0, 0, 0), scale=1.0):
    """创建带冰的树枝"""
    # 创建树枝曲线
    curve_data = bpy.data.curves.new(name="IcyBranchCurve", type='CURVE')
    curve_data.dimensions = '3D'
    curve_data.resolution_u = 12

    # 创建样条线
    spline = curve_data.splines.new('BEZIER')
    spline.bezier_points.add(5)

    # 设置曲线点
    points = [
        (0, 0, 0),
        (0.2, 0.3, 0.1),
        (0.4, 0.6, 0.2),
        (0.6, 0.8, 0.3),
        (0.8, 1.0, 0.4),
        (1.0, 1.2, 0.5)
    ]

    for i, point in enumerate(spline.bezier_points):
        point.co = points[i] + (1,)
        point.handle_left_type = 'AUTO'
        point.handle_right_type = 'AUTO'

    # 创建曲线对象
    branch_obj = bpy.data.objects.new("IcyBranch", curve_data)
    bpy.context.scene.collection.objects.link(branch_obj)
    branch_obj.location = location
    branch_obj.rotation_euler = rotation
    branch_obj.scale = (scale, scale, scale)

    # 添加几何属性设置粗细
    curve_data.bevel_depth = 0.03
    curve_data.bevel_resolution = 4

    # 应用树枝材质
    branch_mat = bpy.data.materials.get("BranchMaterial")
    if branch_mat:
        branch_obj.data.materials.append(branch_mat)

    # 创建冰棱
    ice_count = 8
    for i in range(ice_count):
        t = i / (ice_count - 1)

        # 计算沿曲线的位置
        curve_point = spline.bezier_points[min(i, 5)]
        pos = Vector(curve_point.co[:3])

        # 创建冰棱
        bpy.ops.mesh.primitive_cylinder_add(radius=0.01, depth=0.15, location=pos)
        icicle = bpy.context.active_object
        icicle.name = f"Icicle_{i}"

        # 随机旋转冰棱
        icicle.rotation_euler = (
            random.uniform(0, math.pi * 2),
            random.uniform(0, math.pi * 0.5),
            random.uniform(0, math.pi * 2)
        )

        # 应用冰材质
        ice_mat = bpy.data.materials.get("IceMaterial")
        if ice_mat:
            icicle.data.materials.append(ice_mat)

        # 将冰棱作为树枝的子对象
        icicle.parent = branch_obj
        icicle.location = (pos.x * scale, pos.y * scale, pos.z * scale)

    # 添加子树枝
    for i in range(3):
        bpy.ops.mesh.primitive_cylinder_add(radius=0.015, depth=0.4, location=(0, 0, 0))
        sub_branch = bpy.context.active_object
        sub_branch.name = f"SubBranch_{i}"

        # 随机位置和旋转
        t = (i + 1) / 4
        base_point = Vector(spline.bezier_points[min(i + 1, 5)].co[:3])

        sub_branch.location = (base_point.x * scale, base_point.y * scale, base_point.z * scale)
        sub_branch.rotation_euler = (
            random.uniform(-0.5, 0.5),
            random.uniform(-0.5, 0.5),
            random.uniform(0, math.pi * 2)
        )

        branch_mat = bpy.data.materials.get("BranchMaterial")
        if branch_mat:
            sub_branch.data.materials.append(branch_mat)

        sub_branch.parent = branch_obj

    return branch_obj

def create_snowy_ground():
    """创建雪地"""
    bpy.ops.mesh.primitive_plane_add(size=50, location=(0, 0, -1))
    ground = bpy.context.active_object
    ground.name = "SnowyGround"

    # 添加噪声修改器使地面更自然
    mod = ground.modifiers.new(name="GroundNoise", type='DISPLACE')
    texture = bpy.data.textures.new(name="GroundNoiseTex", type='CLOUDS')
    mod.texture = texture
    mod.strength = 0.5
    mod.texture_coords = 'LOCAL'

    # 应用雪地材质
    snow_ground_mat = bpy.data.materials.get("SnowGroundMaterial")
    if snow_ground_mat:
        ground.data.materials.append(snow_ground_mat)

    return ground

def setup_lighting_and_camera():
    """设置光照和摄像机"""
    # 创建太阳光
    bpy.ops.object.light_add(type='SUN', location=(10, 10, 20))
    sun = bpy.context.active_object
    sun.name = "WinterSun"
    sun.data.energy = 3
    sun.data.angle = 0.3

    # 创建冷色调的环境光
    bpy.ops.object.light_add(type='HEMI', location=(-5, -5, 10))
    hemi = bpy.context.active_object
    hemi.name = "AmbientLight"
    hemi.data.energy = 0.5
    hemi.data.color = (0.7, 0.8, 1)

    # 设置摄像机
    bpy.ops.object.camera_add(location=(8, -12, 6))
    camera = bpy.context.active_object
    camera.name = "MainCamera"

    # 设置摄像机角度
    camera.rotation_euler = (math.radians(70), 0, math.radians(30))

    # 设置为活动摄像机
    bpy.context.scene.camera = camera

    return camera

def setup_world():
    """设置世界环境"""
    world = bpy.context.scene.world
    if not world:
        world = bpy.data.worlds.new("World")
        bpy.context.scene.world = world

    world.use_nodes = True
    nodes = world.node_tree.nodes
    bg = nodes.get("Background")
    if bg:
        bg.inputs['Color'].default_value = (0.6, 0.7, 0.85, 1)
        bg.inputs['Strength'].default_value = 1.5

    # 添加雾效
    bpy.context.scene.world.mist_settings.use_mist = True
    bpy.context.scene.world.mist_settings.start = 15
    bpy.context.scene.world.mist_settings.depth = 30
    bpy.context.scene.world.mist_settings.falloff = 'QUADRATIC'

def create_complete_winter_scene():
    """创建完整的冬天场景"""
    # 清除场景
    clear_scene()

    # 设置材质
    materials = setup_materials()

    # 创建雪地
    create_snowy_ground()

    # 创建山体
    create_mountain(location=(-15, -20, 0), scale=(8, 6, 4), name="Mountain_Back1")
    create_mountain(location=(10, -25, 0), scale=(10, 7, 5), name="Mountain_Back2")
    create_mountain(location=(-8, -15, 0), scale=(5, 4, 3), name="Mountain_Front1")

    # 创建冰枝
    create_icy_branch(location=(3, -2, 2), rotation=(0.2, 0, 0.3), scale=1.5)
    create_icy_branch(location=(-2, 1, 1.5), rotation=(-0.1, 0.2, -0.5), scale=1.2)
    create_icy_branch(location=(5, 2, 2.5), rotation=(0.3, -0.1, 0.8), scale=1.8)

    # 创建雪花粒子系统
    create_snowflake_particles()

    # 设置光照和摄像机
    setup_lighting_and_camera()

    # 设置世界环境
    setup_world()

    # 设置渲染属性
    bpy.context.scene.render.engine = 'CYCLES'
    bpy.context.scene.cycles.device = 'GPU'
    bpy.context.scene.cycles.samples = 128
    bpy.context.scene.render.fps = 24
    bpy.context.scene.render.image_settings.file_format = 'PNG'

    print("冬天场景创建完成！")
    print("按 Space 键播放动画查看飘动的雪花")
    print("按 F12 或点击 Render > Render Image 渲染场景")

# 主函数
if __name__ == "__main__":
    create_complete_winter_scene()
