#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
简单可靠的冬天场景 - 使用几何体雪花 + 关键帧动画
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
    scene.eevee.taa_render_samples = 64

    # 世界背景
    world = bpy.data.worlds.new("World")
    scene.world = world
    world.use_nodes = True
    bg = world.node_tree.nodes.get("Background")
    if bg:
        bg.inputs['Color'].default_value = (0.5, 0.6, 0.75, 1)

    print("  ✓ 场景设置完成")

def create_snowy_ground():
    """创建雪地"""
    bpy.ops.mesh.primitive_plane_add(size=80, location=(0, 0, 0))
    ground = bpy.context.active_object
    ground.name = "Ground"

    # 材质
    mat = bpy.data.materials.new(name="WhiteMat")
    mat.use_nodes = True
    bsdf = mat.node_tree.nodes.get("Principled BSDF")
    bsdf.inputs['Base Color'].default_value = (0.85, 0.88, 0.92, 1)
    ground.data.materials.append(mat)

    print("  ✓ 雪地创建完成")
    return ground

def create_realistic_mountain(name, location, scale):
    """创建真实的山"""
    # 使用 sphere 作为基础
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=4, radius=1, location=location)
    mountain = bpy.context.active_object
    mountain.name = name
    mountain.scale = scale

    # 添加 displacement 让山形更真实
    disp = mountain.modifiers.new(name="Disp", type='DISPLACE')
    texture = bpy.data.textures.new(name=f"{name}Tex", type='CLOUDS')
    disp.texture = texture
    disp.strength = 0.5

    # 材质
    mat = bpy.data.materials.new(name=f"{name}Mat")
    mat.use_nodes = True
    bsdf = mat.node_tree.nodes.get("Principled BSDF")
    bsdf.inputs['Base Color'].default_value = (0.4, 0.45, 0.5, 1)
    bsdf.inputs['Roughness'].default_value = 0.9
    mountain.data.materials.append(mat)

    return mountain

def create_mountains():
    """创建山脉"""
    mountains = []

    # 远山
    locations = [
        ("Mtn1", (-25, -40, 0), (12, 8, 6)),
        ("Mtn2", (0, -45, 0), (15, 10, 7)),
        ("Mtn3", (20, -38, 0), (11, 7, 5.5)),
    ]

    for name, loc, scale in locations:
        mtn = create_realistic_mountain(name, loc, scale)
        mountains.append(mtn)

    print(f"  ✓ 创建了 {len(mountains)} 座山")
    return mountains

def create_river():
    """创建河流"""
    bpy.ops.mesh.primitive_plane_add(size=50, location=(0, 10, 0.02))
    river = bpy.context.active_object
    river.name = "River"

    # 蓝色材质
    mat = bpy.data.materials.new(name="BlueMat")
    mat.use_nodes = True
    bsdf = mat.node_tree.nodes.get("Principled BSDF")
    bsdf.inputs['Base Color'].default_value = (0.25, 0.4, 0.6, 1)
    bsdf.inputs['Roughness'].default_value = 0.3
    river.data.materials.append(mat)

    print("  ✓ 河流创建完成")
    return river

def create_snowflake(name, location):
    """创建单个雪花 - 小尺寸"""
    bpy.ops.mesh.primitive_plane_add(size=0.12, location=location)  # 从0.5改为0.12
    snowflake = bpy.context.active_object
    snowflake.name = name

    # 随机旋转
    snowflake.rotation_euler = (
        random.uniform(0, math.pi * 2),
        random.uniform(0, math.pi * 2),
        random.uniform(0, math.pi * 2)
    )

    # 白色材质 - 半透明
    mat = bpy.data.materials.new(name="SnowflakeMat")
    mat.use_nodes = True
    bsdf = mat.node_tree.nodes.get("Principled BSDF")
    bsdf.inputs['Base Color'].default_value = (1, 1, 1, 1)
    bsdf.inputs['Roughness'].default_value = 0.3

    # 添加透明度
    try:
        mat.blend_method = 'BLEND'
        mat.show_transparent_back = True
    except:
        pass

    snowflake.data.materials.append(mat)
    return snowflake

def animate_snowflake(snowflake, start_pos, end_pos, start_frame, end_frame):
    """为雪花添加飘飞动画 - 包含风效和曲线运动"""
    scene = bpy.context.scene

    # 风效参数 - 随机但统一的风向（从左向右吹）
    wind_strength = random.uniform(8, 15)  # 增加风效
    wind_variation = random.uniform(-3, 3)

    # 起始位置
    scene.frame_set(start_frame)
    snowflake.location = start_pos
    snowflake.keyframe_insert(data_path="location")

    # 中间位置 - 添加曲线运动
    mid_frame = (start_frame + end_frame) // 2
    scene.frame_set(mid_frame)

    mid_x = start_pos.x + (wind_strength / 2) + wind_variation
    mid_y = start_pos.y + random.uniform(-2, 2)
    mid_z = start_pos.z - ((start_pos.z - end_pos.z) / 2)

    snowflake.location = (mid_x, mid_y, mid_z)
    snowflake.keyframe_insert(data_path="location")

    # 结束位置
    scene.frame_set(end_frame)
    end_x = start_pos.x + wind_strength + wind_variation
    end_y = start_pos.y + random.uniform(-4, 4)
    snowflake.location = (end_x, end_y, end_pos.z)
    snowflake.keyframe_insert(data_path="location")

    # 旋转动画 - 持续旋转
    scene.frame_set(start_frame)
    snowflake.rotation_euler = (
        random.uniform(0, math.pi * 2),
        random.uniform(0, math.pi * 2),
        random.uniform(0, math.pi * 2)
    )
    snowflake.keyframe_insert(data_path="rotation_euler")

    scene.frame_set(end_frame)
    snowflake.rotation_euler = (
        snowflake.rotation_euler[0] + random.uniform(-1, 1),
        snowflake.rotation_euler[1] + random.uniform(-1, 1),
        snowflake.rotation_euler[2] + random.uniform(-2, 2)
    )
    snowflake.keyframe_insert(data_path="rotation_euler")

