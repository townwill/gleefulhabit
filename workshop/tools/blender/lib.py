import bpy, bmesh, math, random, os
from mathutils import Vector, Matrix, noise
E=math.radians(52); K=1/math.sin(E)
def G(gx,gy,z=0): return Vector((gx+.5-8, -(gy+.5-4.02)*K, z))
def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True)
_m={}
def mat(name,col,rough=.6,emit=0,snow=0,bump=0,bscale=20,metal=0,sheen=0,sss=0,var=0,coat=0):
    if name in _m: return _m[name]
    m=bpy.data.materials.new(name); m.use_nodes=True; nt=m.node_tree; N=nt.nodes; L=nt.links
    b=next(n for n in N if n.type=='BSDF_PRINCIPLED'); c=tuple(((v/255)**2.2) for v in col)+(1,)
    b.inputs['Base Color'].default_value=c; b.inputs['Roughness'].default_value=rough; b.inputs['Metallic'].default_value=metal
    if sheen: b.inputs['Sheen Weight'].default_value=sheen
    if coat: b.inputs['Coat Weight'].default_value=coat
    if sss: b.inputs['Subsurface Weight'].default_value=sss; b.inputs['Subsurface Scale'].default_value=.05; b.inputs['Subsurface Radius'].default_value=(1,.4,.3)
    if emit: b.inputs['Emission Color'].default_value=c; b.inputs['Emission Strength'].default_value=emit
    src=None
    if var:
        n=N.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value=bscale*.4; r=N.new('ShaderNodeValToRGB')
        r.color_ramp.elements[0].position=.3; r.color_ramp.elements[1].position=.7
        r.color_ramp.elements[0].color=tuple(x*(1-var) for x in c[:3])+(1,); r.color_ramp.elements[1].color=tuple(min(1,x*(1+var)) for x in c[:3])+(1,)
        tc=N.new('ShaderNodeNewGeometry'); L.new(tc.outputs['Position'],n.inputs['Vector']); L.new(n.outputs[0],r.inputs[0]); src=r.outputs[0]; L.new(src,b.inputs['Base Color'])
    if bump:
        n=N.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value=bscale; n.inputs['Detail'].default_value=5
        g=N.new('ShaderNodeNewGeometry'); L.new(g.outputs['Position'],n.inputs['Vector'])
        u=N.new('ShaderNodeBump'); u.inputs['Strength'].default_value=bump; u.inputs['Distance'].default_value=.03
        L.new(n.outputs[0],u.inputs['Height']); L.new(u.outputs[0],b.inputs['Normal'])
    if snow:
        g=N.new('ShaderNodeNewGeometry'); s=N.new('ShaderNodeSeparateXYZ'); L.new(g.outputs['Normal'],s.inputs[0])
        n=N.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value=9; L.new(g.outputs['Position'],n.inputs['Vector'])
        a=N.new('ShaderNodeMath'); a.operation='MULTIPLY_ADD'; L.new(n.outputs[0],a.inputs[0]); a.inputs[1].default_value=.9; L.new(s.outputs[2],a.inputs[2])
        r=N.new('ShaderNodeMapRange'); L.new(a.outputs[0],r.inputs[0]); r.inputs[1].default_value=1.45-snow; r.inputs[2].default_value=1.6-snow
        mx=N.new('ShaderNodeMix'); mx.data_type='RGBA'; L.new(r.outputs[0],mx.inputs[0]); mx.inputs[6].default_value=c
        if src: L.new(src,mx.inputs[6])
        mx.inputs[7].default_value=(.82,.88,.97,1); L.new(mx.outputs[2],b.inputs['Base Color'])
    _m[name]=m; return m
def link(me,name,m,parent=None,smooth=True):
    o=bpy.data.objects.new(name,me); bpy.context.scene.collection.objects.link(o)
    if m: me.materials.append(m)
    if smooth:
        for p in me.polygons: p.use_smooth=True
    if parent: o.parent=parent
    return o
def mkbm(f):
    me=bpy.data.meshes.new('m'); bm=bmesh.new(); f(bm); bm.to_mesh(me); bm.free(); return me
