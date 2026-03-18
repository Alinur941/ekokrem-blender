"""
shared_jar.py — Общий модуль Ekokrem v3
Банка, материалы, свет, утилиты
"""
import bpy, bmesh, math, os


def reset_scene():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    s = bpy.context.scene
    s.render.fps = 25
    s.render.resolution_x = 1080
    s.render.resolution_y = 1920   # 9:16 вертикаль — Reels/Shorts
    return s


# ════════════════════════════════════════════════
#  МАТЕРИАЛЫ
# ════════════════════════════════════════════════

def mat_amber_glass():
    mat = bpy.data.materials.new("AmberGlass")
    mat.use_nodes = True
    mat.blend_method = 'BLEND'
    mat.shadow_method = 'HASHED'
    nodes, links = mat.node_tree.nodes, mat.node_tree.links
    nodes.clear()

    out   = nodes.new('ShaderNodeOutputMaterial')
    glass = nodes.new('ShaderNodeBsdfGlass')
    vol   = nodes.new('ShaderNodeVolumePrincipled')
    add   = nodes.new('ShaderNodeAddShader')
    emit  = nodes.new('ShaderNodeEmission')

    # Тёмно-янтарное стекло
    glass.inputs['Color'].default_value     = (0.58, 0.20, 0.04, 1.0)
    glass.inputs['Roughness'].default_value = 0.015
    glass.inputs['IOR'].default_value       = 1.52

    # Внутреннее янтарное свечение
    emit.inputs['Color'].default_value    = (1.0, 0.55, 0.12, 1.0)
    emit.inputs['Strength'].default_value = 0.08

    # Объёмный scatter
    vol.inputs['Color'].default_value   = (0.88, 0.42, 0.08, 1.0)
    vol.inputs['Density'].default_value = 0.35

    links.new(glass.outputs[0], add.inputs[0])
    links.new(emit.outputs[0],  add.inputs[1])
    links.new(add.outputs[0],   out.inputs['Surface'])
    links.new(vol.outputs[0],   out.inputs['Volume'])
    return mat


def mat_black_lid():
    mat = bpy.data.materials.new("BlackLid")
    mat.use_nodes = True
    b = mat.node_tree.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value         = (0.012, 0.012, 0.012, 1.0)
    b.inputs['Roughness'].default_value          = 0.06
    b.inputs['Metallic'].default_value           = 0.25
    b.inputs['Specular IOR Level'].default_value = 1.2
    return mat


def mat_label():
    mat = bpy.data.materials.new("Label")
    mat.use_nodes = True
    nodes, links = mat.node_tree.nodes, mat.node_tree.links
    b = nodes['Principled BSDF']
    b.inputs['Base Color'].default_value         = (0.94, 0.91, 0.84, 1.0)
    b.inputs['Roughness'].default_value          = 0.70
    b.inputs['Specular IOR Level'].default_value = 0.12

    # Процедурная текстура бумаги
    noise = nodes.new('ShaderNodeTexNoise')
    noise.inputs['Scale'].default_value     = 150.0
    noise.inputs['Detail'].default_value    = 12.0
    noise.inputs['Roughness'].default_value = 0.6

    ramp = nodes.new('ShaderNodeValToRGB')
    ramp.color_ramp.elements[0].color = (0.88, 0.85, 0.78, 1.0)
    ramp.color_ramp.elements[1].color = (0.97, 0.95, 0.89, 1.0)

    links.new(noise.outputs['Fac'],   ramp.inputs['Fac'])
    links.new(ramp.outputs['Color'],  b.inputs['Base Color'])
    return mat


