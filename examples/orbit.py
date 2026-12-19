"""Run in a fresh background Blender process only. Build a lit kinetic sculpture."""
from pathlib import Path
import sys
import math
import bpy

out = Path(sys.argv[sys.argv.index("--")+1]).resolve()
out.mkdir(parents=True,exist_ok=False)
bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
scene.render.engine = "CYCLES"
scene.cycles.samples = 24
scene.cycles.use_denoising = False
scene.render.resolution_x, scene.render.resolution_y = 1280,720
scene.render.resolution_percentage = 100
scene.frame_start, scene.frame_end, scene.render.fps = 1,120,30
scene.render.filepath = str(out/"ring_")
scene.render.image_settings.file_format = "PNG"
scene.world = bpy.data.worlds.new("Midnight")
scene.world.color = (.012,.021,.042)


def aim(obj):
    obj.rotation_euler = (-obj.location).to_track_quat("-Z","Y").to_euler()


def surface(rgb,metal):
    mat = bpy.data.materials.new("Finish")
    mat.use_nodes = True
    inputs = mat.node_tree.nodes["Principled BSDF"].inputs
    inputs["Base Color"].default_value = (*rgb,1)
    inputs["Metallic"].default_value = metal
    inputs["Roughness"].default_value = .245
    bpy.context.object.data.materials.append(mat)
    bpy.ops.object.shade_smooth()


bpy.ops.object.camera_add(location=(0,-9,3))
scene.camera = bpy.context.object
scene.camera.data.lens = 50
aim(scene.camera)
for pos,color,power in [((-3,-4,5),(1,.7,.4),850),((3,1,1),(.18,.66,1),1250),
                        ((0,2,5),(1,.92,.7),900)]:
    bpy.ops.object.light_add(type="AREA", location=pos)
    lamp = bpy.context.object
    lamp.data.energy,lamp.data.size,lamp.data.color = power,3,color
    aim(lamp)
bpy.ops.mesh.primitive_uv_sphere_add(radius=.49,segments=96,ring_count=64)
surface((.92,.19,.03),.32)
for i in range(4):
    bpy.ops.mesh.primitive_torus_add(major_radius=.74+i*.27,minor_radius=.058,
                                    major_segments=128,minor_segments=32)
    ring = bpy.context.object
    surface((.48,.64,.73),.85)
    for n in range(1,122):
        theta = 2*math.pi*(n-1)/120
        ring.rotation_euler = (1+.41*math.sin(theta+i),i*.53,theta+i*.65)
        ring.keyframe_insert("rotation_euler",frame=n)
bpy.ops.wm.save_as_mainfile(filepath=str(out/"orbit.blend"))
