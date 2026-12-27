using System.Collections.Generic;
using UnityEngine;
using static UnityEngine.Mathf;

// What the castle shoots with. Every upgrade has a colour, a trail and a hit of its own.
public enum Barb{Wood,Silver,Gold,Blood,Fire,Black,Ball}

// Draws the arrows, their trails and their hits into one mesh with one material. Nothing here has a state
// of its own: every picture follows from the siege clock, so a pause or a slow motion holds it too.
public sealed class ArrowEffects {
    enum Mark{Hit,Miss,Muzzle}
    struct Spot{public Vector3 at,from;public float time;public Barb kind;public Mark mark;public int seed;public float arc;}
    readonly List<Spot> spots=new(maxSpots);
    const int maxSpots=40,steps=9;
    const float hitTime=.5f,burnTime=.8f,drainTime=.22f,wake=.42f,length=2.5f,gainTime=1f;
    readonly Mesh mesh=new Mesh{name="Arrows in flight"};
    readonly List<Vector3> v=new(4096);
    readonly List<Vector2> uv=new(4096);
    readonly List<Color32> ink=new(4096);
    readonly List<int> tri=new(6144);
    readonly Vector3[] path=new Vector3[steps];
    Vector3 right,up,ahead;
    float clock;bool calm,drawn;

    static readonly Color outline=new(.10f,.06f,.04f),smoke=new(.17f,.14f,.13f),
        flameRed=new(1,.24f,.03f),flame=new(1,.52f,.06f),flameCore=new(1,.93f,.60f),
        steel=new(.72f,.85f,1),shine=new(.97f,.99f,1),goldDeep=new(1,.62f,.05f),goldLight=new(1,.93f,.55f),
        blood=new(.72f,.015f,.035f),bloodDark=new(.27f,0,.02f),bloodWet=new(1,.20f,.20f),
        night=new(.045f,.015f,.085f),violet=new(.60f,.20f,1),violetLight=new(.86f,.62f,1);
    struct Look{public Color shaft,head,feather,glow;}
    static readonly Look[] looks={
        new Look{shaft=new(.56f,.34f,.15f),head=new(.62f,.62f,.60f),feather=new(.97f,.93f,.83f),glow=new(1,.93f,.78f)},
        new Look{shaft=new(.80f,.86f,.93f),head=shine,feather=new(.55f,.74f,.98f),glow=steel},
        new Look{shaft=new(1,.74f,.16f),head=goldLight,feather=new(1,.60f,.04f),glow=new(1,.78f,.22f)},
        new Look{shaft=new(.42f,.02f,.04f),head=new(.92f,.05f,.07f),feather=new(.80f,.03f,.06f),glow=new(.90f,.05f,.08f)},
        new Look{shaft=new(.30f,.13f,.06f),head=flameCore,feather=new(1,.42f,.04f),glow=flame},
        new Look{shaft=new(.07f,.04f,.11f),head=new(.13f,.06f,.20f),feather=new(.42f,.12f,.75f),glow=violet},
        new Look{shaft=goldLight,head=goldLight,feather=goldLight,glow=new(1,.80f,.42f)}};

    public ArrowEffects(Material soft){
        mesh.MarkDynamic();
        var obj=new GameObject(mesh.name);
        obj.AddComponent<MeshFilter>().sharedMesh=mesh;
        var r=obj.AddComponent<MeshRenderer>();
        r.shadowCastingMode=UnityEngine.Rendering.ShadowCastingMode.Off;r.receiveShadows=false;
        if(soft)r.sharedMaterial=new Material(soft){renderQueue=3060};else r.enabled=false;
    }
    public void Clear(){spots.Clear();Wipe();}
    public void Wipe(){if(!drawn)return;drawn=false;mesh.Clear();}

    // ---- What happens ----
    public void Hit(Barb kind,Vector3 from,Vector3 at,float arc,float time,bool missed,int seed)=>
        Add(new Spot{at=at,from=from,time=time,kind=kind,mark=missed?Mark.Miss:Mark.Hit,arc=arc,seed=seed});
    public void Muzzle(Vector3 at,Vector3 to,float time,int seed)=>
        Add(new Spot{at=at,from=to,time=time,kind=Barb.Ball,mark=Mark.Muzzle,seed=seed});
    void Add(Spot s){if(spots.Count>=maxSpots)spots.RemoveAt(0);spots.Add(s);}

