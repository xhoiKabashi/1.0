using UnityEngine;
using static UnityEngine.Mathf;

// A soldier with a hero's body: textured, skinned and moved by the heroes' clips.
// Art/Hero makes the Serbian crossbowman, the German and the Italian rifleman, the Ottoman with sabre,
// spear or shield, the Greek and the Roman with shield and sword or spear, and their commanders in capes, the archer and the rifleman of the castle and the five UÇK soldiers. Actor drives them with the same numbers as the others.
public sealed partial class ArmsMan : SkinnedRig {
    // He is as tall as the soldiers of the other armies.
    const float growth=1.19f,palmToWrist=.117f;
    enum Drill {Shoot,Swing,Thrust,Jab,Bayonet,Draw}
    readonly Drill drill;
    readonly bool sabre;                                    // its edge is on the other side of the hilt
    readonly float fore=.27f;                               // where the left hand holds a gun
    readonly float lift;                                    // and how far above the wrist of the stock
    readonly float rise,lower;                              // the fore-end above the grip of an AK-47, and how much lower he holds it
    readonly Vector3 muzzle=new(0,.045f,.58f);
    readonly Transform shield;readonly float low;           // and how much lower than a small one he holds it
    Transform weapon;                                       // what his hands are on
    // A defender of the castle: the bow, its string and the arrow, and the long rifle he gets later.
    readonly Transform bow,line,arrow,musket;
    readonly float brace;                                   // from the grip to the string at rest
    readonly HeroCape cape;
    readonly HeroPose mix,upright;
    readonly HeroModel.Clip walk,run;
    readonly float own;                                     // his own moment, 0 to 1
    float phase,pace,recoil,last;
    // Set from outside: how deep he crouches, how far his feet are drawn up in a jump, and 0 to 1 through a change of magazine.
    public float crouch,tuck,reload;
    public float kneel,raise;                               // down on his right knee, 0 to 1; how far up he aims, in degrees

    static readonly string[] models={"Serb","SerbChief","Nazi","NaziChief","Ottoman","OttomanChief",
        "Greek","GreekChief","Italian","ItalianChief","Roman","RomanChief","Archer","Rifleman",
        "UckLeader","UckRifleman","UckVeteran","UckScout","UckRecon","Sniper"};
    // The first army has older names for its men.
    static string Model(string role)=>role.StartsWith("Guard")?"Ottoman":role=="Chief"?"OttomanChief":role=="Bow"?"Archer":role;
    public static bool Has(string role)=>System.Array.IndexOf(models,Model(role))>=0;
    public static void Preload(){foreach(var id in models)HeroModel.Load(id);}

