"""
SHOT 02 — REVEAL (4с / 100 кадров)
Банка материализуется из темноты на мраморном диске.
Свет нарастает. Камера долли вперёд — продукт открывается зрителю.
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
lights = luxury_lights()

# Банка появляется снизу с лёгким overshoot
scene.frame_set(1)
jar.location = (0, 0, -2.0)
jar.keyframe_insert("location", frame=1)

scene.frame_set(55)
jar.location = (0, 0, 0.06)
jar.keyframe_insert("location", frame=55)

scene.frame_set(70)
jar.location = (0, 0, -0.02)
jar.keyframe_insert("location", frame=70)

scene.frame_set(80)
jar.location = (0, 0, 0.0)
jar.keyframe_insert("location", frame=80)

smooth(jar)

# Свет нарастает (key light)
key = bpy.data.objects.get("Key")
if key:
    scene.frame_set(1)
    key.data.energy = 0
    key.data.keyframe_insert("energy", frame=1)
    scene.frame_set(60)
    key.data.energy = 850
    key.data.keyframe_insert("energy", frame=60)

# Камера — долли вперёд
cam = add_cam((0, -9.0, 2.8), lens=65, fstop=2.2, focus=jar)
track_to(cam, jar)

scene.frame_set(1)
cam.location = (0, -9.0, 2.8)
cam.keyframe_insert("location", frame=1)
scene.frame_set(100)
cam.location = (0, -5.5, 2.2)
cam.keyframe_insert("location", frame=100)
smooth(cam)

setup_render(scene, "/root/projects/ekokrem/render/s02_reveal.mp4", 1, 100)
bpy.ops.wm.save_as_mainfile(filepath="/root/projects/ekokrem/s02_reveal.blend")
print("✅ s02_reveal")
