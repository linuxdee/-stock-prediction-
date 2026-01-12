#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Blender 下雪场景测试脚本

用于验证高品质下雪场景是否正确创建
"""

import bpy
import sys

def print_section(title):
    """打印分节标题"""
    print("\n" + "="*60)
    print(f" {title}")
    print("="*60)

def test_particle_systems():
    """测试粒子系统"""
    print_section("粒子系统测试")

    particle_count = 0
    for obj in bpy.data.objects:
        if obj.modifiers:
            for mod in obj.modifiers:
                if mod.type == 'PARTICLE_SYSTEM':
                    psys = mod.particle_system
                    settings = psys.settings

                    particle_count += settings.count
                    print(f"\n✓ 粒子系统：{obj.name}")
                    print(f"  - 粒子数量：{settings.count}")
                    print(f"  - 发射类型：{settings.emit_from}")
                    print(f"  - 分布方式：{settings.distribution}")
                    print(f"  - 物理类型：{settings.physics_type}")
                    print(f"  - 存活时间：{settings.lifetime} 帧")
                    print(f"  - 粒子大小：{settings.particle_size}")
                    print(f"  - 随机性：{settings.factor_random}")

    if particle_count == 0:
        print("\n❌ 未找到粒子系统！")
        return False
    else:
        print(f"\n✓ 总粒子数量：{particle_count}")
        return True

def test_force_fields():
    """测试力场"""
    print_section("力场测试")

    force_fields = {'WIND': 0, 'TURBULENCE': 0, 'VORTEX': 0}

    for obj in bpy.data.objects:
        if obj.force_field:
            field_type = obj.force_field.type
            if field_type in force_fields:
                force_fields[field_type] += 1
                print(f"\n✓ 力场：{obj.name}")
                print(f"  - 类型：{field_type}")
                print(f"  - 强度：{obj.force_field.strength}")

    total = sum(force_fields.values())
    if total == 0:
        print("\n❌ 未找到力场！")
        return False
    else:
        print(f"\n✓ 力场统计：")
        for field_type, count in force_fields.items():
            if count > 0:
                print(f"  - {field_type}：{count} 个")
        print(f"  - 总计：{total} 个")
        return True

def test_materials():
    """测试材质"""
    print_section("材质测试")

    materials = {
        'PhotorealSnow': False,
        'SnowGround': False,
        'MountainSnow': False
    }

    for mat in bpy.data.materials:
        if mat.name in materials:
            materials[mat.name] = True
            print(f"\n✓ 材质：{mat.name}")
            print(f"  - 使用节点：{mat.use_nodes}")
            print(f"  - 混合模式：{mat.blend_method}")

    all_found = all(materials.values())
    if not all_found:
        print("\n❌ 缺少材质：")
        for name, found in materials.items():
            if not found:
                print(f"  - {name}")
        return False
    else:
        print(f"\n✓ 所有材质已创建：{list(materials.keys())}")
        return True

def test_lighting():
    """测试光照"""
    print_section("光照测试")

    lights = []
    for obj in bpy.data.objects:
        if obj.type == 'LIGHT':
            lights.append(obj)
            print(f"\n✓ 灯光：{obj.name}")
            print(f"  - 类型：{obj.data.type}")
            print(f"  - 能量：{obj.data.energy}")
            if obj.data.type == 'SUN':
                print(f"  - 角度：{obj.data.angle}")

    if len(lights) == 0:
        print("\n❌ 未找到灯光！")
        return False
    else:
        print(f"\n✓ 灯光总数：{len(lights)}")
        return True

def test_camera():
    """测试相机"""
    print_section("相机测试")

    camera = bpy.context.scene.camera
    if camera:
        print(f"\n✓ 相机：{camera.name}")
        print(f"  - 位置：({camera.location.x:.2f}, {camera.location.y:.2f}, {camera.location.z:.2f})")
        print(f"  - 旋转：({camera.rotation_euler.x:.2f}, {camera.rotation_euler.y:.2f}, {camera.rotation_euler.z:.2f})")
        print(f"  - 景深启用：{camera.data.dof.use_dof}")
        return True
    else:
        print("\n❌ 未找到相机！")
        return False

def test_render_settings():
    """测试渲染设置"""
    print_section("渲染设置测试")

    scene = bpy.context.scene
    print(f"\n✓ 渲染引擎：{scene.render.engine}")
    print(f"✓ 设备：{scene.cycles.device}")
    print(f"✓ 采样数：{scene.cycles.samples}")
    print(f"✓ 去噪：{scene.cycles.use_denoising}")
    print(f"✓ 最大反弹：{scene.cycles.max_bounces}")
    print(f"✓ 帧率：{scene.render.fps} fps")
    print(f"✓ 帧范围：{scene.frame_start} - {scene.frame_end}")

    return True

def test_world_environment():
    """测试世界环境"""
    print_section("世界环境测试")

    world = bpy.context.scene.world
    if world:
        print(f"\n✓ 世界：{world.name}")
        print(f"  - 使用节点：{world.use_nodes}")
        print(f"  - 雾效启用：{world.mist_settings.use_mist}")
        if world.mist_settings.use_mist:
            print(f"  - 雾效起始：{world.mist_settings.start}")
            print(f"  - 雾效深度：{world.mist_settings.depth}")
            print(f"  - 雾效衰减：{world.mist_settings.falloff}")
        return True
    else:
        print("\n❌ 未找到世界环境！")
        return False

def run_all_tests():
    """运行所有测试"""
    print("\n" + "█"*60)
    print("█" + " "*58 + "█")
    print("█" + " "*15 + "下雪场景测试" + " "*15 + "█")
    print("█" + " "*58 + "█")
    print("█"*60)

    results = {}

    # 运行各项测试
    results['粒子系统'] = test_particle_systems()
    results['力场'] = test_force_fields()
    results['材质'] = test_materials()
    results['光照'] = test_lighting()
    results['相机'] = test_camera()
    results['渲染设置'] = test_render_settings()
    results['世界环境'] = test_world_environment()

    # 总结
    print_section("测试总结")

    passed = sum(1 for v in results.values() if v)
    total = len(results)

    for test_name, result in results.items():
        status = "✓ 通过" if result else "❌ 失败"
        print(f"  {test_name}：{status}")

    print(f"\n总计：{passed}/{total} 项测试通过")

    if passed == total:
        print("\n🎉 所有测试通过！场景配置完整。")
        return True
    else:
        print(f"\n⚠️  有 {total - passed} 项测试失败，请检查场景配置。")
        return False

if __name__ == "__main__":
    success = run_all_tests()
    sys.exit(0 if success else 1)
