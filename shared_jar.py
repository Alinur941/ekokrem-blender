"""
Общий модуль — банка Ekokrem + материалы + освещение
Импортируется в каждый shot
"""
import bpy
import bmesh
import math
import random


def reset_scene():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    scene.render.fps = 25
    scene.render.resolution_x = 1080
    scene.render.resolution_y = 1920  # вертикальный формат (как reels)
    return scene


# ─── МАТЕРИАЛЫ ─────────────────────────────────────────────

def mat_amber_glass():
    """Тёмное янтарное стекло с внутренним свечением"""
    mat = bpy.data.materials.new("AmberGlass")
    mat.use_nodes = True
    mat.blend_method = 'BLEND'
    mat.shadow_method = 'HASHED'
    mat.use_backface_culling = False
    nodes = mat.node_tree.nodes
    links = mat.node_tree.links
    nodes.clear()

    out   = nodes.new('ShaderNodeOutputMaterial')
    mix   = nodes.new('ShaderNodeMixShader')
    glass = nodes.new('ShaderNodeBsdfGlass')
    vol   = nodes.new('ShaderNodeVolumePrincipled')

    glass.inputs['Color'].default_value      = (0.60, 0.22, 0.04, 1.0)
    glass.inputs['Roughness'].default_value  = 0.02
    glass.inputs['IOR'].default_value        = 1.52

    # Volumetric scatter — янтарное свечение изнутри
    vol.inputs['Color'].default_value             = (0.85, 0.42, 0.08, 1.0)
    vol.inputs['Density'].default_value           = 0.4
    # vol.inputs['Scatter Anisotropy'] not available in 4.0

    mix.inputs['Fac'].default_value = 1.0
    links.new(glass.outputs[0],  mix.inputs[1])
    links.new(mix.outputs[0],    out.inputs['Surface'])
    links.new(vol.outputs[0],    out.inputs['Volume'])

    for n, pos in zip([out,mix,glass,vol],
                      [(600,0),(400,0),(200,100),(200,-100)]):
        n.location = pos
    return mat


def mat_black_lid():
    mat = bpy.data.materials.new("BlackLid")
    mat.use_nodes = True
    b = mat.node_tree.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value    = (0.015, 0.015, 0.015, 1.0)
    b.inputs['Roughness'].default_value     = 0.08
    b.inputs['Metallic'].default_value      = 0.2
    b.inputs['Specular IOR Level'].default_value = 1.0
    return mat


def mat_label():
    mat = bpy.data.materials.new("Label")
    mat.use_nodes = True
    nodes = mat.node_tree.nodes
    links = mat.node_tree.links
    b = nodes['Principled BSDF']
    b.inputs['Base Color'].default_value    = (0.93, 0.90, 0.83, 1.0)
    b.inputs['Roughness'].default_value     = 0.72
    b.inputs['Specular IOR Level'].default_value = 0.15

    noise = nodes.new('ShaderNodeTexNoise')
    noise.inputs['Scale'].default_value    = 120.0
    noise.inputs['Detail'].default_value   = 10.0
    noise.inputs['Roughness'].default_value = 0.65

    ramp = nodes.new('ShaderNodeValToRGB')
    ramp.color_ramp.elements[0].position = 0.45
    ramp.color_ramp.elements[0].color    = (0.88, 0.85, 0.78, 1.0)
    ramp.color_ramp.elements[1].position = 0.55
    ramp.color_ramp.elements[1].color    = (0.96, 0.94, 0.88, 1.0)

    links.new(noise.outputs['Fac'], ramp.inputs['Fac'])
    links.new(ramp.outputs['Color'], b.inputs['Base Color'])
    return mat


def mat_cream():
    mat = bpy.data.materials.new("Cream")
    mat.use_nodes = True
    b = mat.node_tree.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value        = (0.97, 0.94, 0.87, 1.0)
    b.inputs['Roughness'].default_value         = 0.92
    b.inputs['Subsurface Weight'].default_value = 0.25
    b.inputs['Subsurface Radius'].default_value = (0.4, 0.3, 0.2)
    return mat


