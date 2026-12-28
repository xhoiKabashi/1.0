using UnityEngine;
using static UnityEngine.Mathf;

// Qeni i Sharrit — the Mountain Hound. One appearance is a short rampage built
// as a readable six-beat: STALK, CROUCH, POUNCE, CRUSH, DEVOUR, HOWL. The pounce
// crushes a rank and pins the chosen soldier; the hound feeds on that soldier
// while the rest of the nearby formation cowers, then its howl spreads TERROR
// through the lane.
// Terror is a real status: terrified enemies stop advancing, back away and
// cannot strike the gate until it wears off.
public partial class Siege {
    enum QeniBeat { Stalk,Crouch,Pounce,Crush,Feed,Howl }
    const float qeniBaseLife=8.5f,qeniMealBonus=1.1f,qeniMaxLife=14.5f;
    const float qeniStalkSpeed=12.6f,qeniPounceRange=8.6f,qeniStandoff=1.55f;
    const float qeniCrouchTime=.24f,qeniPounceTime=.5f,qeniCrushTime=.27f;
    const float qeniFeedTime=.94f,qeniBossFeedTime=.74f,qeniHowlTime=.56f;
    const float qeniSmashRadius=4.1f,qeniTerrorRadius=8.2f;
    const float qeniTerrorSeconds=2.4f;
    QeniRig qeni;
    QeniBeat qeniBeat;
    float qeniBeatTime,qeniBeatLength,qeniSummonAt,qeniUntil;
    float qeniTravel,qeniYaw,qeniFootfall,qeniShake,qeniSide;
    int qeniMeals,qeniCrushes,qeniTerrified,qeniBossHits;
    bool qeniBeatEntered,qeniRendDone,qeniCrunchDone;
    Vector3 qeniPos,qeniFrom,qeniTo,qeniGuard;
    Fighter qeniVictim;
    Transform qeniMeal,qeniShadow;
    Actor qeniPrey;
    float qeniPinned;
    Vector3 qeniMealFrom;Quaternion qeniMealFacing;
    QeniMotion qeniMotion;
    // The hound throws up earth, never blood: a LIVE has to stay fit for everyone.
    static readonly Color earthTint=new Color(.92f,.90f,.86f,1f);

    void SetQeniBeat(QeniBeat beat,float length=0f){
        qeniBeat=beat;qeniBeatTime=0f;qeniBeatLength=length;qeniBeatEntered=false;
    }
    void QeniFace(Vector3 dir,float speed){
        dir.y=0;
        if(dir.sqrMagnitude<.000001f)return;
        float target=Atan2(dir.x,dir.z)*Rad2Deg;
        qeniYaw=MoveTowardsAngle(qeniYaw,target,dt*speed);
    }
    void QeniFaceNow(Vector3 dir){
        dir.y=0;
        if(dir.sqrMagnitude<.000001f)return;
        qeniYaw=Atan2(dir.x,dir.z)*Rad2Deg;
    }
    void PlaceQeni(float height){
        if(qeni==null)return;
        qeni.root.SetPositionAndRotation(new Vector3(qeniPos.x,qeniPos.y+height,qeniPos.z),Quaternion.Euler(0,qeniYaw,0));
        if(qeniShadow)qeniShadow.position=new Vector3(qeniPos.x,.021f,qeniPos.z);
    }
    bool QeniAlive(Fighter f)=>f!=null&&f.hp>0&&army.Contains(f);

