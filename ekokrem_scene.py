"""
Ekokrem — Рекламная моушн анимация
Запуск: blender --background --python ekokrem_scene.py
Или открыть в Blender: Scripting → вставить и запустить
"""

import bpy
import math
import random

# ============================================================
# СБРОС СЦЕНЫ
# ============================================================
bpy.ops.wm.read_factory_settings(use_empty=True)

scene = bpy.context.scene
scene.frame_start = 1
scene.frame_end = 750  # 30 сек @ 25fps
scene.render.fps = 25
scene.render.resolution_x = 1920
scene.render.resolution_y = 1080
scene.render.film_transparent = False

# ============================================================
# МАТЕРИАЛЫ
# ============================================================

def make_material(name, color, roughness=0.3, metallic=0.0, alpha=1.0, transmission=0.0):
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    bsdf = mat.node_tree.nodes["Principled BSDF"]
    bsdf.inputs["Base Color"].default_value = (*color, 1.0)
    bsdf.inputs["Roughness"].default_value = roughness
    bsdf.inputs["Metallic"].default_value = metallic
    bsdf.inputs["Alpha"].default_value = alpha
    bsdf.inputs["Transmission Weight"].default_value = transmission
    if alpha < 1.0 or transmission > 0:
        mat.blend_method = 'BLEND'
    return mat

# Тёмное янтарное стекло
mat_glass = make_material("GlassAmber", (0.25, 0.12, 0.04), roughness=0.05, alpha=0.85, transmission=0.9)
mat_glass.node_tree.nodes["Principled BSDF"].inputs["IOR"].default_value = 1.5

# Чёрная крышка
mat_lid = make_material("Lid", (0.05, 0.05, 0.05), roughness=0.15, metallic=0.1)

# Этикетка (кремово-белая)
mat_label = make_material("Label", (0.95, 0.92, 0.85), roughness=0.8)

# Крем внутри
mat_cream = make_material("Cream", (0.98, 0.95, 0.88), roughness=0.9)

# Поверхность (мрамор)
mat_surface = make_material("Marble", (0.92, 0.90, 0.88), roughness=0.2, metallic=0.0)

# Лепестки гардении
mat_petal = make_material("Petal", (0.98, 0.96, 0.90), roughness=0.6, alpha=0.9)

# Листья
mat_leaf = make_material("Leaf", (0.15, 0.40, 0.15), roughness=0.7)

# ============================================================
# БАНКА
# ============================================================

# --- Корпус банки ---
bpy.ops.mesh.primitive_cylinder_add(radius=1.0, depth=1.1, location=(0, 0, 0.55))
jar_body = bpy.context.active_object
jar_body.name = "JarBody"
jar_body.data.materials.append(mat_glass)

# Немного скруглить низ через bevel
bpy.ops.object.mode_set(mode='EDIT')
bpy.ops.mesh.select_all(action='SELECT')
bpy.ops.mesh.subdivide(number_cuts=2)
bpy.ops.object.mode_set(mode='OBJECT')

# --- Крышка ---
bpy.ops.mesh.primitive_cylinder_add(radius=1.02, depth=0.28, location=(0, 0, 1.24))
lid = bpy.context.active_object
lid.name = "Lid"
lid.data.materials.append(mat_lid)

# --- Этикетка ---
bpy.ops.mesh.primitive_cylinder_add(radius=1.01, depth=0.55, location=(0, 0, 0.55))
label = bpy.context.active_object
label.name = "Label"
label.data.materials.append(mat_label)

# --- Крем (виден когда банка открыта) ---
bpy.ops.mesh.primitive_cylinder_add(radius=0.88, depth=0.05, location=(0, 0, 1.08))
cream_top = bpy.context.active_object
cream_top.name = "CreamTop"
cream_top.data.materials.append(mat_cream)

# --- Группировка банки ---
bpy.ops.object.select_all(action='DESELECT')
jar_body.select_set(True)
lid.select_set(True)
label.select_set(True)
cream_top.select_set(True)
bpy.context.view_layer.objects.active = jar_body
bpy.ops.object.parent_set(type='OBJECT', keep_transform=True)

