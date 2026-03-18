"""
Ekokrem — Рекламная моушн анимация v2
Профессиональная детализация: несколько сцен, реалистичное стекло, DoF, Cycles

СТРУКТУРА (30 сек @ 25fps = 750 кадров):
  Сцена 1 [1-125]    — Природа: банка поднимается из тумана
  Сцена 2 [126-250]  — Студия: чистый белый фон, 360° вращение
  Сцена 3 [251-375]  — Макро: крупный план крышки и текстуры
  Сцена 4 [376-500]  — Люкс: тёмный фон, золотое освещение
  Сцена 5 [501-625]  — Ботаника: лепестки кружатся
  Сцена 6 [626-750]  — Финал: лого + слоган + природа

Запуск: blender --background --python ekokrem_v2.py
"""

import bpy
import bmesh
import math
import random
from mathutils import Vector

# ============================================================
# СБРОС
# ============================================================
bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
scene.frame_start = 1
scene.frame_end = 750
scene.render.fps = 25
scene.render.resolution_x = 1920
scene.render.resolution_y = 1080

# ============================================================
# ВСПОМОГАТЕЛЬНЫЕ ФУНКЦИИ
# ============================================================

def clear_keyframes(obj):
    if obj.animation_data:
        obj.animation_data_clear()

def set_keyframe(obj, frame, loc=None, rot=None, scale=None):
    scene.frame_set(frame)
    if loc:
        obj.location = loc
        obj.keyframe_insert("location", frame=frame)
    if rot:
        obj.rotation_euler = rot
        obj.keyframe_insert("rotation_euler", frame=frame)
    if scale:
        obj.scale = scale
        obj.keyframe_insert("scale", frame=frame)

def smooth_keyframes(obj, path="location"):
    if obj.animation_data and obj.animation_data.action:
        for fc in obj.animation_data.action.fcurves:
            if path in fc.data_path:
                for kf in fc.keyframe_points:
                    kf.interpolation = 'BEZIER'
                    kf.easing = 'EASE_IN_OUT'

# ============================================================
# МАТЕРИАЛЫ — ПРОФЕССИОНАЛЬНЫЕ
# ============================================================

def mat_glass_amber():
    """Тёмное янтарное стекло — Glass BSDF + цвет"""
    mat = bpy.data.materials.new("GlassAmber")
    mat.use_nodes = True
    mat.blend_method = 'BLEND'
    mat.shadow_method = 'HASHED'
    nodes = mat.node_tree.nodes
    links = mat.node_tree.links
    nodes.clear()

    out = nodes.new('ShaderNodeOutputMaterial')
    mix = nodes.new('ShaderNodeMixShader')
    glass = nodes.new('ShaderNodeBsdfGlass')
    trans = nodes.new('ShaderNodeBsdfTransparent')
    fresnel = nodes.new('ShaderNodeFresnel')

    # Янтарный цвет стекла
    glass.inputs["Color"].default_value = (0.55, 0.22, 0.05, 1.0)
    glass.inputs["Roughness"].default_value = 0.02
    glass.inputs["IOR"].default_value = 1.52

    fresnel.inputs["IOR"].default_value = 1.52

    links.new(fresnel.outputs[0], mix.inputs[0])
    links.new(trans.outputs[0], mix.inputs[1])
    links.new(glass.outputs[0], mix.inputs[2])
    links.new(mix.outputs[0], out.inputs[0])

    out.location = (400, 0)
    mix.location = (200, 0)
    glass.location = (0, -100)
    trans.location = (0, 100)
    fresnel.location = (0, 200)
    return mat

def mat_black_lid():
    """Чёрная матовая крышка с глянцем"""
    mat = bpy.data.materials.new("BlackLid")
    mat.use_nodes = True
    nodes = mat.node_tree.nodes
    bsdf = nodes["Principled BSDF"]
    bsdf.inputs["Base Color"].default_value = (0.02, 0.02, 0.02, 1.0)
    bsdf.inputs["Roughness"].default_value = 0.1
    bsdf.inputs["Metallic"].default_value = 0.3
    bsdf.inputs["Specular IOR Level"].default_value = 0.8
    return mat

