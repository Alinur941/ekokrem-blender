"""
SHOT 03 — MACRO LID
Камера начинает вплотную к крышке, медленно отходит — macro pull-back.
DoF f/1.2, очень размытый фон.
4 секунды = 100 кадров
"""
import sys
sys.path.insert(0, '/root/projects/ekokrem')
import bpy, math
from shared_jar import (reset_scene, build_jar, build_platform,
                         build_background, setup_world,
                         setup_luxury_lights, add_camera,
                         setup_render, smooth_fcurves)

scene = reset_scene()
setup_world()
build_background()
build_platform()
jar = build_jar()
setup_luxury_lights()

# Банка чуть наклонена — как в референсе
jar.rotation_euler = (math.radians(8), math.radians(-5), 0)

# Камера — macro pull-back от крышки
cam = add_camera((0.3, -1.5, 1.35), lens=135, fstop=1.2, focus_obj=jar)
track = cam.constraints.new('TRACK_TO')
track.target = jar
track.track_axis = 'TRACK_NEGATIVE_Z'
track.up_axis = 'UP_Y'

scene.frame_set(1)
cam.location = (0.3, -1.5, 1.38)
cam.keyframe_insert("location", frame=1)

scene.frame_set(100)
cam.location = (0.5, -3.2, 1.9)
cam.keyframe_insert("location", frame=100)

# Lens — начинаем телевиком, чуть уменьшаем
scene.frame_set(1)
cam.data.lens = 135
cam.data.keyframe_insert("lens", frame=1)
scene.frame_set(100)
cam.data.lens = 105
cam.data.keyframe_insert("lens", frame=100)

smooth_fcurves(cam)

import os
os.makedirs("/root/projects/ekokrem/render", exist_ok=True)
setup_render(scene, "/root/projects/ekokrem/render/shot_03_macro_lid.mp4", 1, 100)
bpy.ops.wm.save_as_mainfile(filepath="/root/projects/ekokrem/shot_03_macro_lid.blend")
print("✅ Shot 03 — MACRO LID сохранён")
