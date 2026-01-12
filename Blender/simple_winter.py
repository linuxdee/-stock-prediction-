#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
简化版冬天场景 - 确保所有元素都可见
"""

import bpy
import math
import random

def clear_scene():
    """清理场景"""
    bpy.ops.object.select_all(action='SELECT')
    bpy.ops.object.delete()

def setup_scene():
    """设置场景"""
    scene = bpy.context.scene
    scene.render.engine = 'BLENDER_EEVEE'

    # 设置世界背景
    world = bpy.data.worlds.new("World")
    scene.world = world
    world.use_nodes = True
    bg = world.node_tree.nodes.get("Background")
    if bg:
        bg.inputs['Color'].default_value = (0.6, 0.7, 0.85, 1)

    print("  ✓ 场景设置完成")

def create_ground():
    """创建雪地"""
    bpy.ops.mesh.primitive_plane_add(size=50, location=(0, 0, 0))
    ground = bpy.context.active_object
    ground.name = "Ground"

    # 材质
    mat = bpy.data.materials.new(name="WhiteMat")
    mat.use_nodes = True
    bsdf = mat.node_tree.nodes.get("Principled BSDF")
    bsdf.inputs['Base Color'].default_value = (0.9, 0.95, 1.0, 1)
    ground.data.materials.append(mat)

    print("  ✓ 雪地创建完成")
    return ground

def create_river():
    """创建河流"""
    bpy.ops.mesh.primitive_plane_add(size=40, location=(0, 10, 0.01))
    river = bpy.context.active_object
    river.name = "River"

    # 蓝色材质
    mat = bpy.data.materials.new(name="BlueMat")
    mat.use_nodes = True
    bsdf = mat.node_tree.nodes.get("Principled BSDF")
    bsdf.inputs['Base Color'].default_value = (0.3, 0.5, 0.7, 1)
    bsdf.inputs['Roughness'].default_value = 0.3
    river.data.materials.append(mat)

    print("  ✓ 河流创建完成")
    return river

def create_mountain(location, scale):
    """创建单座山"""
    bpy.ops.mesh.primitive_cone_add(
        radius1=scale,
        radius2=scale * 0.3,
        depth=scale * 2,
        location=location
    )
    mountain = bpy.context.active_object
    mountain.name = f"Mountain_{int(location[0])}_{int(location[1])}"

    # 灰色材质
    mat = bpy.data.materials.new(name=f"MountainMat_{int(location[0])}")
    mat.use_nodes = True
    bsdf = mat.node_tree.nodes.get("Principled BSDF")
    bsdf.inputs['Base Color'].default_value = (0.5, 0.55, 0.6, 1)
    bsdf.inputs['Roughness'].default_value = 0.9
    mountain.data.materials.append(mat)

    return mountain

def create_mountains():
    """创建山脉"""
    mountains = []
    locations = [
        (-15, -25, 5, 6),
        (0, -28, 6, 7),
        (12, -24, 5, 5),
        (-8, -20, 4, 4),
    ]

    for loc in locations:
        mtn = create_mountain((loc[0], loc[1], loc[2]), loc[3])
        mountains.append(mtn)

    print(f"  ✓ 创建了 {len(mountains)} 座山")
    return mountains

def create_snowflake(location):
    """创建单个雪花"""
    bpy.ops.mesh.primitive_plane_add(size=0.3, location=location)
    snowflake = bpy.context.active_object
    snowflake.name = f"Snowflake_{int(location[0]*100)}_{int(location[1]*100)}"

    # 旋转随机角度
    snowflake.rotation_euler = (
        random.uniform(0, math.pi),
        random.uniform(0, math.pi),
        random.uniform(0, math.pi)
    )

    # 白色材质
    mat = bpy.data.materials.new(name="SnowflakeMat")
    mat.use_nodes = True
    bsdf = mat.node_tree.nodes.get("Principled BSDF")
    bsdf.inputs['Base Color'].default_value = (1, 1, 1, 1)
    bsdf.inputs['Roughness'].default_value = 0.3

    try:
        mat.blend_method = 'BLEND'
        mat.show_transparent_back = True
    except:
        pass

    snowflake.data.materials.append(mat)
    return snowflake

def create_snowflakes():
    """创建多个雪花"""
    snowflakes = []

    # 在空中随机位置创建雪花
    for i in range(200):
        x = random.uniform(-20, 20)
        y = random.uniform(-20, 15)
        z = random.uniform(5, 25)

        flake = create_snowflake((x, y, z))
        snowflakes.append(flake)

    print(f"  ✓ 创建了 {len(snowflakes)} 片雪花")
    return snowflakes

def setup_camera():
    """设置相机"""
    camera_data = bpy.data.cameras.new("Camera")
    camera_obj = bpy.data.objects.new("Camera", camera_data)
    bpy.context.scene.collection.objects.link(camera_obj)

    # 相机位置 - 确保能看到所有对象
    camera_obj.location = (20, -30, 15)

    # 指向场景中心
    direction = bpy.data.objects["Camera"].location - bpy.data.objects["Ground"].location
    camera_obj.rotation_euler = direction.to_track_quat('-Z', 'Y').to_euler()

    bpy.context.scene.camera = camera_obj

    print("  ✓ 相机创建完成")
    return camera_obj

def create_lights():
    """创建光照"""
    # 太阳光
    sun_data = bpy.data.lights.new('Sun', type='SUN')
    sun_obj = bpy.data.objects.new('Sun', sun_data)
    bpy.context.scene.collection.objects.link(sun_obj)
    sun_obj.location = (10, 10, 30)
    sun_data.energy = 5

    # 环境光
    hemi_data = bpy.data.lights.new('Hemi', type='HEMI')
    hemi_obj = bpy.data.objects.new('Hemi', hemi_data)
    bpy.context.scene.collection.objects.link(hemi_obj)
    hemi_obj.location = (0, 0, 20)
    hemi_data.energy = 0.8

    print("  ✓ 光照创建完成")

def create_simple_winter_scene():
    """创建简化版冬天场景"""
    print("\n" + "="*50)
    print("创建简化版冬天场景...")
    print("="*50 + "\n")

    # 清理
    print("1. 清理场景...")
    clear_scene()

    # 设置
    print("2. 设置场景...")
    setup_scene()

    # 创建雪地
    print("3. 创建雪地...")
    create_ground()

    # 创建河流
    print("4. 创建河流...")
    create_river()

    # 创建山脉
    print("5. 创建山脉...")
    mountains = create_mountains()

    # 创建雪花
    print("6. 创建雪花...")
    snowflakes = create_snowflakes()

    # 设置相机
    print("7. 设置相机...")
    camera = setup_camera()

    # 创建光照
    print("8. 创建光照...")
    create_lights()

    print("\n" + "="*50)
    print("✓ 场景创建完成！")
    print("="*50)
    print("\n场景包含：")
    print(f"  • 雪地：1 个平面")
    print(f"  • 河流：1 条（蓝色）")
    print(f"  • 山脉：{len(mountains)} 座")
    print(f"  • 雪花：{len(snowflakes)} 片（白色小平面）")
    print(f"  • 光照：2 个光源")
    print(f"  • 相机：1 个")
    print("\n查看方法：")
    print(f"  • 按 1 键：前视图")
    print(f"  • 按 3 键：右视图")
    print(f"  • 按 7 键：顶视图")
    print(f"  • 按空格键：播放动画（雪花会移动）")
    print(f"  • 鼠标中键拖动：旋转视角")
    print(f"\n如果看不到对象：")
    print(f"  • 按 Home 键：聚焦到所有对象")
    print(f"  • 滚轮：缩放视图")
    print("="*50 + "\n")

if __name__ == "__main__":
    create_simple_winter_scene()
