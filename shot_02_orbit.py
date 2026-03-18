"""
SHOT 02 — ORBIT
Медленный 270° облёт вокруг банки. Камера на одной высоте, плавно.
5 секунд = 125 кадров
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

# Банка медленно вращается
scene.frame_set(1)
jar.rotation_euler = (0, 0, 0)
jar.keyframe_insert("rotation_euler", frame=1)
scene.frame_set(125)
jar.rotation_euler = (0, 0, math.radians(45))
jar.keyframe_insert("rotation_euler", frame=125)
if jar.animation_data:
    for fc in jar.animation_data.action.fcurves:
        for kf in fc.keyframe_points:
            kf.interpolation = 'LINEAR'

# Камера — орбита 270°
cam = add_camera((0, -5.5, 2.2), lens=85, fstop=1.8, focus_obj=jar)
track = cam.constraints.new('TRACK_TO')
track.target = jar
track.track_axis = 'TRACK_NEGATIVE_Z'
track.up_axis = 'UP_Y'

radius = 5.5
height = 2.2
steps = [(1, 0), (42, 90), (84, 180), (125, 270)]
for frame, deg in steps:
    angle = math.radians(deg - 90)
    scene.frame_set(frame)
    cam.location = (radius * math.cos(angle),
                    radius * math.sin(angle), height)
    cam.keyframe_insert("location", frame=frame)

smooth_fcurves(cam)

import os
os.makedirs("/root/projects/ekokrem/render", exist_ok=True)
setup_render(scene, "/root/projects/ekokrem/render/shot_02_orbit.mp4", 1, 125)
bpy.ops.wm.save_as_mainfile(filepath="/root/projects/ekokrem/shot_02_orbit.blend")
print("✅ Shot 02 — ORBIT сохранён")