def ball(p,s,m,par=None,rot=(0,0,0),lump=0,seg=28):
    if not hasattr(s,'__len__'): s=(s,s,s)
    def f(bm):
        bmesh.ops.create_uvsphere(bm,u_segments=seg,v_segments=seg//2+2,radius=1)
        if lump:
            for v in bm.verts: v.co*=1+lump*noise.noise(v.co*2.2+Vector(p)*7)
    o=link(mkbm(f),'ball',m,par); o.location=p; o.scale=s; o.rotation_euler=rot; return o
def box(p,s,m,par=None,rot=(0,0,0),bev=.03,seg=3):
    def f(bm): 
        bmesh.ops.create_cube(bm,size=1)
        for v in bm.verts: v.co=Vector((v.co.x*s[0],v.co.y*s[1],v.co.z*s[2]))
    o=link(mkbm(f),'box',m,par,smooth=False); o.location=p; o.rotation_euler=rot
    if bev: 
        b=o.modifiers.new('b','BEVEL'); b.width=bev; b.segments=seg
        for q in o.data.polygons: q.use_smooth=True
        o.modifiers.new('w','WEIGHTED_NORMAL')
    return o
def tube(pts,r,m,par=None,cyc=False):
    """pts list of Vector; r scalar or list -> tapered smooth tube"""
    cu=bpy.data.curves.new('t','CURVE'); cu.dimensions='3D'; cu.bevel_depth=1; cu.bevel_resolution=5; cu.use_fill_caps=True; cu.resolution_u=10
    s=cu.splines.new('NURBS'); s.points.add(len(pts)-1); s.use_endpoint_u=True; s.order_u=min(4,len(pts)); s.use_cyclic_u=cyc
    for i,q in enumerate(pts): s.points[i].co=(*q,1); s.points[i].radius=r[i] if hasattr(r,'__len__') else r
    o=bpy.data.objects.new('t',cu); bpy.context.scene.collection.objects.link(o); cu.materials.append(m)
    if par: o.parent=par
    return o
def cone(p,r1,r2,h,m,par=None,rot=(0,0,0),seg=24,smooth=True):
    def f(bm): bmesh.ops.create_cone(bm,cap_ends=True,segments=seg,radius1=r1,radius2=r2,depth=h)
    o=link(mkbm(f),'cone',m,par,smooth); o.location=p; o.rotation_euler=rot; return o
def empty(p,par=None,s=1,rot=0):
    o=bpy.data.objects.new('e',None); bpy.context.scene.collection.objects.link(o); o.location=p; o.scale=(s,)*3; o.rotation_euler=(0,0,rot)
    if par: o.parent=par
    return o
def fur(o,m,n,length,kids=40,r=.012,clump=.4,rough=.03,down=.0):
    o.data.materials.append(m)
    md=o.modifiers.new('fur','PARTICLE_SYSTEM'); s=o.particle_systems[0].settings
    s.type='HAIR'; s.count=n;  s.hair_step=4; s.child_type='INTERPOLATED'; s.rendered_child_count=kids; s.child_percent=1
    s.material=len(o.data.materials); s.root_radius=r*100/100; s.tip_radius=.1*r; s.radius_scale=1; s.clump_factor=clump; s.roughness_1=rough; s.roughness_endpoint=rough
    s.render_step=4; s.brownian_factor=.02; s.object_align_factor=(0,0,-down); s.child_length=1; s.hair_length=length; s.object_align_factor=(0,0,-down)
def light(kind,p,e,col,size=1,rot=None):
    l=bpy.data.lights.new('l',kind); l.energy=e; l.color=col
    if kind=='SUN': l.angle=size
    elif kind=='AREA': l.size=size
    else: l.shadow_soft_size=size
    o=bpy.data.objects.new('l',l); bpy.context.scene.collection.objects.link(o); o.location=p
    if rot: o.rotation_euler=rot
    return o
def aim(o,t): o.rotation_euler=(Vector(t)-o.location).to_track_quat('-Z','Y').to_euler()
def camera(center,width,elev=E):
    c=bpy.data.cameras.new('c'); c.type='ORTHO'; c.ortho_scale=width; c.clip_end=200
    o=bpy.data.objects.new('c',c); bpy.context.scene.collection.objects.link(o)
    o.location=Vector(center)+Vector((0,-math.cos(elev),math.sin(elev)))*40; o.rotation_euler=(math.pi/2-elev,0,0); bpy.context.scene.camera=o
def render(path,w,h,samples=64,transparent=False,look=None):
    s=bpy.context.scene; s.render.engine='CYCLES'; s.cycles.device='CPU'; s.cycles.samples=samples; s.cycles.use_denoising=True
    s.cycles.use_adaptive_sampling=True; s.cycles.adaptive_threshold=.03; s.cycles.max_bounces=5; s.cycles.caustics_reflective=False; s.cycles.caustics_refractive=False
    s.render.resolution_x=w; s.render.resolution_y=h; s.render.film_transparent=transparent; s.render.filepath=os.path.abspath(path)
    s.render.image_settings.file_format='PNG'; s.render.image_settings.color_mode='RGBA' if transparent else 'RGB'
    s.view_settings.view_transform='AgX'; 
    try: s.view_settings.look=look or 'AgX - Medium High Contrast'
    except Exception as e: print(e)
    bpy.ops.render.render(write_still=True)
def world(col,st):
    w=bpy.data.worlds.new('w'); bpy.context.scene.world=w; w.use_nodes=True
    b=next(n for n in w.node_tree.nodes if n.type=='BACKGROUND'); b.inputs[0].default_value=(*col,1); b.inputs[1].default_value=st
