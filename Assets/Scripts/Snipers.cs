using UnityEngine;
using System.Collections.Generic;
using static UnityEngine.Mathf;

// The snipers. In every pause between two waves two or three of them run up to the road, kneel down and shoot
// the viewers on the wall who have been silent for a minute. Whoever writes, likes, follows or sends a gift
// before the shot is spared, and whoever was shot comes back the same way, with his kills. You and the simulated
// defenders are never shot. The numbers are in the Direction asset. Art/Hero/SniperSculpt.py makes the figure.
public partial class Siege {
    sealed class Sniper{
        public Actor a;public Vector3 from,place;public Archer prey;
        public float phase,step,kneel,aim,due,shot=-9;
        public Vector3 at; // where he aims
        public Vector3 verge;public float aside; // where he jumps to when the riders come, and how far he has got
    }
    const float arrive=1.9f,sniperShot=3.8f,betweenShots=.95f,seek=2.6f,manCome=2.7f;
    static readonly Vector3[] nests={new(.2f,0,-22.4f),new(4.6f,0,-21.8f),new(2.2f,0,-24.0f)};
    readonly List<Sniper> snipers=new();
    float sniperAt=-99,sniperEnd=-99;
    int sniperAims,sniperKills;string sniperWho="";bool sniperHit; // whose name the strip shows, and whether he was shot or spared
    float heardFrom=-9999; // when the line to TikTok was last down, on viewTime

    // ---- Who is silent ---------------------------------------------------------------------------------
    // While the line to TikTok is down nobody can be heard, so that time does not count as silence.
    void MindTheLine(){if(liveLine!=null&&liveLine.State!="live")heardFrom=viewTime;}
    float Quiet(Archer p)=>viewTime-(p.id==null?p.seen:Max(p.seen,heardFrom));
    // One rule for the snipers and for a new viewer who needs a place on a full wall; only whoever walks keeps his for now.
    bool Asleep(Archer p)=>p.walkFor<=0&&Silent(p);
    bool Silent(Archer p)=>p!=posts[0]&&!p.simulated&&Quiet(p)>(p.gave>0?Style.giverPatience:Style.patience);
    bool Marked(Archer p)=>Style.useSnipers&&!drill&&Fighting&&Silent(p);
    bool Aimed(Archer p)=>p.lit==Lit.Aimed&&hudNow<p.litEnd;