# ============================================================
# ПОВЕРХНОСТЬ
# ============================================================
bpy.ops.mesh.primitive_plane_add(size=12, location=(0, 0, 0))
surface = bpy.context.active_object
surface.name = "Surface"
surface.data.materials.append(mat_surface)

# ============================================================
# ЧАСТИЦЫ (лепестки вокруг банки)
# ============================================================

def create_petal(name, pos, rot, scale):
    bpy.ops.mesh.primitive_uv_sphere_add(radius=0.08, location=pos)
    p = bpy.context.active_object
    p.name = name
    p.scale = (scale*1.5, scale*0.7, scale*0.1)
    p.rotation_euler = rot
    p.data.materials.append(mat_petal)
    return p

random.seed(42)
petals = []
for i in range(18):
    angle = (i / 18) * 2 * math.pi
    r = random.uniform(1.5, 3.5)
    h = random.uniform(0.1, 2.5)
    pos = (r * math.cos(angle), r * math.sin(angle), h)
    rot = (random.uniform(0, math.pi), random.uniform(0, math.pi), angle)
    scale = random.uniform(0.08, 0.18)
    p = create_petal(f"Petal_{i}", pos, rot, scale)
    petals.append(p)

# Листья
for i in range(8):
    angle = (i / 8) * 2 * math.pi + 0.2
    r = random.uniform(1.2, 2.8)
    pos = (r * math.cos(angle), r * math.sin(angle), random.uniform(0.05, 0.8))
    bpy.ops.mesh.primitive_plane_add(size=0.3, location=pos)
    leaf = bpy.context.active_object
    leaf.name = f"Leaf_{i}"
    leaf.scale = (1.0, 0.4, 0.1)
    leaf.rotation_euler = (0.3, 0, angle + math.pi/2)
    leaf.data.materials.append(mat_leaf)

# ============================================================
# ОСВЕЩЕНИЕ
# ============================================================

# Key light (основной — тёплый)
bpy.ops.object.light_add(type='AREA', location=(3, -2, 4))
key_light = bpy.context.active_object
key_light.name = "KeyLight"
key_light.data.energy = 800
key_light.data.size = 2
key_light.data.color = (1.0, 0.92, 0.78)
key_light.rotation_euler = (math.radians(45), 0, math.radians(45))

# Fill light (заполняющий — холодный)
bpy.ops.object.light_add(type='AREA', location=(-4, 1, 2))
fill_light = bpy.context.active_object
fill_light.name = "FillLight"
fill_light.data.energy = 200
fill_light.data.size = 3
fill_light.data.color = (0.78, 0.88, 1.0)

# Rim light (контровой — акцент на банке)
bpy.ops.object.light_add(type='SPOT', location=(0, 3, 3))
rim_light = bpy.context.active_object
rim_light.name = "RimLight"
rim_light.data.energy = 1200
rim_light.data.spot_size = math.radians(30)
rim_light.data.color = (0.9, 1.0, 0.85)
rim_light.rotation_euler = (math.radians(-45), math.pi, 0)

# Ambient (фоновый туман)
world = bpy.data.worlds.new("World")
bpy.context.scene.world = world
world.use_nodes = True
bg = world.node_tree.nodes["Background"]
bg.inputs[0].default_value = (0.03, 0.05, 0.04, 1.0)
bg.inputs[1].default_value = 0.3

# ============================================================
# КАМЕРА — АНИМАЦИЯ
# ============================================================

bpy.ops.object.camera_add(location=(0, -5, 2.5))
camera = bpy.context.active_object
camera.name = "Camera"
camera.data.lens = 85  # портретный объектив
scene.camera = camera

# Трек на банку
constraint = camera.constraints.new(type='TRACK_TO')
constraint.target = jar_body
constraint.track_axis = 'TRACK_NEGATIVE_Z'
constraint.up_axis = 'UP_Y'

def set_cam_keyframe(frame, x, y, z):
    scene.frame_set(frame)
    camera.location = (x, y, z)
    camera.keyframe_insert(data_path="location", frame=frame)

