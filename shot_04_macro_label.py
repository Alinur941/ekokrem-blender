"""
SHOT 04 — MACRO LABEL
Акцент на этикетке. Камера скользит вдоль этикетки снизу вверх.
DoF f/1.4. 4 секунды = 100 кадров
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

jar.rotation_euler = (0, 0, 0)

# Камера скользит снизу этикетки к середине
cam = add_camera((-0.2, -1.8, 0.28), lens=120, fstop=1.4, focus_obj=jar)
track = cam.constraints.new('TRACK_TO')
track.target = jar
track.track_axis = 'TRACK_NEGATIVE_Z'
track.up_axis = 'UP_Y'

scene.frame_set(1)
cam.location = (-0.2, -1.8, 0.28)
cam.keyframe_insert("location", frame=1)

scene.frame_set(100)
cam.location = (0.1, -2.0, 0.72)
cam.keyframe_insert("location", frame=100)

smooth_fcurves(cam)

import os
os.makedirs("/root/projects/ekokrem/render", exist_ok=True)
setup_render(scene, "/root/projects/ekokrem/render/shot_04_macro_label.mp4", 1, 100)
bpy.ops.wm.save_as_mainfile(filepath="/root/projects/ekokrem/shot_04_macro_label.blend")
print("✅ Shot 04 — MACRO LABEL сохранён")
