import bpy
import math
import os
from mathutils import Vector

# Educational short film: a hypothetical month without Earth's rotation.
# This is a simplified visual explanation, not a literal forecast.

bpy.ops.object.select_all(action="SELECT")
bpy.ops.object.delete(use_global=False)

scene = bpy.context.scene
scene.render.engine = "BLENDER_EEVEE_NEXT" if bpy.app.version >= (4, 2, 0) else "BLENDER_EEVEE"
scene.render.resolution_x = 960
scene.render.resolution_y = 540
scene.render.resolution_percentage = 100
scene.render.fps = 24
scene.frame_start = 1
scene.frame_end = 576
scene.render.image_settings.file_format = "FFMPEG"
scene.render.ffmpeg.format = "MPEG4"
scene.render.ffmpeg.codec = "H264"
scene.render.ffmpeg.constant_rate_factor = "MEDIUM"
scene.render.ffmpeg.ffmpeg_preset = "GOOD"
scene.render.filepath = os.path.abspath("output/earth_without_rotation.mp4")
scene.render.use_file_extension = True
scene.render.image_settings.color_mode = "RGB"
scene.view_settings.view_transform = "Standard"

# Deep-space background
scene.world.color = (0.003, 0.006, 0.02)
scene.render.film_transparent = False

# Camera faces the scene from the front; X is horizontal and Z is vertical.
bpy.ops.object.camera_add(location=(0, -14, 0), rotation=(math.radians(90), 0, 0))
camera = bpy.context.object
camera.data.lens = 35
scene.camera = camera

# Lighting
bpy.ops.object.light_add(type="AREA", location=(-4, -6, 6))
key = bpy.context.object
key.data.energy = 1700
key.data.shape = "DISK"
key.data.size = 7
key.rotation_euler = (math.radians(25), 0, math.radians(-25))

bpy.ops.object.light_add(type="AREA", location=(4, 2, -2))
rim = bpy.context.object
rim.data.energy = 900
rim.data.color = (0.12, 0.35, 1.0)
rim.data.size = 5
rim.rotation_euler = (math.radians(20), 0, math.radians(145))

# Earth
bpy.ops.mesh.primitive_uv_sphere_add(segments=96, ring_count=64, radius=2.25, location=(1.0, 0, -0.05))
earth = bpy.context.object
earth.name = "Earth"
bpy.ops.object.shade_smooth()

mat = bpy.data.materials.new("Procedural blue oceans and green continents")
mat.diffuse_color = (0.04, 0.2, 0.5, 1)
mat.use_nodes = True
nodes = mat.node_tree.nodes
links = mat.node_tree.links
bsdf = nodes.get("Principled BSDF")
noise = nodes.new("ShaderNodeTexNoise")
noise.inputs["Scale"].default_value = 4.2
noise.inputs["Detail"].default_value = 3.0
noise.inputs["Roughness"].default_value = 0.72
ramp = nodes.new("ShaderNodeValToRGB")
ramp.color_ramp.elements[0].position = 0.43
ramp.color_ramp.elements[0].color = (0.008, 0.045, 0.19, 1)
ramp.color_ramp.elements[1].position = 0.57
ramp.color_ramp.elements[1].color = (0.12, 0.42, 0.16, 1)
mid = ramp.color_ramp.elements.new(0.52)
mid.color = (0.025, 0.16, 0.36, 1)
bsdf.inputs["Roughness"].default_value = 0.78
links.new(noise.outputs["Fac"], ramp.inputs["Fac"])
links.new(ramp.outputs["Color"], bsdf.inputs["Base Color"])
earth.data.materials.append(mat)

# Blue atmospheric halo
bpy.ops.mesh.primitive_uv_sphere_add(segments=64, ring_count=48, radius=2.31, location=(1.0, 0, -0.05))
halo = bpy.context.object
halo.name = "Atmosphere"
bpy.ops.object.shade_smooth()
halo_mat = bpy.data.materials.new("Atmosphere glow")
halo_mat.diffuse_color = (0.04, 0.28, 0.9, 0.22)
halo_mat.use_nodes = True
h_nodes = halo_mat.node_tree.nodes
h_links = halo_mat.node_tree.links
h_nodes.clear()
out = h_nodes.new("ShaderNodeOutputMaterial")
em = h_nodes.new("ShaderNodeEmission")
em.inputs["Color"].default_value = (0.025, 0.13, 0.7, 1)
em.inputs["Strength"].default_value = 0.45
trans = h_nodes.new("ShaderNodeBsdfTransparent")
mix = h_nodes.new("ShaderNodeMixShader")
mix.inputs[0].default_value = 0.16
h_links.new(trans.outputs[0], mix.inputs[1])
h_links.new(em.outputs[0], mix.inputs[2])
h_links.new(mix.outputs[0], out.inputs["Surface"])
halo.data.materials.append(halo_mat)
halo.display_type = "WIRE"

# The globe spins, then abruptly stops and stays still.
earth.rotation_euler[2] = 0
earth.keyframe_insert(data_path="rotation_euler", index=2, frame=1)
earth.rotation_euler[2] = math.tau
earth.keyframe_insert(data_path="rotation_euler", index=2, frame=72)
earth.keyframe_insert(data_path="rotation_euler", index=2, frame=576)
if earth.animation_data and earth.animation_data.action:
    for fc in earth.animation_data.action.fcurves:
        for kp in fc.keyframe_points:
            kp.interpolation = "LINEAR" if kp.co.x <= 72 else "CONSTANT"

