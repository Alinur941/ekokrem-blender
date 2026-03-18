"""
SHOT 05 — GLOW
Янтарное свечение через стекло. Backlit, камера медленно облетает сзади.
Сильный backlight — стекло светится изнутри.
5 секунд = 125 кадров
"""
import sys
sys.path.insert(0, '/root/projects/ekokrem')
import bpy, math
from shared_jar import (reset_scene, build_jar, build_platform,
                         build_background, setup_world,
                         add_camera, setup_render, smooth_fcurves,
                         mat_dark_marble, mat_natural_stone,
                         mat_terracotta_bg)

scene = reset_scene()
setup_world()

# Тёмный фон для подчёркивания свечения
bpy.ops.mesh.primitive_plane_add(size=14, location=(0, 0, -0.4))
floor = bpy.context.active_object
floor.data.materials.append(mat_terracotta_bg())

build_platform()
jar = build_jar()

# Освещение специальное — акцент на backlight
import bpy as _bpy

# Задний мощный оранжевый свет
_bpy.ops.object.light_add(type='AREA', location=(0, 3.5, 1.2))
back = _bpy.context.active_object
back.name = "BackLight"
back.data.energy = 2200
back.data.size = 0.6
back.data.color = (1.0, 0.55, 0.15)
back.rotation_euler = (math.radians(15), math.pi, 0)

# Слабый key чтобы видеть крышку
_bpy.ops.object.light_add(type='AREA', location=(2.0, -2.0, 3.5))
key = _bpy.context.active_object
key.name = "KeySoft"
key.data.energy = 150
key.data.size = 3.0
key.data.color = (1.0, 0.92, 0.80)
key.rotation_euler = (math.radians(40), 0, math.radians(30))

# Камера — медленно обходит сзади
cam = add_camera((0, 3.0, 1.8), lens=85, fstop=2.0, focus_obj=jar)
track = cam.constraints.new('TRACK_TO')
track.target = jar
track.track_axis = 'TRACK_NEGATIVE_Z'
track.up_axis = 'UP_Y'

# Обход: начинаем почти сзади, уходим в сторону
steps = [
    (1,   3.0,  2.8,  1.8),
    (62,  -0.5, 4.0,  2.0),
    (125, -3.5, 2.2,  1.9),
]
for frame, x, y, z in steps:
    scene.frame_set(frame)
    cam.location = (x, y, z)
    cam.keyframe_insert("location", frame=frame)
smooth_fcurves(cam)

# Банка чуть вращается
scene.frame_set(1)
jar.rotation_euler = (0, 0, 0)
jar.keyframe_insert("rotation_euler", frame=1)
scene.frame_set(125)
jar.rotation_euler = (0, 0, math.radians(30))
jar.keyframe_insert("rotation_euler", frame=125)
if jar.animation_data:
    for fc in jar.animation_data.action.fcurves:
        for kf in fc.keyframe_points:
            kf.interpolation = 'LINEAR'

import os
os.makedirs("/root/projects/ekokrem/render", exist_ok=True)
setup_render(scene, "/root/projects/ekokrem/render/shot_05_glow.mp4", 1, 125)
bpy.ops.wm.save_as_mainfile(filepath="/root/projects/ekokrem/shot_05_glow.blend")
print("✅ Shot 05 — GLOW сохранён")
