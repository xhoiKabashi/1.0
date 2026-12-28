using System.Collections.Generic;
using UnityEngine;
using UnityEngine.Rendering;
using static UnityEngine.Mathf;

// What a battle leaves on the road: footprints that fade, burnt ground, arrows, and gear that lies at the kerb,
// outside the three lanes. Everything has a fixed number of places; the oldest gives way.
public sealed partial class Valley {
    const int prints=400,burns=14,stuck=26,gear=15;
    const float printLife=9;
    struct Stain{public Vector3 at,along;public float wide,age,life;public Color ink;}
    readonly Stain[] stains=new Stain[prints+burns];
    int nextPrint,nextBurn,nextArrow,nextGear;
    float redraw;bool stained;
    Mesh ground;Vector3[] groundAt;Color32[] groundInk;
    readonly Transform[] arrows=new Transform[stuck],pieces=new Transform[gear];
    readonly (Vector3 from,Vector3 to,Quaternion turn,float age)[] tossed=new (Vector3,Vector3,Quaternion,float)[gear];

    static void Stick(Chips c,Vector3 a,Vector3 b,float r,Color32 ink,float end=1){
        var way=(b-a).normalized;var u=Vector3.Cross(way,Abs(way.y)>.8f?Vector3.right:Vector3.up).normalized*r;var w=Vector3.Cross(way,u);
        for(int i=0;i<4;i++){
            Vector3 P(int k)=>(k%4) switch{0=>u,1=>w,2=>-u,_=>-w};
            c.Face(ink,a+P(i),a+P(i+1),b+P(i+1)*end,b+P(i)*end);
        }
    }
    // Shaft and feathers of the arrows that stand in the road, in the order of Barb.
    static readonly (Color32 wood,Color32 vane)[] spent={
        (new(150,108,66,255),new(226,214,190,255)),(new(176,190,206,255),new(150,190,240,255)),(new(214,156,44,255),new(255,196,60,255)),
        (new(110,22,24,255),new(196,24,30,255)),(new(58,40,32,255),new(240,110,24,255)),(new(34,26,46,255),new(130,54,214,255))};
    readonly Mesh[] spentArrows=new Mesh[spent.Length];
    static Mesh ArrowMesh(int kind){
        // Its point is at the origin and it rises along y.
        var c=new Chips();var (wood,vane)=spent[kind];
        Stick(c,new(0,-.1f,0),new(0,1.22f,0),.022f,wood);
        foreach(var d in new[]{Vector3.right,Vector3.forward})
            c.Face(vane,new Vector3(0,.88f,0)-d*.075f,new Vector3(0,.88f,0)+d*.075f,new Vector3(0,1.2f,0)+d*.085f,new Vector3(0,1.2f,0)-d*.085f);
        return c.Bake("Spent arrow");
    }
    static Mesh ShieldMesh(){
        // A round shield with a piece hewn out of it, lying on its back.
        var c=new Chips();const int n=16;const float r=.46f;
        var rim=new Color32(96,98,104,255);
        for(int i=0;i<n;i++){
            float a=i*2*PI/n,b=(i+1)*2*PI/n;if(i==3||i==4)continue;
            Vector3 p=new(Cos(a),0,Sin(a)),q=new(Cos(b),0,Sin(b));
            var wood=i%4<2?new Color32(126,84,52,255):new Color32(108,70,43,255);
            c.Face(wood,Vector3.up*.13f,q*(r*.88f)+Vector3.up*.07f,p*(r*.88f)+Vector3.up*.07f);
            c.Face(rim,p*(r*.88f)+Vector3.up*.08f,q*(r*.88f)+Vector3.up*.08f,q*r+Vector3.up*.03f,p*r+Vector3.up*.03f);
        }
        for(int i=0;i<8;i++){
            float a=i*PI/4,b=(i+1)*PI/4;
            c.Face(new(150,152,156,255),Vector3.up*.21f,new Vector3(Cos(b)*.11f,.13f,Sin(b)*.11f),new Vector3(Cos(a)*.11f,.13f,Sin(a)*.11f));
        }
        return c.Bake("Broken shield");
    }
    static Mesh SpearMesh(){
        var c=new Chips();
        Stick(c,new(-.85f,.05f,0),new(.12f,.05f,.02f),.03f,new(128,90,56,255));
        Stick(c,new(.26f,.05f,.16f),new(.80f,.05f,.32f),.03f,new(128,90,56,255));
        Stick(c,new(.80f,.05f,.32f),new(1.08f,.05f,.40f),.055f,new(162,166,172,255),.1f);
        return c.Bake("Broken spear");
    }
    static Mesh HelmetMesh(){
        var c=new Chips();const int n=10;
        for(int j=0;j<3;j++)for(int i=0;i<n;i++){
            Vector3 P(int k,int l){float a=k*2*PI/n,h=l*PI/6.4f;return new Vector3(Cos(a)*Cos(h)*.21f,.05f+Sin(h)*.27f,Sin(a)*Cos(h)*.21f);}
            byte g=(byte)(118+j*14);c.Face(new(g,g,(byte)(g+6),255),P(i,j),P(i,j+1),P(i+1,j+1),P(i+1,j));
        }
        return c.Bake("Lost helmet");
    }
    void InitMarks(){
        var solid=new Material(enamel);solid.SetFloat("_Surface",0);
        for(int i=0;i<spent.Length;i++)spentArrows[i]=ArrowMesh(i);
        var kinds=new[]{ShieldMesh(),SpearMesh(),HelmetMesh()};
        for(int i=0;i<stuck;i++){arrows[i]=Model(spentArrows[0],solid);arrows[i].gameObject.SetActive(false);}
        for(int i=0;i<gear;i++){pieces[i]=Model(kinds[i%3],solid);pieces[i].gameObject.SetActive(false);}
        var soft=PlumeMaterial();if(!soft)return;
        soft=new Material(soft){name="Atmosphere motes",renderQueue=2620};
        int count=stains.Length;groundAt=new Vector3[count*4];groundInk=new Color32[count*4];
        var uv=new Vector2[count*4];var tri=new int[count*6];
        for(int i=0;i<count;i++){
            int k=i*4,j=i*6;uv[k]=new(0,0);uv[k+1]=new(1,0);uv[k+2]=new(0,1);uv[k+3]=new(1,1);
            tri[j]=k;tri[j+1]=k+2;tri[j+2]=k+1;tri[j+3]=k+1;tri[j+4]=k+2;tri[j+5]=k+3;
        }
        ground=new Mesh{name="Footprints and burns"};ground.MarkDynamic();
        ground.vertices=groundAt;ground.uv=uv;ground.colors32=groundInk;ground.triangles=tri;ground.bounds=new Bounds(Vector3.zero,Vector3.one*400);
        var view=Model(ground,soft).GetComponent<MeshRenderer>();view.shadowCastingMode=ShadowCastingMode.Off;view.receiveShadows=false;
    }
    void Stained(int i,Stain s){
        if(!ground)return;
        stains[i]=s;stained=true;
        var side=Vector3.Cross(Vector3.up,s.along).normalized*s.wide;int k=i*4;
        groundAt[k]=s.at-side-s.along;groundAt[k+1]=s.at+side-s.along;groundAt[k+2]=s.at-side+s.along;groundAt[k+3]=s.at+side+s.along;
    }
    // A sole and a heel, a little darker than the dry road. In one dark piece they looked like holes in it.
    static readonly Color tread=new(.42f,.33f,.23f,.40f);
    public void Footprint(Vector3 at,Vector3 way,float size){
        at.y=.022f;
        Press(at+way*(.09f*size),way*(.17f*size),.095f*size);
        Press(at-way*(.17f*size),way*(.085f*size),.075f*size);
    }
    void Press(Vector3 at,Vector3 along,float wide){
        Stained(nextPrint,new Stain{at=at,along=along,wide=wide,life=printLife,ink=tread});
        nextPrint=(nextPrint+1)%prints;
    }
    public void Scorch(Vector3 at,float size){
        if(at.z>-1.2f)return; // on the wall or over it
        at.y=at.z>-3.95f?.03f:Ground(at.x,at.z)<.2f?.026f:Ground(at.x,at.z)+.05f;
        Stained(prints+nextBurn,new Stain{at=at,along=new Vector3(.3f,0,1).normalized*size,wide=size*1.15f,life=150,ink=new Color(.085f,.07f,.06f,.74f)});
        nextBurn=(nextBurn+1)%burns;
    }
    public void StickArrow(Vector3 at,Vector3 flight,Barb kind){
        flight.y=0;var t=arrows[nextArrow];nextArrow=(nextArrow+1)%stuck;
        t.GetComponent<MeshFilter>().sharedMesh=spentArrows[Min((int)kind,spent.Length-1)];
        t.gameObject.SetActive(true);
        t.SetPositionAndRotation(at,Quaternion.FromToRotation(Vector3.up,(Vector3.up*1.15f-flight.normalized*.55f).normalized));
    }
    public void Toss(Vector3 from,Vector3 to,int kind,int seed){
        while(nextGear%3!=kind%3)nextGear++;
        int i=nextGear%gear;nextGear++;
        to.y=Max(to.y,.01f);
        tossed[i]=(from,to,Quaternion.Euler(Hash(seed)*14-7,Hash(seed+1)*360,Hash(seed+2)*14-7),0);
        pieces[i].gameObject.SetActive(true);pieces[i].position=from;
    }
    public void ClearMarks(){
        for(int i=0;i<stains.Length;i++)stains[i]=default;stained=true;redraw=0;
        foreach(var t in arrows)t.gameObject.SetActive(false);
        foreach(var t in pieces)t.gameObject.SetActive(false);
    }
    void Settle(float dt){
        for(int i=0;i<gear;i++){
            var k=tossed[i];if(k.age>=.6f||!pieces[i].gameObject.activeSelf)continue;
            k.age=Min(.6f,k.age+dt);tossed[i]=k;float u=k.age/.6f;
            pieces[i].SetPositionAndRotation(Vector3.Lerp(k.from,k.to,u)+Vector3.up*(3.2f*u*(1-u)),k.turn*Quaternion.Euler(0,(1-u)*300,(1-u)*(i%2==0?420:-420)));
        }
        if(!ground)return;
        for(int i=0;i<stains.Length;i++)stains[i].age+=dt;
        redraw-=dt;if(redraw>0&&!stained)return;
        // Eight times a second is enough for something that fades so slowly.
        if(redraw>0)return;
        redraw=.125f;
        for(int i=0;i<stains.Length;i++){
            var s=stains[i];var c=s.ink;c.a*=s.life>0?Clamp01((s.life-s.age)/(s.life*.6f)):0;
            groundInk[i*4]=groundInk[i*4+1]=groundInk[i*4+2]=groundInk[i*4+3]=c;
        }
        if(stained)ground.vertices=groundAt;
        ground.colors32=groundInk;stained=false;
    }
}