    void SummonQeni(){
        RetireQeni();
        qeniGuard=Frame.At(470,1248f);
        qeniPos=qeniGuard;
        var root=new GameObject("Qeni i Sharrit").transform;
        root.localScale=Vector3.one*1.5f;
        qeniShadow=world.Shadow(root,1.04f,1.38f);
        qeniShadow.SetParent(null,true);
        qeni=new QeniRig(world,root);
        qeniSummonAt=clock;qeniUntil=clock+qeniBaseLife;
        qeniMeals=qeniCrushes=qeniTerrified=qeniBossHits=0;
        qeniVictim=null;qeniMeal=null;qeniShake=0f;qeniFootfall=clock;
        var forward=-route.Forward(route.length);forward.y=0;
        qeniYaw=Quaternion.LookRotation(forward.normalized).eulerAngles.y;
        SetQeniBeat(QeniBeat.Stalk);
        qeniMotion=default;qeniTravel=0;
        qeniMotion.headPitch=5f;qeniMotion.jaw=6f;qeniMotion.tailPitch=-10f;
        PlaceQeni(0f);
        qeni.Pose(qeniMotion,clock,dt);
        for(int j=0;j<7;j++)Puff(qeniPos+Vector3.up*.12f,new Vector3(2.1f*Sin(j*2.4f),.65f,2.1f*Cos(j*2.4f)),1.9f);
        Play(AudioCue.Howl);
        HudNotice("Qeni i Sharrit  ·  Bisha e malit",false,2.6f);
        Enter(Cast.Qeni);
    }

    void RetireQeni(){
        if(qeniMeal!=null){Destroy(qeniMeal.gameObject);qeniMeal=null;}
        if(qeniShadow!=null){Destroy(qeniShadow.gameObject);qeniShadow=null;}
        if(qeni!=null){Destroy(qeni.root.gameObject);qeni=null;}
        qeniVictim=null;qeniBeatTime=qeniBeatLength=0f;qeniBeatEntered=false;
        qeniMotion=default;
    }

    // Prefer a commander who is already at the front; otherwise take the lead soldier.
    Fighter QeniPick(){
        Fighter front=null,boss=null;float best=-1f;
        foreach(var e in army){
            if(e.a.engine!=null||e.t<=6f||e.hp<=0)continue; // it does not bite timber
            if(e.t>best){best=e.t;front=e;}
        }
        if(front==null)return null;
        foreach(var e in army){
            if(!e.boss||e.a.engine!=null||e.t<=6f||e.hp<=0||e.t<front.t-3.6f)continue;
            if(boss==null||e.t>boss.t)boss=e;
        }
        return boss??front;
    }

    // Terror: no advance, no gate blows, a backward scramble and a cowering pose.
    // Commanders resist: a third of the duration and push, with a short recoil.
    void Terrorize(Vector3 center,float radius,float seconds,float push){
        float r2=radius*radius;int count=0;
        foreach(var e in army){
            if(e.air||e.hp<=0)continue;
            float dx=e.position.x-center.x,dz=e.position.z-center.z;
            if(dx*dx+dz*dz>r2)continue;
            float resist=e.boss?.34f:1f;
            e.terror=Max(e.terror,seconds*resist);
            e.attack=0f;
            e.recoil=Max(e.recoil,push*resist);
            e.a.Terrify(1f);
            count++;
        }
        qeniTerrified+=count;
    }

    void QeniDust(Vector3 at,float scale,float tint){
        for(int j=0;j<7;j++){
            float a=j*2.399f+tint;
            Puff(at+new Vector3(.1f*Sin(a),.05f,.1f*Cos(a)),
                new Vector3(Cos(a)*2.4f*scale,.9f+Sin(j*1.7f)*.9f, Sin(a)*2.4f*scale),1.35f*scale,
                earthTint);
        }
    }

    void UpdateQeni(){
        if(qeni==null)return;
        // The interval is a rest for the hero, but the hound still finishes a kill in progress.
        if(mode!=Mode.March&&mode!=Mode.Stand){
            if(qeniBeat==QeniBeat.Stalk||qeniBeat==QeniBeat.Howl){RetireQeni();return;}
        }
        qeniBeatTime+=dt;
        qeniShake=MoveTowards(qeniShake,0f,dt*5.2f);
        qeniMotion=default;
        qeniMotion.headPitch=5f;qeniMotion.jaw=6f;qeniMotion.tailPitch=-12f;
        float height=0f;
        switch(qeniBeat){
            case QeniBeat.Stalk:height=QeniStalk();break;
            case QeniBeat.Crouch:QeniCrouch();break;
            case QeniBeat.Pounce:height=QeniPounce();break;
            case QeniBeat.Crush:QeniCrush();break;
            case QeniBeat.Feed:QeniFeed();break;
            case QeniBeat.Howl:QeniHowl();break;
        }
        if(qeni==null)return;
        qeniMotion.shiver+=qeniShake*.55f;qeniTravel+=qeniMotion.travel;
        PlaceQeni(height);
        if(qeniMeal!=null)AnimateQeniMeal();
    }

