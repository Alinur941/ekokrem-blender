"""
SHOT 04 — LID CLOSE (3с / 75 кадров)
Резкий cut → сразу крупный план крышки.
Камера "дышит" — медленно входит в фокус и выходит. DoF f/1.2.
"""
import sys; sys.path.insert(0,'/root/projects/ekokrem')
import bpy, math
from shared_jar import (reset_scene, build_jar, build_platform, build_bg,
                        setup_world, luxury_lights, add_cam, track_to,
                        setup_render, smooth)

scene = reset_scene()
setup_world()
build_bg(); build_platform()
jar = build_jar()
jar.rotation_euler = (math.radians(6), math.radians(-4), 0)
luxury_lights()

# Камера вплотную к крышке, чуть сбоку
cam = add_cam((0.6, -1.2, 1.28), lens=150, fstop=1.2, focus=jar)
track_to(cam, jar)

# "Дыхание": cam чуть приближается и чуть отдаляется
scene.frame_set(1)
cam.location = (0.60, -1.20, 1.28)
cam.keyframe_insert("location", frame=1)

scene.frame_set(38)
cam.location = (0.55, -1.08, 1.26)   # вдох — чуть ближе
cam.keyframe_insert("location", frame=38)

scene.frame_set(75)
cam.location = (0.62, -1.30, 1.32)   # выдох — чуть дальше
cam.keyframe_insert("location", frame=75)

smooth(cam)

setup_render(scene, "/root/projects/ekokrem/render/s04_lid_close.mp4", 1, 75)
bpy.ops.wm.save_as_mainfile(filepath="/root/projects/ekokrem/s04_lid_close.blend")
print("✅ s04_lid_close")