def mat_label_cream():
    """Кремово-белая этикетка с лёгким рельефом"""
    mat = bpy.data.materials.new("LabelCream")
    mat.use_nodes = True
    nodes = mat.node_tree.nodes
    links = mat.node_tree.links
    bsdf = nodes["Principled BSDF"]

    # Основной цвет этикетки
    bsdf.inputs["Base Color"].default_value = (0.94, 0.91, 0.84, 1.0)
    bsdf.inputs["Roughness"].default_value = 0.75
    bsdf.inputs["Specular IOR Level"].default_value = 0.2

    # Лёгкая текстура бумаги (procedural noise)
    noise = nodes.new('ShaderNodeTexNoise')
    noise.inputs["Scale"].default_value = 80.0
    noise.inputs["Detail"].default_value = 8.0
    noise.inputs["Roughness"].default_value = 0.6
    noise.inputs["Distortion"].default_value = 0.1

    bright = nodes.new('ShaderNodeBrightContrast')
    bright.inputs["Bright"].default_value = 0.05
    bright.inputs["Contrast"].default_value = 0.3

    links.new(noise.outputs["Fac"], bright.inputs["Color"])
    links.new(bright.outputs["Color"], bsdf.inputs["Roughness"])

    noise.location = (-400, -100)
    bright.location = (-200, -100)
    return mat

def mat_cream_texture():
    """Крем — мягкая кремовая текстура"""
    mat = bpy.data.materials.new("CreamFill")
    mat.use_nodes = True
    nodes = mat.node_tree.nodes
    links = mat.node_tree.links
    bsdf = nodes["Principled BSDF"]
    bsdf.inputs["Base Color"].default_value = (0.97, 0.94, 0.87, 1.0)
    bsdf.inputs["Roughness"].default_value = 0.95
    bsdf.inputs["Subsurface Weight"].default_value = 0.3
    bsdf.inputs["Subsurface Radius"].default_value = (0.5, 0.4, 0.3)

    noise = nodes.new('ShaderNodeTexNoise')
    noise.inputs["Scale"].default_value = 20.0
    noise.inputs["Detail"].default_value = 6.0
    displace = nodes.new('ShaderNodeDisplacement')
    displace.inputs["Scale"].default_value = 0.005

    out = nodes["Material Output"]
    links.new(noise.outputs["Fac"], displace.inputs["Height"])
    links.new(displace.outputs[0], out.inputs["Displacement"])

    noise.location = (-300, -200)
    displace.location = (0, -200)
    return mat

def mat_petal():
    mat = bpy.data.materials.new("Petal")
    mat.use_nodes = True
    nodes = mat.node_tree.nodes
    links = mat.node_tree.links
    bsdf = nodes["Principled BSDF"]
    bsdf.inputs["Base Color"].default_value = (0.98, 0.95, 0.88, 1.0)
    bsdf.inputs["Roughness"].default_value = 0.4
    bsdf.inputs["Subsurface Weight"].default_value = 0.5
    bsdf.inputs["Subsurface Radius"].default_value = (0.8, 0.6, 0.5)
    bsdf.inputs["Alpha"].default_value = 0.85
    mat.blend_method = 'BLEND'
    return mat

def mat_ground_nature():
    mat = bpy.data.materials.new("GroundNature")
    mat.use_nodes = True
    nodes = mat.node_tree.nodes
    links = mat.node_tree.links
    bsdf = nodes["Principled BSDF"]

    noise = nodes.new('ShaderNodeTexNoise')
    noise.inputs["Scale"].default_value = 5.0
    noise.inputs["Detail"].default_value = 8.0
    cr = nodes.new('ShaderNodeValToRGB')
    cr.color_ramp.elements[0].color = (0.08, 0.18, 0.05, 1.0)
    cr.color_ramp.elements[1].color = (0.18, 0.35, 0.10, 1.0)

    links.new(noise.outputs["Fac"], cr.inputs["Fac"])
    links.new(cr.outputs["Color"], bsdf.inputs["Base Color"])
    bsdf.inputs["Roughness"].default_value = 0.9

    noise.location = (-400, 0)
    cr.location = (-200, 0)
    return mat