    public ArmsMan(Transform parent,string role,float own):base(parent,Model(role),Model(role).EndsWith("Chief")||role.StartsWith("Uck")||role=="Sniper"?0:(int)(own*61)%HeroModel.looks){
        root.localScale=Vector3.one*growth;
        this.own=phase=own;
        string id=Model(role);bool leader=id.EndsWith("Chief");
        sabre=id.StartsWith("Ottoman")||id=="ItalianChief";
        // Two of three Greeks fight with the spear, one of three Romans with the pilum.
        bool ancient=id=="Greek"||id=="Roman",spear=ancient&&(id=="Greek"?own<.66f:own<.34f);
        drill=role=="GuardPike"?Drill.Thrust:spear?Drill.Jab:id=="Italian"?Drill.Bayonet:
            sabre||ancient||leader&&id!="NaziChief"?Drill.Swing:Drill.Shoot;
        weapon=bones[model.Bone(spear||drill==Drill.Thrust?"Spear":"Weapon")];
        if(id=="Ottoman"){
            // Every Ottoman has all the weapons; those that he leaves at home vanish.
            shield=bones[model.Bone("Shield")];
            foreach(var part in new[]{"Weapon","Spear","Shield"}){
                var b=bones[model.Bone(part)];
                if(b!=weapon&&(part!="Shield"||role!="Guard"))b.localScale=Vector3.zero;
            }
            if(role!="Guard")shield=null;
        }
        if(ancient){
            shield=bones[model.Bone("Shield")];low=id=="Roman"?.20f:.07f;
            bones[model.Bone(spear?"Weapon":"Spear")].localScale=Vector3.zero;
            if(!spear)bones[model.Bone("Hilt")].localScale=Vector3.zero;     // the scabbard is empty
        }
        if(id=="Italian"){fore=.33f;muzzle=new(0,.047f,1.10f);}
        if(id=="Nazi"){fore=.33f;muzzle=new(0,.047f,.98f);}
        if(id=="NaziChief"){fore=.24f;muzzle=new(0,.10f,.68f);}
        if(id.StartsWith("Uck")){rise=.075f;lower=.055f;fore=.33f;muzzle=new(0,.102f,.77f);}
        if(id=="Sniper"){rise=.10f;lower=.06f;fore=.42f;muzzle=new(0,.138f,1.07f);}
        if(model.Bone("String")>=0){
            drill=Drill.Draw;bow=weapon;line=bones[model.Bone("String")];arrow=bones[model.Bone("Arrow")];
            brace=line.localPosition.y;musket=bones[model.Bone("Musket")];
            fore=.42f;lift=.04f;lower=-.05f;muzzle=new(0,.073f,1.02f);Arm(false);
        }
        walk=model.clips["Walk"];run=model.clips["Run"];mix=new HeroPose(model.animated);upright=new HeroPose(model.animated);
        if(leader)cape=new HeroCape(model,bones,root,id is "NaziChief" or "SerbChief" or "OttomanChief"?.055f:.08f);
    }
    // The tip of the bolt or the end of the barrel.
    public Vector3 Chest=>bones[spine2].position;
    public Vector3 Muzzle=>weapon.TransformPoint(muzzle);

    // The archers of the castle put their bows away for rifles and dress as riflemen, and back again.
    public void Arm(bool gun){
        if(!bow)return;
        weapon=gun?musket:bow;Change(gun?"Rifleman":"Archer");
    }

