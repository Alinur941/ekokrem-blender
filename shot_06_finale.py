"""
SHOT 06 — FINALE
Финальный широкий кадр. Камера медленно отходит назад.
Банка стоит — статично и уверенно. 6 секунд = 150 кадров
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

# Банка наклонена чуть — финальная поза
jar.rotation_euler = (math.radians(3), math.radians(-2), math.radians(15))

# Камера — начинает близко, медленно отходит
cam = add_camera((0.8, -4.5, 2.2), lens=75, fstop=2.8, focus_obj=jar)
track = cam.constraints.new('TRACK_TO')
track.target = jar
track.track_axis = 'TRACK_NEGATIVE_Z'
track.up_axis = 'UP_Y'

scene.frame_set(1)
cam.location = (0.8, -4.5, 2.2)
cam.keyframe_insert("location", frame=1)

scene.frame_set(150)
cam.location = (0.0, -6.8, 2.8)
cam.keyframe_insert("location", frame=150)

# Lens pull — чуть уменьшается для ощущения глубины
scene.frame_set(1)
cam.data.lens = 75
cam.data.keyframe_insert("lens", frame=1)
scene.frame_set(150)
cam.data.lens = 65
cam.data.keyframe_insert("lens", frame=150)

smooth_fcurves(cam)

import os
os.makedirs("/root/projects/ekokrem/render", exist_ok=True)
setup_render(scene, "/root/projects/ekokrem/render/shot_06_finale.mp4", 1, 150)
bpy.ops.wm.save_as_mainfile(filepath="/root/projects/ekokrem/shot_06_finale.blend")
print("✅ Shot 06 — FINALE сохранён")
