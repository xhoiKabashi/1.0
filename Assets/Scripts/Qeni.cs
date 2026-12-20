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
    float qeniYaw,qeniFootfall,qeniShake,qeniViewHigh;
    int qeniMeals,qeniCrushes,qeniTerrified,qeniBossHits;
    bool qeniBeatEntered,qeniRendDone,qeniCrunchDone;
    Vector3 qeniPos,qeniFrom,qeniTo,qeniGuard;
    Fighter qeniVictim;
    Transform qeniMeal,qeniShadow;
    float qeniMealScale;
    QeniMotion qeniMotion;
    static readonly Color bloodTint=new Color(.58f,.07f,.05f,1f);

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
        qeniViewHigh=0f;
        var forward=-route.Forward(route.length);forward.y=0;
        qeniYaw=Quaternion.LookRotation(forward.normalized).eulerAngles.y;
        SetQeniBeat(QeniBeat.Stalk);
        qeniMotion=default;
        qeniMotion.headPitch=5f;qeniMotion.jaw=6f;qeniMotion.tailPitch=-10f;
        PlaceQeni(0f);
        qeni.Pose(qeniMotion,clock,dt);
        for(int j=0;j<7;j++)Puff(qeniPos+Vector3.up*.12f,new Vector3(2.1f*Sin(j*2.4f),.65f,2.1f*Cos(j*2.4f)),1.9f);
        Play(AudioCue.HoundRoar,.88f);
        HudNotice("Qeni i Sharrit  ·  Bisha e malit",false,2.6f);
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
            if(e.t<=6f||e.hp<=0)continue;
            if(e.t>best){best=e.t;front=e;}
        }
        if(front==null)return null;
        foreach(var e in army){
            if(!e.boss||e.t<=6f||e.hp<=0||e.t<front.t-3.6f)continue;
            if(boss==null||e.t>boss.t)boss=e;
        }
        return boss??front;
    }

    // Terror: no advance, no gate blows, a backward scramble and a cowering pose.
    // Commanders resist: a third of the duration and push, with a short recoil.
    void Terrorize(Vector3 center,float radius,float seconds,float push){
        float r2=radius*radius;int count=0;
        foreach(var e in army){
            if(e.hp<=0)continue;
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

    void QeniBlood(Vector3 at,float scale,float tint){
        for(int j=0;j<7;j++){
            float a=j*2.399f+tint;
            Puff(at+new Vector3(.1f*Sin(a),.05f,.1f*Cos(a)),
                new Vector3(Cos(a)*2.4f*scale,.9f+Sin(j*1.7f)*.9f, Sin(a)*2.4f*scale),1.35f*scale,
                bloodTint);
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
        qeniMotion.shiver+=qeniShake*.55f;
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
            float speed=wave==1?4.85f:Min(5.8f,4.2f+.13f*wave);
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
        pops.Add(new Pop{id=e.number,point=Frame.Project(at+Vector3.up*(e.boss?5.5f:3.46f)),at=clock,damage=amount});
    }
    void QeniTake(Fighter e){
        army.Remove(e);
        if(e.a==bearer){
            if(army.Count>0){
                bearer=army[0].a;bearer.flag=e.a.flag;bearer.flag.SetParent(bearer.root,false);
            }else bearer=null;
        }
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
        Fighter primary=QeniAlive(qeniVictim)?qeniVictim:null;
        if(primary!=null){
            Vector3 offset=primary.position-center;offset.y=0;
            if(offset.sqrMagnitude>(qeniSmashRadius+1.2f)*(qeniSmashRadius+1.2f))primary=null;
        }
        if(primary==null){
            float nearest=qeniSmashRadius*qeniSmashRadius;
            foreach(var e in army){
                if(e.hp<=0)continue;
                Vector3 offset=e.position-center;offset.y=0;
                float d=offset.sqrMagnitude;
                if(d<nearest){nearest=d;primary=e;}
            }
        }
        if(primary!=null){
            if(primary.boss){
                qeniBossHits++;
                int amount=RoundToInt(600*mult[tier]+primary.total*.06f);
                Hit(primary,amount,null,null,false,true);
                if(primary.hp>0){
                    primary.attack=0f;primary.recoil=0f;primary.a.Flinch(1f);
                    primary.terror=Max(primary.terror,.55f);
                }
                qeniVictim=primary;
            }else{
                int lost=primary.hp;
                QeniPop(primary,lost,primary.position);
                Vector3 at=primary.position;
                qeniMeal=primary.a.root;qeniMealScale=qeniMeal.localScale.x;
                var shadow=qeniMeal.childCount>0?qeniMeal.GetChild(0):null;
                if(shadow)shadow.gameObject.SetActive(false);
                QeniTake(primary);
                // Mark it dead so arrows already in flight drop their target instead of
                // running a second death/tumble on the body that is being eaten.
                primary.hp=0;
                qeniVictim=null;
                QeniBlood(at+Vector3.up*1.45f,1.25f,0f);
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
            Hit(e,amount,null,null,false,true);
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
            if(qeniMeal!=null)QeniBlood(qeniMeal.position+Vector3.up*.6f,1.05f,1f);
            else if(boss)QeniBlood(qeniVictim.position+Vector3.up*2.1f,1.2f,2f);
        }
        float u=Clamp01(qeniBeatTime/qeniBeatLength);
        qeniMotion.mode=4;qeniMotion.action=u;
        qeniMotion.crouch=.17f;qeniMotion.pitch=6f+2f*Sin(clock*17f);
        qeniMotion.roll=Sin(clock*23f)*1.5f;
        qeniMotion.shiver=1f;
        qeniMotion.headPitch=33f+5f*Sin(clock*21f);
        qeniMotion.headYaw=11f*Sin(clock*18f)+5f*Sin(clock*9.7f);
        qeniMotion.jaw=6f+12f*(.5f+.5f*Sin(clock*24f));
        qeniMotion.headReach=.05f;qeniMotion.tailPitch=-22f;
        if(boss){
            if(!qeniRendDone&&qeniBeatTime>=.30f){
                qeniRendDone=true;
                qeniBossHits++;
                Fighter target=qeniVictim;
                int amount=RoundToInt(450*mult[tier]+target.total*.05f);
                Hit(target,amount,null,null,false,true);
                if(QeniAlive(target)){
                    target.attack=0f;target.recoil=Max(target.recoil,.55f);
                    target.terror=Max(target.terror,.9f);target.a.Flinch(1f);
                }
                QeniBlood(target.position+Vector3.up*2.15f,1.3f,3f);
                qeniShake=.65f;impactShake=Max(impactShake,.24f);
                Play(AudioCue.HoundFeast,.72f);
            }
        }else if(!qeniCrunchDone&&qeniBeatTime>=.48f){
            qeniCrunchDone=true;
            Play(AudioCue.HoundFeast,.68f);
            if(qeniMeal!=null)QeniBlood(qeniMeal.position+Vector3.up*.5f,.9f,4f);
            qeniShake=.42f;
        }
        if(qeniBeatTime>=qeniBeatLength){
            if(qeniMeal!=null){
                QeniBlood(qeniMeal.position+Vector3.up*.35f,1.1f,5f);
                Destroy(qeniMeal.gameObject);qeniMeal=null;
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

    // The soldier is dragged down and held under the jaws: face-down, shaking,
    // shrinking into the hound's mouth until the swallow at the end of the feed.
    void AnimateQeniMeal(){
        if(qeniMeal==null)return;
        float u=Clamp01(qeniBeatTime/Max(.01f,qeniBeatLength));
        Vector3 dir=qeni.root.forward;dir.y=0;dir.Normalize();
        float sink=SmoothStep(0,1,InverseLerp(.5f,1f,u));
        float shake=Sin(clock*37f)*11f+Sin(clock*29f)*7f;
        float roll=Sin(clock*31f)*24f*(1f-sink*.6f);
        var rot=Quaternion.LookRotation(-dir,Vector3.up)*Quaternion.Euler(84f+shake,0f,roll);
        Vector3 at=qeniPos+dir*2.18f+Vector3.up*(.12f-sink*.10f);
        qeniMeal.SetPositionAndRotation(at,rot);
        qeniMeal.localScale=Vector3.one*(qeniMealScale*.86f*(1f-sink*.97f));
    }

    // Follow-cam close-up for F9. It frames the hound, the pinned meal and the
    // cowering rank around them; it is a showcase camera, never needed to play.
    void QeniCamera(float seconds){
        if(paused||inspecting)seconds=0f;
        var c=world.camera;
        c.orthographic=false;c.nearClipPlane=.1f;
        Vector3 heading=qeni.root.forward;heading.y=0;
        if(heading.sqrMagnitude<.001f)heading=Vector3.back;
        heading.Normalize();
        if(!tracking){
            tracking=true;cameraAge=0f;focus=qeniPos;pan=heading;shotWidth=1f;
        }
        cameraAge+=seconds;
        float ease=1f-Exp(-seconds*9f);
        pan=Vector3.Lerp(pan,heading,ease);
        Vector3 anchor=qeniPos+Vector3.up*1.42f;
        focus=Vector3.Lerp(focus,anchor,1f-Exp(-seconds*15f));
        focus=anchor+Vector3.ClampMagnitude(focus-anchor,1.5f);
        float close=qeniBeat==QeniBeat.Feed?1f:qeniBeat==QeniBeat.Crush?.85f:0f;
        // Pull back for the pounce and the howl so the whole dog, the landing and
        // the cowering rank stay in frame; push in while the hound is feeding.
        // Stalking and howling use a higher angle so raised shields around the
        // hound cannot hide it from the lens.
        float high=qeniBeat==QeniBeat.Stalk?.70f:qeniBeat==QeniBeat.Crouch?.55f:
            qeniBeat==QeniBeat.Feed?.22f:qeniBeat==QeniBeat.Howl?.85f:0f;
        qeniViewHigh=Lerp(qeniViewHigh,high,1f-Exp(-seconds*4.5f));
        float want=qeniBeat==QeniBeat.Pounce?1.16f:qeniBeat==QeniBeat.Howl?1.05f:
            qeniBeat==QeniBeat.Feed?.92f:qeniBeat==QeniBeat.Crush?.95f:
            qeniBeat==QeniBeat.Crouch?.99f:1.04f;
        shotWidth=Lerp(shotWidth,want,1f-Exp(-seconds*5.5f));
        float arc=Sin(cameraAge*1.23f);
        Vector3 fwd=pan;fwd.y=0f;
        if(fwd.sqrMagnitude<.001f)fwd=Vector3.back;
        fwd.Normalize();
        Vector3 right=Vector3.Cross(Vector3.up,fwd);
        // Three-quarter front view: the camera leads the hound so its face, the pinned
        // meal and the cowering rank stay in frame instead of the enemy's backs.
        Vector3 center=focus+Vector3.up*(.04f+.10f*close)+fwd*.72f;
        Vector3 offset=(fwd*Lerp(5.2f,4.5f,qeniViewHigh)+right*(4.9f+arc*1.2f)
            +Vector3.up*(Lerp(3.15f,5.6f,qeniViewHigh)+.45f*close))*shotWidth;
        Vector3 jolt=qeniShake*.085f*(ReducedMotion?.32f:1f)*new Vector3(Sin(clock*103f),Cos(clock*137f),0f);
        c.transform.position=center+offset+jolt;
        c.transform.LookAt(center+Vector3.up*.08f-pan*.18f);
        c.transform.Rotate(0f,0f,arc*1.65f+qeniShake*.95f*(ReducedMotion?.35f:1f));
        c.fieldOfView=42f+10f*(shotWidth-1f);
        c.ResetProjectionMatrix();
    }
}