    // ---- One picture ----
    public void Begin(Camera camera,float now,bool reduced){
        v.Clear();uv.Clear();ink.Clear();tri.Clear();
        var t=camera.transform;right=t.right;up=t.up;ahead=t.forward;clock=now;calm=reduced;
        for(int i=spots.Count-1;i>=0;i--){
            var s=spots[i];float age=clock-s.time;
            if(age>(s.kind==Barb.Fire||s.mark==Mark.Muzzle?burnTime:hitTime)){spots.RemoveAt(i);continue;}
            if(s.mark==Mark.Muzzle){Flash(s,age);continue;}
            if(age<drainTime)Trail(s.kind,s.from,s.at,s.arc,Lerp(1-wake,1,age/drainTime),1,1-age/drainTime,s.seed);
            // In front of the body it hits, not inside it.
            s.at-=ahead*1.6f;
            Strike(s,age);
        }
    }
    public void End(){
        if(v.Count==0){Wipe();return;}
        mesh.Clear();mesh.SetVertices(v);mesh.SetUVs(0,uv);mesh.SetColors(ink);mesh.SetTriangles(tri,0);drawn=true;
    }
    public static Vector3 Curve(Vector3 from,Vector3 to,float arc,float u)=>
        Vector3.LerpUnclamped(from,to,u)+Vector3.up*(4*arc*u*(1-u));
    public void Fly(Barb kind,Vector3 from,Vector3 to,float arc,float u,int seed){
        Trail(kind,from,to,arc,Max(0,u-wake),u,1,seed);
        var tip=Curve(from,to,arc,u);
        if(kind==Barb.Ball)return;
        Body(kind,tip,(tip-Curve(from,to,arc,u-.02f)).normalized,1,1);
        if(kind==Barb.Fire){
            float lick=calm?1:1+.16f*Sin(clock*47+seed);
            Disc(tip,.95f*lick,flame,.55f);Disc(tip,.42f*lick,flameCore,.95f);
        }else if(kind==Barb.Silver)Star(tip,.75f+(calm?0:.25f*Sin(clock*38+seed)),shine,.95f,.3f);
    }
    // The string is drawn: the new power gathers at the tip.
    public void Charge(Barb kind,Vector3 at,float u){
        if(kind==Barb.Wood||kind==Barb.Ball)return;
        var c=looks[(int)kind].glow;
        if(kind==Barb.Black)Disc(at,.8f*u,night,.7f*u);
        Disc(at,(kind==Barb.Black?.5f:.75f)*u,c,.6f*u);Disc(at,.24f*u,Color.Lerp(c,Color.white,.6f),.9f*u);
    }
    // The castle gets better arrows: above every archer one of the new kind rises out of a flash.
    public void Gain(Barb kind,Vector3 head,float age,int seed){
        float t=age/gainTime;if(t<=0||t>=1)return;
        var look=looks[(int)kind];
        float show=Clamp01(t*6)*(1-SmoothStep(0,1,(t-.6f)/.4f)),lift=calm?.7f:Lerp(.1f,1.15f,1-Pow(1-t,3));
        var at=head+Vector3.up*lift;
        if(kind==Barb.Black)Disc(at,1.05f,night,.75f*show);
        Disc(at,calm?.7f:.95f*(1.25f-.5f*t),look.glow,.55f*show);
        if(kind==Barb.Ball){Star(at,1.1f,look.glow,show,.4f);return;}
        Body(kind,at+Vector3.up*.75f,Vector3.up,.62f,show);
        if(calm)return;
        if(kind==Barb.Fire)Tongues(at+Vector3.up*.6f,Vector3.up,.55f,show,seed);
        else Star(at+Vector3.up*.75f,.7f*Sin(PI*t),Color.Lerp(look.glow,Color.white,.5f),show,.5f*seed);
        for(int i=0;i<4;i++){
            float a=i*PI/2+seed,far=.3f+1.0f*t;
            Spark(at+(right*Cos(a)+up*Sin(a))*far,right*Cos(a)+up*Sin(a),.26f,.07f,look.glow,show*(1-t));
        }
    }
    public static float GainTime=>gainTime;