# Star field
import random
random.seed(14)
star_mat = bpy.data.materials.new("Star light")
star_mat.diffuse_color = (0.7, 0.82, 1, 1)
for i in range(110):
    x = random.uniform(-7.5, 7.5)
    z = random.uniform(-4.2, 4.2)
    y = random.uniform(3.0, 5.0)
    r = random.uniform(0.012, 0.032)
    bpy.ops.mesh.primitive_uv_sphere_add(segments=8, ring_count=6, radius=r, location=(x, y, z))
    star = bpy.context.object
    star.data.materials.append(star_mat)

# Cyrillic-capable font available on the Ubuntu runner.
font_path = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
font_bold_path = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
font = bpy.data.fonts.load(font_bold_path) if os.path.exists(font_bold_path) else None
font_regular = bpy.data.fonts.load(font_path) if os.path.exists(font_path) else font

def make_text(name, body, size, x, z, material, use_bold=False):
    curve = bpy.data.curves.new(name, type="FONT")
    curve.body = body
    curve.size = size
    curve.align_x = "LEFT"
    curve.align_y = "CENTER"
    chosen = font if use_bold else font_regular
    if chosen:
        curve.font = chosen
    obj = bpy.data.objects.new(name, curve)
    scene.collection.objects.link(obj)
    obj.location = (x, -4.5, z)
    obj.rotation_euler = (math.radians(90), 0, 0)
    obj.data.materials.append(material)
    return obj

def emission_material(name, color, strength=1.0):
    m = bpy.data.materials.new(name)
    m.diffuse_color = (*color, 1)
    m.use_nodes = True
    n = m.node_tree.nodes
    n.clear()
    e = n.new("ShaderNodeEmission")
    e.inputs["Color"].default_value = (*color, 1)
    e.inputs["Strength"].default_value = strength
    o = n.new("ShaderNodeOutputMaterial")
    m.node_tree.links.new(e.outputs[0], o.inputs["Surface"])
    return m

white = emission_material("White typography", (0.88, 0.94, 1), 1.2)
cyan = emission_material("Cyan accent", (0.12, 0.62, 1), 1.5)
muted = emission_material("Muted typography", (0.55, 0.68, 0.82), 1.0)

cards = [
    ("А ЕСЛИ ЗЕМЛЯ ОСТАНЕТСЯ БЕЗ ВРАЩЕНИЯ?", "Представим: вращение внезапно остановилось на целый месяц.", "МЫСЛЕННЫЙ ЭКСПЕРИМЕНТ"),
    ("ПЕРВАЯ СЕКУНДА", "Поверхность остановилась бы, но воздух и океаны сохраняли бы движение по инерции.", "ИНЕРЦИЯ НЕ ИСЧЕЗАЕТ"),
    ("ГЛОБАЛЬНЫЕ ВЕТРЫ", "Атмосфера продолжила бы двигаться относительно поверхности. Последствия были бы разрушительными.", "АТМОСФЕРА ПРОДОЛЖАЕТ ДВИЖЕНИЕ"),
    ("ОКЕАНЫ НЕ ЗАМРУТ", "Вода тоже сохраняла бы импульс. Прибрежные регионы столкнулись бы с экстремальными перемещениями воды.", "ОГРОМНЫЕ ВОЛНЫ И ЗАТОПЛЕНИЯ"),
    ("ДЕНЬ И НОЧЬ ИЗМЕНЯТСЯ", "Без вращения вокруг оси Солнце смещалось бы по небу главным образом из-за движения Земли по орбите.", "СОЛНЕЧНЫЙ ЦИКЛ СТАЛ БЫ СОВСЕМ ДРУГИМ"),
    ("ЧЕРЕЗ 30 ДНЕЙ", "Планета столкнулась бы с тяжелейшими последствиями для климата, океанов и жизни. Быстрое возвращение вращения не отменило бы ущерб.", "ЭТО НЕ ПРОГНОЗ, А УПРОЩЁННАЯ МОДЕЛЬ"),
]

for idx, (title, subtitle, tag) in enumerate(cards):
    start = 1 + idx * 96
    end = start + 95
    title_obj = make_text("Title_%02d" % idx, title, 0.39, -6.15, 3.15, white, True)
    sub_obj = make_text("Subtitle_%02d" % idx, subtitle, 0.205, -6.12, -3.05, muted, False)
    tag_obj = make_text("Tag_%02d" % idx, tag, 0.16, -6.12, -3.65, cyan, True)
    for obj in (title_obj, sub_obj, tag_obj):
        obj.hide_render = True
        obj.keyframe_insert(data_path="hide_render", frame=1)
        obj.hide_render = False
        obj.keyframe_insert(data_path="hide_render", frame=start)
        obj.keyframe_insert(data_path="hide_render", frame=end)
        obj.hide_render = True
        obj.keyframe_insert(data_path="hide_render", frame=end + 1)
        if obj.animation_data and obj.animation_data.action:
            for fc in obj.animation_data.action.fcurves:
                for kp in fc.keyframe_points:
                    kp.interpolation = "CONSTANT"

# Small fixed label
label = make_text("Series label", "ЗЕМЛЯ • 1 МЕСЯЦ БЕЗ ВРАЩЕНИЯ", 0.14, -6.1, 3.85, cyan, True)

# Subtle vignette-like dark plane behind typography
scene.render.image_settings.color_mode = "RGB"
scene.camera.data.dof.use_dof = False
scene.render.resolution_percentage = 100
scene.frame_set(1)

os.makedirs("output", exist_ok=True)
bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath("output/earth_no_rotation.blend"))
bpy.ops.render.render(animation=True)
print("VIDEO_READY: output/earth_without_rotation.mp4")
