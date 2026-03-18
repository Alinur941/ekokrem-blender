"""
SHOT 06 — GLOW (4с / 100 кадров)
Backlit — банка светится изнутри янтарным золотом.
Камера обходит сзади — видим только силуэт и свечение.
"""
import sys; sys.path.insert(0,'/root/projects/ekokrem')
import bpy, math
from shared_jar import (reset_scene, build_jar, build_platform, build_bg,
                        setup_world, backlit_only, add_cam, track_to,
                        setup_render, smooth)

scene = reset_scene()
setup_world(strength=0.02, color=(0.05,0.02,0.01,1))  # почти чёрный
build_bg(); build_platform()
jar = build_jar()
backlit_only()

# Банка медленно вращается
scene.frame_set(1)
jar.rotation_euler = (0, 0, 0)
jar.keyframe_insert("rotation_euler", frame=1)
scene.frame_set(100)
jar.rotation_euler = (0, 0, math.radians(35))
jar.keyframe_insert("rotation_euler", frame=100)
if jar.animation_data:
    for fc in jar.animation_data.action.fcurves:
        for kf in fc.keyframe_points:
            kf.interpolation = 'LINEAR'

# Камера начинает сзади-слева, обходит к сбоку
cam = add_cam((-3.2, 2.8, 1.5), lens=85, fstop=2.0, focus=jar)
track_to(cam, jar)

pts = [(1,-3.2,2.8,1.5),(50,-0.5,4.2,1.8),(100,3.5,2.5,1.6)]
for frame,x,y,z in pts:
    scene.frame_set(frame)
    cam.location = (x,y,z)
    cam.keyframe_insert("location", frame=frame)
smooth(cam)

setup_render(scene, "/root/projects/ekokrem/render/s06_glow.mp4", 1, 100)
bpy.ops.wm.save_as_mainfile(filepath="/root/projects/ekokrem/s06_glow.blend")
print("✅ s06_glow")
