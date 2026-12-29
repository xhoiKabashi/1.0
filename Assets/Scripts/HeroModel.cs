using System.Collections.Generic;
using System.IO;
using UnityEngine;
using static UnityEngine.Mathf;

// A skinned character written by Art/Hero/Rig.py or IsaRig.py. Every bone rests with an
// identity rotation in the T-pose, so a clip stores plain local rotations plus the hips.
public sealed class HeroModel {
    public sealed class Clip {
        public int frames;public float speed;       // rig units per second, for the walk and run
        public Vector3[] hips;public Quaternion[] turns;
    }
    public string[] names;public int[] parent;public Vector3[] joint;
    public int animated;                            // bones driven by clips; the rest belong to the cape
    public Mesh mesh;public Material material;
    public Mesh crowd;public Material distant;      // a light body for the battle picture, or none
    public readonly Dictionary<string,Clip> clips=new();
    static readonly Dictionary<string,HeroModel> cache=new();

    public static HeroModel Load(string id){
        if(!cache.TryGetValue(id,out var m)||!m.material)cache[id]=m=new HeroModel(id);
        return m;
    }
    // Men of one army do not come out of one mould: cloth faded or fresh, leather warmer or cooler, steel dull or
    // bright, more or less dust of the road. x: lightness, y: warmth, z: shine, w: dust. The first is the plain one.
    static readonly Vector4[] wear={Vector4.zero,new(-.16f,.05f,.25f,.10f),new(.13f,-.05f,-.30f,.34f),new(-.05f,.09f,-.12f,.20f),new(.07f,-.08f,.15f,0)};
    public static int looks=>wear.Length;
    readonly Material[] near=new Material[wear.Length],far=new Material[wear.Length];
    public Material Dressed(bool full,int look){
        var plain=full?material:distant;if(look==0)return plain;
        var made=full?near:far;
        if(!made[look]){made[look]=new Material(plain);made[look].SetVector("_Wear",wear[look]);}
        return made[look];
    }
    public int Bone(string name)=>System.Array.IndexOf(names,name);