    float QeniStalk(){
        if(clock>=qeniUntil){RetireQeni();return 0f;}
        if(!QeniAlive(qeniVictim))qeniVictim=QeniPick();
        float gait=0f,travel=0f;
        if(qeniVictim!=null){
            Vector3 delta=qeniVictim.position-qeniPos;delta.y=0;
            float distance=delta.magnitude;
            if(distance<=qeniPounceRange){
                if(distance>.001f)QeniFace(delta/distance,1500f);
                SetQeniBeat(QeniBeat.Crouch,qeniCrouchTime);
                qeniMotion.gait=1f;qeniMotion.headPitch=8f;qeniMotion.jaw=9f;qeniMotion.tailPitch=-16f;
                return 0f;
            }
            Vector3 dir=delta/Max(.0001f,distance);
            float step=Min(qeniStalkSpeed*dt,distance-1f);
            if(step>0f){qeniPos+=dir*step;travel=step;gait=1f;QeniFace(dir,900f);}
            qeniMotion.headPitch=8f;qeniMotion.jaw=9f;qeniMotion.tailPitch=-16f;
        }else{
            Vector3 delta=qeniGuard-qeniPos;delta.y=0;
            float distance=delta.magnitude;
            if(distance>.24f){
                Vector3 dir=delta/distance;float step=Min(5.2f*dt,distance);
                qeniPos+=dir*step;travel=step;gait=.55f;QeniFace(dir,520f);
            }else QeniFace(-route.Forward(route.length),320f);
            qeniMotion.headPitch=2f;qeniMotion.jaw=4f;qeniMotion.tailPitch=-6f;
        }
        if(travel>.0001f){
            qeniFootfall-=dt;
            if(qeniFootfall<=0f){
                qeniFootfall=.15f;
                Puff(qeniPos+Vector3.up*.06f,new Vector3(0f,.45f,0f)-qeni.root.forward,1.12f);
                if(gait>.9f)Play(AudioCue.Footstep,.22f);
            }
        }
        qeniMotion.gait=gait;qeniMotion.travel=travel;
        return 0f;
    }

    void QeniCrouch(){
        if(QeniAlive(qeniVictim)){
            Vector3 delta=qeniVictim.position-qeniPos;delta.y=0;
            if(delta.sqrMagnitude>.001f)QeniFace(delta,1500f);
        }
        float u=Clamp01(qeniBeatTime/qeniBeatLength);
        qeniMotion.mode=1;qeniMotion.action=u;qeniMotion.crouch=.22f;qeniMotion.pitch=6f;
        qeniMotion.headPitch=16f;qeniMotion.jaw=10f;qeniMotion.tailPitch=-26f;
        if(qeniBeatTime>=qeniBeatLength)BeginQeniPounce();
    }

    void BeginQeniPounce(){
        qeniFrom=qeniPos;
        Vector3 dir=qeni.root.forward;dir.y=0;
        if(dir.sqrMagnitude<.001f)dir=Vector3.forward;
        dir.Normalize();
        if(QeniAlive(qeniVictim)){
            Vector3 delta=qeniVictim.position-qeniPos;delta.y=0;
            float distance=delta.magnitude;
            if(distance>.001f)dir=delta/distance;
            QeniFaceNow(dir);
            // Lead the target's stride: normal enemies walk toward the hound, terrified
            // ones scramble away, so the landing must account for both.
            float speed=Pace(qeniVictim);
            float lead=(qeniVictim.terror>0f?1.35f:-speed)*qeniPounceTime*.72f;
            Vector3 aim=qeniVictim.position+dir*lead;
            qeniTo=aim-dir*qeniStandoff;
        }else qeniTo=qeniPos+dir*4.6f;
        Vector3 flight=qeniTo-qeniPos;flight.y=0;
        float span=flight.magnitude;
        if(span>qeniPounceRange+1.2f)qeniTo=qeniPos+flight/span*(qeniPounceRange+1.2f);
        qeniTo.y=0f;
        SetQeniBeat(QeniBeat.Pounce,qeniPounceTime);
        Play(AudioCue.HoundRoar,.64f);
    }

