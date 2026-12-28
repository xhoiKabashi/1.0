using System.Collections.Generic;
using UnityEngine;
using static UnityEngine.Mathf;

// Skuadra e Lirisë: five UÇK soldiers who jump down from the wall, fire bursts from behind sandbags
// on both sides of the bridge, and leave in smoke. Art/Hero/UckSculpt.py makes them and
// Art/Landing.py the two landings they stand on. Both lie in the moat, so no enemy reaches them,
// and all but their boots are above y 1150, where the TikTok chat begins.
public sealed partial class Valley {
    void Landings(){Part("LandingWest",null);Part("LandingEast",null);}
}

public partial class Siege {
    sealed class Rifle {
        public Actor a;public Vector3 place;public float born,shot=-9,aim;public bool ducks;
    }
    const float salvo=1.62f,leap=.45f,round=.07f;
    const int perBurst=3;
    static readonly string[] fighters={"UckRecon","UckLeader","UckRifleman","UckVeteran","UckScout"};
    static readonly Vector3[] stands={new(-8.75f,.12f,-1.98f),new(-6.95f,.12f,-1.92f),new(-5.0f,.12f,-1.98f),new(7.45f,.12f,-1.98f),new(9.55f,.12f,-1.94f)};
    readonly List<Rifle> squad=new();
    float squadEnd,squadNext;int salvos;
    void RetireSquad(){foreach(var s in squad)Destroy(s.a.root.gameObject);squad.Clear();}
    void Deploy(){
        Play(AudioCue.Squad);
        RetireSquad();squadDue=false;squadEnd=clock+12.2f;salvos=0;squadNext=clock+1.05f; // time for seven salvos
        for(int i=0;i<fighters.Length;i++){
            var s=new Rifle{a=new Actor(world,fighters[i],1.12f),place=stands[i],born=clock+i*.08f};
            s.a.root.rotation=Quaternion.Euler(0,180,0);squad.Add(s);Land(s);
        }
    }
    // From the top of the wall to his place behind the sandbags.
    void Land(Rifle s){
        float u=ReducedMotion?1:Clamp01((clock-s.born)/leap);
        s.a.root.position=s.place+new Vector3(0,(1-u)*(5.6f+7.8f*u),1.0f*(1-u));
    }
    void Skirmish(){
        if(squad.Count==0)return;
        if(clock>squadEnd){
            foreach(var s in squad)for(int j=0;j<5;j++)
                Puff(s.place+Vector3.up*(.3f+.45f*j),new Vector3(.7f*Sin(j*2.4f),.5f,.4f*Cos(j*2.4f)),2.3f,new Color(.80f,.80f,.78f));
            RetireSquad();return;
        }
        var first=Target();
        if(clock>=squadNext&&first!=null){
            squadNext=clock+salvo;salvos++;
            for(int i=0;i<squad.Count;i++){
                var s=squad[i];var f=Target(i%3);s.shot=clock+i*.09f;s.ducks=(salvos+i)%3==0;
                Face(s,f,1);
                // One hit for the whole burst; the other rounds are only seen and heard.
                Loose(new Arrow{f=f,rifle=s,deed=squadDeed,origin=s.a.root.position+Vector3.up*1.6f,start=s.shot,time=.19f,dmg=Hurt(f,110*mult[tier])});
            }
        }
        for(int i=0;i<squad.Count;i++){
            var s=squad[i];float was=clock-dt-s.born-leap;
            Land(s);
            if(was<0&&was+dt>=0)for(int j=0;j<4;j++)Puff(s.place,new Vector3(Sin(j*2.4f),.5f,Cos(j*2.4f)),1.1f);
            // The rifle stays at the shoulder while there is somebody to shoot at.
            // In turns they go down behind the sandbags and change the magazine.
            bool up=was>.3f&&(first!=null||clock<s.shot+.4f)&&!(s.ducks&&clock>s.shot+.35f&&clock<s.shot+salvo-.3f);
            s.aim=MoveTowards(s.aim,up?1:0,dt*(up?4:2));
            if(up&&first!=null&&clock>s.shot+.4f)Face(s,Target(i%3),1-Exp(-dt*5));
        }
    }
    void Face(Rifle s,Fighter f,float share){
        var way=f.position-s.a.root.position;way.y=0;
        if(way.sqrMagnitude>.01f)s.a.root.rotation=Quaternion.Slerp(s.a.root.rotation,Quaternion.LookRotation(way),share);
    }
    // The rounds of a burst that leave the barrel in this tick.
    void Crack(Arrow a){
        if(!a.rifle.a.root)return; // he has left while his bullet is still on its way
        for(int k=0;k<perBurst;k++){
            float at=a.start+k*round;
            if(clock<at||clock-dt>=at)continue;
            var from=a.rifle.a.Muzzle;var to=a.to+Vector3.up*(.25f*(k-1)-.44f);
            wake??=new EagleEffects();wake.Shot(from,to,clock,false,ReducedMotion);
            Play(AudioCue.Burst,.26f);
            if(k==0)Puff(from,(to-from).normalized*1.2f+Vector3.up*.9f,.6f);
        }
    }
    void PoseSquad(){
        foreach(var s in squad){
            // Every round is a small dip, which ArmsMan answers with a kick of the rifle.
            float down=clock-s.born-leap,air=1+down/leap; // since he touched the ground; 0 to 1 through the jump
            float bend=down<0?.3f*Clamp01(air*4):down<.07f?Lerp(.3f,1,down/.07f):1-SmoothStep(0,1,(down-.07f)/.42f);
            float away=clock-s.shot-.35f,span=salvo-.65f;
            if(s.ducks&&away>0&&away<span+.25f)bend=Max(bend,.8f*Min(SmoothStep(0,1,away/.22f),1-SmoothStep(0,1,(away-span+.12f)/.35f)));
            s.a.Brace(bend,ReducedMotion||down>=0?0:Clamp01(Min(air*5,(.92f-air)*5)),s.ducks?Clamp01((away-.12f)/(span-.12f)):0);
            float t=clock-s.shot,dip=t>=0&&t<perBurst*round?.06f*(1-Repeat(t,round)/round):0;
            s.a.Pose(0,0,s.aim*(1-dip),0,clock);
        }
    }
}
