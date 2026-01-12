"""
Blender Python 控制脚本示例
演示如何通过 Python 脚本控制 Blender 创建 3D 场景
"""

import bpy
import math
from mathutils import Vector

# ==================== 场景管理 ====================

def clear_scene():
    """清空当前场景中的所有对象"""
    bpy.ops.object.select_all(action='SELECT')
    bpy.ops.object.delete()
    print("场景已清空")

def setup_scene():
    """设置基本场景参数"""
    # 设置渲染引擎
    bpy.context.scene.render.engine = 'CYCLES'
    bpy.context.scene.cycles.device = 'GPU'

    # 设置背景颜色
    bpy.data.worlds["World"].node_tree.nodes["Background"].inputs[0].default_value = (0.1, 0.1, 0.15, 1)

    print("场景设置完成")

# ==================== 基础对象创建 ====================

def create_cube(location=(0, 0, 0), scale=(1, 1, 1), name="Cube"):
    """创建立方体"""
    bpy.ops.mesh.primitive_cube_add(location=location)
    cube = bpy.context.active_object
    cube.scale = scale
    cube.name = name
    print(f"创建立方体: {name}")
    return cube

def create_sphere(location=(0, 0, 0), radius=1, name="Sphere"):
    """创建球体"""
    bpy.ops.mesh.primitive_uv_sphere_add(location=location, radius=radius)
    sphere = bpy.context.active_object
    sphere.name = name
    print(f"创建球体: {name}")
    return sphere

def create_cylinder(location=(0, 0, 0), radius=1, depth=2, name="Cylinder"):
    """创建圆柱体"""
    bpy.ops.mesh.primitive_cylinder_add(location=location, radius=radius, depth=depth)
    cylinder = bpy.context.active_object
    cylinder.name = name
    print(f"创建圆柱体: {name}")
    return cylinder

def create_plane(location=(0, 0, 0), size=10, name="Plane"):
    """创建平面"""
    bpy.ops.mesh.primitive_plane_add(location=location, size=size)
    plane = bpy.context.active_object
    plane.name = name
    print(f"创建平面: {name}")
    return plane

def create_torus(location=(0, 0, 0), major_radius=1, minor_radius=0.3, name="Torus"):
    """创建圆环"""
    bpy.ops.mesh.primitive_torus_add(location=location, major_radius=major_radius, minor_radius=minor_radius)
    torus = bpy.context.active_object
    torus.name = name
    print(f"创建圆环: {name}")
    return torus

def create_monkey(location=(0, 0, 0), name="Suzanne"):
    """创建 Blender 经典猴子模型"""
    bpy.ops.mesh.primitive_monkey_add(location=location)
    monkey = bpy.context.active_object
    monkey.name = name
    print(f"创建猴子: {name}")
    return monkey

# ==================== 材质设置 ====================

def create_material(name, color=(1, 0, 0), metallic=0.0, roughness=0.5):
    """创建基础材质"""
    mat = bpy.data.materials.new(name=name)
    mat.use_nodes = True
    nodes = mat.node_tree.nodes
    bsdf = nodes.get("Principled BSDF")
    if bsdf:
        bsdf.inputs["Base Color"].default_value = (*color, 1)
        bsdf.inputs["Metallic"].default_value = metallic
        bsdf.inputs["Roughness"].default_value = roughness
    print(f"创建材质: {name}")
    return mat

def apply_material(obj, material_name):
    """给对象应用材质"""
    if material_name in bpy.data.materials:
        mat = bpy.data.materials[material_name]
        if obj.data.materials:
            obj.data.materials[0] = mat
        else:
            obj.data.materials.append(mat)
        print(f"应用材质 '{material_name}' 到 '{obj.name}'")

# ==================== 灯光设置 ====================

def add_light(location=(5, 5, 10), energy=1000, light_type='POINT', name="Light"):
    """添加灯光"""
    bpy.ops.object.light_add(location=location, type=light_type)
    light = bpy.context.active_object
    light.data.energy = energy
    light.name = name
    print(f"添加灯光: {name}")
    return light

def setup_basic_lighting():
    """设置基本三点照明"""
    # 主光
    add_light(location=(5, 5, 10), energy=1000, light_type='POINT', name="Main_Light")
    # 补光
    add_light(location=(-5, 3, 5), energy=300, light_type='POINT', name="Fill_Light")
    # 轮廓光
    add_light(location=(0, -5, 5), energy=200, light_type='POINT', name="Rim_Light")
    print("三点照明设置完成")

# ==================== 相机设置 ====================

def setup_camera(location=(7, -7, 5), rotation=(1.1, 0, 0.785)):
    """设置相机位置"""
    if not bpy.data.objects.get("Camera"):
        bpy.ops.object.camera_add(location=location)
    camera = bpy.data.objects["Camera"]
    camera.location = location
    camera.rotation_euler = rotation
    bpy.context.scene.camera = camera
    print("相机设置完成")
    return camera

