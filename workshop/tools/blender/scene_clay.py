"""Look test: level 1 with characters, as it is now or all in clay.  python3 scene_clay.py <now|clay> <samples> <out.png>"""
import sys; MODE,SS,OUTF=sys.argv[1],int(sys.argv[2]),sys.argv[3]; sys.argv=['scene.py','1688',str(SS),OUTF]
src=open('scene.py').read().split("\nif CH:\n")[0]; exec(src)
import ranks3; from clay import *; from chars3 import *; import chars3 as c3
CL=MODE=='clay'
if CL:      # needle trees cannot be clay: swap in sculpted ones, lights and star stay
    for i,o in enumerate([o for o in bpy.data.objects if o.name.startswith('tr') and o.parent]):
        e=o.parent; clay_tree(e.location,e.scale.x,i); [bpy.data.objects.remove(q) for q in list(e.children) if q is o or q.name.startswith('cone') and q.location.z<.3]
def put(e,rot): e.rotation_mode='ZYX'; e.rotation_euler=(-.36,0,rot)
T=lambda gx,gy:G(gx,gy+.18,H(gx,gy)); P=lambda gx,gy:G(gx,gy+.12,-.03)
put(elf3(T(6,3),1.12,0,0),.3); put(elf3(T(3.9,3),1.12,0,2),.75); put(robot(T(6.6,6.2),.98,0,2),.1); put(kin('tall',T(10.4,3.4),1.0,0,1),-.6); put(kin('pointy',T(7.6,3.4),1.0,0,1,look=.4),.6)
put(rogue('naughty',P(1.3,1),1.02,0,ph=.8),.85); put(rogue('naughty',P(2.35,1),1.02,0,ph=2.6),.85); put(notsanta(P(3.75,1),.88,0,ph=1),.62); put(rogue('coal',P(5,2.9),1.05,0,ph=1.2,sway=1.2),.12); put(kin('tall',P(5,4.6),.92,0,bad=True,ph=2),.12)
put(ranks3.rank(rogue('naughty',P(7.9,5),1.02,0,ph=1),'naughty',1),.85); put(ranks3.rank(rogue('coal',P(9.1,3.6),1.05,0,ph=2,sway=2),'coal',2),.3); q=robot(P(11,2)+V((0,0,.45)),.95,0,bad=True); put(q,.7)
if CL: clay([o for o in bpy.data.objects if o.parent is None and o.type in('MESH','EMPTY','CURVE')])
light('SUN',(0,0,5),2.3,(.98,.86,.86),.07,rot=(math.radians(52),0,math.radians(-46))); r=light('AREA',(-9,8,9),700,(.42,.58,1),6); aim(r,(0,0,0))
camera((0,0,0),844/48); render(OUTF,1688,780,SS)