    // ---- The arrow itself ----
    void Body(Barb kind,Vector3 tip,Vector3 way,float size,float alpha){
        var look=looks[(int)kind];
        var side=Vector3.Cross(ahead,way).normalized*size;
        var nock=tip-way*(length*size);
        // A soft dark edge keeps a bright arrow readable on the sunlit road, a violet one the black arrow at night.
        var edge=kind==Barb.Black?violet:kind==Barb.Blood?bloodDark:outline;
        Band(nock-way*.1f,tip+way*.12f,side*.27f,side*.27f,edge,edge,(kind==Barb.Black?.7f:.6f)*alpha,(kind==Barb.Black?.7f:.6f)*alpha,true);
        Band(nock,tip-way*(.35f*size),side*.058f,side*.058f,look.shaft,look.shaft,alpha,alpha,false);
        // Two vanes, swept back.
        for(int s=-1;s<=1;s+=2){
            var a=nock+way*(.66f*size);var b=nock+way*(.10f*size);
            Face(a+side*(s*.05f),a-way*(.16f*size)+side*(s*.21f),b+side*(s*.05f),b-way*(.20f*size)+side*(s*.21f),look.feather,alpha);
        }
        // The broadhead: a lit half and a darker one.
        var neck=tip-way*(.52f*size);var barb=tip-way*(.66f*size);
        Face(tip,neck,barb+side*.21f,neck,look.head,alpha);
        Face(tip,neck,barb-side*.21f,neck,Color.Lerp(look.head,look.shaft,.45f),alpha);
    }

    // ---- What it leaves in the air, from a to b of its way ----
    void Trail(Barb kind,Vector3 from,Vector3 to,float arc,float a,float b,float strength,int seed){
        if(b-a<.004f)return;
        for(int i=0;i<steps;i++)path[i]=Curve(from,to,arc,Lerp(a,b,i/(steps-1f)));
        switch(kind){
            case Barb.Wood:
                Ribbon(.06f,.24f,new(1,.95f,.84f),0,.80f*strength);break;
            case Barb.Silver:
                Ribbon(.10f,.42f,steel,0,.70f*strength);Ribbon(.02f,.13f,shine,0,strength);
                for(int i=0;i<4;i++){
                    float r=(i+.5f)/4,blink=calm?.5f:.5f+.5f*Sin(clock*31+i*2.1f+seed);
                    Star(Along(r),.42f*r*blink,shine,strength*blink,.2f+i);
                }
                break;
            case Barb.Gold:
                Ribbon(.16f,.78f,goldDeep,0,.72f*strength);Ribbon(.05f,.27f,goldLight,0,.95f*strength);
                // Gold dust sinks out of the trail.
                for(int i=0;i<(calm?4:9);i++){
                    float r=Repeat(i*.618f+seed*.37f,1),old=1-r;
                    var p=Along(r)+Vector3.down*(1.5f*old*old)+right*(.38f*Sin(i*2.4f+seed)*old);
                    Star(p,.30f*(1-.55f*old),goldLight,strength*(1-.5f*old),i);
                }
                break;
            case Barb.Blood:
                Ribbon(.12f,.72f,bloodDark,0,.60f*strength,.16f,11,-15,seed);
                Ribbon(.05f,.42f,blood,.1f,.95f*strength,.16f,11,-15,seed);
                Ribbon(.0f,.10f,bloodWet,0,.8f*strength,.16f,11,-15,seed);
                for(int i=0;i<(calm?3:7);i++){
                    float r=Repeat(i*.618f+seed*.21f,1),old=1-r;
                    Drop(Along(r)+Vector3.down*(2.6f*old*old+.1f),.13f+.06f*Hash(i+seed),strength*Clamp01(1.5f-old));
                }
                break;
            case Barb.Fire:
                Ribbon(1.15f,.35f,smoke,.0f,.42f*strength,.14f,7,-9,seed);
                Ribbon(.10f,1.05f,flameRed,0,.80f*strength,.10f,10,-24,seed);
                Ribbon(.03f,.62f,flame,0,.95f*strength,.08f,10,-24,seed);
                Ribbon(0,.27f,flameCore,0,strength);
                for(int i=0;i<(calm?3:8);i++){
                    float r=Repeat(i*.618f+seed*.29f-(calm?0:clock*1.7f),1),old=1-r;
                    var p=Along(r)+up*((.25f+.9f*old)*(.3f+.7f*Hash(i+seed)))+right*(.45f*Sin(i*2.4f+clock*9)*old);
                    if(i%2==0)Disc(p,.38f*r+.08f,Color.Lerp(flameRed,flame,r),.75f*strength*r);
                    Disc(p,.09f,flameCore,strength*r);
                }
                break;
            case Barb.Black:
                Ribbon(.35f,1.05f,night,0,.86f*strength);
                // Two strands wind about each other.
                for(int s=-1;s<=1;s+=2){
                    Ribbon(.05f,.20f,violet,0,.9f*strength,.36f*s,9,calm?0:-26,seed);
                    Ribbon(0,.07f,violetLight,0,strength,.36f*s,9,calm?0:-26,seed);
                }
                break;
            default:
                Ribbon(.05f,.42f,flame,0,.65f*strength);Ribbon(0,.17f,flameCore,.1f,strength);break;
        }
    }