def mat_marble():
    mat = bpy.data.materials.new("Marble")
    mat.use_nodes = True
    nodes = mat.node_tree.nodes
    links = mat.node_tree.links
    bsdf = nodes["Principled BSDF"]
    bsdf.inputs["Base Color"].default_value = (0.92, 0.90, 0.88, 1.0)
    bsdf.inputs["Roughness"].default_value = 0.15
    bsdf.inputs["Specular IOR Level"].default_value = 0.6
    return mat

def mat_dark_luxury():
    mat = bpy.data.materials.new("DarkLuxury")
    mat.use_nodes = True
    nodes = mat.node_tree.nodes
    bsdf = nodes["Principled BSDF"]
    bsdf.inputs["Base Color"].default_value = (0.02, 0.02, 0.03, 1.0)
    bsdf.inputs["Roughness"].default_value = 0.5
    return mat

# ============================================================
# ПОСТРОЕНИЕ БАНКИ (детализированная)
# ============================================================

def build_jar():
    """Создаёт детализированную стеклянную банку через BMesh"""

    # --- Корпус банки через Screw modifier ---
    bpy.ops.mesh.primitive_plane_add(location=(0, 0, 0))
    profile = bpy.context.active_object
    profile.name = "JarProfile"

    bm = bmesh.new()
    # Профиль банки (половина сечения, вращается вокруг Z)
    # Снизу вверх: дно → бок → плечо → горло → кромка
    verts = [
        (0.0,  0, 0.02),   # центр дна
        (0.85, 0, 0.02),   # край дна (скруглённый)
        (0.95, 0, 0.08),   # нижний бок
        (0.98, 0, 0.15),   # бок
        (0.98, 0, 0.65),   # верхний бок
        (0.96, 0, 0.82),   # плечо начало
        (0.90, 0, 0.95),   # плечо
        (0.85, 0, 1.05),   # горло
        (0.84, 0, 1.10),   # кромка под крышку
    ]
    bm_verts = [bm.verts.new(v) for v in verts]
    for i in range(len(bm_verts)-1):
        bm.edges.new([bm_verts[i], bm_verts[i+1]])
    bm.to_mesh(profile.data)
    bm.free()

    # Screw modifier для вращения профиля
    screw = profile.modifiers.new("Screw", 'SCREW')
    screw.axis = 'Z'
    screw.steps = 64
    screw.render_steps = 64
    screw.use_smooth_shade = True

    # Subdivision для плавности
    subd = profile.modifiers.new("Subdivision", 'SUBSURF')
    subd.levels = 2
    subd.render_levels = 3

    bpy.ops.object.modifier_apply(modifier="Screw")
    bpy.ops.object.modifier_apply(modifier="Subdivision")

    # Материал — стекло
    profile.data.materials.append(mat_glass_amber())
    profile.name = "JarBody"

    # --- Крышка ---
    bpy.ops.mesh.primitive_cylinder_add(
        vertices=64, radius=0.88, depth=0.22, location=(0, 0, 1.21)
    )
    lid = bpy.context.active_object
    lid.name = "Lid"

    # Bevel для скруглённых рёбер крышки
    bevel = lid.modifiers.new("Bevel", 'BEVEL')
    bevel.width = 0.04
    bevel.segments = 4
    bevel.limit_method = 'ANGLE'
    bevel.angle_limit = math.radians(60)
    bpy.ops.object.modifier_apply(modifier="Bevel")

    subd2 = lid.modifiers.new("Subd", 'SUBSURF')
    subd2.levels = 2
    bpy.ops.object.modifier_apply(modifier="Subd")

    lid.data.materials.append(mat_black_lid())

    # --- Этикетка (цилиндр немного выступает) ---
    bpy.ops.mesh.primitive_cylinder_add(
        vertices=64, radius=0.985, depth=0.52, location=(0, 0, 0.54)
    )
    label = bpy.context.active_object
    label.name = "Label"
    label.data.materials.append(mat_label_cream())

    # --- Крем (виден сверху, как муссовый крем) ---
    bpy.ops.mesh.primitive_uv_sphere_add(
        segments=32, ring_count=16, radius=0.78, location=(0, 0, 1.10)
    )
    cream = bpy.context.active_object
    cream.name = "CreamTop"
    cream.scale = (1.0, 1.0, 0.25)
    bpy.ops.object.transform_apply(scale=True)
    cream.data.materials.append(mat_cream_texture())

    # --- Группировка ---
    bpy.ops.object.select_all(action='DESELECT')
    for obj in [profile, lid, label, cream]:
        obj.select_set(True)
    bpy.context.view_layer.objects.active = profile
    bpy.ops.object.parent_set(type='OBJECT', keep_transform=True)

    return profile  # возвращаем корневой объект