def mat_dark_marble():
    mat = bpy.data.materials.new("DarkMarble")
    mat.use_nodes = True
    nodes = mat.node_tree.nodes
    links = mat.node_tree.links
    b = nodes['Principled BSDF']

    noise = nodes.new('ShaderNodeTexNoise')
    noise.inputs['Scale'].default_value     = 3.5
    noise.inputs['Detail'].default_value    = 8.0
    noise.inputs['Roughness'].default_value = 0.55
    noise.inputs['Distortion'].default_value = 0.3

    ramp = nodes.new('ShaderNodeValToRGB')
    ramp.color_ramp.elements[0].position = 0.3
    ramp.color_ramp.elements[0].color    = (0.04, 0.04, 0.05, 1.0)
    ramp.color_ramp.elements[1].position = 0.7
    ramp.color_ramp.elements[1].color    = (0.18, 0.16, 0.14, 1.0)

    links.new(noise.outputs['Fac'], ramp.inputs['Fac'])
    links.new(ramp.outputs['Color'], b.inputs['Base Color'])
    b.inputs['Roughness'].default_value     = 0.12
    b.inputs['Specular IOR Level'].default_value = 0.8
    return mat


def mat_natural_stone():
    mat = bpy.data.materials.new("NaturalStone")
    mat.use_nodes = True
    nodes = mat.node_tree.nodes
    links = mat.node_tree.links
    b = nodes['Principled BSDF']

    noise = nodes.new('ShaderNodeTexNoise')
    noise.inputs['Scale'].default_value     = 6.0
    noise.inputs['Detail'].default_value    = 12.0
    noise.inputs['Roughness'].default_value = 0.7

    ramp = nodes.new('ShaderNodeValToRGB')
    ramp.color_ramp.elements[0].color = (0.28, 0.24, 0.18, 1.0)
    ramp.color_ramp.elements[1].color = (0.45, 0.38, 0.28, 1.0)
    ramp.color_ramp.elements.new(0.5)
    ramp.color_ramp.elements[1].color = (0.35, 0.30, 0.22, 1.0)

    links.new(noise.outputs['Fac'], ramp.inputs['Fac'])
    links.new(ramp.outputs['Color'], b.inputs['Base Color'])
    b.inputs['Roughness'].default_value = 0.85
    return mat


def mat_terracotta_bg():
    mat = bpy.data.materials.new("TerracottaBG")
    mat.use_nodes = True
    b = mat.node_tree.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value = (0.52, 0.32, 0.22, 1.0)
    b.inputs['Roughness'].default_value  = 1.0
    b.inputs['Specular IOR Level'].default_value = 0.0
    return mat


# ─── ПОСТРОЙКА БАНКИ ────────────────────────────────────────