    float QeniPounce(){
        float u=Clamp01(qeniBeatTime/qeniBeatLength);
        qeniPos=Vector3.Lerp(qeniFrom,qeniTo,SmoothStep(0,1,u));
        qeniMotion.mode=2;qeniMotion.action=u;
        qeniMotion.pitch=Lerp(-17f,13f,u);
        qeniMotion.headPitch=Lerp(-6f,20f,u);
        qeniMotion.jaw=Lerp(22f,30f,u);
        qeniMotion.tailPitch=Lerp(-24f,8f,u);
        qeniMotion.headReach=.05f;
        if(QeniAlive(qeniVictim)){
            Vector3 delta=qeniVictim.position-qeniPos;delta.y=0;
            if(delta.sqrMagnitude>.001f)QeniFace(delta,420f);
        }
        float height=4f*1.5f*u*(1f-u);
        if(u>=1f)QeniImpact();
        return height;
    }

    void QeniPop(Fighter e,int amount,Vector3 at){
        pops.Add(new Pop{id=e.number,point=e.crown,at=clock,damage=amount});
    }
    void QeniTake(Fighter e){
        army.Remove(e);
        if(e.a==bearer)PassFlag();
    }

    // The landing. One regular soldier is pinned and becomes the meal: it leaves
    // the formation now, but its body stays under the jaws until the feed ends.
    // Commanders are never swallowed; they take the crush and a mauling instead.
    void QeniImpact(){
        if(QeniAlive(qeniVictim)){
            Vector3 delta=qeniVictim.position-qeniPos;delta.y=0;
            if(delta.magnitude<qeniSmashRadius+2.4f){
                if(delta.sqrMagnitude>.001f){
                    QeniFaceNow(delta);
                    Vector3 stand=qeniVictim.position-qeni.root.forward*qeniStandoff;
                    qeniPos=new Vector3(stand.x,0f,stand.z);
                }
            }
        }
        Vector3 dir=qeni.root.forward;dir.y=0;dir.Normalize();
        Vector3 center=qeniPos+dir*qeniStandoff;center.y=0f;
        // It brings a drone down with the blow; only a soldier is a meal.
        Fighter primary=QeniAlive(qeniVictim)&&!qeniVictim.air?qeniVictim:null;
        if(primary!=null){
            Vector3 offset=primary.position-center;offset.y=0;
            if(offset.sqrMagnitude>(qeniSmashRadius+1.2f)*(qeniSmashRadius+1.2f))primary=null;
        }
        if(primary==null){
            float nearest=qeniSmashRadius*qeniSmashRadius;
            foreach(var e in army){
                if(e.air||e.a.engine!=null||e.hp<=0)continue;
                Vector3 offset=e.position-center;offset.y=0;
                float d=offset.sqrMagnitude;
                if(d<nearest){nearest=d;primary=e;}
            }
        }
        if(primary!=null){
            if(primary.boss){
                qeniBossHits++;
                int amount=RoundToInt(600*mult[tier]+primary.total*.06f);
                HitFor(heroDeed,primary,amount,null,false,true);
                if(primary.hp>0){
                    primary.attack=0f;primary.recoil=0f;primary.a.Flinch(1f);
                    primary.terror=Max(primary.terror,.55f);
                }
                qeniVictim=primary;
            }else{
                int lost=primary.hp;
                QeniPop(primary,lost,primary.position);
                Vector3 at=primary.position;
                qeniMeal=primary.a.root;qeniPrey=primary.a;qeniPinned=clock;
                qeniPrey.Mark(0); // no blow may still colour him
                qeniMealFrom=qeniMeal.position;qeniMealFacing=qeniMeal.rotation;
                var shadow=qeniMeal.childCount>0?qeniMeal.GetChild(0):null;
                if(shadow)shadow.gameObject.SetActive(false);
                QeniTake(primary);Fell(null,heroDeed);
                // Mark it dead so arrows already in flight drop their target instead of
                // running a second death/tumble on the body that is being eaten.
                primary.hp=0;
                qeniVictim=null;
                QeniDust(at+Vector3.up*1.45f,1.25f,0f);
                Puff(at+Vector3.up*.15f,Vector3.up*.8f,2.3f);
            }
        }
        for(int i=army.Count-1;i>=0;i--){
            if(i>=army.Count)continue;
            Fighter e=army[i];
            if(e==primary||e.hp<=0)continue;
            Vector3 offset=e.position-center;offset.y=0;
            if(offset.sqrMagnitude>qeniSmashRadius*qeniSmashRadius)continue;
            int amount=RoundToInt(340*mult[tier]+e.total*(e.boss?.018f:.042f));
            HitFor(heroDeed,e,amount,null,false,true);
            if(e.hp>0){e.attack=0f;e.a.Flinch(.86f);}
        }
        qeniCrushes++;
        Terrorize(center,qeniSmashRadius+1.1f,1.7f,.9f);
        for(int j=0;j<15;j++){
            float a=j*2.4f;
            Vector3 radial=new Vector3(Sin(a),0f,Cos(a));
            Puff(center+radial*(.9f+.5f*(j%3))+Vector3.up*.16f,radial*4.4f+Vector3.up*(.75f+.35f*Sin(j*1.7f)),2.45f);
        }
        Scatter(center+Vector3.up*1.12f);
        qeniShake=1f;
        impactShake=Min(1f,impactShake+.56f);
        holdTime=Max(holdTime,.06f*(ReducedMotion?.45f:1f));
        Play(AudioCue.ThunderSlam,.9f);Play(AudioCue.GateHit,.48f);
        SetQeniBeat(QeniBeat.Crush,qeniCrushTime);
        qeniRendDone=qeniCrunchDone=false;
        // If the pin missed (primary died in flight), the crush beat still holds.
    }

