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
    // The red line of a sniper's sight. It lasts for one picture, so whoever aims calls this for each.
    readonly List<(Vector3 from,Vector3 to,float strength)> lasers=new(4);
    static readonly Color red=new(1,.10f,.06f),rose=new(1,.62f,.52f);
    public void Laser(Vector3 from,Vector3 to,float strength)=>lasers.Add((from,to,strength));
    // The air behind a bullet, also for one picture.
    static readonly Color mist=new(.93f,.96f,1);
    readonly List<(Vector3 a,Vector3 b,float wa,float wb,float fa,float fb)> streaks=new(8);
    readonly List<(Vector3 at,Vector3 way,float radius,float strength)> rings=new(8);
    public void Streak(Vector3 a,Vector3 b,float wideA,float wideB,float strongA,float strongB)=>streaks.Add((a,b,wideA,wideB,strongA,strongB));
    public void Ring(Vector3 at,Vector3 way,float radius,float strength)=>rings.Add((at,way,radius,strength));
    void Air(Camera camera){
        foreach(var s in streaks){
            var n=Vector3.Cross(camera.transform.forward,s.b-s.a).normalized;
            Vertex(s.a-n*s.wa,mist,0);Vertex(s.a,mist,s.fa);Vertex(s.b-n*s.wb,mist,0);Vertex(s.b,mist,s.fb);Strip();
            Vertex(s.a,mist,s.fa);Vertex(s.a+n*s.wa,mist,0);Vertex(s.b,mist,s.fb);Vertex(s.b+n*s.wb,mist,0);Strip();
        }
        foreach(var r in rings){
            var side=Vector3.Cross(Vector3.up,r.way).normalized;var up=Vector3.Cross(r.way,side);
            for(int i=0;i<28;i++){
                Vector3 At(int k,float size){float a=k*2*PI/28;return r.at+(side*Cos(a)+up*Sin(a))*size;}
                Vertex(At(i,r.radius*.72f),mist,0);Vertex(At(i,r.radius),mist,r.strength);Vertex(At(i+1,r.radius*.72f),mist,0);Vertex(At(i+1,r.radius),mist,r.strength);Strip();
            }
        }
        streaks.Clear();rings.Clear();
    }
    void Lasers(Camera camera){
        foreach(var (from,to,strength) in lasers){
            var n=Vector3.Cross(camera.transform.forward,to-from).normalized;
            for(int k=0;k<2;k++){
                float w=k==0?.105f:.035f;var c=k==0?red:rose;float a=(k==0?.60f:1)*strength;
                Vertex(from-n*w,c,a*.7f);Vertex(from+n*w,c,a*.7f);Vertex(to-n*w,c,a);Vertex(to+n*w,c,a);Strip();
            }
            // The point where it rests.
            var spot=to-camera.transform.forward*.9f;
            for(int i=0;i<8;i++){
                float a=i*PI/4,b=a+PI/4;
                Vector3 At(float x)=>spot+(camera.transform.right*Cos(x)+camera.transform.up*Sin(x))*.26f;
                Vertex(spot,rose,strength);Vertex(At(a),red,.5f*strength);Vertex(spot,rose,strength);Vertex(At(b),red,.5f*strength);Strip();
            }
        }
        lasers.Clear();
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
    // Skënderbeu's blows. Everything here follows his blade or marks a man he has struck; his body gets no glow.
    struct Arc { public Vector3 at,way,across;public float time,reach,sweep; }
    struct Cut { public Vector3 at,way;public float time,size;public int seed; }
    struct Crack { public Vector3 at,way;public float time,reach; }
    readonly List<Arc> arcs=new(4);
    readonly List<Cut> cuts=new(32);
    readonly List<Crack> cracks=new(2);
    const float trailLife=.23f,arcLife=.30f,cutLife=.46f,crackLife=.85f;
    static readonly Color hot=new Color(1,.88f,.50f),blood=new Color(.80f,.030f,.022f);
    static readonly Color core=new Color(1,.986f,.82f),gold=new Color(1,.57f,.082f),ember=new Color(.95f,.063f,.014f);
    public EagleEffects(){
        mesh.MarkDynamic();
        var obj=new GameObject(mesh.name);
        obj.AddComponent<MeshFilter>().sharedMesh=mesh;
        var r=obj.AddComponent<MeshRenderer>();
        r.shadowCastingMode=UnityEngine.Rendering.ShadowCastingMode.Off;r.receiveShadows=false;
        r.sharedMaterial=new Material(Shader.Find("Sprites/Default")){renderQueue=3080};
    }
    public void Clear(){arcs.Clear();cuts.Clear();cracks.Clear();waves.Clear();trail.Clear();bolts.Clear();shells.Clear();mesh.Clear();}
    public void Trace(EagleRig hero,int number,float time){
        trail.Add(new Sample{hilt=hero.Edge(.074f),tip=hero.Edge(1),id=number,time=time});
    }
    public void Burst(Vector3 at,float time)=>waves.Add(new Wave{at=at,time=time});
    public void Pulse(Vector3 at,float radius,bool heavy,float time)=>
        waves.Add(new Wave{at=at,radius=radius,heavy=heavy,time=time});
    // A crescent that leaves the blade and runs out to the reach of the blow. way: where it goes, across: the line
    // of the cut, sweep: half its opening in degrees; 180 is the whole circle of the spin.
    public void Slash(Vector3 at,Vector3 way,Vector3 across,float reach,float sweep,float time)=>
        arcs.Add(new Arc{at=at,way=way,across=across,reach=reach,sweep=sweep*Deg2Rad,time=time});
    // The mark on a man who is struck: one bright stroke along the cut, and sparks that fly on with it.
    public void Strike(Vector3 at,Vector3 way,float size,float time)=>
        cuts.Add(new Cut{at=at,way=way,size=size,time=time,seed=cuts.Count});
    // The ground breaks open around the landing, mostly along the road (way), so that no crack runs over the water.
    public void Quake(Vector3 at,Vector3 way,float reach,float time)=>cracks.Add(new Crack{at=at,way=way,reach=reach,time=time});
    void Vertex(Vector3 p,Color c,float alpha){
        c.a=Clamp01(alpha);vertices.Add(p);tint.Add(c);
    }
    void Strip(){
        int a=vertices.Count-4;
        triangles.Add(a);triangles.Add(a+1);triangles.Add(a+2);
        triangles.Add(a+2);triangles.Add(a+1);triangles.Add(a+3);
    }
    static Vector3 Smooth(Vector3 a,Vector3 b,Vector3 c,Vector3 d,float t)=>
        .5f*(2*b+(c-a)*t+(2*a-5*b+4*c-d)*(t*t)+(3*b-a-3*c+d)*(t*t*t));
    // One slice of a slash from the inside (from) to the edge (to): red, then gold, a thin bright edge and a soft rim.
    void Slice(Vector3 from0,Vector3 to0,Vector3 from1,Vector3 to1,float a0,float a1){
        void Part(float s,float e,Color x,Color y,float p,float q){
            Vertex(Vector3.LerpUnclamped(from0,to0,s),x,a0*p);Vertex(Vector3.LerpUnclamped(from0,to0,e),y,a0*q);
            Vertex(Vector3.LerpUnclamped(from1,to1,s),x,a1*p);Vertex(Vector3.LerpUnclamped(from1,to1,e),y,a1*q);Strip();
        }
        Part(0,.52f,blood,blood,0,.62f);
        Part(.52f,.84f,blood,gold,.62f,.90f);
        Part(.84f,.95f,gold,hot,.90f,1);
        Part(.95f,1,hot,hot,1,1);
        Part(1,1.07f,gold,ember,.8f,0);
    }
    // The blade's own path, rounded between the ticks. It narrows to its edge as it fades.
    void Wake(float clock){
        const int fine=4;
        for(int i=1;i<trail.Count;i++){
            var b=trail[i-1];var c=trail[i];if(b.id!=c.id)continue;
            var a=i>1&&trail[i-2].id==b.id?trail[i-2]:b;
            var d=i+1<trail.Count&&trail[i+1].id==c.id?trail[i+1]:c;
            // A blade at rest leaves nothing.
            float swift=InverseLerp(.10f,.42f,(c.tip-b.tip).magnitude);
            if(swift<=0)continue;
            Vector3 inner=default,outer=default;float before=0;
            for(int k=0;k<=fine;k++){
                float t=k/(float)fine,left=Clamp01(1-(clock-Lerp(b.time,c.time,t))/trailLife);
                var hilt=Smooth(a.hilt,b.hilt,c.hilt,d.hilt,t);var tip=Smooth(a.tip,b.tip,c.tip,d.tip,t);
                var edge=Vector3.LerpUnclamped(hilt,tip,1.03f+.22f*(1-left));
                var back=Vector3.LerpUnclamped(hilt,tip,Lerp(1,.12f,left));
                float strength=swift*Sqrt(left);
                if(k>0)Slice(inner,outer,back,edge,before,strength);
                inner=back;outer=edge;before=strength;
            }
        }
    }
    void Crescents(float clock){
        foreach(var arc in arcs){
            float t=Clamp01((clock-arc.time)/arcLife),out_=1-(1-t)*(1-t)*(1-t);
            float radius=Lerp(arc.reach*.34f,arc.reach,out_),deep=Lerp(.30f,.07f,out_)*arc.reach,fade=(1-t)*(1-t*.35f);
            bool round=arc.sweep>3;
            int count=round?56:30;
            Vector3 inner=default,outer=default;float before=0;
            for(int j=0;j<=count;j++){
                float x=j*2f/count-1,angle=x*arc.sweep,horn=round?1:Sqrt(Max(0,1-x*x));
                var ray=arc.way*Cos(angle)+arc.across*Sin(angle);
                var edge=arc.at+ray*radius;var back=arc.at+ray*(radius-deep*horn);
                float strength=fade*(round?1:SmoothStep(0,1,horn*1.6f));
                if(j>0)Slice(inner,outer,back,edge,before,strength);
                inner=back;outer=edge;before=strength;
            }
        }
    }
    void Strikes(Camera camera,float clock){
        var lens=camera.transform.forward;
        foreach(var cut in cuts){
            float age=clock-cut.time,t=Clamp01(age/cutLife);
            var way=Vector3.ProjectOnPlane(Quaternion.AngleAxis(-22+(cut.seed*47)%44,lens)*cut.way,lens).normalized;
            var side=Vector3.Cross(lens,way);
            float s=Clamp01(age/.20f);
            // In front of the man, not inside him.
            var place=cut.at-lens*1.3f;
            if(s<1){
                float length=cut.size*Lerp(1.9f,3.3f,1-(1-s)*(1-s)),wide=cut.size*.15f*(1-s);
                var middle=place+way*(cut.size*(s-.35f));
                void Needle(float half,float thick,Color rim,Color heart,float alpha){
                    Vertex(middle-way*half,rim,0);Vertex(middle-side*thick,heart,alpha);
                    Vertex(middle+side*thick,heart,alpha);Vertex(middle+way*half,rim,0);Strip();
                }
                Needle(length,wide*1.9f,blood,ember,.75f*(1-s));
                Needle(length*.92f,wide,gold,gold,1-s*.5f);
                Needle(length*.80f,wide*.42f,hot,hot,1);
            }
            for(int j=0;j<9;j++){
                float h=Repeat(Sin((cut.seed*13+j)*12.9898f)*43758.5f,1),g=Repeat(h*7.31f,1);
                var velocity=(cut.way*(3+8*h)+Vector3.up*(2.5f+5*g)+Vector3.Cross(cut.way,Vector3.up)*(9*Repeat(h*3.7f,1)-4.5f))*cut.size;
                var p=place+velocity*age-Vector3.up*(11*age*age);
                var flow=velocity-Vector3.up*(22*age);
                var tail=flow*.045f;var thin=Vector3.Cross(lens,flow).normalized*(.055f*cut.size*(1-t));
                Vertex(p-tail,ember,0);Vertex(p-thin,gold,1-t*t);Vertex(p+thin,gold,1-t*t);Vertex(p+tail*.3f,hot,1-t*t);Strip();
            }
        }
    }
    void Cracks(float clock){
        foreach(var crack in cracks){
            var aside=new Vector3(crack.way.z,0,-crack.way.x);
            float age=clock-crack.time,t=Clamp01(age/crackLife),open=1-Pow(1-Clamp01(age/.16f),3),fade=1-t*t;
            for(int j=0;j<11;j++){
                float turn=j*2*PI/11+.23f*Sin(j*5.1f),length=crack.reach*(.55f+.45f*Repeat(j*.618f,1))*open;
                Vector3 last=default,flank=default;float width=0;
                for(int k=0;k<=6;k++){
                    float q=k/6f,angle=turn+(k==0?0:.13f*Sin(k*2.7f+j*3.3f));
                    var ray=crack.way*Cos(angle)+aside*(.36f*Sin(angle));
                    var p=crack.at+ray*(.5f+length*q)+Vector3.up*.13f;
                    var beside=new Vector3(ray.z,0,-ray.x).normalized;float w=.30f*(1-q)*(.4f+.6f*fade)+.02f;
                    if(k>0){
                        Vertex(last-flank*width*2.6f,blood,0);Vertex(last,ember,.85f*fade);
                        Vertex(p-beside*w*2.6f,blood,0);Vertex(p,ember,.85f*fade);Strip();
                        Vertex(last,ember,.85f*fade);Vertex(last+flank*width*2.6f,blood,0);
                        Vertex(p,ember,.85f*fade);Vertex(p+beside*w*2.6f,blood,0);Strip();
                        Vertex(last-flank*width*.5f,gold,fade);Vertex(last+flank*width*.5f,hot,fade);
                        Vertex(p-beside*w*.5f,gold,fade);Vertex(p+beside*w*.5f,hot,fade);Strip();
                    }
                    last=p;flank=beside;width=w;
                }
            }
        }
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
                Vertex(basePoint,ember,.03f);Vertex(bend+edge,hot,.91f*strength);
                Vertex(bend-edge*1.45f,ember,.54f*strength);Vertex(split,gold,.6f*strength);Strip();
                Vertex(bend+edge,hot,strength);Vertex(split-edge,ember,.51f*strength);
                Vertex(split+edge*.54f,gold,.89f*strength);Vertex(end,hot,.42f*strength);Strip();
                Vertex(bend,hot,strength);Vertex(bend+edge*.29f,gold,.47f*strength);
                Vertex(end,hot,.68f*strength);Vertex(end+edge*.18f,ember,.03f);Strip();
                float a=Repeat(u*1.9f+t*3.5f,1);
                var spark=end+side*(.12f+.54f*a)+up*(a*.38f);
                Vertex(spark-up*.074f,gold,0);Vertex(spark-side*.027f,hot,strength);
                Vertex(spark+side*.027f,hot,strength);Vertex(spark+up*.098f,gold,0);Strip();
            }
        }
    }
    public void Draw(float clock,Camera camera,int stage,float u,Vector3 center){
        if(!visible&&shells.Count==0&&bolts.Count==0&&trail.Count==0&&waves.Count==0&&arcs.Count==0&&cuts.Count==0&&cracks.Count==0&&lasers.Count==0&&streaks.Count==0&&rings.Count==0&&stage!=3)return;
        while(trail.Count>0&&clock-trail[0].time>trailLife)trail.RemoveAt(0);
        while(arcs.Count>0&&clock-arcs[0].time>arcLife)arcs.RemoveAt(0);
        while(cuts.Count>0&&clock-cuts[0].time>cutLife)cuts.RemoveAt(0);
        while(cracks.Count>0&&clock-cracks[0].time>crackLife)cracks.RemoveAt(0);
        while(waves.Count>0&&clock-waves[0].time>.41f)waves.RemoveAt(0);
        vertices.Clear();triangles.Clear();tint.Clear();
        while(bolts.Count>0&&clock-bolts[0].at>.129f)bolts.RemoveAt(0);
        Tracers(camera,clock);Brass(camera,clock);Lasers(camera);Air(camera);
        if(stage==3)Wings(center,camera,u);
        Cracks(clock);Crescents(clock);Wake(clock);Strikes(camera,clock);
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