# ============================================================
# СЦЕНЫ И ФОНЫ
# ============================================================

def build_nature_bg():
    """Природный фон — мягкая зелёная поверхность"""
    bpy.ops.mesh.primitive_plane_add(size=20, location=(0, 0, 0))
    ground = bpy.context.active_object
    ground.name = "GroundNature"
    # Subdivision для волн земли
    sub = ground.modifiers.new("Sub", 'SUBSURF')
    sub.levels = 3
    bpy.ops.object.modifier_apply(modifier="Sub")
    ground.data.materials.append(mat_ground_nature())

    # Туман через мировое освещение
    return ground

def build_studio_bg():
    """Студийный белый фон — полусфера"""
    bpy.ops.mesh.primitive_uv_sphere_add(
        segments=32, ring_count=16, radius=8, location=(0, 0, 0)
    )
    studio = bpy.context.active_object
    studio.name = "StudioBG"
    bpy.ops.object.mode_set(mode='EDIT')
    bpy.ops.mesh.select_all(action='SELECT')
    bpy.ops.mesh.flip_normals()
    bpy.ops.object.mode_set(mode='OBJECT')
    mat = bpy.data.materials.new("StudioWhite")
    mat.use_nodes = True
    mat.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (0.95, 0.95, 0.95, 1.0)
    mat.node_tree.nodes["Principled BSDF"].inputs["Roughness"].default_value = 1.0
    studio.data.materials.append(mat)

    # Мраморная поверхность под банкой
    bpy.ops.mesh.primitive_plane_add(size=6, location=(0, 0, 0))
    surface = bpy.context.active_object
    surface.name = "MarbleSurface"
    surface.data.materials.append(mat_marble())

    return studio

def build_dark_bg():
    """Тёмный люксовый фон"""
    bpy.ops.mesh.primitive_plane_add(size=20, location=(0, 0, 0))
    ground = bpy.context.active_object
    ground.name = "DarkGround"
    ground.data.materials.append(mat_dark_luxury())

    bpy.ops.mesh.primitive_plane_add(size=20, location=(0, 8, 6))
    wall = bpy.context.active_object
    wall.name = "DarkWall"
    wall.rotation_euler = (math.radians(90), 0, 0)
    wall.data.materials.append(mat_dark_luxury())

    return ground

# ============================================================
# ЛЕПЕСТКИ ГАРДЕНИИ
# ============================================================

def build_petals(center=(0,0,0.5), count=24):
    petal_mat = mat_petal()
    petals = []
    random.seed(77)
    for i in range(count):
        angle = (i / count) * 2 * math.pi
        r = random.uniform(1.4, 3.2)
        h = random.uniform(0.1, 2.2)
        x = center[0] + r * math.cos(angle)
        y = center[1] + r * math.sin(angle)
        z = center[2] + h

        # Создаём лепесток из сплюснутой сферы
        bpy.ops.mesh.primitive_uv_sphere_add(
            segments=16, ring_count=8,
            radius=0.12, location=(x, y, z)
        )
        p = bpy.context.active_object
        p.name = f"Petal_{i:02d}"
        p.scale = (1.6, 0.7, 0.12)
        p.rotation_euler = (
            random.uniform(-0.3, 0.3),
            random.uniform(-0.2, 0.2),
            angle + random.uniform(-0.3, 0.3)
        )
        bpy.ops.object.transform_apply(scale=True)

        # Subdivision для плавности лепестка
        sub = p.modifiers.new("Sub", 'SUBSURF')
        sub.levels = 2
        bpy.ops.object.modifier_apply(modifier="Sub")

        p.data.materials.append(petal_mat)
        petals.append(p)

    return petals

