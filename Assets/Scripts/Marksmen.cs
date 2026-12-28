using UnityEngine;
using static UnityEngine.Mathf;

public partial class Siege {
    MarksmanRig shooter;
    float nextRound,volleyStart,shotL,shotR,stance,rush,gunSpeed,gunDistance,gunYaw,gunShake;
    int burst,rounds,volley,roundCount,specials,gunDamage;
    bool flourish;
    string gunReview;
    void RetireMarksman(){
        if(shooter==null)return;
        Destroy(shooter.root.gameObject);shooter=null;
        portraitView=false;tracking=false;gunShake=0;
        wake?.Clear();
    }
    void CallMarksman(bool heavy){
        RetireEagle();RetireMarksman();RetireQeni();
        var root=new GameObject(heavy?"Adem Jashari":"Isa Boletini").transform;
        root.localScale=Vector3.one*heroSize;
        world.Shadow(root,1.01f,.79f);
        shooter=MarksmanRig.Create(world,root,heavy);
        wake??=new EagleEffects();
        heroEnd=clock+(heavy?30:20);
        gunDistance=route.length-3.4f;
        gunYaw=Quaternion.LookRotation(-route.Forward(gunDistance)).eulerAngles.y;
        root.SetPositionAndRotation(FiringPoint(),Quaternion.Euler(0,gunYaw,0));
        burst=rounds=volley=roundCount=specials=gunDamage=0;
        stance=rush=gunSpeed=0;shotL=shotR=volleyStart=-10;flourish=false;
        shooter.Pose(clock,dt,0,0,0,0,0,10,10,root.TransformPoint(0,1,5));
        HudNotice(heavy?"Adem Jashari Â· Komandanti Legjendar":"Isa Boletini",false,2.4f);
        Play(heavy?AudioCue.Adem:AudioCue.Isa);
        Enter(heavy?Cast.Adem:Cast.Isa);
    }
    Vector3 FiringPoint()=>FiringPoint(gunDistance);
    Vector3 FiringPoint(float at){
        // Stand on the left verge. At the bend, flatten the path to keep
        // clear of the arch and leave the middle lane free for riders.
        var road=route.Point(at);
        float gate=InverseLerp(route.length-14,route.length-3,at);
        return road-Vector3.right*Lerp(1.12f,4.67f,gate);
    }
    // An unhurried but ordinary walking speed, about 1.3 m/s for a man of his height.
    const float strollPace=3.35f*heroStep;
    // The shooters never run. They walk up until the front rank is in range, stand and
    // shoot, and give ground only when it is almost upon them.
    float Stroll(Fighter target,float front,bool busy,float range){
        const float walk=strollPace,back=2.3f*heroStep;
        float away=gunDistance-front;
        if(target==null){
            float home=route.length-7-gunDistance;
            return Abs(home)<(Abs(gunSpeed)>.1f?.25f:2.5f)?0:Clamp(home*1.4f,-walk,walk);
        }
        if(away<5.5f)return back;
        if(busy||away<range-1.5f)return 0;
        return gunDistance>22?-walk:0;
    }
    void MarksmanTick(bool rest=false){
        if(shooter==null)return;
        if(clock>=heroEnd){RetireMarksman();return;}
        var root=shooter.root;
        bool heavy=shooter.heavy;
        var target=rest?null:Target();
        // Keep a lane clear between the hero and the nearest advancing rank.
        float front=target==null?0:target.t;
        float gap=heavy?16:13;
        float elapsed=clock-volleyStart;
        bool busy=rounds>0;
        gunSpeed=MoveTowards(gunSpeed,Stroll(target,front,busy,gap+6),dt*6.5f);
        gunDistance=Clamp(gunDistance+dt*gunSpeed,19,route.length-3.4f);
        var point=FiringPoint();
        var aim=target!=null?target.At(target.boss?2.59f:1.62f):
            point-route.Forward(gunDistance)*11+Vector3.up*2;
        float yaw=Atan2(aim.x-point.x,aim.z-point.z)*Rad2Deg;
        float before=gunYaw,swivel=heavy?495:610;
        if(!busy&&(target==null||gunDistance-front>=gap+6)){
            // Out of range he faces the way he walks.
            var ahead=FiringPoint(gunDistance+(gunSpeed>.25f?1.5f:-1.5f))-point;
            yaw=Atan2(ahead.x,ahead.z)*Rad2Deg;swivel=190;
        }
        gunYaw=MoveTowardsAngle(gunYaw,yaw,dt*swivel);
        float stride=Vector3.Dot(point-root.position,root.forward);
        root.SetPositionAndRotation(point,Quaternion.Euler(0,gunYaw,0));
        // Count the recovery from the last shot as well as the start of
        // the volley. A delayed turn must never queue a pile of late shots.
        float since=clock-Max(shotL,shotR);
        float cycle=flourish?(heavy?1.64f:1.49f):.82f;
        if(!busy&&target!=null&&front>8&&gunDistance-front<gap+6&&elapsed>=cycle&&since>.13f){
            volleyStart=clock;elapsed=0;
            flourish=++volley%3==0||front>route.length-5;
            rounds=heavy?(flourish?22:10):(flourish?10:4);
            nextRound=clock+(flourish?.30f:.18f);
            burst=0;
            if(flourish){
                Play(AudioCue.HeroSwing,.71f);
                if(!ReducedMotion)wake.Pulse(point,heavy?3.5f:2.91f,false,clock);
            }
        }
        if(target==null&&rounds>0&&clock>nextRound+.14f)rounds=0;
        bool active=rounds>0||since<.15f;
        stance=MoveTowards(stance,active?1:0,dt*(active?6.6f:2.8f));
        rush=MoveTowards(rush,flourish&&active?1:0,dt*3.85f);
        gunShake=MoveTowards(gunShake,0,dt*7);
        bool fire=rounds>0&&target!=null&&clock+.0001f>=nextRound&&Abs(DeltaAngle(gunYaw,yaw))<8;
        int hand=heavy?1:1-burst%2;
        if(fire){if(hand==1)shotR=clock;else shotL=clock;}
        var foot=shooter.Pose(clock,dt,stride,Abs(gunSpeed),DeltaAngle(before,gunYaw),
            SmoothStep(0,1,stance),SmoothStep(0,1,rush),clock-shotL,clock-shotR,aim);
        if(foot!=null){Puff(foot.position,Vector3.up*(heavy?.32f:.25f),heavy?.38f:.32f);Play(AudioCue.Footstep,heavy?.27f:.22f);}
        if(!fire)return;
        bool first=burst++==0;
        rounds--;roundCount++;
        // At 60 ticks per second, alternate Isa’s hands every eight ticks
        // (six on crossfire). Adem holds a steady three-tick cadence.
        nextRound=clock+dt*(heavy?3:flourish?6:8);
        if(first&&flourish)specials++;
        var tip=shooter.Muzzle(hand);
        if(heavy)wake.Eject(shooter.Port,root.right,clock);
        wake.Shot(tip,aim,clock,flourish,ReducedMotion);
        Play(heavy?AudioCue.Burst:AudioCue.Revolver,heavy?.57f:.8f);
        gunShake=(ReducedMotion?0:1)*(heavy?.26f:.55f);
        Puff(tip,(aim-tip).normalized*1.45f+Vector3.up*1.22f,.71f);
        int damage=0;
        // Isa can drop a commander in two direct hits, Adem in four.
        // A special also breaks up neighbouring ranks on every impact.
        float radius=heavy?5.5f:6.25f;
        float fraction=heavy?.55f:1f;
        for(int i=army.Count-1;i>=0;i--){
            var e=army[i];
            if(e!=target&&(!flourish||e.t<6||(e.position-target.position).sqrMagnitude>radius*radius))continue;
            int amount=Max((heavy?1450:3100)*mult[tier],CeilToInt(e.total*fraction*(e.boss?.50f:1)));
            if(e!=target)amount=RoundToInt(amount*.82f);
            damage+=Min(e.hp,amount);
            HitFor(heroDeed,e,amount,null,false,true);
            if(e.hp>0){e.recoil=heavy?.16f:.36f;e.attack=0;}
        }
        gunDamage+=damage;
        wake.Burst(aim,clock);
        if(flourish&&first){
            wake.Pulse(target.position,radius,true,clock);
            Play(AudioCue.ThunderSlam,.5f);
            holdTime=ReducedMotion?0:.055f;
        }
    }
}