# ==================== 场景示例 ====================

def create_simple_scene():
    """创建一个简单的场景：桌面上的物体"""
    clear_scene()
    setup_scene()

    # 创建地面
    ground = create_plane(location=(0, 0, 0), size=20, name="Ground")
    ground_mat = create_material("Ground_Mat", color=(0.5, 0.5, 0.5))
    apply_material(ground, "Ground_Mat")

    # 创建中心立方体
    cube = create_cube(location=(0, 0, 1), scale=(2, 2, 2), name="Center_Cube")
    cube_mat = create_material("Cube_Mat", color=(0.2, 0.6, 1), metallic=0.8, roughness=0.2)
    apply_material(cube, "Cube_Mat")

    # 创建环绕的球体
    for i in range(6):
        angle = i * (2 * math.pi / 6)
        x = 4 * math.cos(angle)
        y = 4 * math.sin(angle)
        sphere = create_sphere(location=(x, y, 0.5), radius=0.5, name=f"Sphere_{i}")
        hue = i / 6
        color = hsv_to_rgb(hue, 0.8, 0.9)
        sphere_mat = create_material(f"Sphere_Mat_{i}", color=color, metallic=0.5)
        apply_material(sphere, f"Sphere_Mat_{i}")

    # 设置灯光
    setup_basic_lighting()

    # 设置相机
    setup_camera(location=(8, -8, 6), rotation=(1.2, 0, 0.785))

    print("场景创建完成！")

def create_abstract_scene():
    """创建抽象艺术场景"""
    clear_scene()
    setup_scene()

    # 创建环形排列的立方体
    for i in range(12):
        angle = i * (2 * math.pi / 12)
        radius = 3 + (i % 3) * 0.5
        x = radius * math.cos(angle)
        y = radius * math.sin(angle)
        z = (i % 4) * 1.5

        cube = create_cube(location=(x, y, z), scale=(0.8, 0.8, 0.8), name=f"Abstract_Cube_{i}")
        hue = i / 12
        color = hsv_to_rgb(hue, 0.7, 0.9)
        mat = create_material(f"Abstract_Mat_{i}", color=color, metallic=0.3, roughness=0.3)
        apply_material(cube, f"Abstract_Mat_{i}")

        # 添加旋转动画
        cube.rotation_euler = (0, 0, angle)
        if i % 2 == 0:
            cube.keyframe_insert("rotation_euler", frame=1)
            cube.rotation_euler = (0, 0, angle + math.pi)
            cube.keyframe_insert("rotation_euler", frame=60)

    # 中心圆环
    torus = create_torus(location=(0, 0, 3), major_radius=1.5, minor_radius=0.2, name="Center_Torus")
    torus_mat = create_material("Torus_Mat", color=(1, 0.8, 0.2), metallic=0.9, roughness=0.1)
    apply_material(torus, "Torus_Mat")

    # 灯光
    add_light(location=(0, 0, 10), energy=1500, light_type='POINT', name="Top_Light")
    add_light(location=(5, 5, 5), energy=500, light_type='POINT', name="Accent_Light")

    # 相机
    setup_camera(location=(10, -10, 8), rotation=(1.3, 0, 0.785))

    # 设置动画帧数
    bpy.context.scene.frame_start = 1
    bpy.context.scene.frame_end = 120

    print("抽象场景创建完成！包含动画")

# ==================== 工具函数 ====================

def hsv_to_rgb(h, s, v):
    """HSV 转 RGB 颜色"""
    import colorsys
    return colorsys.hsv_to_rgb(h, s, v)

def get_scene_info():
    """获取场景信息"""
    info = {
        "objects": len(bpy.data.objects),
        "meshes": len([obj for obj in bpy.data.objects if obj.type == 'MESH']),
        "lights": len([obj for obj in bpy.data.objects if obj.type == 'LIGHT']),
        "cameras": len([obj for obj in bpy.data.objects if obj.type == 'CAMERA']),
        "materials": len(bpy.data.materials),
    }
    print(f"场景信息: {info}")
    return info

def render_scene(output_path="render.png", resolution=(1920, 1080)):
    """渲染场景到图片"""
    bpy.context.scene.render.filepath = output_path
    bpy.context.scene.render.resolution_x = resolution[0]
    bpy.context.scene.render.resolution_y = resolution[1]
    bpy.ops.render.render(write_still=True)
    print(f"渲染完成: {output_path}")

# ==================== 主程序 ====================

if __name__ == "__main__":
    # 创建示例场景
    create_simple_scene()

    # 或者创建抽象场景
    # create_abstract_scene()

    # 获取场景信息
    get_scene_info()

    print("\n所有操作完成！可以在 Blender 中查看场景。")
    print("提示：可以运行 render_scene() 来渲染场景")
