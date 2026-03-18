"""
SHOT 05 — LABEL SLIDE (4с / 100 кадров)
Камера начинает внизу этикетки, медленно скользит вверх — раскрывает бренд.
Shallow DoF — только центр этикетки в фокусе.
"""
import sys; sys.path.insert(0,'/root/projects/ekokrem')
import bpy, math
from shared_jar import (reset_scene, build_jar, build_platform, build_bg,
                        setup_world, luxury_lights, add_cam,
                        setup_render, smooth)

scene = reset_scene()
setup_world()
build_bg(); build_platform()
jar = build_jar()
luxury_lights()

# Камера смотрит прямо на этикетку — без constraint, фиксированный угол
cam = add_cam((0, -1.85, 0.25), lens=120, fstop=1.6, focus=jar)

# Фокус на середину этикетки, камера ведёт вверх
scene.frame_set(1)
cam.location = (0, -1.85, 0.25)
cam.rotation_euler = (math.radians(90), 0, 0)   # смотрит прямо
cam.keyframe_insert("location", frame=1)
cam.keyframe_insert("rotation_euler", frame=1)

scene.frame_set(100)
cam.location = (0, -1.85, 0.82)
cam.rotation_euler = (math.radians(90), 0, 0)
cam.keyframe_insert("location", frame=100)
cam.keyframe_insert("rotation_euler", frame=100)

smooth(cam)

setup_render(scene, "/root/projects/ekokrem/render/s05_label_slide.mp4", 1, 100)
bpy.ops.wm.save_as_mainfile(filepath="/root/projects/ekokrem/s05_label_slide.blend")
print("✅ s05_label_slide")
