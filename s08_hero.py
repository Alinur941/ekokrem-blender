"""
SHOT 08 — HERO FINALE (6с / 150 кадров)
Финальный героический кадр. Банка идеально стоит.
Камера очень медленно отдаляется. Продукт и точка.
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
luxury_lights()

# Банка идеально прямо — ни качания, ни вращения
jar.rotation_euler = (0, 0, 0)

# Камера — чуть выше и сбоку, очень медленно уходит назад
cam = add_cam((1.2, -4.8, 2.3), lens=80, fstop=3.2, focus=jar)
track_to(cam, jar)

scene.frame_set(1)
cam.location = (1.2, -4.8, 2.3)
cam.data.lens = 80
cam.keyframe_insert("location", frame=1)
cam.data.keyframe_insert("lens", frame=1)

# Медленный отход + лёгкий поворот вокруг продукта
scene.frame_set(150)
cam.location = (0.0, -7.5, 3.0)
cam.data.lens = 70
cam.keyframe_insert("location", frame=150)
cam.data.keyframe_insert("lens", frame=150)

smooth(cam)

# Свет нарастает чуть в финале — punch
key = bpy.data.objects.get("Key")
if key:
    scene.frame_set(100)
    key.data.energy = 850
    key.data.keyframe_insert("energy", frame=100)
    scene.frame_set(150)
    key.data.energy = 1050
    key.data.keyframe_insert("energy", frame=150)

setup_render(scene, "/root/projects/ekokrem/render/s08_hero.mp4", 1, 150)
bpy.ops.wm.save_as_mainfile(filepath="/root/projects/ekokrem/s08_hero.blend")
print("✅ s08_hero")
