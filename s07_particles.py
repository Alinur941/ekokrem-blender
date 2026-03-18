"""
SHOT 07 — PARTICLES (4с / 100 кадров)
Золотые светящиеся частицы кружатся вокруг банки.
Ощущение магии и роскоши. Камера медленно поднимается.
"""
import sys; sys.path.insert(0,'/root/projects/ekokrem')
import bpy, math, random
from shared_jar import (reset_scene, build_jar, build_platform, build_bg,
                        setup_world, luxury_lights, add_cam, track_to,
                        setup_render, smooth, mat_particle)

scene = reset_scene()
setup_world()
build_bg(); build_platform()
jar = build_jar()
luxury_lights()

# === ЧАСТИЦЫ — золотые светящиеся сферы ===
random.seed(99)
pm = mat_particle()

for i in range(40):
    r   = random.uniform(1.8, 3.5)
    ang = random.uniform(0, 2*math.pi)
    h   = random.uniform(0.2, 2.5)
    sz  = random.uniform(0.012, 0.055)

    bpy.ops.mesh.primitive_uv_sphere_add(
        segments=6, ring_count=4,
        radius=sz, location=(r*math.cos(ang), r*math.sin(ang), h))
    p = bpy.context.active_object
    p.name = f"P{i:02d}"
    p.data.materials.append(pm)

    # Частица кружится вокруг оси Z + лёгкий дрейф
    base_r   = r
    base_ang = ang
    base_h   = h
    speed    = random.uniform(0.8, 2.2) * (1 if i%2==0 else -1)

    for f in range(1, 101, 5):
        a = base_ang + math.radians(speed * f)
        dh = math.sin(f*0.15 + i) * 0.18
        scene.frame_set(f)
        p.location = (base_r*math.cos(a), base_r*math.sin(a), base_h+dh)
        p.keyframe_insert("location", frame=f)

    if p.animation_data and p.animation_data.action:
        for fc in p.animation_data.action.fcurves:
            for kf in fc.keyframe_points:
                kf.interpolation = 'LINEAR'

# Камера медленно поднимается и смотрит на банку сверху
cam = add_cam((0, -5.5, 1.8), lens=65, fstop=2.5, focus=jar)
track_to(cam, jar)

scene.frame_set(1)
cam.location = (0, -5.5, 1.8)
cam.keyframe_insert("location", frame=1)
scene.frame_set(100)
cam.location = (-1.5, -5.0, 3.5)
cam.keyframe_insert("location", frame=100)
smooth(cam)

setup_render(scene, "/root/projects/ekokrem/render/s07_particles.mp4", 1, 100)
bpy.ops.wm.save_as_mainfile(filepath="/root/projects/ekokrem/s07_particles.blend")
print("✅ s07_particles")
