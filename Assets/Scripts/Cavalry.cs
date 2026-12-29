using UnityEngine;
using static UnityEngine.Mathf;
using System.Collections.Generic;

public partial class Siege {
    // Each rig shares one of the three sets of meshes exported by Cavalry.py.
    sealed class Lancer {
        public readonly Transform root,spine,neck,tail,knight,mantle,lance;
        public readonly Transform[] upper=new Transform[4],lower=new Transform[4],hoof=new Transform[4];
        public readonly Vector3[] hips=new Vector3[4];
        public readonly HashSet<Fighter> struck=new();
        public readonly int lane;
        public readonly float file,rank;
        public float stride,thrust,distance,turn;
        public Vector3 previous;
        public Lancer(Valley world,string coat,int side,float delay,float gap,float scale){
            lane=side;file=delay;rank=gap;
            root=new GameObject(coat+" · Kalorësia").transform;
            root.localScale=Vector3.one*scale;
            world.Shadow(root,1.1f,2.2f);
            spine=new GameObject("Withers").transform;
            spine.SetParent(root,false);
            Transform Mount(string id){
                var t=world.Part(coat+id,spine);
                t.localPosition-=Vector3.up*1.42f;
                return t;
            }
            Mount("Barrel");neck=Mount("Neck");tail=Mount("Tail");
            knight=Mount("Knight");mantle=Mount("Mantle");lance=Mount("Lance");
            // Keep the mantle and grip attached as the rider leans into the hit.
            foreach(var t in new[]{mantle,lance}){
                var bind=t.localPosition-knight.localPosition;
                t.SetParent(knight,false);
                t.localPosition=bind;
            }
            for(int j=0;j<4;j++){
                upper[j]=world.Part(coat+"Upper"+j,root);
                hips[j]=upper[j].localPosition-Vector3.up*1.42f;
                lower[j]=world.Part(coat+"Cannon"+j,root);
                hoof[j]=world.Part(coat+"Hoof"+j,root);
            }
            root.gameObject.SetActive(false);
        }
        static void Bone(Transform bone,Vector3 a,Vector3 b,float length){
            bone.localPosition=a;
            bone.localRotation=Quaternion.FromToRotation(Vector3.down,b-a);
            bone.localScale=new Vector3(1,(b-a).magnitude/length,1);
        }
        public void Pose(float metres,float bank){
            stride+=metres/(5.62f*root.localScale.x);
            float p=stride*PI*2, lift=Cos(p+.92f);
            turn=Lerp(turn,bank,.15f);

            spine.localPosition=Vector3.up*(1.426f+lift*.081f);
            spine.localRotation=Quaternion.Euler(3.6f*Sin(p),0,turn);
            neck.localRotation=Quaternion.Euler(5*Sin(p-.7f)-lift*2,1.5f*lift,0);
            tail.localRotation=Quaternion.Euler(13+7*lift,Sin(p*.5f)*14,0);
            knight.localRotation=Quaternion.Euler(9+lift*3+thrust*9,0,turn*.33f);
            mantle.localRotation=Quaternion.Euler(9+Sin(p-1)*8,Sin(p*.76f)*8,0);
            float raised=SmoothStep(0,1,InverseLerp(.65f,3.6f,distance));
            lance.localRotation=Quaternion.Euler(raised*Lerp(-29,15,thrust)-9-thrust*9-lift,-5*thrust,0);
            // Four-beat gallop. Plant the feet through stance, then fold the
            // fore knee forward and the hind hock back on the return stroke.
            for(int j=0;j<4;j++){
                float phase=Repeat(stride-(j<2?.42f:0)-.134f*(j%2),1);
                float swing=Clamp01((phase-.23f)/.77f);
                float reach=phase<.23f?.6463f-phase*5.62f:SmoothStep(-.6463f,.6463f,swing);
                float rise=Sin(swing*PI);
                var hip=spine.localPosition+spine.localRotation*hips[j];
                var foot=new Vector3(hips[j].x,.121f+.41f*rise,hips[j].z+reach);
                float bend=Sqrt(Max(0,.433f-(foot-hip).sqrMagnitude*.25f));
                var knee=Vector3.Lerp(hip,foot,.536f)+Vector3.Cross(Vector3.right,(hip-foot).normalized)*(j<2?1:-1)*(.047f+.86f*bend);
                Bone(upper[j],hip,knee,.695f);Bone(lower[j],knee,foot,.597f);
                hoof[j].localPosition=foot;
                hoof[j].localRotation=Quaternion.Euler(rise*(38-57*swing),0,0);
            }
        }
    }
    struct Fallen {
        public Transform root;
        public Vector3 start,direction;
        public Quaternion facing;
        public float time,scale;
        public bool wreck;public float ground; // where a drone comes to rest
        public Actor who;public Fall kind;public bool mirror;public float yaw;
    }
    readonly List<Fallen> falling=new();
    void KnockAway(Fighter foe,Lancer rider){
        Vector3 side=rider.root.right;
        float s=Vector3.Dot(side,foe.position-rider.root.position);
        if(Abs(s)<.15f)s=foe.number%2==0?1:-1;
        var direction=(side*Sign(s)+rider.root.forward*.53f).normalized;
        Drop(foe,direction,true);
    }
    // A soldier dies. A heavy blow throws him; otherwise his number decides how he goes down.
    void Drop(Fighter e,Vector3 direction,bool heavy){
        int n=e.number*7+wave*3;
        var kind=heavy?Fall.Thrown:(n%10) switch{0 or 3 or 6 or 9=>Fall.Back,1 or 5=>Fall.Side,2 or 7=>e.step>.5f?Fall.Face:Fall.Back,_=>Fall.Knees};
        // Struck from behind he goes down over his own feet.
        if(heavy&&Vector3.Dot(e.a.root.forward,direction)>.45f)kind=Fall.Face;
        Lay(e.a,direction,kind,n%2==0,((n*13)%7-3)*7);
        Litter(e,n);
    }
    void Lay(Actor a,Vector3 direction,Fall kind,bool mirror,float yaw){
        var root=a.root;
        root.GetChild(0).gameObject.SetActive(false); // remove projected foot shadow
        falling.Add(new Fallen{root=root,start=root.position,direction=direction,
            facing=root.rotation,time=clock,scale=root.localScale.x,who=a,kind=kind,mirror=mirror,yaw=yaw});
    }
    // Killed soldiers are thrown over, land, and lie where they fell for a moment before the
    // ground takes them. Soldiers crumble to dust there; wrecks sink. They never shrink.
    const float fallTime=.5f,lieTime=1.7f,sinkTime=.7f;
    // A blow makes a man blink for a moment, and not again at once: a machine gun must not make him flicker.
    const float blinkTime=.09f,blinkRest=1.2f;
    float Blink(float left)=>Direction.Current.hitFlash*(ReducedMotion?.4f:1)*Clamp01(left*1.5f);
    const int mostFallen=26;
    void Clear(Fallen body){if(body.who!=null)Dismiss(body.who);else Destroy(body.root.gameObject);}
    void Tumble(){
        for(int i=falling.Count-1;i>=0;i--){
            var body=falling[i];
            float age=clock-body.time;
            // In a slaughter the oldest go early.
            float lie=i<falling.Count-mostFallen?0:lieTime;
            if(body.who!=null&&(body.who.Jointed||body.kind==Fall.Flung)){
                if(Fold(body,age,lie)){Clear(body);falling.RemoveAt(i);}
                continue;
            }
            body.who?.Limp(age/fallTime);
            float u=Clamp01(age/fallTime),land=Clamp01((age-fallTime)/.17f);
            float s=body.scale;
            float angle=93*Pow(u,1.35f)-7*Sin(land*PI);
            var axis=Vector3.Cross(Vector3.up,body.direction).normalized;
            var rotation=Quaternion.AngleAxis(angle,axis)*body.facing;
            // Turn about the hips; lying down, the back rests a little above the road.
            float hip=1.15f*s;
            float rise=2.6f*u*(1-u)+Lerp(hip,.36f*s,Pow(u,1.6f))+.13f*Sin(land*PI);
            var centre=body.start+body.direction*(2.7f*(1-(1-u)*(1-u))+.35f*land);
            if(body.wreck){
                // A drone rolls out of the sky, twice round, and lies flat on its wings.
                rotation=Quaternion.AngleAxis(720*u,body.direction+Vector3.up*.4f)*body.facing;
                hip=0;rise=Lerp(0,body.ground+.42f-body.start.y,u*u);
            }
            float sink=Clamp01((age-fallTime-lie)/sinkTime);
            centre.y=body.start.y+rise-1.25f*s*sink*sink;
            body.root.SetPositionAndRotation(centre-rotation*Vector3.up*hip,rotation);
            if(u>=1&&age-dt<fallTime)for(int j=0;j<3;j++)
                Puff(centre-Vector3.up*.2f,new Vector3(Sin(j*2.1f)*1.5f,.5f,Cos(j*2.1f)*1.5f),1.25f);
            if(sink>=1){Clear(body);falling.RemoveAt(i);}
        }
    }
    const int dustPuffs=6;
    static readonly Color ash=new(1,.95f,.88f,.8f);
    // The body itself falls (Falls.cs); this moves the place under it. Returns true when he is gone.
    bool Fold(Fallen body,float age,float lie){
        float hit=ArmsMan.Impact(body.kind),u=Clamp01(age/hit),slide=1-(1-u)*(1-u),after=1-Exp(-4*Max(0,age-hit));
        bool thrown=body.kind==Fall.Thrown,flung=body.kind==Fall.Flung;
        float far=thrown?2.7f:flung?1.9f:body.kind==Fall.Face?.7f:.25f;
        var place=body.start+body.direction*(far*slide+(thrown||flung?.45f*after:0));
        if(thrown||flung)place.y+=(thrown?.95f:.5f)*4*u*(1-u);
        var facing=thrown?Quaternion.Slerp(body.facing,Quaternion.LookRotation(-body.direction),SmoothStep(0,1,age/.2f)):
            Quaternion.AngleAxis(flung?(body.mirror?-150:150)*slide:body.yaw*slide,Vector3.up)*body.facing;
        float sink=Clamp01((age-ArmsMan.Length(body.kind)-lie)/sinkTime);
        bool dust=body.who.Jointed;
        if(!dust)place.y-=1.0f*body.scale*sink*sink;
        body.root.SetPositionAndRotation(place,facing);
        if(dust){
            body.who.Die(body.kind,age,dt,body.mirror,clock);
            body.who.Mark(Blink(1-age/blinkTime),sink);
            // The dust rises where he was, a little more to the side every time.
            int puff=(int)(sink*dustPuffs),had=(int)(Clamp01(sink-dt/sinkTime)*dustPuffs);
            if(puff>had&&puff<dustPuffs){
                float a=puff*2.4f+body.yaw;var from=body.who.Chest;from.y=body.start.y+.25f;
                Puff(from+new Vector3(Sin(a),0,Cos(a))*.55f,new Vector3(Sin(a)*.35f+.3f,.95f,Cos(a)*.35f),1.7f,ash);
            }
        }
        if(age>=hit&&age-dt<hit){
            var chest=body.who.Chest;chest.y=body.start.y+.15f;
            for(int j=0;j<(thrown||flung?6:3);j++)
                Puff(chest,new Vector3(Sin(j*2.4f)*1.6f,.5f,Cos(j*2.4f)*1.6f),thrown?1.7f:1.25f);
        }
        return sink>=1;
    }
    readonly List<(Transform shard,Vector3 start,Vector3 velocity,float born)> fragments=new();
    void Scatter(Vector3 center){
        for(int j=0;j<12;j++){
            var velocity=new Vector3(Cos(j*2.4f)*5.2f,2+6*Sin(3.81f*j),Sin(j*2.4f)*5.2f);
            var shard=world.Part("Flint",null);
            shard.position=center;
            shard.rotation=Quaternion.LookRotation(velocity);
            fragments.Add((shard,center,velocity,clock));
        }
    }
    void AdvanceFragments(){
        for(int j=fragments.Count-1;j>=0;j--){
            var f=fragments[j];
            float t=clock-f.born;
            if(t>.32f){Destroy(f.shard.gameObject);fragments.RemoveAt(j);continue;}
            f.shard.position=f.start+f.velocity*t-Vector3.up*(9*t*t);
            f.shard.localScale=Vector3.one*(1-t/.32f);
        }
    }
    Lancer[] riders;
    ParticleSystem dust;
    int waiting,deployed,departed,impacts,inflicted;
    bool charging,follow;
    float lead,pace,lastCrash;
    readonly List<(Vector3 point,float start)> sparks=new();
    void InitCharge(){
        riders=new[]{
            new Lancer(world,"Ivory",0,0,0,1.16f),
            new Lancer(world,"Bay",-1,5,5,1.09f),
            new Lancer(world,"Onyx",1,9.6f,6.6f,1.1f),
            new Lancer(world,"Onyx",-1,14.3f,11.1f,1.07f),
            new Lancer(world,"Bay",1,19,12.7f,1.08f)
        };
        dust=new GameObject("Hoof dust").AddComponent<ParticleSystem>();
        dust.Stop(true,ParticleSystemStopBehavior.StopEmittingAndClear);
        var emission=dust.emission;emission.enabled=false;
        var shape=dust.shape;shape.enabled=false;
        var main=dust.main;main.simulationSpace=ParticleSystemSimulationSpace.World;
        main.maxParticles=512;main.playOnAwake=false;
        var opacity=dust.colorOverLifetime;opacity.enabled=true;
        var fade=new Gradient();
        fade.SetKeys(new[]{new GradientColorKey(new Color(.83f,.6f,.39f),0),new GradientColorKey(new Color(1,.88f,.66f),.52f)},
                     new[]{new GradientAlphaKey(.96f,0),new GradientAlphaKey(.46f,.53f),new GradientAlphaKey(0,1)});
        opacity.color=fade;
        var size=dust.sizeOverLifetime;size.enabled=true;
        size.size=new ParticleSystem.MinMaxCurve(1,AnimationCurve.EaseInOut(0,.22f,1,1));
        var shader=Resources.Load<Shader>("Plume");
        if(shader) dust.GetComponent<ParticleSystemRenderer>().sharedMaterial=new Material(shader);
        else {
            // A previously built player can use its bundled transparent sprite pass.
            shader=Shader.Find("Sprites/Default")??Shader.Find("UI/Default");
            if(shader){
                var cloud=new Texture2D(64,64,TextureFormat.RGBA32,false);
                for(int y=0;y<64;y++)for(int x=0;x<64;x++){
                    float f=Clamp01(1-new Vector2(x-31.5f,y-31.5f).sqrMagnitude/992);
                    cloud.SetPixel(x,y,new Color(1,1,1,f*f));
                }
                cloud.Apply();
                dust.GetComponent<ParticleSystemRenderer>().sharedMaterial=new Material(shader){mainTexture=cloud};
                Debug.Log("Dust shader "+shader.name);
            }else{
                dust.GetComponent<ParticleSystemRenderer>().enabled=false;
                Debug.LogWarning("Dust shading unavailable");
            }
        }
        dust.Pause();
    }
    void ClearCharge(){
        rides.Clear();rideDeed=null;charging=follow=false;waiting=deployed=departed=impacts=inflicted=0;
        foreach(var r in riders){r.root.gameObject.SetActive(false);r.struck.Clear();}
        foreach(var body in falling)Clear(body);
        falling.Clear();
        foreach(var f in fragments)Destroy(f.shard.gameObject);
        fragments.Clear();
        world.Gate(0);sparks.Clear();dust.Clear();
    }
    void QueueCharge(Archer by=null){waiting++;rides.Enqueue(Share(null,by));}
    void DeployCharge(){
        waiting--;charging=true;rideDeed=rides.Dequeue();lead=-6;pace=6.5f;lastCrash=-1;
        foreach(var r in riders){
            r.struck.Clear();r.distance=lead-r.file;r.stride=r.file*.314f;
            r.turn=r.thrust=0;r.previous=Road(r,r.distance)+Vector3.back*1.55f;
        }
        Play(AudioCue.Ride);HudNotice("Kalorësia   ·   5",false,2.5f);
        rideLock=false;Enter(Cast.Riders);
    }
    Vector3 Road(Lancer r,float d){
        var straight=route.Point(route.length)+Vector3.back*d;
        var center=Vector3.Lerp(straight,route.Point(route.length-d),SmoothStep(0,1,InverseLerp(.35f,6,d)));
        var lateral=Vector3.Cross(Vector3.up,route.Forward(route.length-d));
        return center+lateral*(r.lane*2.24f*SmoothStep(0,1,InverseLerp(2.45f,9.75f,d)));
    }
    void Puff(Vector3 at,Vector3 velocity,float size,Color? tint=null){
        dust.Emit(new ParticleSystem.EmitParams{
            position=at,velocity=velocity,startSize=size,startLifetime=.79f,startColor=tint??Color.white
        },1);
    }
    void Trample(Lancer r,Vector3 tip){
        var sweep=tip-r.previous;
        float ready=0;
        for(int i=army.Count-1;i>=0;i--){
            Fighter foe=army[i];
            if(foe.t<5||r.struck.Contains(foe))continue;
            var at=foe.position;
            if(foe.air){if(at.y>5)continue;at.y=tip.y;} // he lifts the lance to a drone that comes low
            var offset=at-r.previous;
            if(offset.sqrMagnitude<49&&Vector3.Dot(offset,r.root.forward)>0)ready=1;
            var near=r.previous+sweep*Clamp01(Vector3.Dot(offset,sweep)/Max(.00001f,sweep.sqrMagnitude));
            float radius=foe.kind.great?2.7f:foe.boss?1.94f:foe.air?2.3f:1.45f;
            if((at-near).sqrMagnitude>radius*radius)continue;
            r.struck.Add(foe);
            at=foe.position;
            int damage=RoundToInt(720*mult[tier]+foe.total*(foe.boss?.025f:.12f));
            impacts++;inflicted+=Min(foe.hp,damage);
            HitFor(rideDeed,foe,damage,r);
            if(foe.hp>0){foe.recoil=foe.boss?.74f:1.63f;foe.attack=0;foe.a.Flinch(.85f);}
            Scatter(at+Vector3.up*1.28f);
            sparks.Add((at+Vector3.up*1.28f,clock));
            for(int j=0;j<8;j++)Puff(at+Vector3.up*.15f,new Vector3(3*Sin(j*2.4f),1+j*.24f,3*Cos(j*2.4f)),2.55f);
            // The first crash of the charge stops time for a blink.
            if(impacts==1||(foe.boss&&lastCrash>0))holdTime=Max(holdTime,.055f*(ReducedMotion?.45f:1f));
            if(clock-lastCrash>.085f){Play(AudioCue.GateHit,.7f);Play(AudioCue.SteelHit,.8f);lastCrash=clock;}
        }
        r.thrust=MoveTowards(r.thrust,ready,dt*6);
    }
    void UpdateCharge(){
        Tumble();AdvanceFragments();
        if(dust.particleCount>0)dust.Simulate(dt,false,false,false);
        sparks.RemoveAll(s=>clock-s.start>.33f);
        if(!charging){
            if(waiting==0||mode!=Mode.March||Staging)return;
            DeployCharge();
        }
        pace=MoveTowards(pace,10.35f,dt*3.15f);
        lead+=pace*dt;
        world.Gate(SmoothStep(0,1,InverseLerp(-6,-2,lead))*(1-SmoothStep(0,1,InverseLerp(22,26,lead))));
        foreach(var r in riders){
            // Compress the single file into two staggered pairs beyond the doors.
            float file=lead-r.file;
            float d=file+(r.file-r.rank)*SmoothStep(0,1,InverseLerp(4,20,file));
            if(d<-5.2f)continue;
            if(d>route.length+3){
                if(r.root.gameObject.activeSelf){r.root.gameObject.SetActive(false);departed++;}
                continue;
            }
            if(!r.root.gameObject.activeSelf){r.root.gameObject.SetActive(true);deployed++;}
            var pos=Road(r,d);
            var dir=(Road(r,d+1)-Road(r,d-1)).normalized;
            var next=(Road(r,d+2)-pos).normalized;
            r.root.SetPositionAndRotation(pos,Quaternion.LookRotation(dir));
            float travel=Vector3.Distance(pos,Road(r,r.distance));
            float prior=r.stride;
            r.distance=d;
            var tip=pos+dir*1.55f;
            if(d>-.55f&&d<route.length-3)Trample(r,tip);
            r.previous=tip;
            r.Pose(travel,Clamp(-Vector3.SignedAngle(dir,next,Vector3.up)*.78f,-9,9));
            if(d<1.5f||d>route.length-5)continue;
            for(int k=0;k<4;k++){
                float phase=(k<2?.42f:0)+.134f*(k%2);
                if(Floor(prior-phase)==Floor(r.stride-phase))continue;
                float sign=k%2==0?-1:1;
                var foot=r.hoof[k].position;
                Puff(foot,Vector3.up*1.52f+r.root.right*sign*1.2f-dir*.86f,2.18f);
                Puff(foot,Vector3.up*.72f+r.root.right*sign*.64f-dir*2.7f,1.69f);
                if(k>=2||r.lane==0)Play(AudioCue.Hoof,r.lane==0?.7f:.42f);
            }
        }
        if(lead>route.length+3)follow=false;
        if(lead>route.length+16){charging=follow=false;world.Gate(0);}
    }
    bool rideLock;
    Vector3 rideEye,rideRate;
    float rideYaw,ridePitch;
    // Above the road in front of the gate as the doors swing open, then backwards down the road ahead of
    // the whole troop. On the last straight the camera stops and lets the riders go past.
    bool FollowCharge(float seconds){
        if(!charging||(!follow&&cast!=Cast.Riders)||lead<-5||lead>route.length+3){rideLock=false;return false;}
        if(paused||inspecting)seconds=0;
        const float fov=38;
        var captain=riders[0];
        float d=Clamp(lead,.5f,route.length-9);
        var at=Road(captain,d);
        var forward=(Road(captain,d+5)-Road(captain,d-3)).normalized;
        float face=Atan2(forward.x,forward.z)*Rad2Deg;
        float open=SmoothStep(0,1,InverseLerp(6,17,d));
        float yaw=face+180+Lerp(17,24,open),pitch=Lerp(35,41,open);
        if(lead<=route.length-9||!rideLock){
            if(!rideLock){rideYaw=yaw;ridePitch=pitch;}
            float follow=seconds>0?1-Exp(-seconds*2.6f):0;
            rideYaw=LerpAngle(rideYaw,yaw,follow);ridePitch=Lerp(ridePitch,pitch,follow);
            var view=Quaternion.Euler(ridePitch,rideYaw,0);
            var right=view*Vector3.right;
            subjects.Clear();
            Hold(at+forward*.6f,right,2.1f,0,5.4f);
            // Bring in the others one by one as they clear the doors.
            foreach(var r in riders){
                if(r==captain||!r.root.gameObject.activeSelf||r.distance<1.5f)continue;
                float joined=SmoothStep(0,1,InverseLerp(1.5f,7,r.distance));
                Hold(Vector3.Lerp(at,r.root.position,joined),right,1.6f,.5f,4.6f);
            }
            var eye=Compose(view,fov,BattleLayout.Action,54,out _);
            if(!rideLock){rideEye=eye;rideRate=Vector3.zero;rideLock=true;}
            else if(seconds>0)rideEye=Vector3.SmoothDamp(rideEye,eye,ref rideRate,.2f,Mathf.Infinity,seconds);
            // Hold the captain himself, whatever the others do.
            subjects.Clear();Hold(at+forward*.6f,right,1.7f,.4f,5f);
            rideEye=KeepInside(rideEye,view,fov,BattleLayout.Action);
            rideEye.y=Max(rideEye.y,world.Ground(rideEye.x,rideEye.z)+.8f);
        }else if(seconds>0){
            // Planted: turn the head after the riders still to come.
            var middle=Vector3.zero;int n=0;
            foreach(var r in riders)if(r.root.gameObject.activeSelf&&r.distance<route.length-4){middle+=r.root.position;n++;}
            if(n>0){
                var line=middle/n+Vector3.up*2.4f-rideEye;
                float wantYaw=Atan2(line.x,line.z)*Rad2Deg;
                float wantPitch=Atan2(-line.y,new Vector2(line.x,line.z).magnitude)*Rad2Deg+Atan(.30f*Tan(fov*.5f*Deg2Rad))*Rad2Deg;
                float turn=1-Exp(-seconds*3.2f);
                rideYaw=LerpAngle(rideYaw,wantYaw,turn);ridePitch=Lerp(ridePitch,wantPitch,turn);
            }
            subjects.Clear();
        }
        SetLens(rideEye,Quaternion.Euler(ridePitch,rideYaw,0),fov,.15f);
        ClearLens(at,6.5f,4,FloorLine(BattleLayout.Action,fov),2f);
        if(subjects.Count>0&&lead>0)CheckShot();
        return true;
    }
    void ChargeEffects(){
        foreach(var spark in sparks){
            float u=(clock-spark.start)/.33f;var at=OnScreen(spark.point);
            float intensity=1-Clamp01(u);
            float radius=13+68*Sqrt(u);
            var flash=new Color(1,.77f,.27f,intensity);
            for(int sign=-1;sign<=1;sign+=2){
                var axis=new Vector2(sign,.31f);
                Line(at,at+axis*radius*intensity,6*intensity,cream);
            }
            for(int j=0;j<11;j++){
                var vector=new Vector2(Cos(2.4f*j),Sin(2.4f*j))*(.67f+.33f*Cos(j*7));
                var point=at+vector*radius+Vector2.up*(u*u*36);
                Line(point-vector*intensity*36,point,7*intensity,flash);
                Gem(point.x,point.y,9*intensity,cream);
            }
        }
    }
}
