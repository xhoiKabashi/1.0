using UnityEngine;
using static UnityEngine.Mathf;

// A soldier of the road with a hero's body: textured, skinned and moved by the heroes' clips.
// Art/Hero makes the Serbian crossbowman, the German rifleman, the Ottoman with sabre, spear or
// shield, and their commanders in capes. Actor drives them with the same numbers as the others.
public sealed class ArmsMan : SkinnedRig {
    // He is as tall as the soldiers of the other armies.
    const float growth=1.19f,palmToWrist=.117f;
    enum Drill {Shoot,Swing,Thrust}
    readonly Drill drill;
    readonly bool sabre;                                    // its edge is on the other side of the hilt
    readonly float fore=.27f;                               // where the left hand holds a gun
    readonly Vector3 muzzle=new(0,.045f,.58f);
    readonly Transform weapon,shield;
    readonly HeroCape cape;
    readonly HeroPose mix,upright;
    readonly HeroModel.Clip walk,run;
    readonly float own;                                     // his own moment, 0 to 1
    float phase,pace,recoil,last;

    static readonly string[] models={"Serb","SerbChief","Nazi","NaziChief","Ottoman","OttomanChief"};
    // The first army has older names for its men.
    static string Model(string role)=>role.StartsWith("Guard")?"Ottoman":role=="Chief"?"OttomanChief":role;
    public static bool Has(string role)=>System.Array.IndexOf(models,Model(role))>=0;
    public static void Preload(){foreach(var id in models)HeroModel.Load(id);}

    public ArmsMan(Transform parent,string role,float own):base(parent,Model(role)){
        root.localScale=Vector3.one*growth;
        this.own=phase=own;
        string id=Model(role);bool leader=id.EndsWith("Chief");
        sabre=id.StartsWith("Ottoman");
        drill=role=="GuardPike"?Drill.Thrust:sabre||id=="SerbChief"?Drill.Swing:Drill.Shoot;
        weapon=bones[model.Bone(drill==Drill.Thrust?"Spear":"Weapon")];
        if(id=="Ottoman"){
            // Every Ottoman has all the weapons; those that he leaves at home vanish.
            shield=bones[model.Bone("Shield")];
            foreach(var part in new[]{"Weapon","Spear","Shield"}){
                var b=bones[model.Bone(part)];
                if(b!=weapon&&(part!="Shield"||role!="Guard"))b.localScale=Vector3.zero;
            }
            if(role!="Guard")shield=null;
        }
        if(id=="Nazi"){fore=.33f;muzzle=new(0,.047f,.98f);}
        if(id=="NaziChief"){fore=.24f;muzzle=new(0,.10f,.68f);}
        walk=model.clips["Walk"];run=model.clips["Run"];mix=new HeroPose(model.animated);upright=new HeroPose(model.animated);
        if(leader)cape=new HeroCape(model,bones,root,.055f);
    }
    // The tip of the bolt or the end of the barrel.
    public Vector3 Muzzle=>weapon.TransformPoint(muzzle);

    // way: how far he has come, in his own size. act rises to 1 at the shot or blow and falls again.
    public void Pose(float time,float dt,float way,float act,bool falling,float jolt,float cheer,float fear,float side){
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
        bones[hips].localPosition=model.joint[hips]+pose.hip+Vector3.up*(cheer*.05f*Abs(Sin(time*8.6f+own*6))-.10f*fear);

        if(act<last-.004f&&last>.8f)recoil=1;
        recoil=Max(0,recoil-dt*6);last=act;
        float breath=Sin(time*1.7f+own*6.28f),step=Sin(2*PI*phase)*(1-still);
        float ready=SmoothStep(0,1,act);
        // Blows and shots push him back; a frightened man leans away.
        float back=-20*jolt-13*fear-3*recoil;
        if(drill==Drill.Swing)Swing(ready,falling,back,step,breath,cheer);
        else if(drill==Drill.Thrust)Thrust(ready,back,step,breath,cheer);
        else Shoot(ready,back,step,breath,cheer);
        Turn(neck,Quaternion.Euler(0,still*(1-ready)*9*Sin(time*.7f+own*9)+side*8*jolt,0));
        cape?.Step(time,dt,Clamp01(pace*.2f+act*.3f));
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
        var place=drift+Vector3.Lerp(new Vector3(.17f+.012f*step,1.13f+.22f*cheer,.33f),new Vector3(.15f,1.545f,.44f-.05f*recoil),ready);
        weapon.SetLocalPositionAndRotation(place,turnTo);
        Hold(sides[1],0,Vector3.Lerp(new Vector3(-.55f,.75f,.10f),new Vector3(-.35f,.80f,.45f),ready),new Vector3(.55f,-1,-.5f));
        Hold(sides[0],fore,Vector3.Lerp(new Vector3(.75f,.45f,.25f),new Vector3(.45f,.80f,.35f),ready),new Vector3(-.5f,-1,-.05f));
        Turn(head,Quaternion.Euler(6*ready,-blade*.7f,-7*ready));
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
    // The way from an arm to a place on the shaft, straight across it.
    Vector3 Across(Side b,float along){
        var line=Quaternion.Inverse(weapon.rotation)*(weapon.TransformPoint(0,0,along)-bones[b.arm].position);
        return Vector3.ProjectOnPlane(line,Vector3.forward).normalized;
    }
    // A hand round the stock at a distance along it. into is a first guess of the way from the wrist
    // to the wood; the palm then follows the forearm around it, so that the wrist never kinks.
    void Hold(Side b,float along,Vector3 into,Vector3 pole){
        float s=root.lossyScale.x;
        var arm=bones[b.arm].position;var place=weapon.TransformPoint(0,0,along);
        pole=root.rotation*pole;
        float top=bones[b.fore].localPosition.magnitude*s,low=bones[b.hand].localPosition.magnitude*s;
        for(int i=0;i<4;i++){
            var wrist=place-weapon.rotation*into.normalized*(palmToWrist*s);
            var line=Quaternion.Inverse(weapon.rotation)*(wrist-Hinge(arm,wrist,pole,top,low)).normalized;
            float wide=new Vector2(line.x,line.y).magnitude;
            if(wide<.05f)break;
            // Across the stock, with a lean along it of forty degrees at most
            line=new Vector3(line.x/wide,line.y/wide,Clamp(line.z/wide,-.84f,.84f)).normalized;
            into=Vector3.Slerp(into.normalized,line,.8f);
        }
        var palm=weapon.rotation*Quaternion.LookRotation(into,Vector3.ProjectOnPlane(Vector3.forward,into));
        Reach(b,place-palm*Vector3.forward*(palmToWrist*s),palm*Quaternion.Inverse(b.grip),pole);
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
            // In front of his left shoulder; it swings aside for the blow.
            var face=Quaternion.LookRotation(new Vector3(-.42f-.5f*cut,.06f,1),Vector3.up);
            shield.SetLocalPositionAndRotation(drift+new Vector3(-.30f-.08f*cut,1.33f+.02f*breath+.12f*lift,.36f-.04f*step-.10f*cut),face);
            var hold=shield.rotation*Quaternion.LookRotation(new Vector3(.75f,.25f,.6f),Vector3.up);
            Reach(l,shield.position-hold*Vector3.forward*(palmToWrist*s),hold*Quaternion.Inverse(l.grip),root.rotation*new Vector3(-.8f,-1,-.3f));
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