    // way: how far he has come, in his own size. act rises to 1 at the shot or blow and falls again.
    public void Pose(float time,float dt,float way,float act,bool falling,float jolt,float cheer,float fear,float side){
        Detail();
        if(bow&&way==0&&pace<.05f){Stand(time,dt,act,falling,jolt,cheer,side);return;}
        way/=growth;
        pace=Lerp(pace,dt>0?Abs(way)/dt:0,1-Exp(-dt*9));
        float fast=SmoothStep(0,1,InverseLerp(1.9f,3.3f,pace));
        float length=Lerp(walk.speed*(walk.frames-1),run.speed*(run.frames-1),fast)/30;
        phase=Repeat(phase+Clamp(way/length,-2.5f*dt,2.5f*dt),1);
        pose.Sample(walk,phase*(walk.frames-1));
        mix.Sample(run,phase*(run.frames-1));pose.Blend(mix,fast);
        float still=1-SmoothStep(0,1,InverseLerp(.12f,.95f,pace));
        mix.Sample(idle,Repeat((time+own*7)*30,idle.frames-1));
        // The heroes wait in a deep fencing stance; a soldier in a queue stands straighter.
        mix.Blend(upright,.55f);pose.Blend(mix,still);
        for(int i=0;i<model.animated;i++)bones[i].localRotation=pose.turn[i];
        bones[hips].localPosition=model.joint[hips]+pose.hip+Vector3.up*(cheer*.05f*Abs(Sin(time*8.6f+own*6)));

        Kick(act,dt);
        Legs(dt,act,falling,jolt,fear,side,still);
        float breath=Sin(time*1.7f+own*6.28f),step=Sin(2*PI*phase)*(1-still);
        float ready=SmoothStep(0,1,act);
        // Blows and shots push him back; a frightened man leans away.
        float back=-25*jolt-13*fear-3*recoil;
        if(drill==Drill.Swing)Swing(ready,falling,back,step,breath,cheer);
        else if(drill==Drill.Thrust)Thrust(ready,back,step,breath,cheer);
        else if(drill==Drill.Jab)Jab(ready,falling,back,step,breath,cheer);
        else if(drill==Drill.Bayonet)Bayonet(ready,back,step,breath,cheer);
        else if(bow&&weapon==bow)Draw(0,false,back,breath,cheer);
        else Shoot(ready,back,step,breath,cheer);
        // The head stays behind when the chest is knocked away.
        Turn(neck,Quaternion.Euler(13*jolt,still*(1-ready)*9*Sin(time*.7f+own*9)+side*14*jolt,side*5*jolt));
        cape?.Step(time,dt,Clamp01(pace*.2f+act*.3f));
    }
    // The feet keep to the ground while the weight above them moves: forward into a blow, back from a
    // hit, down for a landing. A foot that stands stays where it is until the clip lifts it.
    readonly Vector3[] stand=new Vector3[2];readonly float[] hold=new float[2];readonly Vector3[] knees=new Vector3[2];
    readonly bool[] held=new bool[2];
    void Legs(float dt,float act,bool falling,float jolt,float fear,float side,float still){
        float s=root.lossyScale.x,ankle=model.joint[sides[0].foot].y;
        Vector3 a0=bones[sides[0].foot].position,a1=bones[sides[1].foot].position;
        int front=root.InverseTransformPoint(a0).z>root.InverseTransformPoint(a1).z?0:1;
        // Weight: a swing first goes back, then a step into it.
        float lift=falling?0:Sin(PI*Clamp01(act*1.15f)),cut=SmoothStep(0,1,InverseLerp(.45f,1,act));
        bool stab=drill==Drill.Thrust||drill==Drill.Jab||drill==Drill.Bayonet;
        float lunge=drill==Drill.Swing?.20f*cut-.08f*lift*(1-cut):stab?.27f*cut-.09f*lift*(1-cut):0;
        float stepOut=(drill==Drill.Swing?.24f:stab?.34f:0)*cut*still;
        float hard=SmoothStep(0,1,InverseLerp(.35f,.95f,jolt));
        var weight=new Vector3(side*.03f*jolt,-.05f*jolt-.07f*hard-.10f*fear-.09f*Max(0,lunge)/.2f*cut-.40f*crouch-.52f*kneel,lunge-.10f*jolt-.06f*recoil-.05f*fear);
        for(int i=0;i<2;i++){
            var b=sides[i];
            knees[i]=bones[b.calf].position-(bones[b.thigh].position+(i==0?a0:a1))*.5f+root.forward*(.05f*s);
        }
        Quaternion shoe0=bones[sides[0].foot].rotation,shoe1=bones[sides[1].foot].rotation;
        bones[hips].localPosition+=weight;
        for(int i=0;i<2;i++){
            var clip=i==0?a0:a1;
            float up=(clip.y-root.position.y)/s-ankle;
            bool down=up<(held[i]?.075f:.045f)&&tuck<=0&&dt>0;
            if(down&&!held[i]){stand[i]=clip;}
            var gap=stand[i]-clip;gap.y=0;
            if(gap.magnitude>.30f*s)down=false;
            held[i]=down;
            hold[i]=MoveTowards(hold[i],down?1:0,dt*(down?16:7));
            if(gap.magnitude>.6f*s)hold[i]=0;
            var at=clip+gap*SmoothStep(0,1,hold[i]);
            if(i==front&&stepOut>0)at+=root.forward*(stepOut*s)+Vector3.up*(.10f*s*Sin(PI*cut));
            if(i!=front&&hard>0)at+=root.forward*(-.20f*hard*still*s)+Vector3.up*(.07f*s*Sin(PI*hard));
            at+=Vector3.up*(tuck*(i==0?.34f:.22f)*s)+root.forward*(tuck*(i==0?.16f:-.12f)*s);
            var shoe=Quaternion.Slerp(i==0?shoe0:shoe1,(i==0?shoe0:shoe1)*Quaternion.Euler(28,0,0),tuck);
            if(kneel>0){
                // The left foot stands before him; the right knee is on the ground and its foot behind him, on the toes.
                at=Vector3.Lerp(at,root.TransformPoint(i==0?new Vector3(-.17f,ankle,.40f):new Vector3(.17f,ankle+.07f,-.42f)),kneel);
                knees[i]=Vector3.Lerp(knees[i].normalized,root.rotation*(i==0?new Vector3(-.12f,.5f,1):new Vector3(.15f,-.6f,1)).normalized,kneel);
                shoe=Quaternion.Slerp(shoe,root.rotation*Quaternion.Euler(i==0?0:58,i==0?-8:6,0),kneel);
            }
            Step(sides[i],at,knees[i],shoe);
        }
    }
    void Kick(float act,float dt){
        if(act<last-.004f&&last>.8f)recoil=1;
        recoil=Max(0,recoil-dt*6);last=act;
    }

