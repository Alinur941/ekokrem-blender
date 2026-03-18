"""
SHOT 01 — REVEAL
Банка медленно поднимается из темноты. Камера долли вперёд.
Длительность: 5 секунд = 125 кадров @ 25fps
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
disc, stone = build_platform()
jar = build_jar(location=(0, 0, 0))
setup_luxury_lights()

# === АНИМАЦИЯ БАНКИ — поднимается снизу ===
scene.frame_set(1)
jar.location = (0, 0, -1.5)
jar.scale    = (1.0, 1.0, 1.0)
jar.keyframe_insert("location", frame=1)

scene.frame_set(60)
jar.location = (0, 0, 0.05)  # небольшой overshooting
jar.keyframe_insert("location", frame=60)

scene.frame_set(80)
jar.location = (0, 0, -0.02)
jar.keyframe_insert("location", frame=80)

scene.frame_set(95)
jar.location = (0, 0, 0.0)
jar.keyframe_insert("location", frame=95)

# Лёгкое вращение
scene.frame_set(1)
jar.rotation_euler = (0, 0, math.radians(-15))
jar.keyframe_insert("rotation_euler", frame=1)
scene.frame_set(125)
jar.rotation_euler = (0, 0, math.radians(15))
jar.keyframe_insert("rotation_euler", frame=125)

smooth_fcurves(jar)

# === КАМЕРА — долли вперёд + лёгкий подъём ===
cam = add_camera((0, -7.5, 2.8), lens=70, fstop=2.2, focus_obj=jar)

track = cam.constraints.new('TRACK_TO')
track.target    = jar
track.track_axis = 'TRACK_NEGATIVE_Z'
track.up_axis   = 'UP_Y'

scene.frame_set(1)
cam.location = (0, -7.5, 3.2)
cam.keyframe_insert("location", frame=1)
scene.frame_set(125)
cam.location = (0, -5.2, 2.4)
cam.keyframe_insert("location", frame=125)

smooth_fcurves(cam)

# === РЕНДЕР ===
import os
os.makedirs("/root/projects/ekokrem/render", exist_ok=True)
setup_render(scene,
             "/root/projects/ekokrem/render/shot_01_reveal.mp4",
             1, 125)
bpy.ops.wm.save_as_mainfile(
    filepath="/root/projects/ekokrem/shot_01_reveal.blend")
print("✅ Shot 01 — REVEAL сохранён")
