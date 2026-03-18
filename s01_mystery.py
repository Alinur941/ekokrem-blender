"""
SHOT 01 — MYSTERY (3с / 75 кадров)
Открывается с текстуры янтарного стекла вплотную.
Extreme close-up → камера медленно отходит, раскрывая что это банка.
Интрига, тайна.
"""
import sys; sys.path.insert(0,'/root/projects/ekokrem')
import bpy, math
from shared_jar import (reset_scene, build_jar, build_platform, build_bg,
                        setup_world, luxury_lights, add_cam, track_to,
                        setup_render, smooth)

scene = reset_scene()
setup_world(strength=0.05, color=(0.08,0.04,0.02,1))  # почти чёрный
build_bg(); build_platform()
jar = build_jar()
luxury_lights()

# Камера начинает ВПЛОТНУЮ к боку банки (видно только текстуру стекла)
# потом медленно отходит и чуть поднимается
cam = add_cam((0.96, -0.10, 0.55), lens=135, fstop=1.2, focus=jar)
track_to(cam, jar)

scene.frame_set(1)
cam.location = (0.96, -0.10, 0.55)
cam.data.lens = 135
cam.keyframe_insert("location", frame=1)
cam.data.keyframe_insert("lens", frame=1)

scene.frame_set(75)
cam.location = (1.0, -3.8, 1.6)
cam.data.lens = 105
cam.keyframe_insert("location", frame=75)
cam.data.keyframe_insert("lens", frame=75)

smooth(cam)
setup_render(scene, "/root/projects/ekokrem/render/s01_mystery.mp4", 1, 75)
bpy.ops.wm.save_as_mainfile(filepath="/root/projects/ekokrem/s01_mystery.blend")
print("✅ s01_mystery")