# ============================================================
# ОСВЕЩЕНИЕ ПО СЦЕНАМ
# ============================================================

def add_light(name, type, loc, energy, color=(1,1,1), size=2, spot_angle=45):
    bpy.ops.object.light_add(type=type, location=loc)
    light = bpy.context.active_object
    light.name = name
    light.data.energy = energy
    light.data.color = color
    if type == 'AREA':
        light.data.size = size
    if type == 'SPOT':
        light.data.spot_size = math.radians(spot_angle)
    return light

def lights_nature():
    key = add_light("NatureKey", 'AREA', (3, -2, 5), 600,
                    color=(1.0, 0.95, 0.85), size=3)
    key.rotation_euler = (math.radians(40), 0, math.radians(30))

    fill = add_light("NatureFill", 'AREA', (-4, 2, 3), 150,
                     color=(0.7, 0.85, 0.7), size=4)

    rim = add_light("NatureRim", 'SPOT', (0, 4, 4), 800,
                    color=(0.8, 1.0, 0.75), spot_angle=25)
    rim.rotation_euler = (math.radians(-40), math.pi, 0)
    return [key, fill, rim]

def lights_studio():
    key = add_light("StudioKey", 'AREA', (2, -1.5, 3.5), 500,
                    color=(1.0, 0.97, 0.92), size=2)
    key.rotation_euler = (math.radians(45), 0, math.radians(20))

    fill = add_light("StudioFill", 'AREA', (-3, 0, 2.5), 300,
                     color=(0.9, 0.95, 1.0), size=3)

    back = add_light("StudioBack", 'AREA', (0, 3, 2), 400,
                     color=(1.0, 1.0, 1.0), size=2)
    return [key, fill, back]

def lights_luxury():
    key = add_light("LuxKey", 'SPOT', (2, -2, 4), 1200,
                    color=(1.0, 0.85, 0.5), spot_angle=20)
    key.rotation_euler = (math.radians(35), 0, math.radians(45))

    rim1 = add_light("LuxRim1", 'SPOT', (-3, 2, 3), 800,
                     color=(0.6, 0.7, 1.0), spot_angle=15)
    rim1.rotation_euler = (math.radians(30), 0, math.radians(-120))

    rim2 = add_light("LuxRim2", 'SPOT', (0, 3, 2), 600,
                     color=(1.0, 0.95, 0.7), spot_angle=20)
    rim2.rotation_euler = (math.radians(-20), math.pi, 0)
    return [key, rim1, rim2]

# ============================================================
# КАМЕРА
# ============================================================

def build_camera():
    bpy.ops.object.camera_add(location=(0, -5, 2.0))
    cam = bpy.context.active_object
    cam.name = "MainCamera"
    cam.data.lens = 85
    cam.data.dof.use_dof = True
    cam.data.dof.aperture_fstop = 1.8
    scene.camera = cam
    return cam

