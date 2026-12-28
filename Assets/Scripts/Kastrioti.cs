using UnityEngine;
using static UnityEngine.Mathf;

public partial class Siege {
    // The heroes stand half a head above the ranks. heroStep is the latest growth; paces and
    // camera boxes scale with it, so the rhythm of the walk and the lens distance stay.
    const float heroStep=1.15f,heroGrowth=1.15f*1.10f*heroStep,heroSize=1.63f*heroGrowth;
    const float cutRadius=11.5f,spinRadius=13f,slamRadius=16f;
    EagleRig eagle;
    EagleEffects wake;
    float shotWidth;
    Vector3 pan;
    Vector3 mark,look,focus;
    // Track distance along the curved road, plus a small offset across it.
    float roadT,laneOffset,roadSpeed,sideSpeed,patrolTime,patrolDir,turnSpeed;
    float startT,endT,startLane,alert;
    float retiredAt,eagleEnd,stepTime,waitUntil,paceBlend,elevation,shake,cameraAge,holdTime;
    int stage=-1,link,swings,slashes,finishers,damageDone;
    bool tracking;
    Vector3 facing;
    float heroHurt=-9;const float staggerTime=.45f;
    static readonly float[] duration={.405f,.361f,.54f,.856f};
    static readonly float[] contact={.476f,.471f,.4f,.602f};