    // ---- The pause between two waves -------------------------------------------------------------------
    void RetireSnipers(){
        foreach(var s in snipers){if(s.prey!=null)Release(s.prey);Dismiss(s.a);}
        snipers.Clear();sniperEnd=-99;EndFlight();
    }
    void SendSnipers(){
        RetireSnipers();
        if(!Style.useSnipers||drill)return;
        var prey=posts.FindAll(Silent);
        prey.Sort((a,b)=>Quiet(b).CompareTo(Quiet(a)));
        int most=Clamp(Style.mostShot,0,nests.Length);
        if(prey.Count>most)prey.RemoveRange(most,prey.Count-most);
        sniperAims=prey.Count;sniperKills=0;sniperWho="";sniperAt=clock;
        // The one on the left takes the target on the left, so that their red lines do not cross.
        prey.Sort((a,b)=>a.a.root.position.x.CompareTo(b.a.root.position.x));
        for(int i=0;i<Max(2,prey.Count);i++){
            var s=new Sniper{a=new Actor(world,"Sniper",1.3f),place=nests[i],from=nests[i]+new Vector3(i==1?-.6f:i==0?-1.4f:-1f,0,-6.4f),due=clock+sniperShot+i*betweenShots};
            if(i<prey.Count)s.prey=prey[prey.Count==3&&i>0?3-i:i]; // the third one kneels between the others
            s.a.root.SetPositionAndRotation(s.from,Quaternion.LookRotation(s.place-s.from));
            s.verge=Verge(s.place,i==1);s.at=new Vector3(s.place.x,7,1);snipers.Add(s);
        }
        sniperEnd=clock+(prey.Count==0?seek+2.4f:sniperShot+(prey.Count-1)*betweenShots+1.6f);
        timer=sniperEnd-clock+1.8f;
        Log("Snipers: "+prey.Count+" silent of "+viewers+" viewers");
    }
    // The side of the road at a place, clear of the charge.
    Vector3 Verge(Vector3 place,bool right){
        float best=0,near=float.MaxValue;
        for(float t=0;t<route.length;t+=.25f){float d=(route.Point(t)-place).sqrMagnitude;if(d<near){near=d;best=t;}}
        var side=Vector3.Cross(Vector3.up,route.Forward(best));if(side.x>0!=right)side=-side;
        var to=route.Point(best)+side*3.8f;to.y=place.y;return to;
    }
    // Riders before him, or not quite past him yet.
    bool RidersNear(Vector3 place){
        if(charging)foreach(var r in riders)if(r.root.gameObject.activeSelf){
            var way=place-r.root.position;float ahead=Vector3.Dot(way,r.root.forward);
            if(way.sqrMagnitude<(ahead>0?14*14:4*4))return true;
        }
        return false;
    }
    void UpdateSnipers(){
        if(snipers.Count==0)return;
        // While the camera follows a bullet the others wait.
        if(flight!=null){sniperEnd+=dt;timer+=dt;foreach(var s in snipers)s.due+=dt;}
        if(clock>=sniperEnd){
            foreach(var s in snipers)for(int j=0;j<12;j++)
                Puff(s.a.root.position+new Vector3(.5f*Sin(j*2.4f),.2f+.2f*j,.4f*Cos(j*2.4f)),new Vector3(1.1f*Sin(j*2.4f),.4f,.6f*Cos(j*2.4f)),2.7f,new Color(.80f,.88f,1));
            RetireSnipers();return;
        }
        float t=clock-sniperAt;
        for(int i=0;i<snipers.Count;i++){
            var s=snipers[i];var root=s.a.root;
            float u=Clamp01((t-i*.12f)/arrive);var to=Vector3.Lerp(s.from,s.place,u);
            bool flee=RidersNear(root.position),moving=flee?s.aside<1:s.aside>0;
            s.aside=MoveTowards(s.aside,flee?1:0,dt*(flee?1.5f:.7f));to=Vector3.Lerp(to,s.verge,SmoothStep(0,1,s.aside));
            float way=(to-root.position).magnitude;s.phase+=way*2.73f;root.position=to;
            s.step=MoveTowards(s.step,u<1||moving?1:0,dt*8);
            s.kneel=MoveTowards(s.kneel,u>=1&&s.aside<=0?1:0,dt*(flee?6:3));
            s.aim=MoveTowards(s.aim,u>=1?1:0,dt*1.9f);
            // He lets go of whoever wakes up, or is not there any more.
            if(s.prey!=null&&(!posts.Contains(s.prey)||!Silent(s.prey))){
                if(posts.Contains(s.prey)&&!s.prey.simulated)Spared(s.prey);
                s.prey=null;
            }
            if(s.prey!=null&&t>=.9f&&!Aimed(s.prey))Light(s.prey,Lit.Aimed);
            // Without a target he searches the wall from one side to the other.
            var want=s.prey!=null?s.prey.a.root.position+Vector3.up*(1.25f*s.prey.a.root.lossyScale.y):
                clock<s.shot+.7f?s.at:new Vector3(4.6f+(i==0?-1:1)*(3+6.5f*Sin(t*1.5f+i*2)),7.2f+1.6f*Sin(t*1.1f+i),1.2f);
            s.at=Vector3.Lerp(s.at,want,1-Exp(-dt*(s.prey!=null?6:4)));
            var line=s.at-root.position;line.y=0;
            var walk=s.place-s.from;
            root.rotation=Quaternion.Slerp(root.rotation,Quaternion.LookRotation(u<1?walk:line),1-Exp(-dt*9));
            if(s.prey!=null&&clock>=s.due&&s.prey.walkFor<=0){
                if(KillCamDue)Follow(s);
                else{var p=s.prey;s.prey=null;Fire(s,p.a.Chest);wake.Shot(s.a.Muzzle,s.at,clock,true,ReducedMotion);Fell(p,(s.at-s.a.Muzzle).normalized);}
            }
        }
    }
    void Release(Archer p){if(p.lit==Lit.Aimed)p.litEnd=Min(p.litEnd,hudNow);}
    void Spared(Archer p){sniperWho=p.name;sniperHit=false;Release(p);Light(p,Lit.Join);p.a.Cheer(1);}
    void Fire(Sniper s,Vector3 to){
        s.shot=clock;s.at=to;var from=s.a.Muzzle;var way=(to-from).normalized;
        wake??=new EagleEffects();Play(AudioCue.Revolver);
        for(int j=0;j<3;j++)Puff(from,way*(1.5f+j)+Vector3.up*(.4f+.3f*j),.7f);
    }
    // No blood: sparks, dust and splinters of stone, and he falls. A simulated defender takes the place a little later.
    void Fell(Archer p,Vector3 way,bool near=false){
        var body=p.a;var at=body.Chest;
        wake??=new EagleEffects();if(!near)wake.Burst(at,clock);Play(AudioCue.ThunderSlam,.35f);
        for(int j=0;j<6;j++)Puff(at,new Vector3(1.5f*Sin(j*2.4f),.5f+.3f*Cos(j*1.7f),1.2f*Cos(j*2.4f)),near?.55f:1.1f,new Color(.84f,.80f,.72f));
        if(!near)Scatter(at+Vector3.forward*.3f);impactShake=Min(1,impactShake+.22f);
        Release(p);sniperKills++;sniperWho=p.name;sniperHit=true;
        Log("Shot "+Clean(p.name)+" after "+RoundToInt(Quiet(p))+" s of silence");
        string spare=Spare();Leave(p);
        var next=Replace(p,new Archer{name=spare,given=spare,simulated=true});
        next.a=new Actor(world,body.root.name,body.root.localScale.x);next.a.Rifle(tier>=11);
        Post(next,next.place);
        next.a.root.gameObject.SetActive(false);next.from=next.a.root.position;next.walkAt=clock+manCome;next.walkFor=.01f;
        var back=way;back.y=0;
        Lay(body,back.normalized,sniperKills%2==0?Fall.Back:Fall.Side,sniperKills%3==0,0);
        Sort();
    }
    // The strip over the castle while they are there.
    string SniperText=>sniperWho.Length>0?Brief(sniperWho,sniperHit?250:300,38)+(sniperHit?" u vra · shkruaj për t'u kthyer":" shpëtoi!"):
        "Snajperët: të gjithë janë aktivë";

    void PoseSnipers(){
        foreach(var s in snipers){
            var way=s.at-s.a.root.position;float flat=new Vector2(way.x,way.z).magnitude;
            float t=clock-s.shot,kick=t<0?0:t<.05f?t/.05f:Exp(-(t-.05f)*7);
            s.a.Kneel(SmoothStep(0,1,s.kneel),s.aim*Atan2(way.y-1.35f*s.a.root.localScale.y,flat)*Rad2Deg+5*kick);
            s.a.Pose(s.phase,s.step,SmoothStep(0,1,s.aim)*(1-.10f*kick),0,clock);
            // The red line shows the viewers who is meant.
            if(flight==null&&s.aim>.85f&&clock>s.shot+.35f){
                wake??=new EagleEffects();
                wake.Laser(s.a.Muzzle,s.at,s.prey!=null?1:.45f);
            }
        }
    }
}