def create_snowflakes_with_animation():
    """创建带动画的雪花 - 大量小雪花，飘飞效果"""
    scene = bpy.context.scene
    scene.frame_start = 1
    scene.frame_end = 250  # 增加帧数，更慢更优雅
    scene.render.fps = 24

    snowflakes = []
    num_snowflakes = 400  # 从150增加到400

    for i in range(num_snowflakes):
        # 随机起始位置
        start_x = random.uniform(-30, 30)
        start_y = random.uniform(-25, 20)
        start_z = random.uniform(20, 40)  # 更高的起始高度

        # 结束位置（只改变高度）
        end_z = random.uniform(0, 3)

        # 每片雪花有不同的动画时长，错开出现
        start_frame = random.randint(1, 50)
        end_frame = random.randint(180, 250)

        # 创建位置对象
        start_pos = (start_x, start_y, start_z)
        end_pos = (start_x, start_y, end_z)

        # 创建雪花
        snowflake = create_snowflake(f"Snowflake_{i:03d}", (start_x, start_y, start_z))

        # 添加动画（包含风效和曲线运动）
        animate_snowflake(snowflake, start_pos, end_pos, start_frame, end_frame)

        snowflakes.append(snowflake)

    # 重置到第 60 帧，让用户直接看到效果
    scene.frame_set(60)

    print(f"  ✓ 创建并动画化了 {len(snowflakes)} 片小雪花")
    return snowflakes

def create_lights():
    """创建光照"""
    # 太阳
    sun_data = bpy.data.lights.new('Sun', type='SUN')
    sun_obj = bpy.data.objects.new('Sun', sun_data)
    bpy.context.scene.collection.objects.link(sun_obj)
    sun_obj.location = (10, 10, 30)
    sun_data.energy = 4

    # 环境光
    hemi_data = bpy.data.lights.new('Hemi', type='HEMI')
    hemi_obj = bpy.data.objects.new('Hemi', hemi_data)
    bpy.context.scene.collection.objects.link(hemi_obj)
    hemi_obj.location = (0, 0, 20)
    hemi_data.energy = 0.7

    print("  ✓ 光照创建完成")

def setup_camera():
    """设置相机"""
    camera_data = bpy.data.cameras.new("Camera")
    camera_obj = bpy.data.objects.new("Camera", camera_data)
    bpy.context.scene.collection.objects.link(camera_obj)

    camera_obj.location = (30, -40, 15)

    # 指向场景中心
    rot_mode = camera_obj.rotation_mode
    camera_obj.rotation_mode = 'QUATERNION'
    direction = -camera_obj.location
    quat = direction.to_track_quat('-Z', 'Y')
    camera_obj.rotation_quaternion = quat
    camera_obj.rotation_mode = rot_mode

    bpy.context.scene.camera = camera_obj

    print("  ✓ 相机创建完成")
    return camera_obj

def create_simple_scene():
    """创建简单场景"""
    print("\n" + "="*55)
    print("创建简单冬天场景 - 雪花飘落动画")
    print("="*55 + "\n")

    print("1. 清理场景...")
    clear_scene()

    print("2. 设置场景...")
    setup_scene()

    print("3. 创建雪地...")
    create_snowy_ground()

    print("4. 创建山脉...")
    mountains = create_mountains()

    print("5. 创建河流...")
    river = create_river()

    print("6. 创建雪花并添加动画...")
    snowflakes = create_snowflakes_with_animation()

    print("7. 创建光照...")
    create_lights()

    print("8. 设置相机...")
    camera = setup_camera()

    print("\n" + "="*55)
    print("✓ 场景创建完成！")
    print("="*55)
    print("\n场景特点：")
    print(f"  • 雪地")
    print(f"  • {len(mountains)} 座真实的山（displacement 地形）")
    print(f"  • 冰封河流")
    print(f"  • {len(snowflakes)} 片小雪花（0.12 大小）")
    print(f"  • 光照系统")
    print(f"  • 相机")
    print("\n❄️ 雪花特点：")
    print(f"  • 数量：{len(snowflakes)} 片")
    print(f"  • 大小：0.12 单位（很小）")
    print(f"  • 动画：曲线运动 + 风吹飘飞")
    print(f"  • 横向移动：8-15 单位（强风效）")
    print(f"  • 持续旋转：飘落中旋转")
    print("\n📹 动画信息：")
    print(f"  • 总帧数：250 帧")
    print(f"  • 帧率：24 fps")
    print(f"  • 时长：约 10 秒")
    print(f"  • 当前帧：{bpy.context.scene.frame_current}")
    print("\n🎬 操作说明：")
    print(f"  • ⭐ 按 Home 键：聚焦所有对象")
    print(f"  • 按 Space 空格键：播放动画")
    print(f"  • 雪花会从左向右飘飞（风吹效果）")
    print(f"  • 拖动时间轴：查看不同阶段")
    print("="*55 + "\n")
    print("🎬 现在按 Home 键，然后按空格键播放！\n")

if __name__ == "__main__":
    create_simple_scene()
