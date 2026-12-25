"""Export the current Blender scene to the Unity district importer."""
import bpy, math, os, struct
from pathlib import Path
from mathutils.bvhtree import BVHTree
from mathutils import Vector
root=Path(bpy.data.filepath).resolve().parents[1]
scene=bpy.context.scene
objects=[o for o in scene.objects if o.type=='MESH' and not o.hide_render]
points=[];faces=[]
for o in objects:
    if o.name.startswith(('Range','Pass / Meadow','Pennant','Pass / Pines','Town / Cypress')):continue
    m=o.data;start=len(points)
    points.extend([o.matrix_world@v.co for v in m.vertices])
    faces.extend(tuple(i+start for i in p.vertices) for p in m.polygons)
print('Baking corner occlusion',len(faces),flush=True)
bvh=BVHTree.FromPolygons(points,faces)
dirs=[Vector((math.cos(j*2.4),math.sin(j*2.4),.21+j*.124)).normalized() for j in range(9)]
def ao(pt,normal):
    if os.getenv("FAST_DISTRICT"):return 1.
    origin=pt+normal*.069
    acc=0
    for d in dirs:
        ray=(d+normal*.804).normalized()
        if normal.dot(ray)<.04:continue
        dist=bvh.ray_cast(origin,ray,2.42)[3]
        if dist is not None:acc+=1-dist/2.42
    return max(.45,1-acc*.063)
def export(o,f):
    m=o.data
    m.calc_loop_triangles()
    world=o.matrix_world
    rot=world.to_3x3().inverted().transposed()
    colors=m.color_attributes.get('Pigment')
    road=m.attributes.get('Road')
    vertices=[world@v.co for v in m.vertices]
    normals=[(rot@v.normal).normalized() for v in m.vertices]
    puff=m.attributes.get('Puff') # shading normals of rocks and foliage, see Nature.py
    if puff:normals=[p.vector.normalized() for p in puff.data]
    soft=o.name=='Pass / Hillside' or puff is not None
    skip=o.name.startswith(('Range','Pass / Meadow','Pennant','Pass / Rut','Pass / Pines','Town / Cypress'))
    amounts=[1.]*len(vertices) if skip else [ao(p,n) for p,n in zip(vertices,normals)]
    # The joints of the paving stay light, so that the road is an even ground behind the soldiers.
    if road:amounts=[max(a,.84) if r.value<3.3 else a for a,r in zip(amounts,road.data)]
    data=bytearray();ids=[];lut={}
    pack=struct.Struct('<6f4Bf').pack
    for tri in m.loop_triangles:
        normal=(rot@m.polygons[tri.polygon_index].normal).normalized()
        for j in tri.loops:
            i=m.loops[j].vertex_index
            key=i if soft else j
            if key not in lut:
                lut[key]=len(lut)
                x,y,z=vertices[i]
                a,b,c=normals[i] if soft else normal
                pigment=colors.data[j].color_srgb[:3] if colors else (.65,.6,.5)
                data+=pack(x,z,y,a,c,b,*[min(255,round(v*255)) for v in pigment],round(amounts[i]*255),road.data[i].value if road else 0)
            ids.append(lut[key])
    label=o.name.encode('utf8')
    f.write(struct.pack('<B',len(label)));f.write(label)
    f.write(struct.pack('<ii',len(lut),len(ids)))
    f.write(data);f.write(struct.pack('<%di'%len(ids),*ids))
    print(o.name,len(lut),len(ids)//3,flush=True)
with (root/'Assets/District.fort').open('wb') as f:
    f.write(struct.pack('<i',len(objects)))
    for o in objects:export(o,f)