    void Summon(){
        RetireMarksman();
        RetireEagle();
        var root=new GameObject("Gjergj Kastrioti").transform;
        root.localScale=Vector3.one*heroSize;
        world.Shadow(root,1.01f,.79f);
        eagle=new EagleRig(root);
        wake??=new EagleEffects();
        swings=slashes=finishers=damageDone=link=0;
        waitUntil=clock;heroHurt=-9;eagleEnd=clock+20;
        roadT=route.length-2.5f;patrolDir=-1;
        patrolTime=roadSpeed=sideSpeed=laneOffset=turnSpeed=alert=0;
        mark=route.Point(roadT);look=-route.Forward(roadT);
        root.SetPositionAndRotation(mark,Quaternion.LookRotation(look));
        eagle.Pose(-1,0,0,0,clock,dt,0,0,0);
        Play(AudioCue.Skenderbeu);HudNotice("Skënderbeu",false,2.4f);Enter(Cast.Skenderbeu);
    }
    void RetireEagle(){
        if(eagle!=null){retiredAt=clock;Destroy(eagle.root.gameObject);eagle=null;}
        wake?.Clear();stage=-1;
        portraitView=tracking=false;holdTime=shake=paceBlend=elevation=0;
    }
    Vector3 RoadPosition(){
        return route.Point(roadT)+Vector3.Cross(Vector3.up,route.Forward(roadT))*laneOffset;
    }
    void MoveOnRoad(float front){
        // React to the first spawn, including troops still entering below the camera.
        // Keep the blow itself on screen, with the enemy inside the damage zone.
        bool hunting=front>0;
        float wanted,side;
        if(hunting){
            // Advance on the approaching column instead of running into the map edge.
            float intercept=Max(front+4.1f,15.8f+.72f*Max(0,9.45f-front));
            float gap=intercept-roadT;
            wanted=Clamp(gap*5,-34,34);
            side=1.05f*Clamp01((10-front)*.25f)*(link%2==0?1:-1);
            facing=route.Point(front)-mark;
        }else{
            patrolTime+=dt;
            if(roadT>route.length-5)patrolDir=-1;
            if(roadT<19)patrolDir=1;
            wanted=patrolDir*(4.25f+.56f*Sin(patrolTime*2.3f));
            side=1.39f*Sin(patrolTime*1.46f);
        }
        roadSpeed=MoveTowards(roadSpeed,wanted,dt*(hunting?145:20));
        sideSpeed=MoveTowards(sideSpeed,Clamp((side-laneOffset)*4,-4,4),dt*18);
        roadT=Clamp(roadT+roadSpeed*dt,13.8f,route.length-2);
        laneOffset+=sideSpeed*dt;
        var next=RoadPosition();
        if(!hunting){
            // Backpedal in guard for a few steps before turning up the road.
            facing=patrolDir>0&&roadT<24 ? -route.Forward(roadT) : next-mark;
        }
        if(facing.sqrMagnitude>.000001f)facing.Normalize();else facing=look;
        mark=next;
    }
    // Commit only the last few metres of a charge. Retarget between cuts.
    void Engage(float front){
        stage=link;swings++;stepTime=0;
        startT=roadT;startLane=laneOffset;
        endT=Abs(roadT-front)<=5.7f&&roadT>=front+1 ? roadT : Clamp(front+3.55f,15.4f,route.length-1.8f);
        facing=-route.Forward(front);
        roadSpeed=sideSpeed=0;
        if(stage==0)Play(AudioCue.HeroSwing,.9f);
    }
    void BladeHit(bool heavy){
        int contacts=0,beforeDamage=damageDone;
        var impactCenter=Vector3.zero;
        float radius=heavy?slamRadius:stage==2?spinRadius:cutRadius;
        // The first cut falls from his right to his left, the second comes back up.
        float calm=ReducedMotion?.6f:1;
        var aside=Vector3.Cross(Vector3.up,look);
        var across=stage==1?aside+Vector3.up*.42f:-aside-Vector3.up*(stage==2?0:.42f);
        int power=heavy?6400:stage==2?2600:stage==1?2950:2400;
        for(int i=army.Count-1;i>=0;i--){
            Fighter f=army[i];if(f.t<10)continue;
            float wide=radius+f.kind.girth;
            if((f.position-mark).sqrMagnitude>wide*wide)continue;
            // One cut through ordinary ranks. Even maximum-health commanders go
            // down in two contacts, or immediately on the winged landing.
            int floor=heavy?f.total:CeilToInt(f.total*(f.boss?.52f:.63f));
            int amount=Max(power*mult[tier],floor);
            damageDone+=Min(amount,f.hp);contacts++;impactCenter+=f.position;
            Vector3 point=f.At(f.boss?2.6f:1.72f);
            if(contacts<=9){
                wake.Strike(point,heavy?(f.position-mark).normalized+Vector3.up*.8f:across,(f.boss?1.5f:1.1f)*calm,clock);
                Scatter(point);Puff(f.position+Vector3.up*.3f,(f.position-mark).normalized*2.4f+Vector3.up*1.1f,2.1f);
            }
            HitFor(heroDeed,f,amount,null,true);
            // A commander who survives a cut strikes back, and Skënderbeu takes it on the shield. Not in the
            // drill, whose checks count on the plain rhythm of his cuts.
            if(f.hp>0&&f.boss&&f.a.engine==null&&!heavy&&!drill&&clock>heroHurt+2.5f){f.riposte=clock-.02f;heroHurt=clock+.30f;waitUntil=heroHurt+staggerTime-.1f;}
            if(f.hp>0){f.attack=0;f.recoil=f.boss?.76f:1.15f;f.a.Flinch(heavy?1f:.72f);}
        }
        if(!heavy)wake.Slash(mark+Vector3.up*(stage==2?2.1f:2.9f),look,across.normalized,radius*(ReducedMotion?.7f:.92f),stage==2?180:66,clock);
        if(heavy){
            wake.Pulse(mark,radius,true,clock);wake.Quake(mark,route.Forward(roadT),radius*.6f*calm,clock);
            finishers++;Play(AudioCue.ThunderSlam,1f);
            for(int j=0;j<18;j++){
                Vector3 radial=new Vector3(Sin(j*2.4f),0,Cos(j*2.4f));
                Puff(mark+radial*1.7f,radial*4+Vector3.up*(1.46f+.6f*Sin(j)),3.5f);
            }
        }
        if(contacts>0){
            // Keep a single readable total above the struck ranks.
            pops.Add(new Pop{id=-1,point=impactCenter/contacts+Vector3.up*5.4f,
                at=clock,damage=damageDone-beforeDamage});
            slashes+=contacts;
            shake=(heavy?1:.61f)*(ReducedMotion?.32f:1f);holdTime=(heavy?.078f:.043f)*(ReducedMotion?.45f:1f);
            Play(AudioCue.SteelHit,.9f);if(heavy)Play(AudioCue.GateHit,.6f);
        }
    }
    void Duel(bool rest=false){
        if(eagle==null)return;
        if(clock>=eagleEnd){RetireEagle();return;}
        shake=MoveTowards(shake,0,dt*6);
        var before=mark;
        float u=0;elevation=0;
        float front=0;
        if(!rest)foreach(var f in army)front=Max(front,f.t+f.kind.girth);
        alert=MoveTowards(alert,front>0||stage>=0?1:0,dt*(front>0?9:3));
        if(clock-dt<heroHurt&&clock>=heroHurt){
            var shield=mark+look*1.3f+Vector3.up*3.1f;
            Scatter(shield);wake.Burst(shield,clock);Play(AudioCue.SteelHit,.85f);shake=Max(shake,.5f*(ReducedMotion?.32f:1f));
        }
        bool reels=stage<0&&clock>=heroHurt&&clock<heroHurt+staggerTime;
        if(reels){roadSpeed=sideSpeed=0;roadT=Min(roadT+dt*1.5f,route.length-2);mark=RoadPosition();}
        else if(stage<0){
            if(front>=9.45f&&Abs(roadT-front-3.55f)<9.5f&&clock>=waitUntil)Engage(front);
            else MoveOnRoad(front);
        }
        if(stage>=0){
            float old=stepTime/duration[stage];stepTime+=dt;
            u=Clamp01(stepTime/duration[stage]);
            float arrival=stage==3?.57f:stage==2?.34f:.414f;
            float progress=SmoothStep(0,1,Clamp01(u/arrival));
            roadT=Lerp(startT,endT,progress);
            laneOffset=Lerp(startLane,0,progress);
            mark=RoadPosition();
            if(stage==3){
                float t=InverseLerp(.05f,.604f,u);
                elevation=2.85f*4*t*(1-t);
            }
            if(old<contact[stage]-.139f&&u>=contact[stage]-.139f)Play(AudioCue.HeroSwing,stage==3?.9f:.7f);
            if(old<contact[stage]&&u>=contact[stage])BladeHit(stage==3);
            if(stage==2&&old<.552f&&u>=.552f)Play(AudioCue.HeroSwing,.75f);
            if(stage==2&&old<.69f&&u>=.69f)BladeHit(false);
        }
        Vector3 travel=mark-before;
        float heading=Atan2(look.x,look.z)*Rad2Deg;
        float target=Atan2(facing.x,facing.z)*Rad2Deg;
        float yaw=SmoothDampAngle(heading,target,ref turnSpeed,stage>=0?.044f:front>0?.078f:.155f,1350,dt);
        look=Quaternion.Euler(0,yaw,0)*Vector3.forward;
        float turn=DeltaAngle(heading,yaw);
        float speed=travel.magnitude/dt;
        if(travel.sqrMagnitude>.058f)Puff(before+Vector3.up*.09f,-travel.normalized*2+Vector3.up*.98f,1.9f);
        paceBlend=MoveTowards(paceBlend,Clamp01(speed/8.7f),dt*8);
        eagle.root.SetPositionAndRotation(mark,Quaternion.LookRotation(look));
        var foot=eagle.Pose(stage,u,paceBlend,elevation,clock,dt,Vector3.Dot(travel,look),turn,alert,0,reels?(clock-heroHurt)/staggerTime:-1);
        if(foot!=null&&speed<14){
            Puff(foot.position-Vector3.up*.137f,Vector3.up*.32f-travel.normalized*.49f,.64f);
            Play(AudioCue.Footstep,portraitView?.5f:.28f);
        }
        if(stage>=0&&u>(stage==3?.36f:.195f)&&u<(stage==2?.85f:.75f))
            wake.Trace(eagle,swings,clock);
        if(u>=1){
            waitUntil=Max(waitUntil,clock+(stage==3?.09f:.012f));link=(stage+1)%4;stage=-1;
        }
    }
}
