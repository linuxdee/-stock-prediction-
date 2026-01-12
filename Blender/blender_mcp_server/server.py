#!/usr/bin/env python3
"""
Blender MCP Server - Main Server Implementation
Provides MCP tools for controlling Blender through Python API.
"""

import asyncio
import json
import os
import subprocess
import sys
import tempfile
from pathlib import Path
from typing import Any

# Blender path from environment or default
BLENDER_PATH = os.environ.get("BLENDER_PATH", "blender")


class BlenderMCPServer:
    """MCP Server for Blender control."""

    def __init__(self, blender_path: str = BLENDER_PATH):
        self.blender_path = blender_path
        self.temp_dir = Path(tempfile.gettempdir()) / "blender_mcp"
        self.temp_dir.mkdir(exist_ok=True)

    async def run_blender_script(self, script_content: str, background: bool = True, output_path: str = None) -> dict[str, Any]:
        """
        Execute a Python script in Blender.

        Args:
            script_content: Python code to execute in Blender
            background: Run in background mode (no GUI)
            output_path: Optional file path for rendered output

        Returns:
            Result dictionary with status and output
        """
        script_file = self.temp_dir / "temp_script.py"
        script_file.write_text(script_content, encoding='utf-8')

        cmd = [self.blender_path]
        if background:
            cmd.append("--background")
        cmd.extend(["--python", str(script_file)])

        if output_path:
            cmd.extend(["--render-output", output_path])

        try:
            result = subprocess.run(
                cmd,
                capture_output=True,
                text=True,
                timeout=300,
                cwd=str(self.temp_dir)
            )

            return {
                "success": result.returncode == 0,
                "stdout": result.stdout,
                "stderr": result.stderr,
                "returncode": result.returncode
            }
        except subprocess.TimeoutExpired:
            return {
                "success": False,
                "error": "Script execution timed out after 300 seconds"
            }
        except Exception as e:
            return {
                "success": False,
                "error": str(e)
            }

    async def create_cube(self, location: list[float] = None, size: float = 2.0) -> dict[str, Any]:
        """Create a cube in Blender scene."""
        location = location or [0, 0, 0]
        script = f"""
import bpy
import sys

# Clear existing mesh objects
bpy.ops.object.select_all(action='DESELECT')
bpy.ops.object.select_by_type(type='MESH')
bpy.ops.object.delete()

# Create cube
bpy.ops.mesh.primitive_cube_add(size={size}, location=({location[0]}, {location[1]}, {location[2]}))
cube = bpy.context.active_object
cube.name = "Cube"

# Save the file
output_file = r"{self.temp_dir}/cube.blend"
bpy.ops.wm.save_as_mainfile(filepath=output_file)

print(f"{{'success': True, 'message': 'Cube created at {location}', 'output': output_file}}")
"""
        return await self.run_blender_script(script)

    async def create_scene_with_camera(self) -> dict[str, Any]:
        """Create a complete scene with objects, lights, and camera."""
        script = f"""
import bpy
import math

# Clear existing objects
bpy.ops.object.select_all(action='SELECT')
bpy.ops.object.delete()

# Create a cube
bpy.ops.mesh.primitive_cube_add(size=2, location=(0, 0, 0))
cube = bpy.context.active_object
cube.name = "MainCube"

# Create a material for the cube
mat = bpy.data.materials.new(name="CubeMaterial")
mat.use_nodes = True
nodes = mat.node_tree.nodes
bsdf = nodes.get("Principled BSDF")
bsdf.inputs['Base Color'].default_value = (0.2, 0.5, 0.8, 1.0)
cube.data.materials.append(mat)

# Create a sphere
bpy.ops.mesh.primitive_uv_sphere_add(radius=1, location=(3, 2, 1))
sphere = bpy.context.active_object
sphere.name = "Sphere"

# Create material for sphere
mat2 = bpy.data.materials.new(name="SphereMaterial")
mat2.use_nodes = True
nodes = mat2.node_tree.nodes
bsdf = nodes.get("Principled BSDF")
bsdf.inputs['Base Color'].default_value = (0.8, 0.2, 0.3, 1.0)
sphere.data.materials.append(mat2)

# Create a plane as ground
bpy.ops.mesh.primitive_plane_add(size=20, location=(0, 0, -2))
plane = bpy.context.active_object
plane.name = "Ground"

# Create material for plane
mat3 = bpy.data.materials.new(name="GroundMaterial")
mat3.use_nodes = True
nodes = mat3.node_tree.nodes
bsdf = nodes.get("Principled BSDF")
bsdf.inputs['Base Color'].default_value = (0.3, 0.3, 0.3, 1.0)
plane.data.materials.append(mat3)

# Add area light
bpy.ops.object.light_add(type='AREA', location=(-3, -3, 5))
light = bpy.context.active_object
light.data.energy = 500
light.data.size = 5

# Add point light
bpy.ops.object.light_add(type='POINT', location=(3, 3, 5))
light2 = bpy.context.active_object
light2.data.energy = 300
light2.data.color = (0.8, 0.9, 1.0, 1.0)

# Setup camera
bpy.ops.object.camera_add(location=(8, -8, 5))
camera = bpy.context.active_object
camera.name = "MainCamera"

# Point camera at the cube
direction = -camera.location
rot_quat = direction.to_track_quat('-Z', 'Y')
camera.rotation_euler = rot_quat.to_euler()

# Set as active camera
bpy.context.scene.camera = camera

# Setup render settings
bpy.context.scene.render.engine = 'CYCLES'
bpy.context.scene.cycles.device = 'CPU'
bpy.context.scene.cycles.samples = 32

# Set output path
output_file = r"{self.temp_dir}/scene.blend"
render_output = r"{self.temp_dir}/render.png"
bpy.context.scene.render.filepath = render_output

# Save blend file
bpy.ops.wm.save_as_mainfile(filepath=output_file)

# Render the scene
bpy.ops.render.render(write_still=True)

print(f"{{'success': True, 'message': 'Scene created with camera, lights, and objects', 'blend_file': output_file, 'render_output': render_output}}")
"""
        return await self.run_blender_script(script)

    async def create_animation(self, frames: int = 60, fps: int = 24) -> dict[str, Any]:
        """Create a simple rotating cube animation."""
        script = f"""
import bpy
import math

# Clear existing
bpy.ops.object.select_all(action='SELECT')
bpy.ops.object.delete()

# Create cube
bpy.ops.mesh.primitive_cube_add(size=2)
cube = bpy.context.active_object
cube.name = "AnimatedCube"

# Add material
mat = bpy.data.materials.new(name="AnimMaterial")
mat.use_nodes = True
cube.data.materials.append(mat)

# Setup camera
bpy.ops.object.camera_add(location=(6, -6, 4))
camera = bpy.context.active_object
bpy.context.scene.camera = camera

# Add light
bpy.ops.object.light_add(type='POINT', location=(3, -3, 5))
light = bpy.context.active_object
light.data.energy = 500

# Animation settings
scene = bpy.context.scene
scene.frame_start = 1
scene.frame_end = {frames}
scene.render.fps = {fps}
scene.render.engine = 'BLENDER_EEVEE_NEXT'

# Animate rotation
for frame in range(1, {frames + 1}):
    scene.frame_set(frame)
    cube.rotation_euler = (0, frame * 0.05, frame * 0.1)
    cube.keyframe_insert(data_path='rotation_euler')

# Set output
output_file = r"{self.temp_dir}/animation.blend"
video_output = r"{self.temp_dir}/animation"
scene.render.filepath = video_output
scene.render.image_settings.file_format = 'FFMPEG'
scene.render.ffmpeg.format = 'MPEG4'
scene.render.ffmpeg.codec = 'H264'

bpy.ops.wm.save_as_mainfile(filepath=output_file)

print(f"{{'success': True, 'message': 'Animation created with {frames} frames at {fps} FPS', 'blend_file': output_file, 'frames': {frames}, 'fps': {fps}}}")
"""
        return await self.run_blender_script(script)

    async def render_scene(self, blend_file: str, output_path: str, samples: int = 32) -> dict[str, Any]:
        """Render an existing blend file."""
        script = f"""
import bpy
import sys

# Load the blend file
bpy.ops.wm.open_mainfile(filepath=r"{blend_file}")

# Setup render
scene = bpy.context.scene
scene.render.engine = 'CYCLES'
scene.cycles.samples = {samples}
scene.render.filepath = r"{output_path}"
scene.render.image_settings.file_format = 'PNG'

# Render
bpy.ops.render.render(write_still=True)

print(f"{{'success': True, 'output': r'{output_path}'}}")
"""
        return await self.run_blender_script(script)

    def get_tools(self) -> list[dict[str, Any]]:
        """Get available MCP tools."""
        return [
            {
                "name": "create_cube",
                "description": "Create a simple cube in Blender",
                "inputSchema": {
                    "type": "object",
                    "properties": {
                        "location": {
                            "type": "array",
                            "items": {"type": "number"},
                            "minItems": 3,
                            "maxItems": 3,
                            "description": "XYZ coordinates"
                        },
                        "size": {
                            "type": "number",
                            "description": "Size of the cube"
                        }
                    }
                }
            },
            {
                "name": "create_scene_with_camera",
                "description": "Create a complete scene with objects, materials, lights, and camera",
                "inputSchema": {
                    "type": "object",
                    "properties": {}
                }
            },
            {
                "name": "create_animation",
                "description": "Create a rotating cube animation",
                "inputSchema": {
                    "type": "object",
                    "properties": {
                        "frames": {
                            "type": "number",
                            "description": "Number of frames"
                        },
                        "fps": {
                            "type": "number",
                            "description": "Frames per second"
                        }
                    }
                }
            },
            {
                "name": "run_blender_script",
                "description": "Run custom Python script in Blender",
                "inputSchema": {
                    "type": "object",
                    "properties": {
                        "script": {
                            "type": "string",
                            "description": "Python code to execute"
                        },
                        "background": {
                            "type": "boolean",
                            "description": "Run in background mode"
                        }
                    },
                    "required": ["script"]
                }
            },
            {
                "name": "render_scene",
                "description": "Render an existing blend file",
                "inputSchema": {
                    "type": "object",
                    "properties": {
                        "blend_file": {
                            "type": "string",
                            "description": "Path to blend file"
                        },
                        "output_path": {
                            "type": "string",
                            "description": "Output image path"
                        },
                        "samples": {
                            "type": "number",
                            "description": "Render samples"
                        }
                    },
                    "required": ["blend_file", "output_path"]
                }
            }
        ]