# Кадр 1 (0-4 сек): плавный влёт сверху
set_cam_keyframe(1,   0.0,  -7.0,  5.0)
set_cam_keyframe(100, 0.0,  -5.0,  2.5)

# Кадр 2 (4-9 сек): облёт слева направо
set_cam_keyframe(100, 0.0,  -5.0,  2.5)
set_cam_keyframe(225, 5.0,  -3.0,  2.0)

# Кадр 3 (9-14 сек): макро — крупный план крышки
set_cam_keyframe(225, 5.0,  -3.0,  2.0)
set_cam_keyframe(350, 0.5,  -2.2,  1.6)

# Кадр 4 (14-19 сек): облёт сзади
set_cam_keyframe(350, 0.5,  -2.2,  1.6)
set_cam_keyframe(475, -4.0, 2.0,   2.2)

# Кадр 5 (19-24 сек): низкий угол — драматичный
set_cam_keyframe(475, -4.0, 2.0,   2.2)
set_cam_keyframe(600, -0.5, -3.5,  0.8)

# Кадр 6-7 (24-30 сек): финальный отход + статика
set_cam_keyframe(600, -0.5, -3.5,  0.8)
set_cam_keyframe(720, 0.0,  -6.0,  2.8)
set_cam_keyframe(750, 0.0,  -6.0,  2.8)

# Плавность анимации
for fcurve in camera.animation_data.action.fcurves:
    for keyframe in fcurve.keyframe_points:
        keyframe.interpolation = 'BEZIER'

# ============================================================
# АНИМАЦИЯ БАНКИ (вращение)
# ============================================================
scene.frame_set(1)
jar_body.rotation_euler = (0, 0, 0)
jar_body.keyframe_insert(data_path="rotation_euler", frame=1)

scene.frame_set(750)
jar_body.rotation_euler = (0, 0, math.radians(360))
jar_body.keyframe_insert(data_path="rotation_euler", frame=750)

for fcurve in jar_body.animation_data.action.fcurves:
    for kf in fcurve.keyframe_points:
        kf.interpolation = 'LINEAR'

# ============================================================
# АНИМАЦИЯ ЛЕПЕСТКОВ (парение)
# ============================================================
for i, petal in enumerate(petals):
    offset = i * 15
    for frame in [1, 200+offset, 400+offset, 750]:
        scene.frame_set(frame)
        angle = (frame / 750) * 2 * math.pi + (i / 18) * 2 * math.pi
        r = 1.5 + math.sin(frame * 0.02 + i) * 0.8
        petal.location = (
            r * math.cos(angle + i * 0.3),
            r * math.sin(angle + i * 0.3),
            petal.location.z + math.sin(frame * 0.01 + i) * 0.3
        )
        petal.keyframe_insert(data_path="location", frame=frame)
        petal.rotation_euler = (petal.rotation_euler.x, petal.rotation_euler.y, angle)
        petal.keyframe_insert(data_path="rotation_euler", frame=frame)

# ============================================================
# РЕНДЕР — EEVEE (быстрый)
# ============================================================
scene.render.engine = 'BLENDER_EEVEE'
scene.eevee.use_bloom = True
scene.eevee.bloom_intensity = 0.05
scene.eevee.use_gtao = True
scene.render.image_settings.file_format = 'FFMPEG'
scene.render.ffmpeg.format = 'MPEG4'
scene.render.ffmpeg.codec = 'H264'
scene.render.ffmpeg.constant_rate_factor = 'HIGH'
scene.render.filepath = "/root/projects/ekokrem/render/ekokrem_ad.mp4"

# ============================================================
# СОХРАНИТЬ .BLEND
# ============================================================
import os
os.makedirs("/root/projects/ekokrem/render", exist_ok=True)
bpy.ops.wm.save_as_mainfile(filepath="/root/projects/ekokrem/ekokrem_scene.blend")

print("=" * 50)
print("✅ Сцена создана и сохранена!")
print("📁 /root/projects/ekokrem/ekokrem_scene.blend")
print("▶️  Для рендера: blender --background ekokrem_scene.blend --render-anim")
print("=" * 50)
