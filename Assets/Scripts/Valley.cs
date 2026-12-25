using System;
using System.IO;
using System.Collections.Generic;
using UnityEngine;
using static UnityEngine.Mathf;

public static class Frame {
    // Where the people of the castle stand: six rows from the back to the front, on the map 20 above
    // their feet, and the x of everybody in each row. Art/Castle.py builds the castle round the same numbers.
    public static readonly int[] Rows={721,783,846,908,971,1033};
    public static readonly int[][] Columns={
        new[]{86,184,297,411,524,638,751,865,994}, // the covered gallery
        new[]{86,216,329,443,556,670,783,897,994}, // the terrace before the keep
        new[]{86,184,297,411,524,638,751,865,994}, // the courtyard
        new[]{86,216,329,443,556,670,783,897,994},
        new[]{86,196,304,414,522,632,746,862,994}, // the four front towers, and the courtyard between them
        new[]{200,306,518,622,857}                 // the front wall
    };
    public const int Places=50;
    // The height of the floor there. The first and the last of a row stand on the side walls.
    static float Deck(int row,int col){
        bool edge=col==0||col==Columns[row].Length-1;
        return row switch{5=>5.12f,4=>edge||col==3||col==6?6.86f:4.2f,_=>edge?6.4f:row==0?6.7f:row==1?5.6f:4.2f};
    }
    public static readonly Vector2[] Guide={new(812,1985),new(800,1905),new(745,1830),new(617,1765),new(525,1690),new(621,1610),new(718,1535),new(774,1475),new(783,1420),new(754,1372),new(692,1324),new(633,1280),new(592,1247),new(570,1221)};
    public const float Pitch=31.176915f;
    // The battle view looks this much lower on the map: the wall ends just under the panel and
    // more of the road stays clear of the chat. Map coordinates are not affected.
    public const float Lift=112;
    public static Vector3 At(float x,float y,float h=0)=>new((x-540)/36,h,(1221-y-Pitch*h)/18);
    public static Vector2 Project(Vector3 v)=>new(540+36*v.x,1221-Lift-18*v.z-Pitch*v.y);
    public static Vector3 Slot(int row,int col){
        return At(Columns[row][col],Rows[row]+20,Deck(row,col));
    }
    public static Rect Fit(Rect r){
        float s=Min(r.width/1080,r.height/1920);
        return new Rect(r.center.x-540*s,r.center.y-960*s,1080*s,1920*s);
    }
}

public class Route {
    readonly List<Vector3> path=new();
    readonly List<float> dist=new();
    public float length=>dist[^1];
    public Route(){
        var p=new List<Vector3>{Frame.At(812,2110)};
        foreach(var a in Frame.Guide)p.Add(Frame.At(a.x,a.y));
        for(int i=0;i<p.Count-1;i++){
            Vector3 a=p[Max(0,i-1)],b=p[i],c=p[i+1],d=p[Min(i+2,p.Count-1)];
            for(int j=0;j<32;j++){
                float u=j/32f;
                Add(.5f*((2*b)+(c-a)*u+(2*a-5*b+4*c-d)*u*u+(3*b-a-3*c+d)*u*u*u));
            }
        }
        Add(p[^1]);
    }
    void Add(Vector3 v){dist.Add(path.Count==0?0:length+Vector3.Distance(path[^1],v));path.Add(v);}
    public Vector3 Point(float t){
        if(t<=0)return path[0]+Vector3.forward*t;
        int i=dist.BinarySearch(t);
        if(i>=0)return path[i];
        i=~i;
        return i>=path.Count?path[^1]:Vector3.Lerp(path[i-1],path[i],(t-dist[i-1])/(dist[i]-dist[i-1]));
    }
    public Vector3 Forward(float t)=>(Point(t+.6f)-Point(t-.6f)).normalized;
    public Vector3 Lane(float t,int lane){
        var side=Vector3.Cross(Vector3.up,Forward(t));
        return Point(t)+lane*Vector3.Lerp(side*2.35f,Vector3.right*1.57f,InverseLerp(length-7,length,t));
    }
}

