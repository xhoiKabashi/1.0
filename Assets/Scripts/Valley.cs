using System;
using System.IO;
using System.Collections.Generic;
using UnityEngine;
using static UnityEngine.Mathf;

public static class Frame {
    public static readonly int[] Rows={658,734,807,883,958,1033};
    public static readonly Vector2[] Guide={new(300,1916),new(286,1860),new(318,1790),new(390,1720),new(495,1655),new(620,1595),new(718,1535),new(774,1475),new(783,1420),new(754,1372),new(692,1324),new(633,1280),new(592,1247),new(570,1221)};
    public const float Pitch=31.176915f;
    public static Vector3 At(float x,float y,float h=0)=>new((x-540)/36,h,(1221-y-Pitch*h)/18);
    public static Vector2 Project(Vector3 v)=>new(540+36*v.x,1221-18*v.z-Pitch*v.y);
    public static Vector3 Slot(int row,int col){
        float u=59+63*col+15*(row%2);
        return At(u+Clamp(.08f*(u-540),-24,24),Rows[row]+20,5.12f+(5-row)*.79f);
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
        var p=new List<Vector3>{Frame.At(344,2110)};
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
        var asset=Resources.Load<TextAsset>(resource);
        using var r=new BinaryReader(new MemoryStream(asset?asset.bytes:File.ReadAllBytes(Path.Combine(Application.streamingAssetsPath,resource+".bytes"))));
        Vector3 Read()=>new(r.ReadSingle(),r.ReadSingle(),r.ReadSingle());
        int count=r.ReadInt32();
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
            if(resource=="Legends"&&!id.StartsWith("Fir")&&!id.StartsWith("Under")&&id!="Masonry"){
                for(int i=0;i<c.Count;i++){
                    Color col=c[i];float lift=1.2f;
                    // Separate crimson wool, peacock cloth and gilt from bare steel.
                    if(col.r>col.g*2.3f && col.b>col.g){col.r*=1.36f;col.g*=.88f;}
                    else if(col.g>col.r*1.8f && col.b>col.r*1.8f){col.g*=1.36f;col.b*=1.16f;}
                    else if(col.r>col.g*1.19f && col.g>col.b*1.48f){col.g*=.96f;col.b*=.76f;}
                    c[i]=new Color(col.r*lift,col.g*lift,col.b*lift,1);
                }
            }
            if(resource=="Lancers")Patina(id,v,c);
            Mesh m=new(){name=id,indexFormat=UnityEngine.Rendering.IndexFormat.UInt32};m.SetVertices(v);m.SetNormals(n);m.SetColors(c);m.SetTriangles(tri,0);
            shapes[id]=(m,pivot);
        }
    }
    public Valley(){
        LoadParts("Foundry");
        LoadParts("Lancers");LoadParts("Legends");
        camera=Camera.main;
        camera.gameObject.AddComponent<AudioListener>();
        camera.orthographic=true;camera.orthographicSize=1920/72f;
        camera.transform.rotation=Quaternion.Euler(30,0,0);
        camera.transform.position=Frame.At(540,960)-camera.transform.forward*80;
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
    public Transform Part(string name,Transform parent){
        var (mesh,pivot)=shapes[name];
        var t=Model(mesh,enamel,parent);t.localPosition=pivot;Worn(t,mesh,name);return t;
    }
    public Transform Shadow(Transform parent,float width,float depth){
        var t=Model(disc,shade,parent);t.localScale=new Vector3(width,1,depth);t.localPosition=new Vector3(0,.019f,0);return t;
    }
    public void View(float blend,float seconds,float turn,float tilt,float zoom){
        float angle=Sin(seconds*.20f)*3.8f-9+turn;
        var target=Vector3.Lerp(Frame.At(540,960),new Vector3(1.61f,8.16f,0),blend);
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
        west=Part("DoorWest",door);east=Part("DoorEast",door);
        crack=Part("Fracture",door);hole=Part("Breach",door);
        
    }
}

