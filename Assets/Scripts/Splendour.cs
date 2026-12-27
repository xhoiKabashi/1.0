using System.Collections.Generic;
using UnityEngine;
using UnityEngine.Rendering;
using static UnityEngine.Mathf;

// The castle grows with every few waves it holds out: shields and flags, a new roof and a gilded arch, eagles
// at the bridge, red spires on the keep and at last the golden double eagle over the gate. The pieces are the Rise
// parts of Art/Works.py, already in their places. When the gate is losing, it burns.
public sealed partial class Valley {
    static readonly int[] riseAfter={3,7,11,15,19};
    public static int StageAfter(int waves){int n=0;foreach(int w in riseAfter)if(waves>=w)n++;return n;}
    readonly Transform[] rises=new Transform[5],poles=new Transform[6];
    Mesh cloth;Vector3[] flat,weave;const float clothWide=3.5f,clothHigh=2.5f;
    // The gate towers, the outer towers and the ridge of the long roof.
    static readonly (Vector3 at,float size,float yaw)[] poleAt={
        (new(-3.1f,6.9f,3.1f),1,0),(new(4.6f,6.9f,3.1f),1,0),(new(-12.9f,6.8f,3.9f),.95f,0),(new(11.2f,6.8f,3.9f),.95f,0),
        (new(-7.4f,11.8f,17),1.05f,0),(new(4.2f,11.8f,17),1.05f,0)};
    void Raise(){
        var built=new Material(enamel);built.SetFloat("_Surface",0); // weathered and snowed on like the rest of the castle
        for(int i=0;i<rises.Length;i++){
            rises[i]=Part("Rise"+i,null);rises[i].GetComponent<MeshRenderer>().sharedMaterial=built;rises[i].gameObject.SetActive(false);
        }
        // The flag of Albania with the eagle of Skënderbeu's shield, from Art/Flag.py. It hangs flat in the library.
        (cloth,_)=shapes["Flag"];cloth.MarkDynamic();
        flat=cloth.vertices;weave=new Vector3[flat.Length];
        cloth.bounds=new Bounds(new Vector3(clothWide*.5f,0,0),new Vector3(6,5,4));
        for(int i=0;i<poles.Length;i++){
            var p=poles[i]=Part("FlagPole",null);p.localScale=Vector3.one*poleAt[i].size;
            var sheet=Model(cloth,enamel,p);sheet.localPosition=new Vector3(.08f,5.4f-clothHigh*.5f,0);
            p.gameObject.SetActive(false);
        }
    }
    // stage pieces stand; the newest comes down into its place while settled goes from 0 to 1.
    int shownRise=-1;
    public void Grown(int stage,float settled){
        if(shownRise!=stage){shownRise=stage;for(int i=0;i<rises.Length;i++)rises[i].gameObject.SetActive(i<stage);}
        if(stage>0)rises[stage-1].localPosition=Vector3.up*(5*(1-settled)*(1-settled));
    }
    // Where dust and sparks fly when a piece lands.
    static readonly Vector3[][] landing={
        new[]{new Vector3(-9,5.2f,-1.6f),new Vector3(9.5f,5.2f,-1.6f)},new[]{new Vector3(-6,11,15),new Vector3(6,11,15),new Vector3(.83f,4.8f,-1)},
        new[]{new Vector3(-3.7f,2,-2.8f),new Vector3(5.4f,2,-2.8f)},new[]{new Vector3(5.6f,19,19),new Vector3(11.7f,19,19),new Vector3(-13.3f,4,-1.4f),new Vector3(14,4,-1.4f)},
        new[]{new Vector3(.83f,6,-1.4f)}};
    public Vector3[] Landing(int stage)=>landing[Clamp(stage-1,0,landing.Length-1)];
    float hoisted=-1;
    // The flags of victory: 0 they are gone, 1 at the top of their poles.
    public void Hoist(float u){
        if(u==hoisted)return;hoisted=u;
        for(int i=0;i<poles.Length;i++){
            float k=SmoothStep(0,1,Clamp01(u*2.2f-i*.2f));poles[i].gameObject.SetActive(k>0);
            poles[i].position=poleAt[i].at+Vector3.down*(5.2f*(1-k));
        }
    }
    void Waving(float seconds){
        if(hoisted<=0)return;
        Vector3 P(float u,float v){
            float free=u*u*.6f+u*.4f;
            return new Vector3(u*clothWide*(1-.05f*free),(v-.5f)*clothHigh-.22f*free+.13f*free*Sin(u*7-seconds*5.2f),.30f*free*Sin(u*6.5f-seconds*6+v*.9f));
        }
        // Many points of the eagle lie on the edges of the same patch; each is moved the same way.
        for(int i=0;i<flat.Length;i++){
            var q=flat[i];weave[i]=P(q.x,q.y*clothWide/clothHigh+.5f)+new Vector3(0,0,q.z*clothWide);
        }
        cloth.vertices=weave;
    }
}