def mat_dark_marble():
    mat = bpy.data.materials.new("DarkMarble")
    mat.use_nodes = True
    nodes, links = mat.node_tree.nodes, mat.node_tree.links
    b = nodes['Principled BSDF']
    b.inputs['Roughness'].default_value          = 0.10
    b.inputs['Specular IOR Level'].default_value = 0.9

    noise = nodes.new('ShaderNodeTexNoise')
    noise.inputs['Scale'].default_value      = 3.0
    noise.inputs['Detail'].default_value     = 10.0
    noise.inputs['Distortion'].default_value = 0.4

    ramp = nodes.new('ShaderNodeValToRGB')
    ramp.color_ramp.elements[0].color    = (0.03, 0.03, 0.04, 1.0)
    ramp.color_ramp.elements[1].color    = (0.20, 0.17, 0.14, 1.0)
    ramp.color_ramp.elements[0].position = 0.25
    ramp.color_ramp.elements[1].position = 0.75

    links.new(noise.outputs['Fac'],  ramp.inputs['Fac'])
    links.new(ramp.outputs['Color'], b.inputs['Base Color'])
    return mat


def mat_stone():
    mat = bpy.data.materials.new("Stone")
    mat.use_nodes = True
    nodes, links = mat.node_tree.nodes, mat.node_tree.links
    b = nodes['Principled BSDF']
    b.inputs['Roughness'].default_value = 0.88

    noise = nodes.new('ShaderNodeTexNoise')
    noise.inputs['Scale'].default_value  = 7.0
    noise.inputs['Detail'].default_value = 14.0

    ramp = nodes.new('ShaderNodeValToRGB')
    ramp.color_ramp.elements[0].color = (0.25, 0.20, 0.15, 1.0)
    ramp.color_ramp.elements[1].color = (0.42, 0.35, 0.25, 1.0)

    links.new(noise.outputs['Fac'],  ramp.inputs['Fac'])
    links.new(ramp.outputs['Color'], b.inputs['Base Color'])
    return mat


def mat_terracotta():
    mat = bpy.data.materials.new("Terracotta")
    mat.use_nodes = True
    b = mat.node_tree.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value         = (0.50, 0.30, 0.20, 1.0)
    b.inputs['Roughness'].default_value          = 1.0
    b.inputs['Specular IOR Level'].default_value = 0.0
    return mat


def mat_particle():
    mat = bpy.data.materials.new("GoldParticle")
    mat.use_nodes = True
    nodes = mat.node_tree.nodes
    nodes.clear()
    out  = nodes.new('ShaderNodeOutputMaterial')
    emit = nodes.new('ShaderNodeEmission')
    emit.inputs['Color'].default_value    = (1.0, 0.78, 0.25, 1.0)
    emit.inputs['Strength'].default_value = 6.0
    mat.node_tree.links.new(emit.outputs[0], out.inputs['Surface'])
    return mat


def mat_cream():
    mat = bpy.data.materials.new("Cream")
    mat.use_nodes = True
    b = mat.node_tree.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value        = (0.97, 0.94, 0.87, 1.0)
    b.inputs['Roughness'].default_value         = 0.92
    b.inputs['Subsurface Weight'].default_value = 0.2
    return mat


# ════════════════════════════════════════════════
#  БАНКА
# ════════════════════════════════════════════════