    void QeniCrush(){
        float u=Clamp01(qeniBeatTime/qeniBeatLength);
        qeniMotion.mode=3;qeniMotion.action=u;
        qeniMotion.crouch=.20f*(1f-.35f*u);qeniMotion.pitch=7f;
        qeniMotion.headPitch=25f-6f*u;qeniMotion.jaw=12f;
        qeniMotion.tailPitch=-24f;qeniMotion.shiver=.8f*(1f-u);
        if(qeniBeatTime>=qeniBeatLength){
            if(qeniMeal!=null)SetQeniBeat(QeniBeat.Feed,qeniFeedTime);
            else if(QeniAlive(qeniVictim))SetQeniBeat(QeniBeat.Feed,qeniBossFeedTime);
            else SetQeniBeat(QeniBeat.Howl,qeniHowlTime);
        }
    }

    void QeniFeed(){
        bool boss=QeniAlive(qeniVictim)&&qeniMeal==null;
        if(!qeniBeatEntered){
            qeniBeatEntered=true;
            qeniRendDone=qeniCrunchDone=false;
            Play(AudioCue.HoundFeast,.95f);
            if(qeniMeal!=null)QeniDust(qeniMeal.position+Vector3.up*.6f,1.05f,1f);
            else if(boss)QeniDust(qeniVictim.position+Vector3.up*2.1f,1.2f,2f);
        }
        float u=Clamp01(qeniBeatTime/qeniBeatLength);
        qeniMotion.mode=4;qeniMotion.action=u;
        qeniMotion.crouch=.30f;qeniMotion.pitch=13f+2f*Sin(clock*17f);
        qeniMotion.roll=Sin(clock*23f)*1.5f;
        qeniMotion.shiver=1f;
        qeniMotion.headPitch=52f+6f*Sin(clock*21f);
        qeniMotion.headYaw=11f*Sin(clock*18f)+5f*Sin(clock*9.7f);
        qeniMotion.jaw=6f+12f*(.5f+.5f*Sin(clock*24f));
        qeniMotion.headReach=.05f;qeniMotion.tailPitch=-22f;
        if(boss){
            if(!qeniRendDone&&qeniBeatTime>=.30f){
                qeniRendDone=true;
                qeniBossHits++;
                Fighter target=qeniVictim;
                int amount=RoundToInt(450*mult[tier]+target.total*.05f);
                HitFor(heroDeed,target,amount,null,false,true);
                if(QeniAlive(target)){
                    target.attack=0f;target.recoil=Max(target.recoil,.55f);
                    target.terror=Max(target.terror,.9f);target.a.Flinch(1f);
                }
                QeniDust(target.position+Vector3.up*2.15f,1.3f,3f);
                qeniShake=.65f;impactShake=Max(impactShake,.24f);
                Play(AudioCue.HoundFeast,.72f);
            }
        }else if(!qeniCrunchDone&&qeniBeatTime>=.48f){
            qeniCrunchDone=true;
            Play(AudioCue.HoundFeast,.68f);
            if(qeniMeal!=null)QeniDust(qeniMeal.position+Vector3.up*.5f,.9f,4f);
            qeniShake=.42f;
        }
        if(qeniBeatTime>=qeniBeatLength){
            if(qeniMeal!=null){
                QeniDust(qeniMeal.position+Vector3.up*.35f,1.1f,5f);
                // One last shake of the head throws the body aside.
                var aside=(qeni.root.right*(qeniMeals%2==0?1:-1)+qeni.root.forward*.45f).normalized;
                var spot=qeniMeal.position;spot.y=qeniMealFrom.y;qeniMeal.position=spot;
                Lay(qeniPrey,aside,Fall.Flung,qeniMeals%2==1,0);qeniMeal=null;
                qeniMeals++;
                qeniUntil=Min(qeniSummonAt+qeniMaxLife,Max(qeniUntil,clock)+qeniMealBonus);
            }
            qeniVictim=null;
            SetQeniBeat(QeniBeat.Howl,qeniHowlTime);
        }
    }

