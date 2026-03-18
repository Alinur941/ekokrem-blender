"""
SHOT 03 — POWER ORBIT (5с / 125 кадров)
Камера низко, смотрит снизу вверх на банку — продукт выглядит как трон.
Плавный облёт 270°. Банка медленно вращается навстречу.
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

# Банка медленно вращается
scene.frame_set(1)
jar.rotation_euler = (0, 0, 0)
jar.keyframe_insert("rotation_euler", frame=1)
scene.frame_set(125)
jar.rotation_euler = (0, 0, math.radians(60))
jar.keyframe_insert("rotation_euler", frame=125)
if jar.animation_data:
    for fc in jar.animation_data.action.fcurves:
        for kf in fc.keyframe_points:
            kf.interpolation = 'LINEAR'

# Камера — низкая орбита, смотрит снизу-вверх (величие продукта)
cam = add_cam((0, -4.8, 0.35), lens=28, fstop=2.8, focus=jar)
track_to(cam, jar)

radius, height = 4.8, 0.35
# Начинаем спереди, уходим 270° по часовой
waypoints = [(1,0), (32,90), (63,180), (94,270), (125,360)]
for frame, deg in waypoints:
    a = math.radians(deg - 90)
    scene.frame_set(frame)
    cam.location = (radius*math.cos(a), radius*math.sin(a), height)
    cam.keyframe_insert("location", frame=frame)
smooth(cam)

setup_render(scene, "/root/projects/ekokrem/render/s03_power_orbit.mp4", 1, 125)
bpy.ops.wm.save_as_mainfile(filepath="/root/projects/ekokrem/s03_power_orbit.blend")
print("✅ s03_power_orbit")