def build_jar(location=(0, 0, 0)):
    """
    Детализированная стеклянная банка:
    профиль → Screw → Bevel → Subdivision
    """

    # --- Корпус (вращение профиля) ---
    mesh = bpy.data.meshes.new("JarBodyMesh")
    body = bpy.data.objects.new("JarBody", mesh)
    bpy.context.collection.objects.link(body)

    bm = bmesh.new()
    # Профиль половины сечения (r, 0, z) снизу→вверх
    profile = [
        (0.00, 0, 0.015),
        (0.72, 0, 0.015),
        (0.85, 0, 0.06),
        (0.92, 0, 0.14),
        (0.95, 0, 0.25),
        (0.96, 0, 0.62),
        (0.95, 0, 0.78),
        (0.90, 0, 0.90),
        (0.86, 0, 0.98),
        (0.84, 0, 1.04),
    ]
    verts = [bm.verts.new(v) for v in profile]
    for i in range(len(verts)-1):
        bm.edges.new([verts[i], verts[i+1]])
    bm.to_mesh(mesh)
    bm.free()

    screw = body.modifiers.new("Screw", 'SCREW')
    screw.axis      = 'Z'
    screw.steps     = 72
    screw.render_steps = 72
    screw.use_smooth_shade = True

    bevel = body.modifiers.new("Bevel", 'BEVEL')
    bevel.width    = 0.012
    bevel.segments = 3

    subd = body.modifiers.new("Subd", 'SUBSURF')
    subd.levels        = 2
    subd.render_levels = 3

    bpy.context.view_layer.objects.active = body
    bpy.ops.object.modifier_apply(modifier="Screw")
    bpy.ops.object.modifier_apply(modifier="Bevel")
    bpy.ops.object.modifier_apply(modifier="Subd")
    body.data.materials.append(mat_amber_glass())

    # --- Крышка ---
    bpy.ops.mesh.primitive_cylinder_add(vertices=72, radius=0.87, depth=0.20,
                                        location=(0, 0, 1.14))
    lid = bpy.context.active_object
    lid.name = "Lid"
    bevel2 = lid.modifiers.new("Bevel", 'BEVEL')
    bevel2.width    = 0.025
    bevel2.segments = 4
    bevel2.limit_method = 'ANGLE'
    bevel2.angle_limit  = math.radians(55)
    subd2 = lid.modifiers.new("Subd", 'SUBSURF')
    subd2.levels = 2
    bpy.ops.object.modifier_apply(modifier="Bevel")
    bpy.ops.object.modifier_apply(modifier="Subd")
    lid.data.materials.append(mat_black_lid())

    # --- Этикетка ---
    bpy.ops.mesh.primitive_cylinder_add(vertices=72, radius=0.962, depth=0.50,
                                        location=(0, 0, 0.53))
    label = bpy.context.active_object
    label.name = "Label"
    label.data.materials.append(mat_label())

    # --- Крем сверху ---
    bpy.ops.mesh.primitive_uv_sphere_add(segments=32, ring_count=16,
                                          radius=0.75, location=(0, 0, 1.07))
    cream = bpy.context.active_object
    cream.name = "Cream"
    cream.scale.z = 0.18
    bpy.ops.object.transform_apply(scale=True)
    cream.data.materials.append(mat_cream())

    # --- Родитель ---
    bpy.ops.object.select_all(action='DESELECT')
    for o in [body, lid, label, cream]:
        o.select_set(True)
    bpy.context.view_layer.objects.active = body
    bpy.ops.object.parent_set(type='OBJECT', keep_transform=True)
    body.location = location
    return body


# ─── ПЛАТФОРМА (мрамор + камень) ───────────────────────────

def build_platform():
    # Мраморный диск
    bpy.ops.mesh.primitive_cylinder_add(vertices=64, radius=1.6, depth=0.12,
                                         location=(0, 0, -0.06))
    disc = bpy.context.active_object
    disc.name = "MarbleDisc"
    subd = disc.modifiers.new("Subd", 'SUBSURF')
    subd.levels = 2
    bpy.ops.object.modifier_apply(modifier="Subd")
    disc.data.materials.append(mat_dark_marble())

    # Натуральный камень под диском
    bpy.ops.mesh.primitive_cylinder_add(vertices=32, radius=2.2, depth=0.22,
                                         location=(0, 0, -0.23))
    stone = bpy.context.active_object
    stone.name = "NaturalStone"
    # Добавить неровности
    disp = stone.modifiers.new("Displace", 'DISPLACE')
    disp.strength = 0.08
    tex = bpy.data.textures.new("StoneDisp", 'CLOUDS')
    tex.noise_scale = 0.5
    disp.texture = tex
    bpy.ops.object.modifier_apply(modifier="Displace")
    stone.data.materials.append(mat_natural_stone())

    return disc, stone


# ─── ФОН (терракота) ────────────────────────────────────────

def build_background():
    # Полусфера-фон
    bpy.ops.mesh.primitive_uv_sphere_add(segments=32, ring_count=16,
                                          radius=12, location=(0, 0, 0))
    bg = bpy.context.active_object
    bg.name = "Background"
    bpy.ops.object.mode_set(mode='EDIT')
    bpy.ops.mesh.select_all(action='SELECT')
    bpy.ops.mesh.flip_normals()
    bpy.ops.object.mode_set(mode='OBJECT')
    bg.data.materials.append(mat_terracotta_bg())

    # Плоскость под платформой
    bpy.ops.mesh.primitive_plane_add(size=14, location=(0, 0, -0.35))
    floor = bpy.context.active_object
    floor.name = "Floor"
    floor.data.materials.append(mat_terracotta_bg())
    return bg