public sealed partial class Valley {
    readonly Dictionary<string,(Mesh,Vector3)> shapes=new();
    readonly Material enamel=new(Resources.Load<Shader>("Enamel"));
    readonly Material shade=new(Resources.Load<Shader>("Penumbra"));
    readonly Mesh disc;
    public Transform door,crack,hole;
    public Camera camera;
    Transform west,east;
    public float opening { get; private set; }
    public void Gate(float fraction){
        opening=Clamp01(fraction);
        west.localRotation=Quaternion.Euler(0,-98*opening,0);
        east.localRotation=Quaternion.Euler(0,98*opening,0);
    }
    void LoadParts(string resource){
        // Prefer the mutable StreamingAssets copy so UpdatePlayer can refresh
        // mesh libraries in an existing player; the built-in asset is the fallback.
        string path=Path.Combine(Application.streamingAssetsPath,resource+".bytes");
        byte[] data=File.Exists(path)?File.ReadAllBytes(path):null;
        if(data==null){var asset=Resources.Load<TextAsset>(resource);data=asset?asset.bytes:null;}
        if(data==null)throw new IOException("Missing mesh library "+resource);
        using var r=new BinaryReader(new MemoryStream(data));
        Vector3 Read()=>new(r.ReadSingle(),r.ReadSingle(),r.ReadSingle());
        int count=r.ReadInt32();
        bool cast=resource=="Legends"||resource=="Armies";
        var drawn=cast?new Dictionary<string,(Mesh mesh,List<int> ids,List<Vector3> n,List<Color32> c,List<Vector2> pigment)>():null;
        for(int q=0;q<count;q++){
            string id=r.ReadString();var pivot=Read();int nv=r.ReadInt32(),nf=r.ReadInt32();
            var points=new Vector3[nv];for(int i=0;i<nv;i++)points[i]=Read();
            List<Vector3> v=new(),n=new(); List<Color32> c=new();List<int> tri=new();
            var ids=new List<int>();var smooth=new Vector3[nv];
            for(int i=0;i<nf;i++){
                var color=new Color32(r.ReadByte(),r.ReadByte(),r.ReadByte(),255);
                var normal=Read();int sides=r.ReadByte(),start=v.Count;
                for(int j=0;j<sides;j++){
                    int idx=r.ReadUInt16();ids.Add(idx);smooth[idx]+=normal;
                    v.Add(points[idx]);n.Add(normal);c.Add(color);
                    if(j>=2){tri.Add(start);tri.Add(start+j-1);tri.Add(start+j);}
                }
            }
            if(resource!="Foundry" && !id.StartsWith("Door") && id!="Masonry"){
                for(int i=0;i<v.Count;i++){
                    var avg=smooth[ids[i]].normalized;
                    float f=InverseLerp(.47f,.925f,Vector3.Dot(avg,n[i]));
                    n[i]=Vector3.Lerp(n[i],avg,.89f*f).normalized;
                }
            }
            // Company and the others repaint the colours; keep the authored ones to tell metal from cloth.
            List<Vector2> authored=null;
            if(drawn!=null){
                authored=new List<Vector2>(c.Count);
                foreach(var k in c)authored.Add(new Vector2((k.r<<16)|(k.g<<8)|k.b,0));
            }
            bool company=cast&&Company(id,c,v,pivot,n);
            if(resource=="Legends"&&(id.StartsWith("Fir")||id.StartsWith("Underbrush")||id.StartsWith("OakTree"))){
                for(int i=0;i<c.Count;i++){
                    Color col=c[i];
                    if(col.g>col.r*.98f&&col.g>col.b){
                        col.r*=.94f;col.g*=1.03f;col.b*=1.1f;
                        c[i]=col;
                    }
                }
            }
            else if(resource=="Legends"&&!company&&!id.StartsWith("Kastrioti")&&id!="Masonry"){
                for(int i=0;i<c.Count;i++){
                    Color col=c[i];float lift=1.07f;
                    // Separate crimson wool, blue cloth and gilt from bare steel,
                    // with enough richness to survive the softer daylight grade.
                    if(col.r>col.g*2.3f && col.b>col.g){col.r*=1.12f;col.g*=.96f;}
                    else if(col.g>col.r*1.8f && col.b>col.r*1.8f){col.g*=1.12f;col.b*=1.06f;}
                    else if(col.r>col.g*1.19f && col.g>col.b*1.48f){col.g*=.98f;col.b*=.84f;}
                    float neutral=col.grayscale;
                    col=Color.Lerp(col,new Color(neutral*1.02f,neutral,neutral*.96f,1),.08f);
                    c[i]=new Color(col.r*lift,col.g*lift,col.b*lift,1);
                }
            }
            if(id.StartsWith("Kastrioti")){
                // Occlusion under the helmet and between cloth folds. Hero metal
                // retains the game's specular pass while face and wool use diffuse.
                bool skin=id=="KastriotiHead",cloth=id=="KastriotiCloak"||id=="KastriotiMantle";
                bool metal=id=="KastriotiHelm"||id=="KastriotiCrest"||id=="KastriotiClasps";
                for(int i=0;i<c.Count;i++){
                    Color col=c[i];var normal=n[i];var p=v[i]+pivot;
                    float cavity=1;
                    if(skin)cavity=1-.19f*InverseLerp(2.157f,2.213f,p.y);
                    else if(cloth)cavity=.87f+.12f*normal.y;
                    else if(metal){
                        float edge=.85f+.16f*normal.y+.065f*Sin(p.y*613+4*p.z);
                        col*=edge;
                        if(id=="KastriotiHelm"&&Abs(col.r-col.g)<.075f)col*=1.28f;
                    }
                    col.a=cavity;c[i]=col;
                }
            }
            if(resource=="Lancers")Patina(id,v,c);
            Mesh m=new(){name=id,indexFormat=UnityEngine.Rendering.IndexFormat.UInt32};m.SetVertices(v);m.SetNormals(n);m.SetColors(c);m.SetTriangles(tri,0);
            shapes[id]=(m,pivot);
            if(drawn!=null)drawn[id]=(m,ids,n,c,authored);
        }
        if(drawn!=null)Soften(r,drawn);
    }
    // The end of Legends.bytes and Armies.bytes: which colours shine, and for each of the newer figures how much
    // light reaches every point and, for a coat of fur, which way it lies. Libraries from before
    // this block simply end here.
    static void Soften(BinaryReader r,Dictionary<string,(Mesh mesh,List<int> ids,List<Vector3> n,List<Color32> c,List<Vector2> pigment)> drawn){
        if(r.BaseStream.Length-r.BaseStream.Position<8||new string(r.ReadChars(4))!="SOFT")return;
        var metals=new HashSet<int>();
        for(int i=r.ReadInt32();i>0;i--)metals.Add((r.ReadByte()<<16)|(r.ReadByte()<<8)|r.ReadByte());
        for(int q=r.ReadInt32();q>0;q--){
            var (mesh,ids,n,c,pigment)=drawn[r.ReadString()];
            bool coat=r.ReadByte()!=0;int nv=r.ReadInt32();
            var open=r.ReadBytes(nv);
            Vector3[] lie=null;
            if(coat){
                lie=new Vector3[nv];
                for(int i=0;i<nv;i++)lie[i]=new Vector3(r.ReadSByte(),r.ReadSByte(),r.ReadSByte()).normalized;
            }
            for(int i=0;i<c.Count;i++){
                var k=c[i];k.a=open[ids[i]];c[i]=k;
                if(coat)n[i]=lie[ids[i]];
                pigment[i]=new Vector2(metals.Contains((int)pigment[i].x)?0:1,0);
            }
            mesh.SetColors(c);mesh.SetUVs(0,pigment);
            if(coat)mesh.SetNormals(n);
        }
    }
    public Valley(){
        LoadParts("Foundry");
        LoadParts("Lancers");LoadParts("Legends");LoadParts("Armies");
        camera=Camera.main;
        camera.gameObject.AddComponent<AudioListener>();
        camera.orthographic=true;camera.orthographicSize=1920/72f;
        camera.transform.rotation=Quaternion.Euler(30,0,0);
        camera.transform.position=Frame.At(540,960+Frame.Lift)-camera.transform.forward*80;
        camera.clearFlags=CameraClearFlags.Skybox;camera.backgroundColor=new Color(.04f,.049f,.082f);
        disc=Quad("Contact",new(-1,0,1),new(1,0,1),new(-1,0,-1),new(1,0,-1),0,1,1,0);
        Dress();Scenery();
    }
    Mesh Quad(string id,Vector3 a,Vector3 b,Vector3 c,Vector3 d,float u,float v,float s,float t){
        Mesh m=new(){name=id,vertices=new[]{a,b,c,d},uv=new Vector2[]{new(u,v),new(s,v),new(u,t),new(s,t)},triangles=new[]{0,1,2,1,3,2}};
        m.RecalculateNormals();return m;
    }
    Transform Model(Mesh mesh,Material mat,Transform parent=null){
        var go=new GameObject(mesh.name);
        go.transform.SetParent(parent,false);
        go.AddComponent<MeshFilter>().sharedMesh=mesh;
        go.AddComponent<MeshRenderer>().sharedMaterial=mat;
        return go.transform;
    }
    Material matte,own;
    public Transform Part(string name,Transform parent){
        var (mesh,pivot)=shapes[name];
        bool soft=((name.StartsWith("Isa")||name.StartsWith("Adem"))&&!name.EndsWith("Gun"))||name=="KastriotiHead"||name=="KastriotiWhiskers"||name=="KastriotiBeard"||name=="KastriotiCloak"||name=="KastriotiMantle";
        if(soft&&!matte){matte=new Material(enamel);matte.SetFloat("_Surface",6);}
        // The people of the castle are a little brighter than everyone else, to stand out from its walls.
        bool ours=name.StartsWith("Bow")||name.StartsWith("Hood")||name.StartsWith("Veteran");
        if(ours&&!own){own=new Material(enamel);own.SetColor("_Tint",new Color(1.16f,1.12f,1.10f));}
        var t=Model(mesh,soft?matte:ours?own:enamel,parent);t.localPosition=pivot;Worn(t,mesh,name);return t;
    }
    public Transform Shadow(Transform parent,float width,float depth){
        var t=Model(disc,shade,parent);t.localScale=new Vector3(width,1,depth);t.localPosition=new Vector3(0,.019f,0);return t;
    }
    public void View(float blend,float seconds,float turn,float tilt,float zoom){
        float angle=Sin(seconds*.20f)*3.8f-9+turn;
        var target=Vector3.Lerp(Frame.At(540,960+Frame.Lift),new Vector3(1.61f,8.16f,0),blend);
        var rotation=Quaternion.Euler(Lerp(30,10.5f+tilt,blend),angle*blend,0);
        float d=Lerp(80,31+zoom,blend);
        camera.transform.SetPositionAndRotation(target-rotation*Vector3.forward*d,rotation);
        camera.orthographic=blend<=.0001f;
        camera.nearClipPlane=Max(.17f,d-59);
        camera.farClipPlane=d+162;
        float half=Lerp(26.66667f,18.98f*(1+zoom/31),blend);
        camera.fieldOfView=Rad2Deg*2*Atan(half/d);
        if(blend<=.0001f||blend>=.9999f){camera.ResetProjectionMatrix();return;}
        // Blend the perspective divide about the focus plane. Keep both clipping planes fixed.
        var proj=Matrix4x4.zero;
        float n=camera.nearClipPlane,f=camera.farClipPlane;
        float nearW=1-blend+blend*n/d,farW=1-blend+blend*f/d;
        proj.m00=1/(half*camera.aspect);proj.m11=1/half;
        proj.m22=-(nearW+farW)/(f-n);proj.m23=n*proj.m22-nearW;
        proj.m32=-blend/d;proj.m33=1-blend;
        camera.projectionMatrix=proj;
    }
    void Scenery(){
#if UNITY_EDITOR
        var preview=GameObject.Find("Gate · Oak editor view");
        if(preview)preview.SetActive(false);
#endif
        door=new GameObject("Porta e Lisit").transform;
        door.position=Frame.At(570,1221);
        door.rotation=Quaternion.Euler(0,180,0);
        // Dark inset jambs behind the oak leaves.
        var jamb=Part("Oak",door);jamb.localPosition=new Vector3(0,0,-1.31f);
        jamb.localScale=new Vector3(1.07f,.997f,.36f);
        var timber=new Material(enamel);timber.SetColor("_Tint",new Color(.109f,.085f,.134f));
        jamb.GetComponent<MeshRenderer>().sharedMaterial=timber;
        // Darkness behind the arch, so that no sky shows between the jamb and the wall.
        Model(Quad("Gate passage",new(-3.3f,4.9f,-1.6f),new(3.3f,4.9f,-1.6f),new(-3.3f,0,-1.6f),new(3.3f,0,-1.6f),0,1,1,0),timber,door);
        west=Part("DoorWest",door);east=Part("DoorEast",door);
        crack=Part("Fracture",door);hole=Part("Breach",door);
        Ambience();
    }
}