public partial class Siege {
    int risen;float risenAt=-9;
    // What the defence has earned so far. The menu shows the castle of the best match on this computer.
    void ShowCastle(){
        bool menu=mode==Mode.Ready;
        int shown=menu?capture||smoke?0:Valley.StageAfter(record):risen;
        world.Grown(shown,menu||ReducedMotion?1:Clamp01((clock-risenAt)/.75f));
    }
    // After a wave has been beaten.
    void GrowCastle(){
        int next=Story?Valley.StageAfter(wave):0;
        if(next<=risen)return;
        risen=next;risenAt=clock;raised=true;
    }
    bool raised;
    void GrowTick(){
        if(!raised||clock<risenAt+.7f)return;
        raised=false;impactShake=Max(impactShake,.45f);Play(AudioCue.GateHit,.7f);Play(AudioCue.Bell,.8f);
        foreach(var at in world.Landing(risen)){
            Scatter(at);
            for(int j=0;j<10;j++)Puff(at,new Vector3(Sin(j*2.4f)*3,1.2f+Cos(j*1.7f),-.8f+Cos(j*2.4f)),2.3f);
        }
    }
    // Fires: two when half the gate is gone, five when a quarter is left, all of them when it has fallen.
    static readonly (Vector3 at,float size)[] fires={
        (new(-8.6f,5.8f,-1.1f),1.6f),(new(10.4f,5.8f,-1.1f),1.6f),(new(-7.2f,11.5f,15.4f),2.1f),(new(3.4f,5.2f,.2f),1.1f),(new(7.6f,11.5f,15.4f),2.1f),
        (new(-12.2f,7.0f,.2f),1.5f),(new(12.9f,7.0f,.2f),1.5f),(new(8.6f,19.4f,21.5f),2.4f)};
    readonly float[] burning=new float[8];
    void Burn(float seconds){
        float life=(float)hp/Max(1,maxHp);
        int n=mode==Mode.Result?fires.Length:mode==Mode.Ready||mode==Mode.Victory?0:life<=.25f?5:life<=.5f?2:0;
        for(int i=0;i<fires.Length;i++){
            burning[i]=mode==Mode.Ready?0:MoveTowards(burning[i],i<n?1:0,seconds*(i<n?.8f:1.6f));
            world.Blaze(fires[i].at,fires[i].size,burning[i],viewTime,i*17);
        }
    }

    // The light a hero brings: gold for Skënderbeu, red for the gunmen, ember for the hound. Strong while he
    // makes his entrance and the first moments after, then a soft shine that keeps him findable in the crowd.
    static readonly Color goldLight=new(1,.70f,.26f),redLight=new(1,.27f,.18f),emberLight=new(1,.46f,.14f);
    float heroGlow;Color heroTint=goldLight;Vector3 heroSpot;
    void HeroLight(float seconds){
        var hero=eagle!=null?eagle.root:shooter!=null?shooter.root:qeni?.root;
        float wanted=0;
        if(hero!=null&&mode!=Mode.Result){
            heroTint=eagle!=null?goldLight:shooter!=null?redLight:emberLight;heroSpot=hero.position;
            bool enters=CastHolds&&cast!=Cast.Boss;
            wanted=enters?1:viewTime-castEnd<3.2f?.9f:.55f;
        }
        heroGlow=MoveTowards(heroGlow,wanted,seconds*(wanted>heroGlow?2.6f:.7f));
        float beat=1+.06f*Sin(viewTime*6);
        if(burstGlow>heroGlow)world.Glow(burstSpot,burstTint,burstGlow);
        else world.Glow(heroSpot+Vector3.up*3.2f+Vector3.back*.8f,heroTint,1.15f*heroGlow*beat);
        if(heroGlow>.45f&&!ReducedMotion){
            // Sparks rise around him.
            float k=(heroGlow-.45f)/.55f;
            for(int i=0;i<16;i++){
                float u=Repeat(viewTime*(.45f+.02f*i)+i*.37f,1),a=i*2.4f+viewTime*.8f;
                world.Spark(heroSpot+new Vector3(Cos(a)*(1.7f-.6f*u),.2f+5.4f*u,Sin(a)*(1.7f-.6f*u)),.11f,.17f,new Color(heroTint.r,heroTint.g*1.25f,heroTint.b*1.5f,k*Sin(PI*u)));
            }
        }
    }
}