    // At his place on the castle. There are fifty of him, so he skips the walk and the run.
    void Stand(float time,float dt,float act,bool falling,float jolt,float cheer,float side){
        pose.Sample(idle,Repeat((time+own*7)*30,idle.frames-1));pose.Blend(upright,.55f);
        for(int i=0;i<model.animated;i++)bones[i].localRotation=pose.turn[i];
        bones[hips].localPosition=model.joint[hips]+pose.hip+Vector3.up*(cheer*.05f*Abs(Sin(time*8.6f+own*6)));
        Kick(act,dt);
        float breath=Sin(time*1.7f+own*6.28f),back=-20*jolt-3*recoil;
        if(weapon==musket)Shoot(SmoothStep(0,1,act),back,0,breath,cheer);
        else Draw(act,falling,back,breath,cheer);
        Turn(neck,Quaternion.Euler(0,(1-act)*9*Sin(time*.7f+own*9)+side*8*jolt,0));
    }
    // The bow hangs in his left hand. It comes up, the right hand takes the string to his cheek and
    // lets go at the top of act; then the arm sinks again.
    void Draw(float act,bool falling,float back,float breath,float cheer){
        // Bow and string hand rise together, already apart; then the hand goes on to the cheek.
        float up=SmoothStep(0,1,act/.42f),pull=SmoothStep(0,1,InverseLerp(.30f,.85f,act));
        float blade=48*up+6,wave=cheer*(1-up);
        Turn(spine,Quaternion.Euler(back*.4f+2*up,blade*.3f,0));
        Turn(spine1,Quaternion.Euler(back*.3f+2*up,blade*.35f,0));
        Turn(spine2,Quaternion.Euler(back*.3f+3*up,blade*.35f,0));
        Turn(sides[0].shoulder,Quaternion.Euler(0,6*up,0));
        var drift=root.InverseTransformPoint(bones[spine2].position)-model.joint[spine2];
        // z runs along the bow and y back to the string. The enemy stands below the wall.
        // He stands sideways: the left arm straight out to the bow, the right fist at his cheek.
        Vector3 cheek=new(.19f,1.66f,.17f),grip=new(-.24f,1.56f,.74f),aim=(grip-cheek).normalized;
        var rest=Quaternion.LookRotation(new Vector3(-.10f,.86f,.50f),new Vector3(.25f,.35f,-1));
        var level=Quaternion.LookRotation(new Vector3(.16f,1,.30f),-aim);
        var place=Vector3.Lerp(new Vector3(-.42f,.98f+.01f*breath,.30f),grip,up);
        place+=new Vector3(-.10f,.86f,.02f)*wave;
        // Where the string hand goes is measured on the raised bow, so that it never follows a low bow across his body.
        var r=sides[1];float s=root.lossyScale.x,full=(grip-cheek).magnitude,drawn=Lerp(full-.15f,full,pull);
        var draws=new Vector3(1,.05f,-.6f);
        bow.SetLocalPositionAndRotation(drift+grip,level);
        Hold(r,new Vector3(0,drawn,0),Vector3.down,draws);
        Vector3 taken=bones[r.hand].position;var round=bones[r.hand].rotation;
        bow.SetLocalPositionAndRotation(drift+place,Quaternion.Slerp(rest,level,up));
        line.localPosition=arrow.localPosition=new Vector3(0,falling?brace:Lerp(brace,drawn,up),0);
        arrow.localScale=falling||act<.34f?Vector3.zero:Vector3.one;
        Hold(sides[0],0,Vector3.down,new Vector3(-.9f,-1,-.2f));
        // The right hand waits at the belt. It rises before his chest, never through it, takes the string on
        // its way back to the cheek and opens there at the shot.
        var fist=root.rotation*Quaternion.LookRotation(new Vector3(-.42f,-.35f,.9f),Vector3.up)*Quaternion.Inverse(r.grip);
        float sink=falling?up:0,arc=4*sink*(1-sink);
        var free=Vector3.Lerp(new Vector3(.40f,1.08f,.20f),new Vector3(.30f,1.68f,.02f),sink)+new Vector3(.14f,0,.12f)*arc;
        free+=new Vector3(.08f,.72f,.10f)*wave;
        var elbow=Vector3.Lerp(new Vector3(.7f,-1,-.7f),new Vector3(1,-.2f,-.5f),sink);
        float grab=falling?0:up;
        var at=root.TransformPoint(drift+free);var turn=fist;
        if(grab>0){
            at=Vector3.Lerp(at,taken,grab)+root.rotation*new Vector3(.20f,0,.06f)*(4*grab*(1-grab)*s);
            turn=Quaternion.Slerp(fist,round,grab);elbow=Vector3.Lerp(elbow,draws,Clamp01(grab*3));
        }
        Reach(r,at,turn,root.rotation*elbow);
        Turn(head,Quaternion.Euler(4*up,-blade*.72f,0));
    }