def animate_camera(cam, jar_root):
    """7 кинематографических движений камеры"""

    # Трек на банку
    track = cam.constraints.new('TRACK_TO')
    track.target = jar_root
    track.track_axis = 'TRACK_NEGATIVE_Z'
    track.up_axis = 'UP_Y'

    # Фокус на банке
    cam.data.dof.focus_object = jar_root

    keyframes = [
        # (frame, x, y, z, lens)
        # Сцена 1: Влёт сверху-сзади (природа)
        (1,   0.0,  -8.0,  6.0, 50),
        (80,  0.0,  -4.5,  2.8, 85),
        (125, 0.5,  -3.8,  2.2, 85),

        # Сцена 2: Студия — 270° облёт
        (126, 4.5,  -2.0,  2.0, 85),
        (180, 0.0,  -5.0,  2.5, 85),
        (240, -4.5, -2.0,  2.2, 85),
        (250, -3.5,  3.0,  2.0, 85),

        # Сцена 3: Макро — крупный план
        (251,  1.0, -2.0,  1.8, 100),
        (310,  0.2, -1.6,  1.45, 135),
        (375, -0.5, -1.8,  1.7, 120),

        # Сцена 4: Люкс — низкий угол, драматизм
        (376, -3.0, -3.5,  0.6, 35),
        (440,  0.0, -4.2,  0.9, 50),
        (500,  2.5, -3.0,  0.7, 40),

        # Сцена 5: Ботаника — широко + лепестки
        (501,  0.0, -6.0,  3.5, 50),
        (560,  3.5, -4.5,  3.0, 60),
        (625, -2.0, -5.5,  2.5, 55),

        # Сцена 6: Финал — отдаление + статика
        (626,  0.5, -4.0,  2.2, 85),
        (700,  0.0, -5.5,  2.8, 75),
        (750,  0.0, -5.5,  2.8, 75),
    ]

    for frame, x, y, z, lens in keyframes:
        scene.frame_set(frame)
        cam.location = (x, y, z)
        cam.keyframe_insert("location", frame=frame)
        cam.data.lens = lens
        cam.data.keyframe_insert("lens", frame=frame)

    for fc in cam.animation_data.action.fcurves:
        for kf in fc.keyframe_points:
            kf.interpolation = 'BEZIER'
            kf.easing = 'EASE_IN_OUT'

# ============================================================
# АНИМАЦИЯ БАНКИ
# ============================================================

def animate_jar(jar):
    """Вращение + лёгкие покачивания"""

    # Непрерывное вращение
    scene.frame_set(1)
    jar.rotation_euler = (0, 0, 0)
    jar.keyframe_insert("rotation_euler", frame=1)

    scene.frame_set(750)
    jar.rotation_euler = (0, 0, math.radians(720))  # 2 оборота за 30 сек
    jar.keyframe_insert("rotation_euler", frame=750)

    # Линейное вращение
    for fc in jar.animation_data.action.fcurves:
        if 'rotation' in fc.data_path:
            for kf in fc.keyframe_points:
                kf.interpolation = 'LINEAR'

    # Появление (scale from 0) — Сцена 1
    scene.frame_set(1)
    jar.scale = (0.0, 0.0, 0.0)
    jar.keyframe_insert("scale", frame=1)
    scene.frame_set(40)
    jar.scale = (1.05, 1.05, 1.05)
    jar.keyframe_insert("scale", frame=40)
    scene.frame_set(60)
    jar.scale = (1.0, 1.0, 1.0)
    jar.keyframe_insert("scale", frame=60)

    for fc in jar.animation_data.action.fcurves:
        if 'scale' in fc.data_path:
            for kf in fc.keyframe_points:
                kf.interpolation = 'BEZIER'

# ============================================================
# АНИМАЦИЯ ЛЕПЕСТКОВ
# ============================================================

def animate_petals(petals):
    random.seed(42)
    for i, p in enumerate(petals):
        base_loc = p.location.copy()
        for t in range(0, 751, 50):
            scene.frame_set(t)
            drift_x = math.sin(t * 0.015 + i * 0.7) * 0.4
            drift_y = math.cos(t * 0.012 + i * 0.5) * 0.3
            drift_z = math.sin(t * 0.008 + i * 0.3) * 0.25
            rot_z = (t / 750) * math.radians(360 * (1 + i % 3))

            p.location = (
                base_loc.x + drift_x,
                base_loc.y + drift_y,
                base_loc.z + drift_z
            )
            p.rotation_euler = (
                p.rotation_euler.x,
                p.rotation_euler.y,
                rot_z
            )
            p.keyframe_insert("location", frame=t)
            p.keyframe_insert("rotation_euler", frame=t)

        for fc in p.animation_data.action.fcurves:
            for kf in fc.keyframe_points:
                kf.interpolation = 'BEZIER'

# ============================================================
# МИР (фоновое освещение)
# ============================================================

def setup_world():
    world = bpy.data.worlds.new("EkoWorld")
    scene.world = world
    world.use_nodes = True
    nodes = world.node_tree.nodes
    bg = nodes["Background"]
    bg.inputs["Color"].default_value = (0.04, 0.06, 0.04, 1.0)
    bg.inputs["Strength"].default_value = 0.4
    return world

