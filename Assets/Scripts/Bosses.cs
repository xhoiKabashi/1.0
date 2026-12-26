using UnityEngine;
using static UnityEngine.Mathf;

// Every seventh wave something great leads the attack: a giant commander, an iron ram, a siege tower. It comes
// alone, the army queues behind it, it has an entrance of its own (Director.cs) and a bar on the HUD
// (BattleHud.cs). Neither terror nor blows push it back.
public partial class Siege {
    static readonly Kind[] greats={
        new(){role="Chief",title="Komandanti Gjigant",great=true,size=3.05f,pace=.70f,blow=2.1f,rest=2.5f,wind=.62f,girth=1.7f,tail=5.6f,crown=9.2f},
        new(){role="Ram",title="Dashi i Hekurt",great=true,size=1,pace=.62f,blow=2.6f,rest=3f,wind=.36f,girth=3.5f,tail=7.4f,crown=6.0f},
        new(){role="Tower",title="Kulla e Rrethimit",great=true,size=1,pace=.55f,blow=1.5f,rest=2.3f,girth=2.7f,tail=6.2f,crown=10.8f}
    };
    const int greatEvery=7,lastWave=21;
    bool Story=>!drill&&!armyReview;         // the reviews and older checks fight plain waves
    bool GreatWave=>Story&&wave%greatEvery==0;
    Kind Great=>greats[(wave/greatEvery-1)%greats.Length];
    Fighter great;                            // the one on the road, or null
    float greatShown=-1;                      // what the bar shows
    float greatSpot;                          // where it has its entrance
    // As strong as the defence it meets, so that it stands about half a minute whatever the gifts.
    int GreatHealth=>RoundToInt(100*mult[tier]*(66+6*(wave/greatEvery))*(tier>=4?1.25f:1));
    // No single blow may take more than a slice of it, or a hero would fell it in two.
    int Slice(Fighter e,int amount,bool sword,Lancer lancer,bool hush)=>
        !e.kind.great?amount:Min(amount,Max(1,CeilToInt(e.total*(sword?.06f:lancer!=null?.03f:hush?.014f:.05f))));

    void GreatTick(Fighter e){
        e.terror=e.recoil=0;
        if(greatSpot>0&&e.t>=greatSpot){greatSpot=0;Enter(Cast.Boss);}
        // The road trembles under it.
        if(e.step>.5f){
            float was=e.trodden;e.trodden+=dt;const float pace=.62f;
            if(Floor(was/pace)<Floor(e.trodden/pace)){
                impactShake=Max(impactShake,.20f);
                var side=e.a.root.right*(Floor(e.trodden/pace)%2==0?1.1f:-1.1f);
                for(int j=0;j<4;j++)Puff(e.position+side+Vector3.up*.15f,new Vector3(Sin(j*1.6f)*1.6f,.9f,Cos(j*1.6f)*1.6f),1.9f);
                Play(AudioCue.Footstep,.8f);
            }
        }
        var engine=e.a.engine;
        if(engine==null)return;
        engine.work=e.kind.rest<=0?0:Clamp01(e.attack/e.kind.rest);
        if(engine.ram||mode!=Mode.March)return;
        // The tower: once it stands at the wall its bridge falls, and its men shoot on the way there.
        engine.bridge=MoveTowards(engine.bridge,e.t>=Stop(e)-.05f?1:0,dt*1.4f);
        if(e.t<route.length-19)return;
        float before=e.shot;e.shot+=dt;const float reload=.72f;
        if(Floor(before/reload)==Floor(e.shot/reload))return;
        int shot=(int)(e.shot/reload);shotsFired++;
        var target=posts[(shot*7+3)%posts.Count].a.root.position+Vector3.up*.9f;
        bombs.Add(new Bomb{root=world.Part("Bolt",null),from=engine.Muzzle(shot),to=target,born=clock,power=Blow(e)*.10f,bolt=true});
        Play(AudioCue.BowRelease,.45f);
    }
    // Where it stands when it is at work on the gate, and the last place for whoever comes behind it.
    float Stop(Fighter e)=>route.length-1.09f-e.kind.girth;
    float Behind(Fighter e)=>e.t-(e.kind.great?e.kind.tail:e.boss?4.4f:3.24f);
    void GreatBlow(Fighter e){
        if(e.a.engine is {ram:false} tower){
            bombs.Add(new Bomb{root=world.Part("DroneBomb",null),from=tower.Top,to=GateFront,born=clock,power=Blow(e)});
            return;
        }
        Strike(Blow(e));impactShake=1;
        var at=GateFront;at.z-=.6f;
        for(int j=0;j<10;j++)Puff(at,new Vector3(Sin(j*2.4f)*3.4f,1.4f+Cos(j*1.7f)*1.4f,-1.2f+Cos(j*2.1f)),2.7f);
        Play(AudioCue.ThunderSlam,.7f);
    }
    // The end of it: fire, planks, and everything in the picture feels it.
    struct Ruin {public Transform root;public Vector3 at;public Quaternion turn;public float time,lean;public int fires;}
    readonly System.Collections.Generic.List<Ruin> ruins=new();
    void Topple(Fighter e){
        great=null;greatFell=clock;greatStood=Behind(e);
        var at=e.position;
        Blast(at+Vector3.up*2.6f,1.35f);Blast(at+Vector3.up*.6f+e.a.root.forward*1.6f);
        impactShake=1;holdTime=ReducedMotion?.03f:.10f;
        Play(AudioCue.GateCollapse,.8f);Play(AudioCue.CrowdCheer,.7f);
        foreach(var p in posts)p.a.Cheer(1);
        HudNotice(e.kind.title+" ra!",false,3.2f);
        if(e.a.engine==null)return;
        for(int i=0;i<2;i++){
            var man=e.a.engine.Release(i);
            Lay(man,(at-man.root.position+Vector3.back*9).normalized*-1,Fall.Thrown,i==0,i*20-10);
        }
        ruins.Add(new Ruin{root=e.a.root,at=at,turn=e.a.root.rotation,time=clock,lean=e.a.engine.ram?-14:-24});
    }
    float greatFell=-99,greatStood;
    void UpdateRuins(){
        const float sink=2.6f;
        for(int i=ruins.Count-1;i>=0;i--){
            var r=ruins[i];float age=clock-r.time,u=Clamp01(age/sink);
            float fall=u*u;
            r.root.SetPositionAndRotation(r.at+Vector3.down*(8.6f*fall*u),r.turn*Quaternion.Euler(-6*fall,0,r.lean*SmoothStep(0,1,u*1.3f)));
            int fires=(int)(age/.13f);
            if(fires>r.fires){
                r.fires=fires;ruins[i]=r;
                float a=fires*2.4f;var spot=r.at+new Vector3(1.5f*Sin(a),.5f+3.4f*(1-u)*Abs(Sin(fires*1.3f)),2.2f*Cos(a));
                Puff(spot,new Vector3(Sin(a)*.6f,3.4f,.3f),2.5f,flame);Puff(spot+Vector3.up*.8f,Vector3.up*2.6f,3.1f,soot);
                if(fires%4==1)Scatter(spot);
            }
            if(age<sink)continue;
            world.Scorch(r.at,2.6f);Destroy(r.root.gameObject);ruins.RemoveAt(i);
        }
    }
    void ClearRuins(){foreach(var r in ruins)Destroy(r.root.gameObject);ruins.Clear();great=null;greatShown=-1;greatSpot=0;}
}