public class Actor {
    // Per-actor style resolved once in the constructor. Every field is a plain
    // float, so Pose never allocates.
    struct Motion {
        public float gait,stride,bob,lean,sway,roll,scan,idle,breath;
        public float drawPow,releasePow,pull,follow;
        public float splay,stagger,brace,lunge;
        public float bowArm,cant,cantAmp;
        public float shieldArm,shieldLift,shieldSwing,shieldYaw,shieldRoll;
        public float swordLift,swordArc,swordYaw,swordCut,swordRoll;
    }
    public Transform root,body,l,r,left,right,flag,gun;
    readonly bool hound;
    public void Rifle(bool armed){
        if(!gun)return;
        gun.gameObject.SetActive(armed);left.gameObject.SetActive(!armed);
    }
    readonly bool bow,chief,lord,gunner,drone;
    readonly ArmsMan man; // instead of the five parts, for the soldiers made like the heroes
    float lastPhase;
    readonly Transform shadow;
    readonly List<Transform> rotors=new();
    // Where a carried long gun ends, in the space of the right arm (see Art/Armies.py).
    static readonly Vector3 muzzle=new(-.59f,.41f,.83f);
    public Vector3 Muzzle=>man!=null?man.Muzzle:right.TransformPoint(muzzle);
    static int serial;
    readonly int style;
    readonly float p0,p1,p2,p3;
    readonly Motion motion;
    // Reaction envelopes run on Pose's own clock and always decay to zero.
    float cheer,flinch,recoil,standard,fear,lastAct,lastTime;
    bool started,falling,kicked;