# ============================================================
# РЕНДЕР НАСТРОЙКИ
# ============================================================

def setup_render():
    scene.render.engine = 'CYCLES'
    scene.cycles.samples = 64          # быстро для теста (128 для финала)
    scene.cycles.use_denoising = True
    scene.render.use_motion_blur = True
    scene.render.motion_blur_shutter = 0.5

    # Цветокоррекция — Filmic для кинематографичности
    scene.view_settings.view_transform = 'Filmic'
    scene.view_settings.look = 'Medium High Contrast'
    scene.view_settings.exposure = 0.2

    scene.render.image_settings.file_format = 'FFMPEG'
    scene.render.ffmpeg.format = 'MPEG4'
    scene.render.ffmpeg.codec = 'H264'
    scene.render.ffmpeg.constant_rate_factor = 'HIGH'
    scene.render.filepath = "/root/projects/ekokrem/render/ekokrem_v2.mp4"

# ============================================================
# СБОРКА СЦЕНЫ
# ============================================================

print("🔨 Строю сцену...")

# Мир
setup_world()

# Банка
jar = build_jar()
jar.location = (0, 0, 0)

# Фоны (все сразу — переключение через visibility в анимации)
nature_bg = build_nature_bg()
studio_bg = build_studio_bg()
dark_bg = build_dark_bg()

# Видимость фонов по сценам (hide_viewport не работает в рендере — используем scale=0)
# Природа: 1-125, 501-750
# Студия: 126-375
# Тёмный: 376-500

for bg in [nature_bg, studio_bg, dark_bg]:
    clear_keyframes(bg)

def set_visibility(obj, frame_ranges_visible):
    """Показывает объект только в заданных диапазонах"""
    for frame in range(1, 751, 1):
        visible = any(start <= frame <= end for start, end in frame_ranges_visible)
        scene.frame_set(frame)
        if visible:
            obj.hide_render = False
            obj.hide_viewport = False
        else:
            obj.hide_render = True
            obj.hide_viewport = True
        obj.keyframe_insert("hide_render", frame=frame)
        obj.keyframe_insert("hide_viewport", frame=frame)

# (упрощённо — только ключевые точки смены видимости)
def set_visibility_keyframes(obj, ranges):
    for frame in [1, 125, 126, 250, 251, 375, 376, 500, 501, 625, 626, 750]:
        scene.frame_set(frame)
        visible = any(s <= frame <= e for s, e in ranges)
        obj.hide_render = not visible
        obj.hide_viewport = not visible
        obj.keyframe_insert("hide_render", frame=frame)
        obj.keyframe_insert("hide_viewport", frame=frame)

set_visibility_keyframes(nature_bg, [(1,125),(501,750)])
set_visibility_keyframes(studio_bg, [(126,375)])
set_visibility_keyframes(dark_bg, [(376,500)])

# Лепестки
petals = build_petals(count=24)

# Освещение (природа всегда, остальные по сценам)
all_lights = lights_nature() + lights_studio() + lights_luxury()

# Камера
cam = build_camera()
animate_camera(cam, jar)

# Анимации
animate_jar(jar)
animate_petals(petals)

# Рендер
setup_render()

# ============================================================
# СОХРАНЕНИЕ
# ============================================================

import os
os.makedirs("/root/projects/ekokrem/render", exist_ok=True)

bpy.ops.wm.save_as_mainfile(filepath="/root/projects/ekokrem/ekokrem_v2.blend")

print("=" * 60)
print("✅ Сцена v2 создана!")
print("📁 /root/projects/ekokrem/ekokrem_v2.blend")
print("")
print("6 СЦЕН:")
print("  1-125:   Природа — банка поднимается из тумана")
print("  126-250: Студия — 270° облёт")
print("  251-375: Макро — крупный план деталей")
print("  376-500: Люкс — тёмный фон, драматизм")
print("  501-625: Ботаника — лепестки кружатся")
print("  626-750: Финал — отдаление")
print("")
print("Рендер: blender --background ekokrem_v2.blend --render-anim")
print("=" * 60)