    HeroModel(string id){
        string folder=Path.Combine(Application.streamingAssetsPath,"Hero");
        using var r=new BinaryReader(new MemoryStream(File.ReadAllBytes(Path.Combine(folder,id+".bytes"))));
        Vector3 V3()=>new(r.ReadSingle(),r.ReadSingle(),r.ReadSingle());
        Vector4 V4()=>new(r.ReadSingle(),r.ReadSingle(),r.ReadSingle(),r.ReadSingle());
        string Text()=>new(r.ReadChars(r.ReadByte()));
        int count=r.ReadInt32();animated=r.ReadInt32();
        names=new string[count];parent=new int[count];joint=new Vector3[count];
        var bind=new Matrix4x4[count];
        for(int i=0;i<count;i++){
            names[i]=Text();parent[i]=r.ReadInt32();joint[i]=V3();
            // The mesh may have been modelled in another pose than the T-pose of the clips.
            var at=V3();var q=V4();
            bind[i]=Matrix4x4.TRS(at,new Quaternion(q.x,q.y,q.z,q.w),Vector3.one).inverse;
        }
        int nv=r.ReadInt32(),ni=r.ReadInt32();
        var p=new Vector3[nv];var n=new Vector3[nv];var t=new Vector4[nv];var uv=new Vector2[nv];var w=new BoneWeight[nv];
        for(int i=0;i<nv;i++)p[i]=V3();
        for(int i=0;i<nv;i++)n[i]=V3();
        for(int i=0;i<nv;i++)t[i]=V4();
        for(int i=0;i<nv;i++)uv[i]=new Vector2(r.ReadSingle(),r.ReadSingle());
        for(int i=0;i<nv;i++){var q=V4();w[i].weight0=q.x;w[i].weight1=q.y;w[i].weight2=q.z;w[i].weight3=q.w;}
        for(int i=0;i<nv;i++){
            w[i].boneIndex0=r.ReadByte();w[i].boneIndex1=r.ReadByte();
            w[i].boneIndex2=r.ReadByte();w[i].boneIndex3=r.ReadByte();
        }
        var tri=new int[ni];for(int i=0;i<ni;i++)tri[i]=r.ReadInt32();
        mesh=new Mesh{name=id,indexFormat=UnityEngine.Rendering.IndexFormat.UInt32,
            vertices=p,normals=n,tangents=t,uv=uv,boneWeights=w,bindposes=bind,triangles=tri};
        mesh.RecalculateBounds();mesh.UploadMeshData(true);
        // Written by Art/Hero/Crowd.py. A soldier without it is always shown in full.
        string few=Path.Combine(folder,id+"Crowd.bytes");
        if(File.Exists(few)){
            using var c=new BinaryReader(new MemoryStream(File.ReadAllBytes(few)));
            int cv=c.ReadInt32(),ci=c.ReadInt32();var lend=new int[cv];bool fits=true;
            for(int i=0;i<cv;i++){lend[i]=c.ReadInt32();fits&=lend[i]<nv;}
            var place=new Vector2[cv];for(int i=0;i<cv;i++)place[i]=new Vector2(c.ReadSingle(),c.ReadSingle());
            var small=new int[ci];for(int i=0;i<ci;i++)small[i]=c.ReadUInt16();
            T[] Lent<T>(T[] all)=>System.Array.ConvertAll(lend,i=>all[i]);
            if(fits){
                crowd=new Mesh{name=id+" crowd",vertices=Lent(p),normals=Lent(n),tangents=Lent(t),uv=place,boneWeights=Lent(w),bindposes=bind,triangles=small};
                crowd.RecalculateBounds();crowd.UploadMeshData(true);
            }
        }
        int total=r.ReadInt32();
        for(int c=0;c<total;c++){
            string name=Text();
            var clip=new Clip{frames=r.ReadInt32(),speed=r.ReadSingle()};
            clip.hips=new Vector3[clip.frames];clip.turns=new Quaternion[clip.frames*animated];
            for(int i=0;i<clip.frames;i++)clip.hips[i]=V3();
            for(int i=0;i<clip.turns.Length;i++)clip.turns[i]=new Quaternion(r.ReadSingle(),r.ReadSingle(),r.ReadSingle(),r.ReadSingle());
            clips[name]=clip;
        }
        Texture2D Map(string file,bool linear){
            var tex=new Texture2D(2,2,TextureFormat.RGBA32,true,linear){name=id+" "+file,anisoLevel=file.StartsWith("Crowd")?1:8,wrapMode=TextureWrapMode.Clamp};
            // Many different men are in memory at once: colours and masks are packed and take an eighth of the space.
            // The relief stays as it is, because packing would show as blocks in the light.
            var pack=file!="Normal";
            tex.LoadImage(File.ReadAllBytes(Path.Combine(folder,id+file+".png")),!pack);
            if(pack){tex.Compress(true);tex.Apply(false,true);}
            return tex;
        }
        material=new Material(Resources.Load<Shader>("Hero")){name=id};
        material.SetTexture("_Albedo",Map("Albedo",false));
        material.SetTexture("_Normal",Map("Normal",true));
        material.SetTexture("_Mask",Map("Mask",true));
        Dye(material,id);
        if(!crowd)return;
        // From far away the relief is smaller than a pixel.
        distant=new Material(Resources.Load<Shader>("Hero")){name=id+" crowd"};
        distant.SetTexture("_Albedo",Map("CrowdAlbedo",false));
        distant.SetTexture("_Mask",Map("CrowdMask",true));
        distant.SetFloat("_Relief",0);
        Dye(distant,id);
    }
    // One colour for each army, the one its commander's cape has on the model sheet, so that a viewer knows at a
    // glance who is coming. Red belongs to the castle. The second colour dyes the field grey of the uniforms.
    static readonly (string army,Vector4 dress,Vector4 leaf)[] liveries={
        ("Ottoman",new Vector4(.20f,.50f,.34f,1),Vector4.one),
        ("Serb",new Vector4(.92f,.62f,.24f,1),Vector4.one),
        ("Greek",new Vector4(.16f,.36f,.85f,1),Vector4.one),
        ("Italian",Vector4.zero,new Vector4(.55f,.85f,1.02f)), // deep teal: sand was lost on the road
        ("Nazi",Vector4.zero,new Vector4(.74f,.80f,.98f)),
        ("Roman",new Vector4(.47f,.30f,.62f,1),Vector4.one)
    };
    static void Dye(Material material,string id){
        // A soldier dissolves when he stands between a close camera and its hero.
        bool cavalry=id=="Rider"||id=="Warhorse";
        material.SetFloat("_Soldier",ArmsMan.Has(id)||cavalry?1:0);
        if(cavalry){material.SetVector("_Cloth",id=="Rider"?new Vector4(0,.2f):new Vector4(.10f,0)); // in low sun the bay coat turns orange
            material.SetVector("_Edge",new Vector4(1.3f,4));}
        if(ArmsMan.Has(id)){
            // They stand on pale stone and a pale road, so brighter cloth would hide them: it gets more colour
            // instead. _Edge shapes the pale edge that castEdge in the Direction asset can switch on.
            bool castle=id=="Archer"||id=="Rifleman"||id.StartsWith("Uck");
            material.SetVector("_Cloth",castle?new Vector4(0,.2f):new Vector4(.12f,.7f));
            if(!castle)foreach(var (army,dress,leaf) in liveries)if(id.StartsWith(army)){
                material.SetVector("_Dress",dress);material.SetVector("_Leaf",leaf);
            }
            if(id=="Sniper")material.SetVector("_Cloth",new Vector4(.04f,.35f)); // camouflage, but not lost on the road
            material.SetVector("_Edge",castle?new Vector4(1.3f,4):new Vector4(1.5f,4.5f));
        }
        if(id=="Adem"){
            // The camouflage stays dark and green; a slight lift parts it from the lawn.
            material.SetVector("_Leaf",new Vector4(1.09f,1.07f,1.02f));
            material.SetVector("_Edge",new Vector4(1.5f,3.2f));
        }
    }
}