    void QeniHowl(){
        if(!qeniBeatEntered){
            qeniBeatEntered=true;
            Play(AudioCue.HoundRoar,1f);
            Vector3 center=qeniPos+qeni.root.forward*qeniStandoff;center.y=0f;
            Terrorize(center,qeniTerrorRadius,qeniTerrorSeconds,1.7f);
            qeniShake=Max(qeniShake,.22f);impactShake=Max(impactShake,.22f);
            for(int j=0;j<9;j++){
                Vector3 radial=new Vector3(Sin(j*2.4f),0f,Cos(j*2.4f));
                Puff(qeniPos+radial*(.55f+.2f*(j%3))+Vector3.up*.12f,radial*2.7f+Vector3.up*.7f,2.15f);
            }
        }
        float u=Clamp01(qeniBeatTime/qeniBeatLength);
        float up=SmoothStep(0,1,InverseLerp(0f,.28f,u))*(1f-SmoothStep(0,1,InverseLerp(.82f,1f,u)));
        qeniMotion.mode=5;qeniMotion.action=u;
        qeniMotion.pitch=Lerp(-4f,-14f,up);
        qeniMotion.headPitch=Lerp(-8f,-54f,up);
        qeniMotion.headLift=.06f*up;
        qeniMotion.jaw=Lerp(12f,36f,up)+3f*Sin(clock*23f);
        qeniMotion.tailPitch=-30f*up-8f;qeniMotion.crouch=.04f;
        if(qeniBeatTime>=qeniBeatLength){
            qeniVictim=null;
            SetQeniBeat(QeniBeat.Stalk);
        }
    }

