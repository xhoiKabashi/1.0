using System.Collections.Generic;
using UnityEngine;
using static UnityEngine.Mathf;

// The outline follows samples of the actual tip, including the wrist turn.
// All lifetimes use siege ticks so freeze frames and pause freeze the wake.
public sealed class EagleEffects {
    struct Sample { public Vector3 hilt,tip;public float time;public int id; }
    struct Wave { public Vector3 at;public float time,radius;public bool heavy; }
    struct Shell { public Vector3 from,velocity;public float at; }
    readonly List<Shell> shells=new(12);
    public void Eject(Vector3 port,Vector3 right,float time){
        shells.Add(new Shell{from=port,velocity=right*(2.65f+.5f*Sin(time*32))+Vector3.up*(2.81f+Sin(time*43)),at=time});
    }
    void Brass(Camera camera,float clock){
        while(shells.Count>0&&clock-shells[0].at>.85f)shells.RemoveAt(0);
        foreach(var s in shells){
            float t=clock-s.at;
            var p=s.from+t*s.velocity-Vector3.up*(8*t*t);
            var axis=camera.transform.right*Sin(28*t)+camera.transform.up*Cos(28*t);
            var w=Vector3.Cross(axis,camera.transform.forward)*.024f;
            axis*=.071f;
            Vertex(p-axis-w,gold,.98f);Vertex(p-axis+w,core,.93f);
            Vertex(p+axis-w,ember,.89f);Vertex(p+axis+w,gold,.96f);Strip();
        }
    }
    struct Bolt { public Vector3 muzzle,end; public float at,size; }
    readonly List<Bolt> bolts=new(8);
    public void Shot(Vector3 from,Vector3 to,float time,bool special,bool reduced){
        bolts.Add(new Bolt{muzzle=from,end=to,at=time,size=reduced?.32f:special?1.31f:1});
    }
    void Tracers(Camera camera,float clock){
        foreach(var b in bolts){
            float t=Clamp01((clock-b.at)/.129f);
            Vector3 d=(b.end-b.muzzle).normalized;
            Vector3 n=Vector3.Cross(camera.transform.forward,d).normalized;
            float w=(1-t)*b.size;
            var start=Vector3.Lerp(b.muzzle,b.end,t*t);
            var end=Vector3.Lerp(b.muzzle,b.end,Clamp01(.42f+2*t));
            Vertex(start-n*.077f*w,gold,0);Vertex(start+n*.077f*w,gold,0);
            Vertex(end-n*.026f*w,core,w);Vertex(end+n*.026f*w,core,w);Strip();
            if(b.size>1){
                // A short-lived star of sparks follows the charged muzzle.
                for(int k=0;k<8;k++){
                    float a=2.4f*k+b.at;
                    var r=camera.transform.right*Cos(a)+camera.transform.up*Sin(a);
                    var side=Vector3.Cross(r,camera.transform.forward)*.036f*w;
                    var p=b.muzzle+(r*(.47f+.07f*k)+d*.53f)*Sqrt(t);
                    Vertex(p-r*.45f,ember,0);Vertex(p-side,gold,w);
                    Vertex(p+side,core,w);Vertex(p+r*.095f,core,0);Strip();
                }
            }
            if(t>.61f)continue;
            w*=1-t/.61f;
            var center=b.muzzle+d*.17f*w;
            for(int i=0;i<9;i++){
                float a=i*2*PI/9;
                var r=camera.transform.up*Sin(a)+camera.transform.right*Cos(a);
                var edge=Vector3.Cross(camera.transform.forward,r)*.077f*w;
                Vertex(center-edge,core,w);Vertex(center+edge,core,w);
                Vertex(center+r*.18f*w,gold,w);
                Vertex(center+(d*.46f+r*(i%2==0?.19f:.41f))*w,ember,0);Strip();
            }
        }
    }
    readonly List<Sample> trail=new();
    readonly List<Wave> waves=new();
    readonly Mesh mesh=new Mesh{name="Kastrioti · blade wake"};
    readonly List<Vector3> vertices=new(2048);
    readonly List<Color32> tint=new(2048);
    readonly List<int> triangles=new(3072);
    static readonly Color core=new Color(1,.986f,.82f),gold=new Color(1,.57f,.082f),ember=new Color(.95f,.063f,.014f);
    public EagleEffects(){
        mesh.MarkDynamic();
        var obj=new GameObject(mesh.name);
        obj.AddComponent<MeshFilter>().sharedMesh=mesh;
        var r=obj.AddComponent<MeshRenderer>();
        r.shadowCastingMode=UnityEngine.Rendering.ShadowCastingMode.Off;r.receiveShadows=false;
        r.sharedMaterial=new Material(Shader.Find("Sprites/Default")){renderQueue=3080};
    }
    public void Clear(){waves.Clear();trail.Clear();bolts.Clear();shells.Clear();mesh.Clear();}
    public void Trace(EagleRig hero,int number,float time){
        trail.Add(new Sample{hilt=hero.Edge(.074f),tip=hero.Edge(1),id=number,time=time});
    }
    public void Burst(Vector3 at,float time)=>waves.Add(new Wave{at=at,time=time});
    public void Pulse(Vector3 at,float radius,bool heavy,float time)=>
        waves.Add(new Wave{at=at,radius=radius,heavy=heavy,time=time});
    void Vertex(Vector3 p,Color c,float alpha){
        c.a=Clamp01(alpha);vertices.Add(p);tint.Add(c);
    }
    void Strip(){
        int a=vertices.Count-4;
        triangles.Add(a);triangles.Add(a+1);triangles.Add(a+2);
        triangles.Add(a+2);triangles.Add(a+1);triangles.Add(a+3);
    }
    void Band(Sample a,Sample b,float start,float end,Color from,Color to,float a0,float a1,float power){
        Vertex(Vector3.LerpUnclamped(a.hilt,a.tip,start),from,a0*power);
        Vertex(Vector3.LerpUnclamped(a.hilt,a.tip,end),to,a0);
        Vertex(Vector3.LerpUnclamped(b.hilt,b.tip,start),from,a1*power);
        Vertex(Vector3.LerpUnclamped(b.hilt,b.tip,end),to,a1);Strip();
    }
    bool visible;
    // Each primary feather has a glowing spine, a translucent vane and
    // a tapered tip. They unfold on ascent and sweep down before landing.
    void Wings(Vector3 center,Camera lens,float u){
        float strength=SmoothStep(0,1,InverseLerp(.05f,.27f,u))*(1-SmoothStep(0,1,InverseLerp(.45f,.626f,u)));
        if(strength<=0)return;
        var up=lens.transform.up;
        var root=center+lens.transform.forward*.55f;
        for(int sign=-1;sign<=1;sign+=2){
            Vector3 side=sign*lens.transform.right;
            var basePoint=root+.34f*side;
            float flap=Sin(PI*InverseLerp(.05f,.62f,u));
            for(int j=0;j<10;j++){
                float t=j/9f;
                var bend=basePoint+side*(.54f+.94f*strength-.83f*t)+up*(1.04f*flap-1.21f*t);
                var end=basePoint+side*(.47f+strength*(2.53f-1.38f*t))+
                    up*(1.96f*flap-3.04f*t-.71f+Pow(1-t,5)*.32f);
                var split=Vector3.Lerp(bend,end,.48f)-up*.131f;
                Vector3 edge=up*.132f*strength;
                Vertex(basePoint,ember,.03f);Vertex(bend+edge,core,.91f*strength);
                Vertex(bend-edge*1.45f,ember,.54f*strength);Vertex(split,gold,.6f*strength);Strip();
                Vertex(bend+edge,core,strength);Vertex(split-edge,ember,.51f*strength);
                Vertex(split+edge*.54f,gold,.89f*strength);Vertex(end,core,.42f*strength);Strip();
                Vertex(bend,core,strength);Vertex(bend+edge*.29f,gold,.47f*strength);
                Vertex(end,core,.68f*strength);Vertex(end+edge*.18f,ember,.03f);Strip();
                float a=Repeat(u*1.9f+t*3.5f,1);
                var spark=end+side*(.12f+.54f*a)+up*(a*.38f);
                Vertex(spark-up*.074f,gold,0);Vertex(spark-side*.027f,core,strength);
                Vertex(spark+side*.027f,core,strength);Vertex(spark+up*.098f,gold,0);Strip();
            }
        }
    }
    public void Draw(float clock,Camera camera,int stage,float u,Vector3 center){
        if(!visible&&shells.Count==0&&bolts.Count==0&&trail.Count==0&&waves.Count==0&&stage!=3)return;
        while(trail.Count>0&&clock-trail[0].time>.174f)trail.RemoveAt(0);
        while(waves.Count>0&&clock-waves[0].time>.41f)waves.RemoveAt(0);
        vertices.Clear();triangles.Clear();tint.Clear();
        while(bolts.Count>0&&clock-bolts[0].at>.129f)bolts.RemoveAt(0);
        Tracers(camera,clock);Brass(camera,clock);
        if(stage==3)Wings(center,camera,u);
        for(int i=1;i<trail.Count;i++){
            var a=trail[i-1];var b=trail[i];if(a.id!=b.id)continue;
            float fa=1-(clock-a.time)/.175f,fb=1-(clock-b.time)/.175f;
            Band(a,b,.09f,.8f,ember,ember,fa*.41f,fb*.41f,0);
            Band(a,b,.8f,.945f,ember,gold,fa,fb,.45f);
            Band(a,b,.945f,1,gold,core,fa*1.5f,fb*1.5f,.79f);
            Band(a,b,1,1.067f,core,ember,fa*.12f,fb*.12f,7);
            Band(a,b,.588f,.601f,ember,gold,fa,fb,.07f);
            Band(a,b,1.118f,1.132f,ember,gold,fa*.8f,fb*.8f,.08f);
        }
        foreach(var w in waves){
            float t=Clamp01((clock-w.time)/.41f);
            if(w.radius>0){
                float radius=Lerp(1.3f,w.radius,1-Pow(1-t,4));
                for(int k=0;k<(w.heavy?2:1);k++){
                    for(int j=0;j<=88;j++){
                        float angle=j*2*PI/88;
                        Vector3 radial=new Vector3(Sin(angle),0,Cos(angle));
                        var point=w.at+radial*(radius*(1-k*.18f)) + Vector3.up*(.19f+.063f*Sin(angle*7+t*8));
                        Vertex(point-radial*(k==0?.85f:.33f),ember,0);
                        Vertex(point+Vector3.up*.123f, k==0?core:gold,(1-t)*(w.heavy?.96f:.67f));
                        if(j>0)Strip();
                    }
                }
            }
            if(w.radius>0&&!w.heavy)continue;
            int count=w.heavy?38:14;
            for(int j=0;j<count;j++){
                Vector3 dir=new Vector3(Cos(j*2.399f),w.heavy?.92f+.55f*Cos(j*3):Sin(j*3.8f),Sin(j*2.399f));
                Vector3 p=w.at+dir*((.5f+.5f*t+Sin(j*7)*.3f)*(w.heavy?6:3)*Sqrt(t))-Vector3.up*(t*t*1.74f);
                Vector3 side=Vector3.Cross(camera.transform.forward,dir).normalized*(1-t)*(w.heavy?.067f:.04f);
                Vertex(p-dir*(1-t)*1.54f,ember,0);Vertex(p-side,gold,1-t);
                Vertex(p+side,core,1-t);Vertex(p+dir*.29f,core,1-t);Strip();
            }
        }
        mesh.Clear();
        visible=vertices.Count>0;
        if(visible){
            mesh.SetVertices(vertices);mesh.SetColors(tint);mesh.SetTriangles(triangles,0);
        }
    }
}