// One pose: local rotations and the hip offset. Buffers are reused; nothing allocates per tick.
public sealed class HeroPose {
    public readonly Quaternion[] turn;public Vector3 hip;
    public HeroPose(int bones){turn=new Quaternion[bones];for(int i=0;i<bones;i++)turn[i]=Quaternion.identity;}
    public void Copy(HeroPose other){hip=other.hip;System.Array.Copy(other.turn,turn,turn.Length);}
    public void Sample(HeroModel.Clip clip,float frame){
        frame=Clamp(frame,0,clip.frames-1);
        int a=Min(FloorToInt(frame),clip.frames-2);float f=frame-a;
        hip=Vector3.LerpUnclamped(clip.hips[a],clip.hips[a+1],f);
        int n=turn.Length,i0=a*n,i1=i0+n;
        for(int i=0;i<n;i++)turn[i]=Quaternion.Slerp(clip.turns[i0+i],clip.turns[i1+i],f);
    }
    public void Blend(HeroPose other,float w){
        if(w<=0)return;
        hip=Vector3.Lerp(hip,other.hip,w);
        for(int i=0;i<turn.Length;i++)turn[i]=Quaternion.Slerp(turn[i],other.turn[i],w);
    }
}

// The cape: five hanging chains with cross ties, integrated once per siege tick.
// It works in world space, so charging, turning and landing all throw the cloth.
public sealed class HeroCape {
    const int columns=5,rows=5;
    readonly Transform[] link=new Transform[columns*rows];
    readonly Transform chest,body,armLeft,armRight;
    readonly Vector3 seamLeft,seamRight;                    // top corners, relative to the upper arms
    readonly Vector3[] rest=new Vector3[columns*rows];      // offsets from the chest joint in the bind pose
    readonly Vector3[] now=new Vector3[columns*rows],before=new Vector3[columns*rows];
    readonly Quaternion[] frame=new Quaternion[columns*rows];
    readonly (Transform a,Transform b,float r)[] solid;
    bool settled;
    // On horseback it is spread over the croup: how far it hangs back, in degrees, and how little it folds, 0 to 1.
    public float trail,firm;
    // bulk: how much further his clothes stand off than Kastrioti's armour. more: what else it may lie on.
    public HeroCape(HeroModel model,Transform[] bones,Transform root,float bulk=0,params (Transform a,Transform b,float r)[] more){
        body=root;chest=bones[model.Bone("Spine2")];
        int first=model.Bone("Cape00");
        for(int i=0;i<link.Length;i++){
            link[i]=bones[first+i];
            rest[i]=model.joint[first+i]-model.joint[model.Bone("Spine2")];
        }
        int l=model.Bone("LeftArm"),k=model.Bone("RightArm");
        // Chain 0 hangs behind the right arm, chain 4 behind the left.
        armLeft=bones[l];armRight=bones[k];
        seamRight=model.joint[first]-model.joint[k];seamLeft=model.joint[first+4*rows]-model.joint[l];
        if(seamRight.x*seamLeft.x>0||Abs(seamRight.x)>.3f){
            (armLeft,armRight)=(armRight,armLeft);
            seamRight=model.joint[first]-model.joint[l];seamLeft=model.joint[first+4*rows]-model.joint[k];
        }
        for(int i=0;i<link.Length;i++)frame[i]=Quaternion.Inverse(Frame(rest,i));
        Transform B(string s)=>bones[model.Bone(s)];
        var man=new[]{(B("Hips"),B("Spine1"),.285f+bulk),(B("Spine1"),B("Spine2"),.255f+bulk),
            (B("LeftUpLeg"),B("LeftLeg"),.185f+bulk),(B("RightUpLeg"),B("RightLeg"),.185f+bulk),
            (B("LeftLeg"),B("LeftFoot"),.125f),(B("RightLeg"),B("RightFoot"),.125f)};
        solid=new (Transform,Transform,float)[man.Length+more.Length];
        man.CopyTo(solid,0);more.CopyTo(solid,man.Length);
    }
    static Quaternion Frame(Vector3[] p,int i){
        int c=i/rows,r=i%rows;
        int up=r==rows-1?i-1:i,down=up+1;
        var fall=p[down]-p[up];
        int left=Max(c-1,0)*rows+r,right=Min(c+1,columns-1)*rows+r;
        var across=p[right]-p[left];
        return Quaternion.LookRotation(Vector3.Cross(across,fall),-fall);
    }
    public void Reset(){settled=false;}
    // Take the cloth along with a fast horse, so that it feels only a part of the wind of the ride.
    public void Carry(Vector3 way){for(int i=0;i<link.Length;i++){now[i]+=way;before[i]+=way;}}
    public void Step(float time,float dt,float lift){
        float s=body.lossyScale.y;
        // Cloth hangs from the shoulders but falls with gravity, not with the lean of the back.
        var hang=Quaternion.Slerp(Quaternion.LookRotation(Flat(chest.forward,body.forward)),chest.rotation,.35f)*Quaternion.Euler(trail,0,0);
        for(int c=0;c<columns;c++)now[c*rows]=chest.TransformPoint(rest[c*rows]);
        // The corners are pinned under the shoulder guards and come in as the arms drop.
        now[0]=Vector3.Lerp(now[0],armRight.TransformPoint(seamRight),.5f);
        now[4*rows]=Vector3.Lerp(now[4*rows],armLeft.TransformPoint(seamLeft),.5f);
        if(!settled||(now[2*rows]-before[2*rows]).sqrMagnitude>16){
            for(int i=0;i<link.Length;i++){
                int top=i/rows*rows;
                now[i]=before[i]=now[top]+hang*(rest[i]-rest[top])*s;
            }
            settled=true;
        }
        float drag=Exp(-dt*3.4f),pull=1-Exp(-dt*5.5f);
        var wind=body.forward*-.9f+new Vector3(Sin(time*1.7f),0,Cos(time*1.3f))*(.8f*(1-firm));
        for(int c=0;c<columns;c++)for(int r=1;r<rows;r++){
            int i=c*rows+r;
            var v=(now[i]-before[i])*drag;
            v=Vector3.ClampMagnitude(v,18*dt*s);
            before[i]=now[i];
            float flutter=Sin(time*6.3f+c*1.3f-r*.9f)*(.35f+1.9f*lift);
            now[i]+=v+(Vector3.down*13f+wind+body.right*flutter+Vector3.up*(lift*3.4f))*(s*dt*dt*r*.42f);
            var shape=now[c*rows]+hang*(rest[i]-rest[c*rows])*s;
            now[i]=Vector3.Lerp(now[i],shape,pull*(1-.17f*r));
        }
        for(int k=0;k<4;k++){
            for(int c=0;c<columns;c++)for(int r=1;r<rows;r++){
                int i=c*rows+r;
                float len=(rest[i]-rest[i-1]).magnitude*s;
                var d=now[i]-now[i-1];float m=d.magnitude;
                if(m>.0001f){
                    float want=Clamp(m,len*.86f,len*1.02f);
                    var fix=d*((want-m)/m);
                    if(r==1)now[i]+=fix;else{now[i]+=fix*.62f;now[i-1]-=fix*.38f;}
                }
                if(c>0){
                    int j=i-rows;
                    float wide=(rest[i]-rest[j]).magnitude*s;
                    d=now[i]-now[j];m=d.magnitude;
                    if(m>.0001f){
                        var fix=d*((Clamp(m,wide*Lerp(.72f,.93f,firm),wide*1.16f)-m)/m*.5f);
                        now[i]+=fix;now[j]-=fix;
                    }
                }
            }
            for(int c=0;c<columns;c++)for(int r=1;r<rows;r++){
                int i=c*rows+r;
                foreach(var (a,b,radius) in solid){
                    var ab=b.position-a.position;
                    var near=a.position+ab*Clamp01(Vector3.Dot(now[i]-a.position,ab)/ab.sqrMagnitude);
                    var away=now[i]-near;float gap=radius*s;
                    if(away.sqrMagnitude>=gap*gap)continue;
                    // Always leave through the back, so the cloth cannot be caught in front of a leg.
                    away-=body.forward*(gap*.35f);
                    now[i]=near+away.normalized*gap;
                }
                now[i].y=Max(now[i].y,body.position.y+.05f*s);
            }
        }
        for(int i=0;i<link.Length;i++){
            var q=Frame(now,i)*frame[i];
            link[i].SetPositionAndRotation(now[i],q);
        }
    }
    static Vector3 Flat(Vector3 v,Vector3 fallback){v.y=0;return v.sqrMagnitude<.04f?fallback:v.normalized;}
}