    // ---- Where it strikes ----
    void Strike(Spot s,float age){
        float whole=s.kind==Barb.Fire?burnTime:hitTime,t=age/whole,left=1-t,size=s.mark==Mark.Miss?.6f:1;
        float quick=Clamp01(1-age/.16f);
        int n=calm?4:9;
        switch(s.kind){
            case Barb.Wood:
                Disc(s.at,(.4f+.8f*t)*size,new(.86f,.76f,.60f),.5f*left);
                for(int i=0;i<n-3;i++)Spark(Thrown(s,i,age,3.4f,9),Spray(s,i),.30f*size,.055f,looks[0].shaft,left);
                break;
            case Barb.Silver:
                Disc(s.at,.95f*size,steel,.65f*quick);
                Star(s.at,(calm?.9f:1.4f)*size*Sqrt(left),shine,left,.2f);
                for(int i=0;i<n;i++)Spark(s.at+Spray(s,i)*(1.6f*size*Sqrt(t)),Spray(s,i),.50f*left*size,.075f,i%2==0?shine:steel,left);
                break;
            case Barb.Gold:
                Disc(s.at,1.25f*size,goldDeep,.7f*quick);
                Ring(s.at,(.25f+1.05f*Sqrt(t))*size,.22f*left,goldDeep,goldLight,left);
                for(int i=0;i<n;i++)Star(Thrown(s,i,age,3.6f,7),.40f*left*size,goldLight,left,i);
                break;
            case Barb.Blood:
                Disc(s.at,(.5f+.6f*Sqrt(t))*size,bloodDark,.75f*left);Disc(s.at,.75f*size,blood,.95f*quick);
                for(int i=0;i<n+2;i++)Drop(Thrown(s,i,age,4.4f,13),(.16f+.12f*Hash(i+s.seed))*size*(1-.4f*t),Clamp01(left*2));
                break;
            case Barb.Fire:
                Disc(s.at,1.9f*size,flame,.75f*quick);
                for(int i=0;i<3;i++)Disc(s.at+up*((.8f+1.5f*t)*size)+right*(.4f*Sin(i*2.1f+s.seed)),(.4f+.75f*t)*size,smoke,.26f*Sin(PI*t));
                Tongues(s.at-up*.2f,up,size*(1.15f-.55f*t),left,s.seed);
                for(int i=0;i<n;i++)Disc(s.at+Spray(s,i)*(1.7f*size*Sqrt(t))+up*(1.5f*t),.10f*left+.03f,i%2==0?flameCore:flame,left);
                break;
            case Barb.Black:
                // It draws the light in before it lets go.
                Disc(s.at,1.15f*size*Sin(PI*Sqrt(t)),night,.90f*left);
                Ring(s.at,Lerp(1.25f,.12f,Sqrt(t))*size,.20f*left+.04f,violet,violetLight,.85f*left);
                for(int i=0;i<n;i++)Spark(s.at+Spray(s,i)*(Lerp(1.5f,.2f,t)*size),Spray(s,i),.36f*size,.065f,violetLight,Sin(PI*Clamp01(t+.15f)));
                break;
            default:
                Disc(s.at,.7f*size,flame,.8f*quick);
                for(int i=0;i<n-2;i++)Spark(s.at+Spray(s,i)*(1.3f*size*Sqrt(t)),Spray(s,i),.40f*left,.06f,flameCore,left);
                break;
        }
    }
    void Flash(Spot s,float age){
        var way=(s.from-s.at).normalized;
        float quick=Clamp01(1-age/.09f),t=age/burnTime;
        for(int i=0;i<3;i++)Disc(s.at+way*(.3f+.35f*i+.5f*Sqrt(t))+Vector3.up*(.7f*t),.28f+.55f*Sqrt(t)+.08f*i,new(.86f,.85f,.83f),.42f*(1-t)*(1-t));
        if(quick<=0)return;
        Disc(s.at+way*.2f,.85f,flame,.8f*quick);Disc(s.at+way*.2f,.36f,flameCore,quick);
        Spark(s.at+way*.55f,way,.8f,.16f,flameCore,quick);
    }
    void Tongues(Vector3 root,Vector3 way,float size,float strength,int seed){
        for(int i=0;i<5;i++){
            float beat=calm?.6f:.5f+.5f*Sin(clock*(19+3*i)+i*1.9f+seed),x=(i-2)*.24f;
            var foot=root+right*(x*size);var top=foot+way*((1.0f+.75f*beat-Abs(x)*1.1f)*size)+right*(.18f*Sin(clock*13+i+seed)*size);
            Band(foot,top,right*(.42f*size),right*(.05f*size),flameRed,flameRed,.80f*strength,.15f*strength,true);
            Band(foot,Vector3.Lerp(foot,top,.72f),right*(.24f*size),right*(.03f*size),flame,flameCore,.95f*strength,.3f*strength,true);
        }
        Disc(root+way*(.2f*size),.45f*size,flameCore,.75f*strength);
    }

