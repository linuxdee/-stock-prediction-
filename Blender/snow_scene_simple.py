#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
简单可靠的雪花场景生成器
使用 Blender 经典的 HALO 粒子渲染方式
"""

import bpy
import math
import random

def clear_scene():
    """清理场景"""
    bpy.ops.object.select_all(action='SELECT')
    bpy.ops.object.delete()

def setup_renderer():
    """设置渲染器为 Eevee（更快更稳定）"""
    scene = bpy.context.scene
    scene.render.engine = 'BLENDER_EEVEE'
    scene.eevee.taa_render_samples = 64
    print("  ✓ 使用 Eevee 渲染器")

def create_ground():
    """创建雪地"""
    bpy.ops.mesh.primitive_plane_add(size=60, location=(0, 0, -2))
    ground = bpy.context.active_object
    ground.name = "SnowGround"

    # 材质
    mat = bpy.data.materials.new(name="SnowGroundMat")
    mat.use_nodes = True
    bsdf = mat.node_tree.nodes.get("Principled BSDF")
    bsdf.inputs['Base Color'].default_value = (0.95, 0.97, 1.0, 1)
    bsdf.inputs['Roughness'].default_value = 0.9

    ground.data.materials.append(mat)
    print("  ✓ 雪地创建完成")
    return ground

def create_snow_particles():
    """创建雪花粒子系统 - 使用 HALO 渲染"""
    # 创建发射器 - 大立方体区域
    bpy.ops.mesh.primitive_cube_add(size=1, location=(0, 0, 20))
    emitter = bpy.context.active_object
    emitter.name = "SnowEmitter"
    emitter.scale = (40, 40, 25)
    emitter.hide_render = True

    # 创建粒子系统
    mod = emitter.modifiers.new(name="SnowParticles", type='PARTICLE_SYSTEM')
    psys = mod.particle_system
    settings = psys.settings

    # 基本参数
    settings.count = 8000  # 粒子数量
    settings.frame_start = 1
    settings.frame_end = 300
    settings.lifetime = 300
    settings.lifetime_random = 0.5

    # 发射设置
    settings.emit_from = 'VOLUME'
    settings.distribution = 'RAND'
    settings.use_render_emitter = False

    # 物理设置
    settings.physics_type = 'NEWTON'
    settings.mass = 0.05
    settings.particle_size = 0.3  # HALO 大小 - 这是关键！
    settings.size_random = 0.6

    # 速度设置
    settings.normal_factor = 0.05
    settings.tangent_factor = 0.03
    settings.factor_random = 0.8
    settings.angular_velocity_factor = 0.5

    # **关键：使用 HALO 渲染**
    settings.render_type = 'HALO'
    settings.halo_step = 5

    print(f"  ✓ 粒子系统创建完成：{settings.count} 个雪花（HALO 渲染）")

    return emitter

def create_wind_system(emitter):
    """创建风力系统"""
    mod = emitter.modifiers.get("SnowParticles")
    settings = mod.particle_system.settings

    # 主风力
    wind = bpy.data.objects.new("Wind", None)
    bpy.context.scene.collection.objects.link(wind)
    wind.force_field.type = 'WIND'
    wind.force_field.strength = 0.3
    wind.force_field.flow = 0.5
    wind.force_field.noise = 1.5
    wind.location = (10, 10, 25)
    wind.hide_set(True)

    # 湍流
    turb = bpy.data.objects.new("Turbulence", None)
    bpy.context.scene.collection.objects.link(turb)
    turb.force_field.type = 'TURBULENCE'
    turb.force_field.strength = 0.2
    turb.force_field.size = 8.0
    turb.location = (0, 0, 15)
    turb.hide_set(True)

    # 力场权重
    settings.effector_weights.gravity = 0.05
    settings.effector_weights.wind = 2.0
    settings.effector_weights.turbulence = 1.5

    print("  ✓ 风力系统创建完成")

def create_lights():
    """创建光照"""
    # 太阳光
    bpy.ops.object.light_add(type='SUN', location=(10, 10, 30))
    sun = bpy.context.active_object
    sun.name = "SunLight"
    sun.data.energy = 5
    sun.data.angle = 0.5

    # 环境光
    bpy.ops.object.light_add(type='HEMI', location=(-5, -5, 15))
    hemi = bpy.context.active_object
    hemi.name = "AmbientLight"
    hemi.data.energy = 0.5
    hemi.data.color = (0.8, 0.85, 1.0, 1)

    print("  ✓ 光照创建完成")

def setup_camera():
    """设置相机"""
    camera_data = bpy.data.cameras.new("CameraData")
    camera = bpy.data.objects.new("Camera", camera_data)

    bpy.context.scene.collection.objects.link(camera)
    camera.location = (12, -15, 8)
    camera.rotation_euler = (math.radians(70), 0, math.radians(30))

    bpy.context.scene.camera = camera
    print("  ✓ 相机创建完成")
    return camera

def setup_material():
    """设置粒子材质"""
    # 创建白色材质
    mat = bpy.data.materials.new(name="SnowflakeMat")
    mat.use_nodes = True
    nodes = mat.node_tree.nodes
    bsdf = nodes.get("Principled BSDF")

    bsdf.inputs['Base Color'].default_value = (1, 1, 1, 1)
    bsdf.inputs['Roughness'].default_value = 0.2
    try:
        bsdf.inputs['Emission'].default_value = (0.3, 0.3, 0.3, 1)
    except:
        pass

    # 将材质应用到粒子系统
    for obj in bpy.data.objects:
        if obj.name == "SnowEmitter":
            mod = obj.modifiers.get("SnowParticles")
            if mod:
                # 粒子系统使用 HALO 渲染，不需要材质
                # 但我们可以设置场景的颜色
                pass

    return mat

def create_snow_scene():
    """创建完整的雪花场景"""
    print("\n" + "="*50)
    print("开始创建雪花场景...")
    print("="*50 + "\n")

    # 清理
    print("1. 清理场景...")
    clear_scene()

    # 设置渲染器
    print("2. 设置渲染器...")
    setup_renderer()

    # 创建雪地
    print("3. 创建雪地...")
    create_ground()

    # 创建粒子系统
    print("4. 创建雪花粒子...")
    emitter = create_snow_particles()

    # 创建风力
    print("5. 创建风力...")
    create_wind_system(emitter)

    # 创建光照
    print("6. 创建光照...")
    create_lights()

    # 设置相机
    print("7. 设置相机...")
    camera = setup_camera()

    # 设置动画
    scene = bpy.context.scene
    scene.frame_start = 1
    scene.frame_end = 300
    scene.render.fps = 24

    print("\n" + "="*50)
    print("✓ 雪花场景创建完成！")
    print("="*50)
    print("\n场景信息：")
    print(f"  • 粒子数量：8000")
    print(f"  • 渲染方式：HALO（经典粒子渲染）")
    print(f"  • 渲染器：Eevee（实时预览）")
    print(f"  • 动画帧数：300帧")
    print(f"  • 风力系统：主风 + 湍流")
    print("\n操作说明：")
    print(f"  • 按空格键播放动画")
    print(f"  • 按F12渲染当前帧")
    print(f"  • 按Z键切换线框/实体模式")
    print(f"\n提示：")
    print(f"  • 雪花使用 HALO 渲染，显示为白色光点")
    print(f"  • 如果看不见，尝试调整视图")
    print(f"  • 可以按小键盘3或7查看不同角度")
    print("="*50 + "\n")

if __name__ == "__main__":
    create_snow_scene()