public class Actor {
    public Transform root,body,l,r,left,right,flag,gun;
    readonly bool hound;
    public void Rifle(bool armed){
        if(!gun)return;
        gun.gameObject.SetActive(armed);left.gameObject.SetActive(!armed);
    }
    readonly bool bow,kastrioti;
    public Actor(Valley v,string role,float size){
        kastrioti=role=="Kastrioti";
        root=new GameObject(role).transform;root.localScale=Vector3.one*size;
        bow=role=="Bow"||role=="Hood"||role=="Veteran";
        v.Shadow(root,.94f,.8f);
        var rider=new GameObject("Pose").transform;rider.SetParent(root,false);
        hound=role=="Hound";
        if(hound){
            body=v.Part("Hound",rider);l=v.Part("Paw0",rider);r=v.Part("Paw1",rider);return;
        }
        body=v.Part(role+"Body",rider);l=v.Part(role+"Heel",rider);r=v.Part(role+"Toe",rider);
        left=v.Part(role+"Left",rider);right=v.Part(role+"Right",rider);
        if(bow){gun=v.Part("Musket",rider);Rifle(false);}

    }
    public void Pose(float phase,float stride,float act,float hit,float time){
        float swing=Sin(phase)*stride,bob=Abs(swing)*.068f+.014f*Sin(time*3);
        if(hound){
            body.localPosition=new(0,bob+act*.23f,act*.36f);
            l.localRotation=Quaternion.Euler(31*swing,0,0);r.localRotation=Quaternion.Euler(-31*swing,0,0);
            return;
        }
        if(gun&&gun.gameObject.activeSelf)gun.localRotation=Quaternion.Euler(-19*act,0,0);
        body.localPosition=new(0,.94f+bob,0);
        body.localRotation=Quaternion.Euler(-hit*26+act*9+(bow?Sin(time*1.96f)*3:0),act*(bow?-32:23)+swing*5+(bow?Sin(time)*8:0),0);
        l.localRotation=Quaternion.Euler(30*swing,0,0);r.localRotation=Quaternion.Euler(-30*swing,0,0);
        left.localRotation=Quaternion.Euler(-42*act-8*swing-hit*41+(bow?14*Sin(time*1.53f):0),0,bow?15+17*Sin(time*1.3f):0);
        right.localRotation=Quaternion.Euler(-73*act+18*swing,bow?-60*act:14*act,0);
        left.localPosition=new(-.39f,1.713f+bob,0);
        right.localPosition=new(.39f-(bow?.36f*act:0),1.713f+bob,bow?-.26f*act:0);
        if(!bow){
            float sweep=Sin(PI*act);
            right.localRotation=Quaternion.Euler(14+76*sweep+13*swing,34-99*act,12-29*sweep);
            left.localRotation=Quaternion.Euler(-12+24*swing+act*22,-8,kastrioti?-18:0);
            body.localRotation=Quaternion.Euler(-hit*22+act*8,swing*4+act*26-10*sweep,0);
            if(kastrioti){
                float t=1-act;
                float cut=SmoothStep(0,1,InverseLerp(.05f,.44f,t));
                float recover=SmoothStep(0,1,InverseLerp(.48f,1,t));
                float lean=Sin(PI*t);
                var turn=Quaternion.Euler(6*lean+3*stride,13-41*cut+28*recover+4*swing,4*lean);
                body.localRotation=turn;
                left.localPosition=body.localPosition+turn*new Vector3(-.39f,.773f,0);
                right.localPosition=body.localPosition+turn*new Vector3(.39f,.773f,0);
                float pitch=-32+100*cut-36*recover;
                right.localRotation=turn*Quaternion.Euler(pitch+9*swing,23-44*cut+34*recover,-8+37*lean);
                left.localRotation=turn*Quaternion.Euler(-8+16*swing+lean*21,-16,-19);
                 
                l.localRotation=Quaternion.Euler(24*swing-5,0,-4);
                r.localRotation=Quaternion.Euler(-24*swing+5,0,5);
                l.localPosition=new(-.178f,1.031f,.126f*(1-stride));
                r.localPosition=new(.178f,1.031f,-.125f*(1-stride));
            }
        }
        if(flag)flag.localRotation=Quaternion.Euler(-5,8*Sin(time*4),-6+4*Sin(time*3));

    }
}
