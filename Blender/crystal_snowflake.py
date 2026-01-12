#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
创建一片晶体雪花 - 晶莹透明
使用六边形结晶结构
"""

import bpy
import math
from mathutils import Vector

def clear_scene():
    """清理场景"""
    bpy.ops.object.select_all(action='SELECT')
    bpy.ops.object.delete()

def setup_scene():
    """设置场景"""
    scene = bpy.context.scene
    scene.render.engine = 'BLENDER_EEVEE'
    scene.eevee.taa_render_samples = 128

    # 深色背景，突出透明雪花
    world = bpy.data.worlds.new("World")
    scene.world = world
    world.use_nodes = True
    bg = world.node_tree.nodes.get("Background")
    if bg:
        bg.inputs['Color'].default_value = (0.05, 0.08, 0.15, 1)

    print("  ✓ 场景设置完成")

def create_crystal_branch(length=3, thickness=0.08):
    """创建单条晶体分枝"""
    # 创建六边形的冰晶柱
    bpy.ops.mesh.primitive_cylinder_add(
        radius=thickness,
        depth=length,
        location=(0, 0, length/2),
        rotation=(0, 0, 0)
    )
    branch = bpy.context.active_object

    return branch

def create_crystal_snowflake():
    """创建六边形晶体雪花"""
    snowflake_parts = []

    # 六条主枝
    for i in range(6):
        angle = i * (math.pi / 3)  # 60度间隔

        # 创建主枝
        branch = create_crystal_branch(length=4, thickness=0.12)
        branch.rotation_euler = (0, 0, angle)
        branch.name = f"MainBranch_{i}"
        snowflake_parts.append(branch)

        # 在主枝上添加侧枝（左右各两个）
        for side in [-1, 1]:
            for dist in [0.4, 0.7]:
                # 侧枝长度和角度
                side_length = 1.5 * dist
                side_angle = angle + side * (math.pi / 6)  # 30度偏转

                # 创建侧枝
                side_branch = create_crystal_branch(length=side_length, thickness=0.06)

                # 计算侧枝位置（沿着主枝）
                dist_from_center = 4 * dist
                pos_x = dist_from_center * math.cos(angle)
                pos_y = dist_from_center * math.sin(angle)

                side_branch.location = (pos_x, pos_y, 0)
                side_branch.rotation_euler = (0, 0, side_angle)
                side_branch.name = f"SideBranch_{i}_{side}_{dist}"
                snowflake_parts.append(side_branch)

        # 在主枝末端添加小分叉
        for j in range(3):
            fork_angle = angle + (j - 1) * (math.pi / 12)
            fork_branch = create_crystal_branch(length=0.8, thickness=0.04)

            # 位置在主枝末端
            end_x = 3.8 * math.cos(angle)
            end_y = 3.8 * math.sin(angle)

            fork_branch.location = (end_x, end_y, 0)
            fork_branch.rotation_euler = (0, 0, fork_angle)
            fork_branch.name = f"ForkBranch_{i}_{j}"
            snowflake_parts.append(fork_branch)

    # 中心六边形核心
    bpy.ops.mesh.primitive_cylinder_add(
        radius=0.3,
        depth=0.15,
        location=(0, 0, 0),
        rotation=(0, 0, 0)
    )
    core = bpy.context.active_object
    core.name = "SnowflakeCore"
    snowflake_parts.append(core)

    print(f"  ✓ 创建了 {len(snowflake_parts)} 个晶体部件")
    return snowflake_parts

def create_crystal_material():
    """创建晶莹透明的冰晶材质"""
    mat = bpy.data.materials.new(name="CrystalIce")
    mat.use_nodes = True
    nodes = mat.node_tree.nodes
    links = mat.node_tree.links

    # 清除默认节点
    nodes.clear()

    # 创建节点
    output = nodes.new(type='ShaderNodeOutputMaterial')
    output.location = (400, 0)

    glass = nodes.new(type='ShaderNodeBsdfGlass')
    glass.location = (0, 0)

    transp = nodes.new(type='ShaderNodeBsdfTransparent')
    transp.location = (0, -300)

    mix = nodes.new(type='ShaderNodeMixShader')
    mix.location = (200, 0)

    fresnel = nodes.new(type='ShaderNodeFresnel')
    fresnel.location = (-200, 100)

    # 设置玻璃参数
    glass.inputs['Color'].default_value = (0.95, 0.98, 1.0, 1)
    glass.inputs['Roughness'].default_value = 0.02
    glass.inputs['IOR'].default_value = 1.31  # 冰的折射率

    # 设置混合因子
    mix.inputs['Fac'].default_value = 0.3

    # 连接节点
    links.new(fresnel.outputs['Fac'], mix.inputs['Fac'])
    links.new(glass.outputs['BSDF'], mix.inputs[1])
    links.new(transp.outputs['BSDF'], mix.inputs[2])
    links.new(mix.outputs['Shader'], output.inputs['Surface'])

    # 材质设置
    try:
        mat.blend_method = 'HASHED'
        mat.show_transparent_back = True
        if hasattr(mat, 'shadow_method'):
            mat.shadow_method = 'HASHED'
    except:
        mat.blend_method = 'BLEND'

    print("  ✓ 晶体材质创建完成")
    return mat

def setup_lighting():
    """设置光照 - 多角度照亮透明物体"""
    # 主光源
    sun_data = bpy.data.lights.new('MainLight', type='SUN')
    sun_obj = bpy.data.objects.new('MainLight', sun_data)
    bpy.context.scene.collection.objects.link(sun_obj)
    sun_obj.location = (5, 5, 15)
    sun_data.energy = 8

    # 背光 - 突出边缘
    back_light_data = bpy.data.lights.new('BackLight', type='SUN')
    back_light_obj = bpy.data.objects.new('BackLight', back_light_data)
    bpy.context.scene.collection.objects.link(back_light_obj)
    back_light_obj.location = (-5, -8, 10)
    back_light_data.energy = 4

    # 侧光 - 增加立体感
    side_light_data = bpy.data.lights.new('SideLight', type='SUN')
    side_light_obj = bpy.data.objects.new('SideLight', side_light_data)
    bpy.context.scene.collection.objects.link(side_light_obj)
    side_light_obj.location = (10, 0, 5)
    side_light_data.energy = 3

    # 底光 - 从下方照亮
    bottom_light_data = bpy.data.lights.new('BottomLight', type='SUN')
    bottom_light_obj = bpy.data.objects.new('BottomLight', bottom_light_data)
    bpy.context.scene.collection.objects.link(bottom_light_obj)
    bottom_light_obj.location = (0, 0, -10)
    bottom_light_obj.rotation_euler = (math.pi, 0, 0)
    bottom_light_data.energy = 2

    print("  ✓ 光照设置完成")

def setup_camera():
    """设置相机"""
    camera_data = bpy.data.cameras.new("Camera")
    camera_obj = bpy.data.objects.new("Camera", camera_data)
    bpy.context.scene.collection.objects.link(camera_obj)

    camera_obj.location = (0, -12, 6)

    # 指向中心
    direction = Vector((0, 0, 0)) - camera_obj.location
    quat = direction.to_track_quat('-Z', 'Y')
    camera_obj.rotation_euler = quat.to_euler()

    bpy.context.scene.camera = camera_obj

    print("  ✓ 相机设置完成")
    return camera_obj

def create_animation(snowflake_parts):
    """创建缓慢旋转动画"""
    scene = bpy.context.scene
    scene.frame_start = 1
    scene.frame_end = 200
    scene.render.fps = 24

    # 为所有部件设置父级关系，一起旋转
    # 创建空对象作为旋转中心
    empty = bpy.data.objects.new("SnowflakeRotator", None)
    bpy.context.scene.collection.objects.link(empty)
    empty.location = (0, 0, 0)

    # 将所有部件设为空对象的子对象
    for part in snowflake_parts:
        part.parent = empty

    # 设置旋转关键帧
    scene.frame_set(1)
    empty.rotation_euler = (0, 0, 0)
    empty.keyframe_insert(data_path='rotation_euler')

    scene.frame_set(200)
    empty.rotation_euler = (0, 0, math.pi * 2)  # 完整旋转一圈
    empty.keyframe_insert(data_path='rotation_euler')

    # 设置当前帧到中间
    scene.frame_set(100)

    print("  ✓ 动画设置完成")

def create_crystal_snowflake_scene():
    """创建晶体雪花场景"""
    print("\n" + "="*55)
    print("创建晶体雪花 - 晶莹透明")
    print("="*55 + "\n")

    print("1. 清理场景...")
    clear_scene()

    print("2. 设置场景...")
    setup_scene()

    print("3. 创建六边形晶体雪花...")
    snowflake_parts = create_crystal_snowflake()

    print("4. 创建晶莹透明材质...")
    crystal_mat = create_crystal_material()

    # 应用材质到所有部件
    for part in snowflake_parts:
        if part.data.materials:
            part.data.materials[0] = crystal_mat
        else:
            part.data.materials.append(crystal_mat)

    print("5. 设置多角度光照...")
    setup_lighting()

    print("6. 设置相机...")
    camera = setup_camera()

    print("7. 创建旋转动画...")
    create_animation(snowflake_parts)

    print("\n" + "="*55)
    print("✓ 晶体雪花创建完成！")
    print("="*55)
    print("\n雪花特点：")
    print(f"  • 📐 六边形对称结构")
    print(f"  • ❄️  {len(snowflake_parts)} 个晶体部件")
    print(f"  • 💎 晶莹透明的冰晶材质")
    print(f"  • ✨ 折射率 1.31（真实冰的折射率）")
    print(f"  • 🔄 缓慢旋转动画")
    print("\n材质特性：")
    print(f"  • Glass BSDF + Fresnel 效应")
    print(f"  • 极低粗糙度（0.02）")
    print(f"  • HASHED 透明混合模式")
    print("\n操作说明：")
    print(f"  • 按空格键播放旋转动画")
    print(f"  • 按F12渲染场景")
    print(f"  • 按Z键切换显示模式")
    print(f"  • 鼠标拖动旋转视角")
    print("\n提示：")
    print(f"  • 在深色背景下观察最佳")
    print(f"  • 多角度光照突出了晶体的透明感")
    print(f"  • 建议渲染以获得最佳透明效果")
    print("="*55 + "\n")

    # 保存 .blend 文件
    blend_path = "E:/ProgramCodes/ClaudeCodes/Blender/crystal_snowflake.blend"
    bpy.ops.wm.save_as_mainfile(filepath=blend_path)
    print(f"✓ Blend 文件已保存: {blend_path}")

    # 渲染并保存图片
    render_path = "E:/ProgramCodes/ClaudeCodes/Blender/crystal_snowflake_render.png"
    scene = bpy.context.scene
    scene.render.filepath = render_path
    scene.render.image_settings.file_format = 'PNG'
    bpy.ops.render.render(write_still=True)
    print(f"✓ 渲染图片已保存: {render_path}")

if __name__ == "__main__":
    create_crystal_snowflake_scene()