    [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.SubsystemRegistration)]
    static void ResetSerial()=>serial=0;

    static uint Mix(uint x){x^=x>>16;x*=0x7feb352du;x^=x>>15;x*=0x846ca68bu;x^=x>>16;return x;}
    static float Safe(float value)=>float.IsNaN(value)?0f:Clamp(value,0f,1f);

    // Battle-layer hooks: wave clear -> Cheer, heavy impacts -> Flinch. Repeated
    // calls keep the strongest value; the envelope decays inside Pose.
    public void Cheer(float strength){cheer=Max(cheer,Safe(strength));}
    public void Flinch(float strength){flinch=Max(flinch,Safe(strength));}
    public void Terrify(float strength){fear=Max(fear,Safe(strength));}

    Motion BuildMotion(int s){
        // Neutral baseline is the shared pose this file used before variation.
        var m=new Motion{
            gait=1f,stride=1f,bob=1f,lean=0f,sway=.034f,roll=1.5f,scan=5f,idle=1f,breath=2.2f,
            drawPow=1f,releasePow=1f,pull=1f,follow=1f,
            splay=3.5f,stagger=0f,brace=1f,lunge=.36f,
            bowArm=0f,cant=13f,cantAmp=12f,
            shieldArm=-12f,shieldLift=22f,shieldSwing=24f,shieldYaw=-8f,shieldRoll=0f,
            swordLift=14f,swordArc=76f,swordYaw=34f,swordCut=99f,swordRoll=12f
        };
        if(hound){
            switch(s){
                // Bounder, loper, sniffer.
                case 0:m.gait=1.12f;m.stride=1.08f;m.bob=1.25f;m.lunge=.34f;m.sway=.03f;m.roll=2.2f;m.scan=8f;m.idle=1.1f;m.breath=2f;m.lean=.5f;m.drawPow=.9f;break;
                case 1:m.gait=.95f;m.stride=1.05f;m.bob=.9f;m.lunge=.38f;m.sway=.022f;m.roll=1.4f;m.scan=5f;m.idle=.9f;m.breath=1.6f;m.lean=1.8f;m.releasePow=1.2f;break;
                default:m.gait=1.04f;m.stride=.95f;m.bob=1f;m.lunge=.32f;m.sway=.04f;m.roll=2.6f;m.scan=11f;m.idle=.8f;m.breath=3.6f;m.lean=3.5f;m.drawPow=1.1f;break;
            }
            return m;
        }
        if(bow){
            // Three archer silhouettes: quick and high, steady marksman, heavy warbow.
            switch(s){
                case 0:
                    m.gait=1.08f;m.bob=.9f;m.lean=.5f;m.sway=.028f;m.roll=1.3f;m.scan=7.5f;m.idle=1.15f;m.breath=1.8f;
                    m.drawPow=.72f;m.releasePow=.68f;m.pull=.92f;m.follow=1.25f;
                    m.bowArm=-5f;m.cant=20f;m.cantAmp=13f;m.splay=2.5f;m.stagger=3.5f;break;
                case 1:
                    m.gait=1f;m.bob=1f;m.lean=0f;m.sway=.034f;m.roll=1.6f;m.scan=5f;m.idle=.92f;m.breath=2.4f;
                    m.drawPow=1f;m.releasePow=1f;m.pull=1f;m.follow=1f;
                    m.bowArm=0f;m.cant=13f;m.cantAmp=11f;m.splay=3.5f;m.stagger=4.5f;break;
                default:
                    m.gait=.9f;m.bob=1.1f;m.lean=3.5f;m.sway=.052f;m.roll=2.4f;m.scan=4f;m.idle=.78f;m.breath=2.8f;
                    m.drawPow=1.38f;m.releasePow=1.35f;m.pull=1.12f;m.follow=1.15f;
                    m.bowArm=5f;m.cant=6f;m.cantAmp=17f;m.splay=5.5f;m.stagger=6f;m.brace=1.15f;break;
            }
            return m;
        }
        if(lord){
            // The Lord is a deliberate swordsman. All three cuts land on the same
            // impact pose, but wind up differently.
            switch(s){
                case 0:
                    m.lean=2.5f;m.splay=5.5f;m.stagger=5.5f;m.gait=.96f;m.stride=.95f;m.sway=.03f;m.roll=1.3f;m.scan=4.5f;m.idle=.9f;m.breath=2.4f;
                    m.drawPow=1.08f;m.releasePow=1.08f;m.pull=1.06f;m.follow=1.15f;
                    m.shieldArm=-14f;m.shieldLift=18f;m.shieldYaw=-10f;m.shieldRoll=4f;
                    m.swordLift=10f;m.swordArc=88f;m.swordYaw=32f;m.swordCut=102f;m.swordRoll=8f;break;
                case 1:
                    m.lean=3.2f;m.splay=6.5f;m.stagger=6.5f;m.gait=1.04f;m.stride=1.02f;m.bob=1.05f;m.sway=.042f;m.roll=1.8f;m.scan=6f;m.idle=1f;m.breath=2.2f;
                    m.drawPow=.9f;m.releasePow=.88f;m.pull=1.1f;m.follow=1.22f;
                    m.shieldArm=-8f;m.shieldLift=26f;m.shieldYaw=-16f;m.shieldRoll=8f;
                    m.swordLift=18f;m.swordArc=68f;m.swordYaw=44f;m.swordCut=112f;m.swordRoll=15f;m.brace=.96f;break;
                default:
                    m.lean=3.8f;m.splay=5f;m.stagger=5f;m.gait=.92f;m.stride=.92f;m.bob=1.12f;m.sway=.028f;m.roll=1.2f;m.scan=4f;m.idle=.84f;m.breath=2.8f;
                    m.drawPow=1.18f;m.releasePow=1.12f;m.pull=1.08f;m.follow=1.05f;
                    m.shieldArm=-18f;m.shieldLift=16f;m.shieldYaw=6f;m.shieldRoll=0f;
                    m.swordLift=6f;m.swordArc=100f;m.swordYaw=24f;m.swordCut=92f;m.swordRoll=4f;m.brace=1.08f;break;
            }
            return m;
        }
        if(chief){
            // Commanders stand lower and wider than guards and lean over their cuts.
            switch(s){
                case 0:
                    m.lean=4.5f;m.splay=8f;m.stagger=7f;m.gait=.9f;m.stride=.84f;m.bob=1.15f;m.sway=.028f;m.roll=1.1f;m.scan=4.5f;m.idle=.82f;m.breath=2.8f;
                    m.drawPow=1.16f;m.releasePow=1.14f;m.pull=1.08f;m.follow=1.1f;
                    m.shieldArm=-20f;m.shieldLift=20f;m.shieldYaw=12f;m.shieldRoll=6f;m.shieldSwing=20f;
                    m.swordLift=10f;m.swordArc=88f;m.swordYaw=34f;m.swordCut=98f;m.swordRoll=8f;m.brace=1.06f;break;
                case 1:
                    m.lean=5.5f;m.splay=7f;m.stagger=6f;m.gait=.86f;m.stride=.8f;m.bob=1.2f;m.sway=.025f;m.roll=1.2f;m.scan=5f;m.idle=.8f;m.breath=3f;
                    m.drawPow=1.22f;m.releasePow=1.2f;m.pull=1.12f;m.follow=1f;
                    m.shieldArm=-12f;m.shieldLift=16f;m.shieldYaw=-4f;m.shieldRoll=2f;m.shieldSwing=22f;
                    m.swordLift=6f;m.swordArc=102f;m.swordYaw=22f;m.swordCut=88f;m.swordRoll=2f;m.brace=1.12f;break;
                default:
                    m.lean=7f;m.splay=9f;m.stagger=8f;m.gait=.96f;m.stride=.9f;m.bob=1.25f;m.sway=.035f;m.roll=1.6f;m.scan=6f;m.idle=.9f;m.breath=2.6f;
                    m.drawPow=.92f;m.releasePow=1.05f;m.pull=1.14f;m.follow=1.25f;
                    m.shieldArm=-9f;m.shieldLift=28f;m.shieldYaw=-16f;m.shieldRoll=10f;m.shieldSwing=26f;
                    m.swordLift=22f;m.swordArc=58f;m.swordYaw=48f;m.swordCut=114f;m.swordRoll=16f;m.brace=1.05f;break;
            }
            return m;
        }
        // Guard: shieldwall, reaver, overhead chop.
        switch(s){
            case 0:
                m.lean=2.2f;m.splay=4f;m.stagger=4.5f;m.gait=1.02f;m.stride=.96f;m.bob=.95f;m.sway=.032f;m.roll=1.5f;m.scan=5.5f;m.idle=1f;m.breath=2.2f;
                m.shieldArm=-16f;m.shieldLift=18f;m.shieldYaw=10f;m.shieldRoll=5f;m.shieldSwing=22f;
                m.swordLift=12f;m.swordArc=74f;m.swordYaw=40f;m.swordCut=96f;m.swordRoll=10f;break;
            case 1:
                m.lean=3.2f;m.splay=6f;m.stagger=6f;m.gait=1.08f;m.stride=1.08f;m.bob=1.06f;m.sway=.045f;m.roll=2.2f;m.scan=6.5f;m.idle=1.1f;m.breath=2.4f;
                m.drawPow=.86f;m.releasePow=.82f;m.pull=1.06f;m.follow=1.2f;
                m.shieldArm=-7f;m.shieldLift=26f;m.shieldYaw=-13f;m.shieldRoll=8f;m.shieldSwing=28f;
                m.swordLift=20f;m.swordArc=56f;m.swordYaw=46f;m.swordCut=110f;m.swordRoll=16f;break;
            default:
                m.lean=3.8f;m.splay=4.5f;m.stagger=5f;m.gait=.93f;m.stride=.9f;m.bob=1.1f;m.sway=.03f;m.roll=1.2f;m.scan=4.2f;m.idle=.86f;m.breath=2.6f;
                m.drawPow=1.13f;m.releasePow=1.12f;m.pull=1.02f;m.follow=.9f;
                m.shieldArm=-13f;m.shieldLift=14f;m.shieldYaw=2f;m.shieldRoll=-3f;m.shieldSwing=20f;
                m.swordLift=8f;m.swordArc=94f;m.swordYaw=24f;m.swordCut=88f;m.swordRoll=4f;m.brace=1.1f;break;
        }
        return m;
    }

    public Actor(Valley v,string role,float size){
        root=new GameObject(role).transform;root.localScale=Vector3.one*size;
        bow=role=="Bow"||role=="Hood"||role=="Veteran";
        hound=role=="Hound";chief=role.EndsWith("Chief");lord=role=="Lord";
        gunner=role=="Greek"||role=="Italian";
        drone=role=="Scout"||role=="Bomber";
        // Stable variation: seeded from construction order and role name, never from
        // time, so an actor keeps its gait for its whole life.
        uint tag=2166136261u;
        for(int i=0;i<role.Length;i++)tag=(tag^(uint)role[i])*16777619u;
        uint h1=Mix((uint)(serial++)*0x9E3779B1u^tag^0x6B2F1D3u);
        uint h2=Mix(h1^0xA511E9B3u);
        style=(int)(h1%3u);
        p0=((h1>>8)&1023)*(1f/1023f);p1=((h1>>18)&1023)*(1f/1023f);
        p2=((h2>>8)&1023)*(1f/1023f);p3=((h2>>18)&1023)*(1f/1023f);
        motion=BuildMotion(style);
        shadow=v.Shadow(root,.94f,.8f);
        var rider=new GameObject("Pose").transform;rider.SetParent(root,false);
        if(hound){
            body=v.Part("Hound",rider);l=v.Part("Paw0",rider);r=v.Part("Paw1",rider);return;
        }
        if(ArmsMan.Has(role)){man=new ArmsMan(rider,role,p2);return;}
        if(drone){
            body=v.Part(role+"Body",rider);
            int arms=role=="Scout"?4:6;
            for(int i=0;i<arms;i++){
                var rotor=v.Part(role+"Rotor",body);rotors.Add(rotor);
                float a=(i+.5f)*2*PI/arms;
                rotor.localPosition=arms==4?new Vector3(.56f*Sign(Sin(a)),.085f,.52f*Sign(Cos(a))):new Vector3(.98f*Sin(a),.115f,.98f*Cos(a));
            }
            return;
        }
        body=v.Part(role+"Body",rider);l=v.Part(role+"Heel",rider);r=v.Part(role+"Toe",rider);
        left=v.Part(role+"Left",rider);right=v.Part(role+"Right",rider);
        if(bow){gun=v.Part("Musket",rider);Rifle(false);}
    }

    public void Pose(float phase,float stride,float act,float hit,float time){
        act=Clamp01(act);
        float moving=Clamp01(stride);
        // One clock step for the reaction envelopes. Clamping the delta keeps a
        // reset clock or a long frame from snapping or growing a reaction.
        float dt=started?Clamp(time-lastTime,0f,.1f):0f;
        started=true;lastTime=time;
        cheer=Max(0f,cheer-dt*1.15f);
        flinch=Max(0f,flinch-dt*4.2f);
        fear=Max(0f,fear-dt*1.35f);
        standard=MoveTowards(standard,flag?1f:0f,dt*5f);
        if(act<lastAct-.0005f)falling=true;else if(act>lastAct+.0005f)falling=false;
        // Draw curves differ per style but always reach full draw at act = 1, so
        // the arrow release time owned by Siege stays aligned with the pose.
        float a=act<=0f?0f:falling?1f-Pow(1f-act,motion.releasePow):Pow(act,motion.drawPow);
        recoil=Max(0f,recoil-dt*7.5f);
        if(!kicked&&lastAct>.78f&&act<lastAct-.004f){recoil=1f;kicked=true;}
        if(act>lastAct+.0005f)kicked=false;
        float jolt=Max(Clamp(hit,0f,1.25f),flinch);
        float swing=Sin(phase*motion.gait+p0*2*PI)*stride*motion.stride;
        float bob=Abs(swing)*.068f*motion.bob;
        float slow=Sin(time*(.62f*motion.idle+.18f*p0)+p2*2*PI);
        float scan=Sin(time*(.44f*motion.idle+.13f*p1)+p3*2*PI)*.7f+Sin(time*(.71f*motion.idle+.2f*p2)+p0*2*PI)*.3f;
        float breath=Sin(time*(1.42f*motion.idle+.34f*p1)+p1*2*PI);
        float armWave=Sin(time*(1.18f*motion.idle+.3f*p2)+p3*2*PI);
        float side=p0<.5f?-1f:1f;
        if(man!=null){
            float way=dt>0?(phase-lastPhase)/2.73f/root.localScale.x:0;
            man.Pose(time,dt,way,act,falling,jolt,cheer,fear,side);
        }else if(hound){
            // The dog lopes with a bounding stride; its paw pairs travel with the
            // body so a lunge or cheer hop lifts the whole animal instead of stretching it.
            float bodyX=slow*motion.sway*(1f-.5f*a);
            float bodyY=bob+a*.20f+breath*.010f+cheer*(.05f+.11f*Abs(Sin(time*(9.2f+2.2f*p0)+p2*2*PI)))-jolt*.07f;
            float bodyZ=a*motion.lunge-jolt*.24f+swing*.04f;
            float pitch=a*9f+motion.lean+breath*motion.breath+Sin(time*(2.7f+1.2f*p1)+p3*2*PI)*1.2f-cheer*11f-jolt*13f;
            float yaw=slow*motion.scan*(1f-.7f*a)+cheer*8f*Sin(time*(5.6f+2f*p1)+p0*2*PI)+jolt*5f*side;
            float roll=slow*motion.roll+swing*3.2f+jolt*5f*side+cheer*4f*Sin(time*(5f+2f*p2)+p3*2*PI);
            var turn=Quaternion.Euler(pitch,yaw,roll);
            body.localPosition=new Vector3(bodyX,bodyY,bodyZ);
            body.localRotation=turn;
            var paw=body.localPosition+turn*new Vector3(0f,.696f,0f);
            l.localPosition=paw;r.localPosition=paw;
            float tuck=a*20f-cheer*12f-jolt*10f;
            l.localRotation=Quaternion.Euler(31f*swing+tuck,0,0);
            r.localRotation=Quaternion.Euler(-31f*swing+tuck,0,0);
        }else if(drone){
            // It leans into its flight, sways in the wind and is knocked about by every hit.
            float drift=Sin(time*(1.7f+.6f*p0)+p1*2*PI);
            body.localRotation=Quaternion.Euler(15f*moving-24f*jolt+3f*drift,5f*Sin(time*1.1f+p2*2*PI),6f*Sin(time*(1.3f+.5f*p2)+p3*2*PI)+22f*jolt*side);
            // Neighbouring rotors turn against each other. The shadow stays on the road below.
            for(int i=0;i<rotors.Count;i++)rotors[i].localRotation=Quaternion.Euler(0,Repeat(time*(i%2==0?1930f:-1930f)+i*47,360),0);
            shadow.localPosition=new Vector3(0,(.03f-root.position.y)/root.localScale.y,0);
        }else if(gunner){
            // Both hands stay on the long gun: across the chest on the march, then down to the hip
            // for the shot or the bayonet. The gun points left of the chest, so the body turns right.
            float idle=(1f-.82f*moving)*(1f-.85f*a);
            float hop=cheer*.06f*Abs(Sin(time*(8.2f+2.4f*p0)+p2*2*PI));
            var turn=Quaternion.Euler(
                -jolt*20f*motion.brace+motion.lean*(.55f+.55f*moving)+breath*motion.breath*idle+a*4f-recoil*5f-cheer*6f,
                36f*a+swing*3f+scan*motion.scan*.6f*idle+jolt*6f*side,
                slow*motion.roll*idle+swing*1.2f+jolt*5f*side);
            body.localPosition=new Vector3(slow*motion.sway*idle,.94f+bob+breath*.010f+hop-jolt*.045f,.17f*a-jolt*.10f-recoil*.05f);
            body.localRotation=turn;
            float st=motion.stagger*(1f-.7f*moving)+9f*a,splay=motion.splay*(1f-.35f*moving);
            l.localRotation=Quaternion.Euler(30f*swing-st,0,-splay);
            r.localRotation=Quaternion.Euler(-30f*swing+st,0,splay);
            var arms=turn*Quaternion.Euler(43f*a+3.5f*swing+armWave*1.6f*idle-jolt*14f-recoil*7f-cheer*20f,0,0);
            left.localPosition=body.localPosition+turn*new Vector3(-.39f,.773f,0);left.localRotation=arms;
            right.localPosition=body.localPosition+turn*new Vector3(.39f,.773f,0);right.localRotation=arms;
        }else if(bow){
            float draw=a*motion.pull;
            float bodyX=slow*motion.sway*(1f-.55f*a);
            float bodyY=.94f+bob+breath*.010f+cheer*(.03f+.06f*Abs(Sin(time*(8.4f+2.2f*p0)+p2*2*PI)))-jolt*.025f;
            float bodyZ=-jolt*.07f*motion.brace;
            float pitch=-jolt*26f*motion.brace+a*9f+motion.lean+breath*motion.breath-recoil*2.5f*motion.follow-cheer*7f;
            float yaw=-32f*draw+scan*motion.scan*(1f-.6f*a)+swing*5f+jolt*5f*side+cheer*4f*Sin(time*(5.3f+2f*p1)+p0*2*PI);
            float roll=slow*motion.roll*(1f-.5f*a)+jolt*4.5f*side+cheer*3f*Sin(time*(4.6f+2f*p2)+p3*2*PI);
            var turn=Quaternion.Euler(pitch,yaw,roll);
            body.localPosition=new Vector3(bodyX,bodyY,bodyZ);
            body.localRotation=turn;
            l.localRotation=Quaternion.Euler(30f*swing-motion.stagger,0,-motion.splay);
            r.localRotation=Quaternion.Euler(-30f*swing+motion.stagger,0,motion.splay);
            // Bow arm: style controls how high the bow waits and how far it rises.
            left.localPosition=body.localPosition+turn*new Vector3(-.39f,.773f,0f);
            left.localRotation=Quaternion.Euler(
                motion.bowArm-42f*draw-8f*swing-jolt*38f*motion.brace+armWave*motion.breath*1.4f+slow*2.4f+recoil*6f*motion.follow-cheer*55f,
                0f,
                motion.cant+motion.cantAmp*armWave+recoil*4f*motion.follow-cheer*8f);
            // String/trigger arm crosses the chest at full draw and snaps open on release.
            right.localPosition=body.localPosition+turn*new Vector3(.39f-.36f*draw+.035f*recoil*motion.follow+.03f*cheer,.773f,-.26f*draw+.025f*recoil*motion.follow);
            right.localRotation=Quaternion.Euler(
                -73f*draw+18f*swing-jolt*30f*motion.brace-recoil*9f*motion.follow-cheer*46f+armWave*2f,
                -60f*draw+recoil*11f*motion.follow-cheer*10f-2f*slow,
                cheer*7f);
            if(gun&&gun.gameObject.activeSelf){
                gun.localRotation=Quaternion.Euler(
                    -19f*a-8f*recoil*motion.follow-12f*cheer+1.8f*armWave+jolt*9f*motion.brace,
                    2.4f*Sin(time*(.9f*motion.idle)+p0*2*PI)+5f*jolt*side,
                    2f*slow+6f*cheer*Sin(time*(5.3f+2f*p1)+p2*2*PI));
            }
        }else{
            float idle=(1f-.82f*moving)*(1f-.85f*a);
            float sway=slow*idle;
            float look=scan*idle;
            float sweep=Sin(PI*a);
            float hop=cheer*(.035f+.06f*Abs(Sin(time*(8.2f+2.4f*p0)+p2*2*PI)))*(1f-.55f*standard);
            float bodyX=sway*motion.sway*(1f-.6f*standard);
            float bodyY=.94f+bob+breath*.011f+hop-jolt*.045f*motion.brace-.015f*standard;
            float bodyZ=-jolt*.10f*motion.brace-flinch*.08f;
            float pitch=-jolt*22f*motion.brace+a*8f+motion.lean*(.55f+.55f*moving)-2.5f*standard+breath*motion.breath+recoil*3.5f*motion.follow-cheer*8f;
            float yaw=swing*4f+a*26f*motion.pull-10f*sweep+look*motion.scan+jolt*6f*side+recoil*5f*motion.follow+cheer*4f*Sin(time*(5.1f+1.8f*p1)+p0*2*PI);
            float roll=sway*motion.roll*(1f-.6f*standard)+jolt*5f*side+swing*1.2f+cheer*3f*Sin(time*(4.6f+2f*p2)+p3*2*PI);
            var turn=Quaternion.Euler(pitch,yaw,roll);
            body.localPosition=new Vector3(bodyX,bodyY,bodyZ);
            body.localRotation=turn;
            float st=motion.stagger*(1f-.7f*moving)*(1f-.5f*a);
            float splay=motion.splay*(1f-.35f*moving)+1.6f*standard;
            l.localRotation=Quaternion.Euler(30f*swing-st,0,-splay);
            r.localRotation=Quaternion.Euler(-30f*swing+st,0,splay);
            // Shield/off arm braces against impacts and lifts for the cheer.
            left.localPosition=body.localPosition+turn*new Vector3(-.39f,.773f,0f);
            left.localRotation=Quaternion.Euler(
                motion.shieldArm+motion.shieldSwing*swing+motion.shieldLift*a-jolt*26f*motion.brace-recoil*4f*motion.follow+breath*motion.breath*.8f+slow*2.4f-cheer*38f,
                motion.shieldYaw+6f*a+jolt*6f*side,
                motion.shieldRoll+cheer*5f*side);
            // Sword arm: the sweep peaks mid-wind-up and lands at act = 1 for every style.
            right.localPosition=body.localPosition+turn*new Vector3(.39f,.773f,0f);
            right.localRotation=Quaternion.Euler(
                motion.swordLift+motion.swordArc*sweep+13f*swing-jolt*12f*motion.brace+recoil*8f*motion.follow-cheer*72f+flinch*8f,
                motion.swordYaw-motion.swordCut*a+recoil*6f*motion.follow-cheer*10f,
                motion.swordRoll-29f*sweep+recoil*8f*motion.follow+cheer*6f);
        }
        // Terror: drop the guard, lean away from the hound and raise both arms
        // around the head. The mechanical terror timer in Siege keeps the effect
        // refreshed while the enemy is recoiling.
        if(fear>.001f&&man==null){
            float c=SmoothStep(0,1,Clamp01(fear*1.15f));
            body.localPosition+=new Vector3(-side*.03f*c,-.20f*c,-.07f*c);
            body.localRotation=body.localRotation*Quaternion.Euler(-13f*c,side*12f*c,side*6f*c);
            if(hound||drone){}
            else if(gunner){
                var duck=Quaternion.Euler(-24f*c,0,0);
                left.localRotation*=duck;right.localRotation*=duck;
                l.localRotation*=Quaternion.Euler(10f*c,0,0);r.localRotation*=Quaternion.Euler(10f*c,0,0);
            }
            else if(bow){
                left.localRotation=left.localRotation*Quaternion.Euler(-34f*c,0f,side*10f*c);
                right.localRotation=right.localRotation*Quaternion.Euler(-28f*c,12f*c,0f);
                l.localRotation=l.localRotation*Quaternion.Euler(10f*c,0f,0f);
                r.localRotation=r.localRotation*Quaternion.Euler(10f*c,0f,0f);
            }else{
                left.localRotation=left.localRotation*Quaternion.Euler(-48f*c,8f*side*c,0f);
                right.localRotation=right.localRotation*Quaternion.Euler(20f*c,-12f*c,0f);
                l.localRotation=l.localRotation*Quaternion.Euler(10f*c,0f,0f);
                r.localRotation=r.localRotation*Quaternion.Euler(10f*c,0f,0f);
            }
        }
        if(flag){
            // The standard behaves like a slow inverted pendulum: shared wind, plus
            // per-carrier step sway, brace, and a pumping wave during a cheer.
            float wind=time*1.63f;
            float gust=Sin(wind)+.55f*Sin(wind*2.17f+1.3f)+.3f*Sin(wind*3.11f+2.1f);
            float step=Sin(phase*motion.gait+p0*2*PI)*stride;
            float pulse=cheer*(.55f+.45f*Sin(time*(5.6f+1.8f*p1)+p0*2*PI));
            flag.localRotation=Quaternion.Euler(
                -5f+2.3f*gust+2.8f*step-10f*pulse-8f*jolt+2f*breath,
                7.5f*Sin(wind*1.47f+.7f)+3.2f*Sin(wind*2.63f+2.3f)+12f*pulse*Sin(time*(4.2f+1.4f*p1)+p2*2*PI)-6f*jolt*side,
                -6f+4.2f*Sin(wind*1.19f+1.1f)+2.2f*Sin(wind*2.6f+.4f)+4.5f*step+8f*pulse*Sin(time*(4.8f+1.6f*p2)+p3*2*PI)+6f*jolt*side);
        }
        lastAct=act;lastPhase=phase;
    }
}