    void Shoot(float ready,float back,float step,float breath,float cheer){
        float blade=26*ready+4;
        Turn(spine,Quaternion.Euler(back*.4f+3*ready,blade*.3f,0));
        Turn(spine1,Quaternion.Euler(back*.3f+3*ready,blade*.35f,0));
        Turn(spine2,Quaternion.Euler(back*.3f+2*ready,blade*.35f,0));
        Turn(sides[0].shoulder,Quaternion.Euler(0,10+14*ready,0));
        var chest=bones[spine2];
        var drift=root.InverseTransformPoint(chest.position)-model.joint[spine2];
        // Across the chest on the march, the bow high on his left; at the shoulder for the shot.
        var across=Quaternion.LookRotation(new Vector3(-.46f,.50f+.10f*cheer,.62f))*Quaternion.Euler(2*breath+3*step,0,8);
        var level=Quaternion.Euler(-3-7*recoil+.6f*breath,-2,0);
        var turnTo=Quaternion.Slerp(across,level,ready);
        // Up at the wall: the rifle turns about its butt, and he leans back a little.
        float high=raise*ready;
        if(high!=0)turnTo=Quaternion.Euler(-high,0,0)*turnTo;
        var place=drift+Vector3.Lerp(new Vector3(.17f+.012f*step,1.13f+.22f*cheer,.33f),new Vector3(.15f,1.545f-lower,.44f-.05f*recoil),ready);
        if(high!=0)place+=Quaternion.Euler(-high,0,0)*Vector3.forward*.30f-Vector3.forward*.30f;
        weapon.SetLocalPositionAndRotation(place,turnTo);
        // The right hand lies around the wrist of a stock, or around the pistol grip of an AK-47.
        if(rise>0)Hold(sides[1],Vector3.zero,new Vector3(-.35f,.25f,.90f),new Vector3(.75f,-1,-.45f),new Vector3(0,.987f,.16f));
        else Hold(sides[1],0,Vector3.Lerp(new Vector3(-.55f,.75f,.10f),new Vector3(-.35f,.80f,.45f),ready),musket?Vector3.Lerp(new Vector3(1,-.7f,-.35f),new Vector3(1,-.3f,.15f),ready):new Vector3(.55f,-1,-.5f));
        // A new magazine: the left hand leaves the fore-end, pulls the old one down, takes a new one from
        // the belt and pushes it in.
        var grasp=new Vector3(0,rise+lift,fore);
        if(reload>0&&reload<1){
            Vector3 well=new(0,-.10f,.19f),belt=new(-.16f,-.38f,.02f);float r=reload*5;
            grasp=r<1?Vector3.Lerp(grasp,well,SmoothStep(0,1,r)):r<2?Vector3.Lerp(well,belt,SmoothStep(0,1,r-1)):
                r<2.6f?belt:r<3.6f?Vector3.Lerp(belt,well,SmoothStep(0,1,r-2.6f)):Vector3.Lerp(well,grasp,SmoothStep(0,1,(r-3.6f)/1.4f));
        }
        Hold(sides[0],grasp,Vector3.Lerp(new Vector3(.75f,.45f,.25f),new Vector3(.45f,.80f,.35f),ready),new Vector3(-.5f,-1,-.05f));
        Turn(head,Quaternion.Euler(6*ready-.75f*high,-blade*.7f,-7*ready));
    }
    // Both hands on the spear: upright across the body, then level and forward from the hip.
    void Thrust(float ready,float back,float step,float breath,float cheer){
        float twist=30*ready;
        Turn(spine,Quaternion.Euler(back*.4f+5*ready,twist*.3f,0));
        Turn(spine1,Quaternion.Euler(back*.3f+4*ready,twist*.35f,0));
        Turn(spine2,Quaternion.Euler(back*.3f+3*ready,twist*.35f,0));
        var drift=root.InverseTransformPoint(bones[spine2].position)-model.joint[spine2];
        var way=Vector3.Slerp(new Vector3(-.26f,.93f,.24f+.03f*step),new Vector3(-.10f,-.03f,1),SmoothStep(0,1,ready*1.6f));
        // Drawn back for a moment, then out to the full length of the arms
        float reach=Lerp(.16f,-.02f,Clamp01(ready*2.4f))+.34f*SmoothStep(0,1,InverseLerp(.45f,1,ready));
        var place=Vector3.Lerp(new Vector3(.27f,1.10f+.012f*breath+.25f*cheer,.27f),new Vector3(.24f,1.20f,reach),ready);
        weapon.SetLocalPositionAndRotation(drift+place,Quaternion.LookRotation(way,Vector3.right));
        var r=sides[1];var l=sides[0];
        Hold(r,0,Across(r,0),new Vector3(.8f,-1,-.6f));
        Hold(l,.42f,Across(l,.42f),new Vector3(-.7f,-1,-.2f));
        Turn(head,Quaternion.Euler(0,-twist*.8f,0));
    }
    // The spear in one hand behind the shield: upright on the march, over the rim of the shield for the thrust.
    void Jab(float ready,bool falling,float back,float step,float breath,float cheer){
        float level=SmoothStep(0,1,ready*2.1f),cut=SmoothStep(0,1,InverseLerp(.45f,1,ready));
        float yaw=22*level-44*cut,bow=-3*level+13*cut+back;
        Turn(spine,Quaternion.Euler(bow*.4f,yaw*.3f,0));
        Turn(spine1,Quaternion.Euler(bow*.3f,yaw*.35f,0));
        Turn(spine2,Quaternion.Euler(bow*.3f,yaw*.35f,0));
        var drift=root.InverseTransformPoint(bones[spine2].position)-model.joint[spine2];
        var way=Vector3.Slerp(new Vector3(.05f,.95f,.20f+.04f*step),new Vector3(-.10f,-.13f,1),level);
        var place=Vector3.Lerp(new Vector3(.43f,1.17f+.012f*breath+.3f*cheer,.27f+.03f*step),Vector3.Lerp(new Vector3(.38f,1.56f,-.06f),new Vector3(.24f,1.56f,.52f),cut),level);
        weapon.SetLocalPositionAndRotation(drift+place,Quaternion.LookRotation(way,Vector3.right));
        var r=sides[1];
        Hold(r,0,Across(r,0),new Vector3(.9f,-.8f,-.45f));
        Cover(drift,level*(1-cut),cut*.55f,step,breath);
        Turn(head,Quaternion.Euler(-bow*.5f,-yaw*.8f,0));
    }
    // The rifle across the chest, then the bayonet forward from the hip with the weight behind it.
    void Bayonet(float ready,float back,float step,float breath,float cheer){
        float level=SmoothStep(0,1,ready*1.9f),cut=SmoothStep(0,1,InverseLerp(.45f,1,ready)),twist=34*level;
        Turn(spine,Quaternion.Euler(back*.4f+4*level+4*cut,twist*.3f,0));
        Turn(spine1,Quaternion.Euler(back*.3f+3*level+3*cut,twist*.35f,0));
        Turn(spine2,Quaternion.Euler(back*.3f+2*level+3*cut,twist*.35f,0));
        Turn(sides[0].shoulder,Quaternion.Euler(0,10+12*level,0));
        var drift=root.InverseTransformPoint(bones[spine2].position)-model.joint[spine2];
        var across=Quaternion.LookRotation(new Vector3(-.46f,.50f+.10f*cheer,.62f))*Quaternion.Euler(2*breath+3*step,0,8);
        var place=Vector3.Lerp(new Vector3(.17f+.012f*step,1.13f+.22f*cheer,.33f),new Vector3(.22f,1.20f+.10f*cut,Lerp(.12f,.46f,cut)),level);
        weapon.SetLocalPositionAndRotation(drift+place,Quaternion.Slerp(across,Quaternion.LookRotation(new Vector3(-.10f,.10f,1)),level));
        Hold(sides[1],0,Vector3.Lerp(new Vector3(-.55f,.75f,.10f),new Vector3(-.45f,.80f,.30f),level),new Vector3(.65f,-1,-.6f));
        Hold(sides[0],fore,Vector3.Lerp(new Vector3(.75f,.45f,.25f),new Vector3(.55f,.75f,.25f),level),new Vector3(-.5f,-1,-.05f));
        Turn(head,Quaternion.Euler(0,-twist*.8f,0));
    }
    // The way from an arm to a place on the shaft, straight across it.
    Vector3 Across(Side b,float along){
        var line=Quaternion.Inverse(weapon.rotation)*(weapon.TransformPoint(0,0,along)-bones[b.arm].position);
        return Vector3.ProjectOnPlane(line,Vector3.forward).normalized;
    }
    // A hand round the stock at a distance along it. into is a first guess of the way from the wrist
    // to the wood; the palm then follows the forearm around it, so that the wrist never kinks.
    void Hold(Side b,float along,Vector3 into,Vector3 pole)=>Hold(b,Vector3.forward*along,into,pole);
    void Hold(Side b,Vector3 spot,Vector3 into,Vector3 pole)=>Hold(b,spot,into,pole,Vector3.forward);
    // bar: the way of what the hand closes around, towards the thumb; like into, as the weapon sees it.
    void Hold(Side b,Vector3 spot,Vector3 into,Vector3 pole,Vector3 bar){
        var tilt=Quaternion.FromToRotation(Vector3.forward,bar);var turn=weapon.rotation*tilt;into=Quaternion.Inverse(tilt)*into;
        float s=root.lossyScale.x;
        var arm=bones[b.arm].position;var place=weapon.TransformPoint(spot);
        pole=root.rotation*pole;
        float top=bones[b.fore].localPosition.magnitude*s,low=bones[b.hand].localPosition.magnitude*s;
        for(int i=0;i<4;i++){
            var wrist=place-turn*into.normalized*(palmToWrist*s);
            var line=Quaternion.Inverse(turn)*(wrist-Hinge(arm,wrist,pole,top,low)).normalized;
            float wide=new Vector2(line.x,line.y).magnitude;
            if(wide<.05f)break;
            // Across the stock or grip, with a lean along it of forty degrees at most
            line=new Vector3(line.x/wide,line.y/wide,Clamp(line.z/wide,-.84f,.84f)).normalized;
            into=Vector3.Slerp(into.normalized,line,.8f);
        }
        var palm=turn*Quaternion.LookRotation(into,Vector3.ProjectOnPlane(Vector3.forward,into));
        Reach(b,place-palm*Vector3.forward*(palmToWrist*s),palm*Quaternion.Inverse(b.grip),pole);
    }