public partial class Siege {
    // Every man leaves a print for each step, left and right in turn.
    static readonly Color marchDust=new(1,.93f,.82f,.42f);
    void Tread(Fighter e,float stride){
        if(e.air||stride<=0)return;
        float size=e.a.root.localScale.x;e.trod+=stride;
        if(e.trod<.80f*size)return;
        e.trod=0;e.left=!e.left;
        var way=route.Forward(e.t);var side=Vector3.Cross(Vector3.up,way);
        if(e.position.z<-3.95f)world.Footprint(e.position+side*(e.left?-.15f:.15f)*size,way,size*.86f);
        // Dry earth rises behind a marching army; rain, snow and the bridge give none.
        if(e.left&&e.position.z<-6&&!world.Damp)Puff(e.position-way*.35f+Vector3.up*.1f,Vector3.up*.45f-way*.5f+side*(.3f*Sin(e.number*2.4f+e.t)),.95f*size,marchDust);
    }
    // Some of what he carried rolls to the kerb. An arrow or two went past him.
    void Litter(Fighter e,int n){
        if(e.air)return;
        float t=Min(e.t,route.length-5.2f);var way=route.Forward(t);var side=Vector3.Cross(Vector3.up,way);
        float sign=e.lane!=0?e.lane:n%2==0?1:-1,off=2.98f+.030f*(n*7%10);
        var kerb=route.Point(t)+way*(((n*11)%9-4)*.16f);
        if(n%3!=1)world.Toss(e.position+Vector3.up*1.3f,kerb+side*(sign*off),n/3,n*5);
        else world.StickArrow(kerb+side*(sign*(off-.25f)),way*-1+side*(.25f*sign),BarbOf(tier));
    }
}