# ─── МИР ────────────────────────────────────────────────────

def setup_world():
    world = bpy.data.worlds.new("EkoWorld")
    bpy.context.scene.world = world
    world.use_nodes = True
    bg = world.node_tree.nodes["Background"]
    bg.inputs["Color"].default_value    = (0.18, 0.10, 0.06, 1.0)
    bg.inputs["Strength"].default_value = 0.15


# ─── ОСВЕЩЕНИЕ (люкс) ───────────────────────────────────────

def setup_luxury_lights():
    lights = []

    # Key — тёплый боковой
    bpy.ops.object.light_add(type='AREA', location=(2.5, -1.5, 3.5))
    k = bpy.context.active_object
    k.name = "KeyLight"
    k.data.energy = 800
    k.data.size   = 1.5
    k.data.color  = (1.0, 0.88, 0.65)
    k.rotation_euler = (math.radians(40), 0, math.radians(35))
    lights.append(k)

    # Fill — холодный противоположный
    bpy.ops.object.light_add(type='AREA', location=(-3.5, 1.0, 2.5))
    f = bpy.context.active_object
    f.name = "FillLight"
    f.data.energy = 120
    f.data.size   = 3.0
    f.data.color  = (0.72, 0.82, 1.0)
    lights.append(f)

    # Rim — золотой контровой
    bpy.ops.object.light_add(type='SPOT', location=(0.5, 3.5, 3.0))
    r = bpy.context.active_object
    r.name = "RimLight"
    r.data.energy    = 1400
    r.data.spot_size = math.radians(22)
    r.data.color     = (1.0, 0.92, 0.60)
    r.rotation_euler = (math.radians(-35), math.pi, math.radians(10))
    lights.append(r)

    # Back glow — подсветка снизу-сзади (для янтарного свечения)
    bpy.ops.object.light_add(type='AREA', location=(0, 2.0, 0.5))
    bg = bpy.context.active_object
    bg.name = "BackGlow"
    bg.data.energy = 600
    bg.data.size   = 0.8
    bg.data.color  = (1.0, 0.65, 0.20)
    bg.rotation_euler = (math.radians(20), math.pi, 0)
    lights.append(bg)

    return lights


# ─── РЕНДЕР (Cycles) ────────────────────────────────────────

def setup_render(scene, output_path, frame_start, frame_end):
    scene.frame_start = frame_start
    scene.frame_end   = frame_end
    scene.render.engine = 'CYCLES'
    scene.cycles.samples = 96
    scene.cycles.use_denoising = True
    scene.render.use_motion_blur = True
    scene.render.motion_blur_shutter = 0.4
    scene.view_settings.view_transform = 'Filmic'
    scene.view_settings.look = 'Medium High Contrast'
    scene.view_settings.exposure = 0.3
    scene.render.image_settings.file_format = 'FFMPEG'
    scene.render.ffmpeg.format = 'MPEG4'
    scene.render.ffmpeg.codec  = 'H264'
    scene.render.ffmpeg.constant_rate_factor = 'MEDIUM'
    scene.render.filepath = output_path


# ─── КАМЕРА ─────────────────────────────────────────────────

def add_camera(location, lens=85, fstop=1.6, focus_obj=None):
    bpy.ops.object.camera_add(location=location)
    cam = bpy.context.active_object
    cam.data.lens = lens
    cam.data.dof.use_dof    = True
    cam.data.dof.aperture_fstop = fstop
    if focus_obj:
        cam.data.dof.focus_object = focus_obj
    bpy.context.scene.camera = cam
    return cam


def smooth_fcurves(obj):
    if obj.animation_data and obj.animation_data.action:
        for fc in obj.animation_data.action.fcurves:
            for kf in fc.keyframe_points:
                kf.interpolation = 'BEZIER'
                kf.easing = 'EASE_IN_OUT'