    // ---- Pieces ----
    static float Hash(int n){float f=Sin(n*12.9898f)*43758.547f;return f-Floor(f);}
    Vector3 Spray(Spot s,int i){float a=i*2.4f+s.seed*.7f;return right*Cos(a)+up*Sin(a);}
    Vector3 Thrown(Spot s,int i,float age,float speed,float fall){
        var way=Spray(s,i)*(.45f+.55f*Hash(i*3+s.seed));
        return s.at+(way+up*.45f)*(speed*age)+Vector3.down*(.5f*fall*age*age);
    }
    Vector3 Along(float r){float f=Clamp01(r)*(steps-1);int i=Min(steps-2,(int)f);return Vector3.Lerp(path[i],path[i+1],f-i);}
    // A soft band along the path that may sway from side to side; wide and alpha from its tail to its head.
    void Ribbon(float wideTail,float wideHead,Color c,float tail,float head,float sway=0,float waves=0,float speed=0,int seed=0){
        Vector3 before=default,sideBefore=default;float alphaBefore=0;
        for(int i=0;i<steps;i++){
            float r=i/(steps-1f);
            var way=path[Min(steps-1,i+1)]-path[Max(0,i-1)];
            var side=Vector3.Cross(ahead,way).normalized;
            var at=path[i]+side*(sway*(1-r)*Sin(r*waves+(calm?0:clock*speed)+seed));
            side*=.5f*Lerp(wideTail,wideHead,r);
            float alpha=Lerp(tail,head,r);
            if(i>0){
                Point(before-sideBefore,0,.5f,c,alphaBefore);Point(before+sideBefore,1,.5f,c,alphaBefore);
                Point(at-side,0,.5f,c,alpha);Point(at+side,1,.5f,c,alpha);Close();
            }
            before=at;sideBefore=side;alphaBefore=alpha;
        }
    }
    void Band(Vector3 a,Vector3 b,Vector3 sideA,Vector3 sideB,Color ca,Color cb,float alphaA,float alphaB,bool soft){
        float l=soft?0:.5f;
        Point(a-sideA,l,.5f,ca,alphaA);Point(a+sideA,1-l,.5f,ca,alphaA);Point(b-sideB,l,.5f,cb,alphaB);Point(b+sideB,1-l,.5f,cb,alphaB);Close();
    }
    void Face(Vector3 a,Vector3 b,Vector3 c,Vector3 d,Color tint,float alpha){
        Point(a,.5f,.5f,tint,alpha);Point(b,.5f,.5f,tint,alpha);Point(c,.5f,.5f,tint,alpha);Point(d,.5f,.5f,tint,alpha);Close();
    }
    void Disc(Vector3 at,float r,Color c,float alpha){
        if(r<=.01f||alpha<=.01f)return;
        Point(at-right*r-up*r,0,0,c,alpha);Point(at+right*r-up*r,1,0,c,alpha);Point(at-right*r+up*r,0,1,c,alpha);Point(at+right*r+up*r,1,1,c,alpha);Close();
    }
    void Spark(Vector3 at,Vector3 way,float half,float wide,Color c,float alpha){
        if(half<=.01f||alpha<=.01f)return;
        var side=Vector3.Cross(ahead,way).normalized*wide;
        Face(at-way*half,at-side,at+side,at+way*half,c,alpha);
    }
    void Star(Vector3 at,float r,Color c,float alpha,float turn){
        if(r<=.02f)return;
        var a=right*Cos(turn)+up*Sin(turn);
        Spark(at,a,r,r*.13f,c,alpha);Spark(at,Vector3.Cross(ahead,a),r,r*.13f,c,alpha);
        Disc(at,r*.42f,c,.8f*alpha);
    }
    void Drop(Vector3 at,float r,float alpha){
        Face(at+up*(r*2.1f),at-right*r,at+right*r,at-up*r,blood,alpha);
        Disc(at+up*(r*.3f)-right*(r*.25f),r*.5f,bloodWet,alpha);
    }
    void Ring(Vector3 at,float r,float wide,Color outer,Color inner,float alpha){
        if(wide<=.01f||alpha<=.01f)return;
        const int n=20;
        for(int i=0;i<n;i++){
            float a=i*2*PI/n,b=(i+1)*2*PI/n;
            var p=right*Cos(a)+up*Sin(a);var q=right*Cos(b)+up*Sin(b);
            Point(at+p*(r-wide),0,.5f,inner,alpha);Point(at+p*(r+wide),1,.5f,outer,alpha);
            Point(at+q*(r-wide),0,.5f,inner,alpha);Point(at+q*(r+wide),1,.5f,outer,alpha);Close();
        }
    }
    // Plume.shader fades from the middle of the uv square to its edge.
    void Point(Vector3 p,float x,float y,Color c,float alpha){c.a=Clamp01(alpha);v.Add(p);uv.Add(new Vector2(x,y));ink.Add(c);}
    void Close(){int a=v.Count-4;tri.Add(a);tri.Add(a+1);tri.Add(a+2);tri.Add(a+2);tri.Add(a+1);tri.Add(a+3);}
}