def build_jar(location=(0, 0, 0)):
    # Корпус через профиль + Screw
    mesh = bpy.data.meshes.new("JarMesh")
    body = bpy.data.objects.new("JarBody", mesh)
    bpy.context.collection.objects.link(body)

    bm = bmesh.new()
    profile = [
        (0.00, 0, 0.014),
        (0.70, 0, 0.014),
        (0.84, 0, 0.058),
        (0.91, 0, 0.135),
        (0.945,0, 0.24),
        (0.955,0, 0.62),
        (0.942,0, 0.78),
        (0.895,0, 0.895),
        (0.855,0, 0.975),
        (0.840,0, 1.04),
    ]
    verts = [bm.verts.new(v) for v in profile]
    for i in range(len(verts)-1):
        bm.edges.new([verts[i], verts[i+1]])
    bm.to_mesh(mesh)
    bm.free()

    screw = body.modifiers.new("Screw", 'SCREW')
    screw.axis = 'Z'; screw.steps = 72; screw.render_steps = 72
    screw.use_smooth_shade = True

    bevel = body.modifiers.new("Bevel", 'BEVEL')
    bevel.width = 0.010; bevel.segments = 3

    subd = body.modifiers.new("Subd", 'SUBSURF')
    subd.levels = 2; subd.render_levels = 3

    bpy.context.view_layer.objects.active = body
    for mod in ["Screw","Bevel","Subd"]:
        bpy.ops.object.modifier_apply(modifier=mod)
    body.data.materials.append(mat_amber_glass())

    # Крышка
    bpy.ops.mesh.primitive_cylinder_add(
        vertices=72, radius=0.868, depth=0.195, location=(0,0,1.137))
    lid = bpy.context.active_object; lid.name = "Lid"
    bev2 = lid.modifiers.new("B2",'BEVEL')
    bev2.width=0.022; bev2.segments=4
    bev2.limit_method='ANGLE'; bev2.angle_limit=math.radians(55)
    sub2 = lid.modifiers.new("S2",'SUBSURF'); sub2.levels=2
    bpy.ops.object.modifier_apply(modifier="B2")
    bpy.ops.object.modifier_apply(modifier="S2")
    lid.data.materials.append(mat_black_lid())

    # Этикетка
    bpy.ops.mesh.primitive_cylinder_add(
        vertices=72, radius=0.960, depth=0.50, location=(0,0,0.53))
    lbl = bpy.context.active_object; lbl.name = "Label"
    lbl.data.materials.append(mat_label())

    # Крем
    bpy.ops.mesh.primitive_uv_sphere_add(
        segments=32, ring_count=16, radius=0.74, location=(0,0,1.06))
    cr = bpy.context.active_object; cr.name = "Cream"
    cr.scale.z = 0.16
    bpy.ops.object.transform_apply(scale=True)
    cr.data.materials.append(mat_cream())

    # Группа
    bpy.ops.object.select_all(action='DESELECT')
    for o in [body, lid, lbl, cr]:
        o.select_set(True)
    bpy.context.view_layer.objects.active = body
    bpy.ops.object.parent_set(type='OBJECT', keep_transform=True)
    body.location = location
    return body


# ════════════════════════════════════════════════
#  ПЛАТФОРМА
# ════════════════════════════════════════════════

def build_platform():
    bpy.ops.mesh.primitive_cylinder_add(
        vertices=64, radius=1.55, depth=0.10, location=(0,0,-0.05))
    disc = bpy.context.active_object; disc.name = "Disc"
    s = disc.modifiers.new("S",'SUBSURF'); s.levels=2
    bpy.ops.object.modifier_apply(modifier="S")
    disc.data.materials.append(mat_dark_marble())

    bpy.ops.mesh.primitive_cylinder_add(
        vertices=36, radius=2.1, depth=0.20, location=(0,0,-0.20))
    st = bpy.context.active_object; st.name = "StoneBase"
    d = st.modifiers.new("D",'DISPLACE'); d.strength=0.06
    t = bpy.data.textures.new("T",'CLOUDS'); t.noise_scale=0.4; d.texture=t
    bpy.ops.object.modifier_apply(modifier="D")
    st.data.materials.append(mat_stone())
    return disc, st


# ════════════════════════════════════════════════
#  ФОН
# ════════════════════════════════════════════════

def build_bg():
    bpy.ops.mesh.primitive_uv_sphere_add(
        segments=32, ring_count=16, radius=14, location=(0,0,0))
    bg = bpy.context.active_object; bg.name = "BG"
    bpy.ops.object.mode_set(mode='EDIT')
    bpy.ops.mesh.select_all(action='SELECT')
    bpy.ops.mesh.flip_normals()
    bpy.ops.object.mode_set(mode='OBJECT')
    bg.data.materials.append(mat_terracotta())

    bpy.ops.mesh.primitive_plane_add(size=16, location=(0,0,-0.32))
    fl = bpy.context.active_object; fl.name = "Floor"
    fl.data.materials.append(mat_terracotta())
    return bg


# ════════════════════════════════════════════════
#  МИР
# ════════════════════════════════════════════════

def setup_world(strength=0.12, color=(0.15, 0.08, 0.05, 1)):
    w = bpy.data.worlds.new("W")
    bpy.context.scene.world = w
    w.use_nodes = True
    bg = w.node_tree.nodes["Background"]
    bg.inputs["Color"].default_value    = color
    bg.inputs["Strength"].default_value = strength


