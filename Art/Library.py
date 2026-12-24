"""The mesh library format that Valley.LoadParts reads. A generator runs this first, fills the parts
with start and face, puts its figures through occlusion into soft, and calls save."""
from math import sqrt
def start(name,p=(0,0,0)):
    global verts,faces,colors,piv
    verts=[]; faces=[]; colors=[]; piv=Vector(p)
    parts.append((name,piv,verts,faces,colors))
def face(indices,c):
    faces.append(indices); colors.append(c)
from mathutils.bvhtree import BVHTree
def occlusion(prefix,reach):
    group=[m for m in parts if m[0].startswith(prefix)];points=[];polys=[];out={}
    for name,p,v,f,_ in group:
        base=len(points);points+=[p+a for a in v];polys+=[[i+base for i in q] for q in f[:skins.get(name,len(f))]]
    tree=BVHTree.FromPolygons(points,polys)
    rays=[Vector((sin(k*2.4)*sqrt(1-t*t),cos(k*2.4)*sqrt(1-t*t),t)) for k in range(18) for t in [(k+.5)/18]]
    for name,p,v,f,_ in group:
        n=[Vector() for _ in v]
        for q in f:
            c=(v[q[1]]-v[q[0]]).cross(v[q[2]]-v[q[0]])
            for i in q:n[i]+=c
        coat=furs.get(name);dark=bytearray()
        for i,a in enumerate(v):
            d=Vector(coat[i]) if coat else n[i].normalized() if n[i].length else Vector((0,0,1))
            turn=d.to_track_quat('Z','Y');o=p+a+d*(.05 if coat else .012);open_=0
            for r in rays:
                w=turn@r;hit=tree.ray_cast(o,w,reach)[3]
                sky=.55+.45*w.z
                open_+=sky*(1 if hit is None else .8*(hit/reach)**.7)
            dark.append(round(255*min(1,(min(1,max(0,open_/(18*.62)))**1.5)*(shades[name][i] if coat else 1))))
        out[name]=(bytes(dark),coat)
    return out
soft={}
def save(path,columns):
  with path.open('wb') as f:
      def put(fmt,*v):f.write(struct.pack('<'+fmt,*v))
      def vec(v):put('3f',v.x,v.z,v.y)
      put('i',len(parts))
      for name,p,v,faces,cs in parts:
          mesh=bpy.data.meshes.new(name);mesh.from_pydata(v,[],faces);mesh.update()
          ob=bpy.data.objects.new(name,mesh);bpy.context.collection.objects.link(ob)
          col=next((i for i,key in enumerate(columns) if name.startswith(key)),len(columns))
          ob.location=p+Vector((col*3,0,0))
          for c in dict.fromkeys(cs):
              if c not in palette:
                  m=bpy.data.materials.new(c);m.diffuse_color=tuple((int(c[t:t+2],16)/255)**2.2 for t in (0,2,4))+(1,);palette[c]=m
              mesh.materials.append(palette[c])
          put('B',len(name));f.write(name.encode());vec(p)
          put('ii',len(v),len(faces))
          for a in v:vec(a)
          for poly,c in zip(mesh.polygons,cs):
              poly.material_index=mesh.materials.find(c)
              f.write(bytes.fromhex(c));vec(poly.normal)
              put('B',len(poly.vertices))
              for a in poly.vertices:put('H',a)
      f.write(b'SOFT');put('i',len(metals)) # the colours that shine; all the rest is cloth, skin and wood
      for c in sorted(metals):f.write(bytes.fromhex(c))
      put('i',len(soft))
      for name,(dark,coat) in soft.items():
          put('B',len(name));f.write(name.encode());put('Bi',1 if coat else 0,len(dark));f.write(dark)
          if coat:f.write(b''.join(struct.pack('3b',*(round(127*c) for c in (d[0],d[2],d[1]))) for d in coat))
