"""Render the same ungraded GL pose via Blender Workbench for visual comparison.
Run from the project root using blender -b -t 4 --factory-startup -P tools/compare_frame.py -- JOB_DIR.
"""

import json
import math
import sys
import time
from pathlib import Path

import bpy
from mathutils import Matrix

sys.path.insert(0, str(Path.cwd()))
from studio import gl, scene  # noqa: E402

root = Path(sys.argv[sys.argv.index("--") + 1])
board = json.loads((root / "board.json").read_text())
t = 0.5
bpy.ops.wm.read_factory_settings(use_empty=True)
world = bpy.context.scene
start = time.monotonic()
stack = [Matrix.Identity(4)]
meshes = {}
points = []
color = (1, 1, 1)


def move(x, y, z):
    stack[-1] = stack[-1] @ Matrix.Translation((x, y, z))


def rotate(angle, *axis):
    stack[-1] = stack[-1] @ Matrix.Rotation(math.radians(angle), 4, axis)


def scale(x, y, z):
    stack[-1] = stack[-1] @ Matrix.Diagonal((x, y, z, 1))


def begin(idx, _):
    meshes[idx] = None
    points.clear()


def finish():
    mesh = bpy.data.meshes.new("rounded")
    faces = []
    for i in range(0, len(points), 4):
        face = list(range(i, i + 4))
        from mathutils import Vector

        a, b, c = [Vector(v) for v in points[i : i + 3]]
        if (b - a).cross(c - a).dot(a) < 0:
            face.reverse()
        faces.append(face)
    mesh.from_pydata(points, [], faces)
    mesh.update()
    meshes[next(reversed(meshes))] = mesh


def set_color(*rgb):
    global color
    color = (*rgb, 1)


def draw(idx):
    obj = bpy.data.objects.new("part", meshes[idx])
    world.collection.objects.link(obj)
    obj.matrix_world = stack[-1]
    obj.color = color


gl.move, gl.scale, gl.rotate = move, scale, rotate
gl.push = lambda: stack.append(stack[-1].copy())
gl.pop = stack.pop
gl.new = begin
gl.vertex = lambda *xyz: points.append(xyz)
gl.color = set_color
gl.call = draw
gl.close = finish
gl.normal = gl.clear = gl.begin = gl.end = gl.identity = gl.pixels = lambda *_: None
scene.frame(board["lines"], board["cast"], board["place"], t, 360, 640)
camera = bpy.data.cameras.new("camera")
camera.sensor_fit = "VERTICAL"
camera.lens = camera.sensor_height / 0.90
world.camera = bpy.data.objects.new("camera", camera)
world.collection.objects.link(world.camera)
world.render.engine = "BLENDER_WORKBENCH"
world.display.shading.color_type = "OBJECT"
world.display.shading.light = "STUDIO"
world.display.shading.show_shadows = True
world.display.shading.show_cavity = True
world.display.render_aa = "8"
world.render.resolution_x = 360
world.render.resolution_y = 640
world.render.resolution_percentage = 100
world.render.filepath = str((root / "workbench.png").resolve())
before = time.monotonic()
bpy.ops.render.render(write_still=True)
print("pose setup", before - start, "still with PNG", time.monotonic() - before)