    // The soldier is thrown on his back and held under the jaws, which shake him by the chest.
    void AnimateQeniMeal(){
        if(qeniMeal==null)return;
        Vector3 dir=qeni.root.forward;dir.y=0;dir.Normalize();
        if(qeniPrey.Jointed){
            float age=clock-qeniPinned,down=SmoothStep(0,1,age/.2f);
            float tug=qeniBeat==QeniBeat.Feed?1:0;
            // His chest lies this far behind his feet at the end of the fall.
            var place=qeniPos+dir*(2.18f-1.18f*1.19f*qeniMeal.localScale.x);
            place.y=qeniMealFrom.y+tug*(.10f+.16f*Abs(Sin(clock*19f)));
            var lie=Quaternion.LookRotation(-dir)*Quaternion.Euler(0,tug*(9*Sin(clock*18f)+4*Sin(clock*31f)),0);
            qeniMeal.SetPositionAndRotation(Vector3.Lerp(qeniMealFrom,place,down),Quaternion.Slerp(qeniMealFacing,lie,down));
            qeniPrey.Die(Fall.Back,age*2.2f,dt,false,clock);
            return;
        }
        float shake=Sin(clock*37f)*11f+Sin(clock*29f)*7f;
        float roll=Sin(clock*31f)*24f;
        var rot=Quaternion.LookRotation(-dir,Vector3.up)*Quaternion.Euler(84f+shake,0f,roll);
        Vector3 at=qeniPos+dir*2.18f+Vector3.up*.12f;
        qeniMeal.SetPositionAndRotation(at,rot);
    }

    // Follow the hound from the side and from above, with its head, the pinned meal and the
    // ground it stands on inside the clear part of the picture. The road between the lens and
    // the hound is kept open by dissolving the soldiers who step into it.
    void QeniCamera(float seconds){
        if(paused||inspecting)seconds=0f;
        Vector3 heading=qeni.root.forward;heading.y=0;
        if(heading.sqrMagnitude<.001f)heading=Vector3.back;
        heading.Normalize();
        if(!tracking){
            tracking=true;cameraAge=0f;pan=heading;battleAnchor=qeniPos;
            battleVelocity=offsetRate=Vector3.zero;battleOffset=Vector3.zero;punch=0;
            // Stay on the side of the road the hound is not running towards.
            qeniSide=Vector3.Dot(Vector3.Cross(Vector3.up,heading),Vector3.right)>0?1:-1;
        }
        cameraAge+=seconds;
        // The hound whips round between two victims; the camera only follows the drift.
        pan=Vector3.Slerp(pan,heading,1f-Exp(-seconds*1.5f)).normalized;
        // Three quarters from the front, always from the lower side of the road.
        float yaw=Atan2(pan.x,pan.z)*Rad2Deg+180-qeniSide*56;
        float side=Aside(qeniPos);
        yaw=Clamp(DeltaAngle(0,yaw),-side,side);
        float height=qeni.root.position.y;
        bool howl=qeniBeat==QeniBeat.Howl;
        var view=Quaternion.Euler(40f,yaw,0);
        var right=view*Vector3.right;
        const float fov=36;
        subjects.Clear();
        Hold(qeniPos+heading*.5f,right,2.9f,0,Max(howl?5f:4.2f,height+3.6f));
        var place=Compose(view,fov,BattleLayout.Action,56,out _)-qeniPos;
        if(battleOffset==Vector3.zero)battleOffset=place;
        else if(seconds>0){
            battleAnchor=Vector3.SmoothDamp(battleAnchor,qeniPos,ref battleVelocity,.17f,Mathf.Infinity,seconds);
            battleOffset=Vector3.SmoothDamp(battleOffset,place,ref offsetRate,.5f,30,seconds);
        }
        subjects.Clear();Hold(qeniPos+heading*.6f,right,2.1f,height,height+(howl?4.6f:3.6f));
        var eye=KeepInside(battleAnchor+battleOffset,view,fov,BattleLayout.Action);
        eye.y=Max(eye.y,world.Ground(eye.x,eye.z)+.8f);
        if(qeniShake>.95f&&!ReducedMotion)punch=1;
        punch=MoveTowards(punch,0,seconds*3.4f);
        float jolt=qeniShake*.06f*(ReducedMotion?.3f:1f);
        SetLens(eye+view*new Vector3(Sin(clock*103f),Cos(clock*137f),0)*jolt,view,fov*(1-.055f*punch),.2f);
        ClearLens(qeniPos,4,3f,FloorLine(BattleLayout.Action,fov));
        CheckShot();
    }
}