public partial class Siege {
    ArrowEffects quiver;
    float gainedAt=-9;
    const float gainWave=.045f; // seconds a new kind of arrow takes for each metre along the wall
    static Barb BarbOf(int tier)=>tier>=11?Barb.Ball:tier>=9?Barb.Black:tier>=7?Barb.Fire:tier>=5?Barb.Blood:tier>=3?Barb.Gold:tier>=1?Barb.Silver:Barb.Wood;
    void Better(int before){if(BarbOf(before)!=BarbOf(tier))gainedAt=clock;}
    void Struck(Arrow a){
        if(a.rifle!=null)return;
        quiver?.Hit(a.barb,a.origin,a.End(1),a.arc,clock,a.lost>=0,a.seed);
    }
    void DrawArrows(){
        // The entrance of a hero stops the battle; arrows would hang in the air.
        if(CastHolds||mode==Mode.Ready){quiver?.Wipe();return;}
        quiver??=new ArrowEffects(world.Soft);
        quiver.Begin(world.camera,clock,ReducedMotion);
        foreach(var a in arrows){
            if(a.rifle!=null)continue; // bullets of the squad have tracers of their own
            float u=(clock-a.start)/a.time;
            if(u>=0)quiver.Fly(a.barb,a.origin,a.End(Min(1,u)),a.arc,Min(1,u),a.seed);
            else quiver.Charge(a.barb,a.origin+Vector3.up*.45f+(a.to-a.origin).normalized*.8f,Clamp01(1+(clock-a.start)/.22f));
        }
        if(clock-gainedAt<5){
            float middle=Frame.At(570,1221).x;
            for(int i=0;i<posts.Count;i++){
                var p=posts[i].a.root.position;
                quiver.Gain(BarbOf(tier),p+Vector3.up*2.1f,clock-gainedAt-Abs(p.x-middle)*gainWave,i);
            }
        }
        quiver.End();
    }
}