    // The shield in front of his left shoulder; it swings aside for the blow.
    void Cover(Vector3 drift,float lift,float cut,float step,float breath){
        var l=sides[0];float s=root.lossyScale.x;
        var face=Quaternion.LookRotation(new Vector3(-.42f-.5f*cut,.06f,1),Vector3.up);
        shield.SetLocalPositionAndRotation(drift+new Vector3(-.30f-.08f*cut,1.33f-low+.02f*breath+.12f*lift,.36f-.04f*step-.10f*cut),face);
        var hold=shield.rotation*Quaternion.LookRotation(new Vector3(.75f,.25f,.6f),Vector3.up);
        Reach(l,shield.position-hold*Vector3.forward*(palmToWrist*s),hold*Quaternion.Inverse(l.grip),root.rotation*new Vector3(-.8f,-1,-.3f));
    }
    void Swing(float ready,bool falling,float back,float step,float breath,float cheer){
        // Up over the shoulder, down in front of him, and back to the guard along a lower path.
        float lift=falling?0:Sin(PI*Clamp01(ready*1.15f)),cut=falling?ready:SmoothStep(0,1,InverseLerp(.45f,1,ready));
        float yaw=24*lift-26*cut,bow=-8*lift+17*cut+back;
        Turn(spine,Quaternion.Euler(bow*.4f,yaw*.3f,0));
        Turn(spine1,Quaternion.Euler(bow*.3f,yaw*.35f,0));
        Turn(spine2,Quaternion.Euler(bow*.3f,yaw*.35f,0));
        var drift=root.InverseTransformPoint(bones[spine2].position)-model.joint[spine2];
        var guard=new Vector3(.40f,1.22f+.012f*breath,.30f+.05f*step);
        var place=Vector3.Lerp(guard,new Vector3(.20f,1.38f,.56f),cut);
        place=Vector3.Lerp(place,new Vector3(.36f,1.92f,.08f),Max(lift*(1-cut),cheer*.8f));
        var way=Vector3.Lerp(new Vector3(.10f,.93f,.30f+.05f*step),new Vector3(-.12f,-.18f,1),cut);
        way=Vector3.Lerp(way,new Vector3(.05f,.62f,-.70f),lift*(1-cut));
        // The edge leads the blow.
        weapon.SetLocalPositionAndRotation(drift+place,Quaternion.LookRotation(way,Vector3.Lerp(Vector3.forward,Vector3.down,cut)*(sabre?-1:1)));
        var r=sides[1];
        var fore=Quaternion.Inverse(weapon.rotation)*(weapon.position-bones[r.arm].position);
        var into=Vector3.ProjectOnPlane(fore,Vector3.forward).normalized+Vector3.forward*.15f;
        Hold(r,0,into,new Vector3(.9f,-1,-.45f));
        var l=sides[0];float s=root.lossyScale.x;
        if(shield){
            Cover(drift,lift,cut,step,breath);
            Turn(head,Quaternion.Euler(-bow*.5f,-yaw*.8f,0));
            return;
        }
        // The left hand rests closed at his belt and swings a little as he walks.
        var fist=root.rotation*Quaternion.LookRotation(new Vector3(.42f,-.10f,.9f),Vector3.up);
        var at=root.TransformPoint(drift+new Vector3(-.36f,1.17f+.1f*lift,.22f-.10f*step-.12f*cut));
        Reach(l,at,fist*Quaternion.Inverse(l.grip),root.rotation*new Vector3(-.7f,-1,-.7f));
        Turn(head,Quaternion.Euler(-bow*.5f,-yaw*.8f,0));
    }
}
