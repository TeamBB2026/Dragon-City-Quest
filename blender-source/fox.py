import bpy, math, mathutils, sys
src, out, png = sys.argv[-3:]
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=src)
objs=list(bpy.context.scene.objects)
meshes=[o for o in objs if o.type=='MESH']; arm=[o for o in objs if o.type=='ARMATURE'][0]
print('ACTIONS',[a.name for a in bpy.data.actions])
# measure size in the rest pose
bpy.context.view_layer.update()
pts=[o.matrix_world@mathutils.Vector(c) for o in meshes for c in o.bound_box]
mn=mathutils.Vector((min(p.x for p in pts),min(p.y for p in pts),min(p.z for p in pts)));mx=mathutils.Vector((max(p.x for p in pts),max(p.y for p in pts),max(p.z for p in pts)))
print('SIZE',mx-mn)
# smooth shading + a softer, warmer fur material
for o in meshes:
    for p in o.data.polygons:p.use_smooth=True
    for m in o.data.materials:
        b=m.node_tree.nodes.get('Principled BSDF')
        if b:
            b.inputs['Roughness'].default_value=.85
            if 'Sheen Weight' in b.inputs:b.inputs['Sheen Weight'].default_value=.4
# normalize: 1 unit tall (Blender Z up), feet on the ground, centered
h=(mx-mn).z;s=1/h;root=arm
root.scale=[v*s for v in root.scale];root.location=(-(mn.x+mx.x)/2*s,-(mn.y+mx.y)/2*s,-mn.z*s)
bpy.context.view_layer.update()
bpy.ops.export_scene.gltf(filepath=out,export_format='GLB',export_animations=True,export_apply=False,export_yup=True)
# a beauty render of the fox mid-run
run=[a for a in bpy.data.actions if 'Run' in a.name or 'run' in a.name]
if run:
    arm.animation_data.action=run[0];bpy.context.scene.frame_set(int(run[0].frame_range[0]+6))
sc=bpy.context.scene
cam=bpy.data.objects.new('cam',bpy.data.cameras.new('cam'));sc.collection.objects.link(cam);cam.location=(2.2,-2.6,1.2);cam.rotation_euler=(math.radians(76),0,math.radians(40));sc.camera=cam
sun=bpy.data.objects.new('sun',bpy.data.lights.new('sun','SUN'));sun.data.energy=4;sun.rotation_euler=(math.radians(50),math.radians(10),math.radians(30));sc.collection.objects.link(sun)
bpy.ops.mesh.primitive_plane_add(size=30);g=bpy.context.object;gm=bpy.data.materials.new('g');gm.use_nodes=True;gm.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value=(.35,.6,.25,1);g.data.materials.append(gm)
w=bpy.data.worlds.new('w');sc.world=w;w.use_nodes=True;w.node_tree.nodes['Background'].inputs[0].default_value=(.55,.75,1,1);w.node_tree.nodes['Background'].inputs[1].default_value=1
sc.render.engine='CYCLES';sc.cycles.samples=48;sc.cycles.device='CPU';sc.render.resolution_x=640;sc.render.resolution_y=480;sc.render.filepath=png
bpy.ops.render.render(write_still=True)
print('DONE')