# ════════════════════════════════════════════════
#  ОСВЕЩЕНИЕ
# ════════════════════════════════════════════════

def luxury_lights():
    def area(name, loc, energy, color, size, rot):
        bpy.ops.object.light_add(type='AREA', location=loc)
        l = bpy.context.active_object; l.name = name
        l.data.energy = energy; l.data.size = size; l.data.color = color
        l.rotation_euler = rot; return l

    def spot(name, loc, energy, color, angle, rot):
        bpy.ops.object.light_add(type='SPOT', location=loc)
        l = bpy.context.active_object; l.name = name
        l.data.energy = energy
        l.data.spot_size = math.radians(angle); l.data.color = color
        l.rotation_euler = rot; return l

    key  = area("Key",  (2.5,-1.5, 3.5), 850,  (1.0,0.88,0.65), 1.4,
                (math.radians(42),0,math.radians(35)))
    fill = area("Fill", (-3.5,1.0, 2.5), 110,  (0.72,0.82,1.0), 3.0,
                (0,0,0))
    rim  = spot("Rim",  (0.5, 3.5, 3.0), 1600, (1.0,0.92,0.60), 20,
                (math.radians(-35),math.pi,math.radians(10)))
    back = area("Back", (0,   2.2, 0.6), 700,  (1.0,0.65,0.20), 0.7,
                (math.radians(18),math.pi,0))
    return key, fill, rim, back


def backlit_only():
    """Только подсветка сзади — для GLOW шота"""
    bpy.ops.object.light_add(type='AREA', location=(0, 3.8, 1.0))
    bl = bpy.context.active_object; bl.name = "BigBack"
    bl.data.energy = 2800; bl.data.size = 0.5
    bl.data.color  = (1.0, 0.55, 0.15)
    bl.rotation_euler = (math.radians(10), math.pi, 0)

    bpy.ops.object.light_add(type='AREA', location=(2.0,-2.0,3.5))
    kl = bpy.context.active_object; kl.name = "KeySoft"
    kl.data.energy = 120; kl.data.size = 3.5
    kl.data.color  = (1.0,0.92,0.80)
    return bl, kl


# ════════════════════════════════════════════════
#  КАМЕРА
# ════════════════════════════════════════════════

def add_cam(loc, lens=85, fstop=1.8, focus=None):
    bpy.ops.object.camera_add(location=loc)
    cam = bpy.context.active_object
    cam.data.lens = lens
    cam.data.dof.use_dof = True
    cam.data.dof.aperture_fstop = fstop
    if focus:
        cam.data.dof.focus_object = focus
    bpy.context.scene.camera = cam
    return cam


def track_to(cam, target):
    c = cam.constraints.new('TRACK_TO')
    c.target = target; c.track_axis = 'TRACK_NEGATIVE_Z'; c.up_axis = 'UP_Y'


def smooth(obj):
    if obj.animation_data and obj.animation_data.action:
        for fc in obj.animation_data.action.fcurves:
            for kf in fc.keyframe_points:
                kf.interpolation = 'BEZIER'
                kf.easing = 'EASE_IN_OUT'


# ════════════════════════════════════════════════
#  РЕНДЕР
# ════════════════════════════════════════════════

def setup_render(scene, path, f_start, f_end, samples=96):
    scene.frame_start = f_start; scene.frame_end = f_end
    scene.render.engine = 'CYCLES'
    scene.cycles.samples = samples
    scene.cycles.use_denoising = True
    scene.render.use_motion_blur = True
    scene.render.motion_blur_shutter = 0.45
    scene.view_settings.view_transform = 'Filmic'
    scene.view_settings.look = 'Medium High Contrast'
    scene.view_settings.exposure = 0.3
    scene.render.image_settings.file_format = 'FFMPEG'
    scene.render.ffmpeg.format = 'MPEG4'
    scene.render.ffmpeg.codec  = 'H264'
    scene.render.ffmpeg.constant_rate_factor = 'MEDIUM'
    scene.render.filepath = path
    os.makedirs(os.path.dirname(path), exist_ok=True)