async def main():
    """Main entry point for MCP server."""
    import argparse

    parser = argparse.ArgumentParser(description="Blender MCP Server")
    parser.add_argument("--blender-path", default=BLENDER_PATH, help="Path to Blender executable")
    args = parser.parse_args()

    server = BlenderMCPServer(args.blender_path)

    # Simple stdio protocol implementation
    print(json.dumps({
        "jsonrpc": "2.0",
        "method": "initialize",
        "result": {
            "serverInfo": {
                "name": "blender-controller",
                "version": "0.1.0"
            },
            "capabilities": {
                "tools": {}
            }
        }
    }), flush=True)

    # Process requests
    while True:
        try:
            line = sys.stdin.readline()
            if not line:
                break

            request = json.loads(line)
            method = request.get("method")
            params = request.get("params", {})
            req_id = request.get("id")

            if method == "tools/list":
                result = {"tools": server.get_tools()}
            elif method == "tools/call":
                tool_name = params.get("name")
                tool_args = params.get("arguments", {})

                if tool_name == "create_cube":
                    result = await server.create_cube(
                        location=tool_args.get("location"),
                        size=tool_args.get("size", 2.0)
                    )
                elif tool_name == "create_scene_with_camera":
                    result = await server.create_scene_with_camera()
                elif tool_name == "create_animation":
                    result = await server.create_animation(
                        frames=tool_args.get("frames", 60),
                        fps=tool_args.get("fps", 24)
                    )
                elif tool_name == "run_blender_script":
                    result = await server.run_blender_script(
                        script_content=tool_args.get("script", ""),
                        background=tool_args.get("background", True)
                    )
                elif tool_name == "render_scene":
                    result = await server.render_scene(
                        blend_file=tool_args.get("blend_file"),
                        output_path=tool_args.get("output_path"),
                        samples=tool_args.get("samples", 32)
                    )
                else:
                    result = {"error": f"Unknown tool: {tool_name}"}
            else:
                result = {"error": f"Unknown method: {method}"}

            print(json.dumps({
                "jsonrpc": "2.0",
                "id": req_id,
                "result": result
            }), flush=True)

        except json.JSONDecodeError:
            continue
        except Exception as e:
            print(json.dumps({
                "jsonrpc": "2.0",
                "id": req_id if 'req_id' in locals() else None,
                "error": str(e)
            }), flush=True)


if __name__ == "__main__":
    asyncio.run(main())
