"""Claymation look test: clay(e) turns a finished character into plasticine. Matte surfaces, pressed lumps, thumbprints, no fur."""
from chars3 import *
import colorsys
def _clay_mat(m,eye):
    soft=.45 if m.name.startswith(('skin','sk','nose')) else 1
    b=next((n for n in m.node_tree.nodes if n.type=='BSDF_PRINCIPLED'),None)
    if not b: return m
    c=b.inputs['Base Color'].default_value[:3]; em=b.inputs['Emission Strength'].default_value; metal=b.inputs['Metallic'].default_value>.4
    h,s,v=colorsys.rgb_to_hsv(*c); s=min(1,s*.92); v=min(.86,max(.018,v*1.05)); c=colorsys.hsv_to_rgb(h,s,v)
    if metal: c=(.62,.36,.05) if s>.3 else (.42,.44,.48)      # metal parts become yellow or gray clay
    n=bpy.data.materials.new(m.name.split('.')[0]+'_clay'); n.use_nodes=True; nt=n.node_tree; N=nt.nodes; L=nt.links; p=next(q for q in N if q.type=='BSDF_PRINCIPLED'); I=p.inputs
    I['Roughness'].default_value=.22 if eye else .60; I['Subsurface Weight'].default_value=0 if eye else .16; I['Subsurface Scale'].default_value=.03; I['Coat Weight'].default_value=.6 if eye else .10; I['Coat Roughness'].default_value=.1 if eye else .45
    I['Base Color'].default_value=(*c,1)
    if em: I['Emission Color'].default_value=(*c,1); I['Emission Strength'].default_value=em*.8
    if eye: return n
    geo=N.new('ShaderNodeNewGeometry').outputs['Position']
    def tex(kind,sc,**k):
        t=N.new('ShaderNodeTex'+kind); t.inputs['Scale'].default_value=sc; L.new(geo,t.inputs['Vector'])
        for a,q in k.items(): t.inputs[a.replace('_',' ')].default_value=q
        return t
    ma=lambda op,a,q:(lambda t:(setattr(t,'operation',op),[L.new(x,t.inputs[i]) if hasattr(x,'links') else setattr(t.inputs[i],'default_value',x) for i,x in enumerate((a,q))],t.outputs[0])[-1])(N.new('ShaderNodeMath'))
    # slightly unmixed colour, like kneaded plasticine
    r=N.new('ShaderNodeValToRGB'); r.color_ramp.elements[0].position=.32; r.color_ramp.elements[1].position=.68; r.color_ramp.elements[0].color=(*[x*(1-.20*soft) for x in c],1); r.color_ramp.elements[1].color=(*[min(1,x*1.12+.006) for x in c],1); L.new(tex('Noise',5,Distortion=2.0).outputs[0],r.inputs[0]); L.new(r.outputs[0],I['Base Color'])
    # thumbprints: fine ridges, only in patches; plus dents and grain
    w=tex('Wave',58,Distortion=11.0,Detail=1.0,Detail_Scale=.55); w.wave_type='RINGS'
    mk=N.new('ShaderNodeMapRange'); L.new(tex('Noise',6.5).outputs[0],mk.inputs[0]); mk.inputs[1].default_value=.55; mk.inputs[2].default_value=.64
    nrm=None
    for hgt,st,ds in((tex('Noise',11,Detail=1.0).outputs[0],.55,.05),(ma('MULTIPLY',w.outputs[1],mk.outputs[0]),.30,.006),(tex('Noise',95,Detail=3.0).outputs[0],.16,.006)):
        u=N.new('ShaderNodeBump'); u.inputs['Strength'].default_value=st*soft; u.inputs['Distance'].default_value=ds; L.new(hgt,u.inputs['Height']); 
        if nrm: L.new(nrm,u.inputs['Normal'])
        nrm=u.outputs[0]
    L.new(nrm,I['Normal']); return n
def clay(e,eyes=('hi','pu','glint','wt')):
    bpy.context.view_layer.update(); dg=bpy.context.evaluated_depsgraph_get(); done={}
    tx=bpy.data.textures.new('lumps','CLOUDS'); tx.noise_scale=.20; T2=bpy.data.textures.new('lumps2','CLOUDS'); T2.noise_scale=.05
    def walk(o):
        yield o
        for c in o.children: yield from walk(c)
    for o in list(walk(e)):
        furry=bool(getattr(o,'particle_systems',None))
        while furry and o.particle_systems: o.modifiers.remove(next(m for m in o.modifiers if m.type=='PARTICLE_SYSTEM'))
        if o.type=='CURVE':      # rolled sausages of clay
            me=bpy.data.meshes.new_from_object(o.evaluated_get(dg)); q=bpy.data.objects.new(o.name+'_m',me); bpy.context.scene.collection.objects.link(q); q.parent=o.parent; q.matrix_basis=o.matrix_basis.copy()
            q.matrix_parent_inverse=o.matrix_parent_inverse.copy()
            for c in list(o.children): c.parent=q
            for f in me.polygons: f.use_smooth=True
            bpy.data.objects.remove(o); o=q
        if o.type!='MESH': continue
        for sl in o.material_slots:
            m=sl.material
            if m:
                k=m.name.split('.')[0]
                if k not in done: done[k]=_clay_mat(m,k in eyes)
                sl.link='OBJECT'; sl.material=done[k]
        d=min(x for x in o.dimensions) if o.dimensions.length else 0
        if d<.02: continue
        if len(o.data.vertices)<400: q=o.modifiers.new('sub','SUBSURF'); q.levels=q.render_levels=2; q.subdivision_type='SIMPLE'
        skin=any(sl.material and sl.material.name.startswith(('skin','sk','nose')) for sl in o.material_slots); a=min(.030,d*.11)*(.40 if skin else 1)      # faces stay young
        for t_,k in((tx,1.0),(T2,1.5 if furry else .30)):
            q=o.modifiers.new('lump','DISPLACE'); q.texture=t_; q.texture_coords='GLOBAL'; q.strength=a*k*(1.0 if k!=1.5 else .8); q.mid_level=.5
    return e
