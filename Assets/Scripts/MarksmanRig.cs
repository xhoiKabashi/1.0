using UnityEngine;
using static UnityEngine.Mathf;

// What the two shooters share: a skinned body, an ordinary human walk, and arms that
// reach for whatever the hands hold.
public abstract class MarksmanRig {
    public readonly Transform root;
    public readonly bool heavy;
    protected readonly HeroModel model;
    protected readonly Transform[] bones;
    protected readonly HeroPose pose;
    protected readonly int hips,spine,spine1,spine2,neck,head;
    readonly HeroModel.Clip idle;
    protected sealed class Side {
        public int shoulder,arm,fore,hand,thigh,calf,foot,toe;public float sign;
        public Quaternion grip;                         // axes of a held bar in the hand
    }
    protected readonly Side[] sides=new Side[2];        // 0 left, 1 right
    protected float phase,still=1,moving,bank,crouch;
    float rest=1,stretch=1;

    public static MarksmanRig Create(Valley world,Transform parent,bool automatic)=>
        automatic?new Rifleman(parent):new Gunslinger(world,parent);

    protected MarksmanRig(Transform parent,string id,bool automatic){
        root=parent;heavy=automatic;model=HeroModel.Load(id);
        int n=model.names.Length;
        bones=new Transform[n];
        for(int i=0;i<n;i++){
            var b=bones[i]=new GameObject(model.names[i]).transform;
            int up=model.parent[i];
            b.SetParent(up<0?root:bones[up],false);
            b.localPosition=up<0?model.joint[i]:model.joint[i]-model.joint[up];
        }
        var skin=new GameObject(id+" body").AddComponent<SkinnedMeshRenderer>();
        skin.transform.SetParent(root,false);
        skin.sharedMesh=model.mesh;skin.sharedMaterial=model.material;
        skin.bones=bones;skin.rootBone=bones[0];skin.quality=SkinQuality.Bone4;
        skin.localBounds=new Bounds(Vector3.zero,Vector3.one*5);
        pose=new HeroPose(model.animated);
        idle=model.clips["Idle"];
        hips=model.Bone("Hips");spine=model.Bone("Spine");spine1=model.Bone("Spine1");
        spine2=model.Bone("Spine2");neck=model.Bone("Neck");head=model.Bone("Head");
        for(int i=0;i<2;i++){
            string k=i==0?"Left":"Right";
            var b=sides[i]=new Side{sign=2*i-1,shoulder=model.Bone(k+"Shoulder"),arm=model.Bone(k+"Arm"),
                fore=model.Bone(k+"ForeArm"),hand=model.Bone(k+"Hand"),
                thigh=model.Bone(k+"UpLeg"),calf=model.Bone(k+"Leg"),foot=model.Bone(k+"Foot"),toe=model.Bone(k+"ToeBase")};
            // At rest the arm points sideways with the thumb forward.
            b.grip=Quaternion.LookRotation(Vector3.right*b.sign,Vector3.forward);
        }
    }
    public abstract Vector3 Muzzle(int i);
    public virtual Vector3 Port=>Muzzle(1);
    // Returns the foot that has just landed, if any.
    public abstract Transform Pose(float time,float dt,float stride,float speed,float turn,float ready,float special,
                                   float leftAge,float rightAge,Vector3 aim);

    // One cycle is two steps, and the left heel lands at phase 0. Lengths are in rig units
    // (his height is 2.2). At his usual pace of 1.62 a second he takes 125 steps a minute.
    const float usual=1.62f,strideLength=1.55f,lead=.39f,standing=.61f,heel=.10f;
    protected Transform Walk(float time,float dt,float stride,float speed,float turn){
        float s=root.localScale.x,pace=Abs(speed)/s;
        // Slower means shorter steps as well as fewer.
        stretch=Clamp(Sqrt(pace/usual),.45f,1.1f);
        float old=phase;
        phase=Repeat(phase+Clamp(stride/s/(strideLength*stretch),-2.5f*dt,2.5f*dt),1);
        bool halt=pace<.7f;
        rest=MoveTowards(rest,halt?1:0,dt*(halt?4:2.8f));
        still=SmoothStep(0,1,rest);moving=1-still;
        pose.Sample(idle,Repeat(time*30,idle.frames-1));
        bank=Lerp(bank,Clamp(turn/Max(dt,.001f)/300,-1,1),1-Exp(-dt*8));
        return moving>.5f&&FloorToInt(old*2)!=FloorToInt(phase*2)?bones[sides[phase<.5f?0:1].foot]:null;
    }
    // A wave through the walk that peaks once a cycle, at the given phase.
    protected float Beat(float at)=>Cos(2*PI*(phase-at))*moving;

    // The ankle through one cycle from heel strike: z ahead of the hip, height, and the pitch
    // of the foot (toes down is positive). On the ground it moves back exactly as fast as he
    // walks: it rolls over the heel, stands flat, then rises over the ball of the foot.
    Vector3 Ankle(Side b,float u){
        if(u<=standing)return Grounded(b,u);
        const float e=.001f;
        Vector3 off=Grounded(b,standing),on=Grounded(b,0);
        var leave=(off-Grounded(b,standing-e))/e;var land=(Grounded(b,e)-on)/e;
        leave.y=.95f*stretch;leave.z*=.3f;
        float span=1-standing,t=(u-standing)/span,t2=t*t,t3=t2*t;
        return off*(2*t3-3*t2+1)+leave*(span*(t3-2*t2+t))+on*(3*t2-2*t3)+land*(span*(t3-t2));
    }
    Vector3 Grounded(Side b,float u){
        Vector3 ankle=model.joint[b.foot],ball=model.joint[b.toe]-ankle;
        float pitch=u<.10f?-20*Pow(1-u/.10f,2):u<.33f?0:62*Pow((u-.33f)/(standing-.33f),1.8f);
        pitch*=stretch;
        float c=Cos(pitch*Deg2Rad),n=Sin(pitch*Deg2Rad),z=(lead-strideLength*u)*stretch;
        return pitch<=0?new Vector3(z-heel+heel*c+ankle.y*n,ankle.y*c-heel*n,pitch):
            new Vector3(z+ball.z-ball.z*c-ball.y*n,ankle.y+ball.y-ball.y*c+ball.z*n,pitch);
    }
    // Feet on the ground he walks over, or at the given places when he stands. The body is
    // set afterwards, so a crouch or a sway never lifts or slides the soles.
    protected void Legs(float calm,float width,Quaternion pelvis,Vector3 shift,Vector3 left,Vector3 right,float leftYaw,float rightYaw,float open){
        for(int i=0;i<model.animated;i++)bones[i].localRotation=pose.turn[i];
        foreach(int b in new[]{spine,spine1,spine2,neck,head})
            bones[b].localRotation=Quaternion.Slerp(pose.turn[b],Quaternion.identity,Max(calm,moving));
        var soles=new (Vector3 at,Quaternion turn)[2];
        for(int i=0;i<2;i++){
            var b=sides[i];float u=Repeat(phase+.5f*i,1);
            var step=Ankle(b,u);
            var spot=i==0?left:right;
            var path=new Vector3(b.sign*width,step.y,step.x+model.joint[b.thigh].z);
            // He halts and starts one foot after the other, and lifts it on the way.
            float w=SmoothStep(0,1,Clamp01(rest*1.7f-.7f*i));
            var at=Vector3.Lerp(path,spot,w);
            at.y+=.06f*Sin(PI*w)*Clamp01(new Vector2(path.x-spot.x,path.z-spot.z).magnitude*5);
            soles[i]=(root.TransformPoint(at),root.rotation*Quaternion.Slerp(
                Quaternion.Euler(step.z,b.sign*8,0),Quaternion.Euler(0,i==0?leftYaw:rightYaw,0),w));
            // The toes stay down until the foot has left the ground.
            float flex=Max(0,step.z)*(1-Clamp01((u-standing)*7))*(1-w);
            bones[b.toe].localRotation=Quaternion.Euler(-.85f*flex,0,0);
        }
        // The pelvis rides over the standing leg, turns with the leading one and drops a
        // little on the swinging side; the ribcage turns against it.
        var sway=new Vector3(-.024f*Beat(.32f),-.020f*moving-.019f*stretch*Cos(4*PI*(phase-.05f))*moving,0);
        bones[hips].localPosition=model.joint[hips]+shift+sway;
        bones[hips].localRotation=Quaternion.Slerp(pelvis,Quaternion.identity,moving)*
            Quaternion.Euler(1.5f*moving,5.5f*stretch*Beat(0),-3.5f*Beat(.2f));
        for(int i=0;i<2;i++)Plant(sides[i],soles[i].at,soles[i].turn,root.rotation*new Vector3(sides[i].sign*Lerp(.08f,open,still),0,1));
        float against=-4.2f*stretch*Beat(.03f);
        Turn(spine,Quaternion.Euler(0,against,1.6f*Beat(.2f)));
        Turn(spine1,Quaternion.Euler(0,against,1.6f*Beat(.2f)));
        Turn(spine2,Quaternion.Euler(0,against,.8f*Beat(.2f)));
    }
    protected void Turn(int bone,Quaternion q){
        bones[bone].rotation=root.rotation*q*Quaternion.Inverse(root.rotation)*bones[bone].rotation;
    }
    protected static Vector3 Hinge(Vector3 a,Vector3 end,Vector3 pole,float top,float low){
        Vector3 d=end-a;float m=Clamp(d.magnitude,Abs(top-low)+.01f,(top+low)*.998f);
        var axis=d.normalized;
        float along=(top*top-low*low+m*m)/(2*m);
        return a+axis*along+Vector3.ProjectOnPlane(pole,axis).normalized*Sqrt(Max(0,top*top-along*along));
    }
    // Put a hand somewhere: the elbow drops towards the pole, the forearm shares the wrist's twist.
    protected void Reach(Side b,Vector3 at,Quaternion hand,Vector3 pole){
        Transform arm=bones[b.arm],fore=bones[b.fore],palm=bones[b.hand];
        float s=root.lossyScale.x;
        float top=fore.localPosition.magnitude*s,low=palm.localPosition.magnitude*s;
        var a=arm.position;
        var elbow=Hinge(a,at,pole,top,low);
        Vector3 u=(elbow-a).normalized,f=(at-elbow).normalized;
        var bend=Vector3.ProjectOnPlane(f,u);
        if(bend.sqrMagnitude<.0004f)bend=-pole;
        arm.rotation=Along(u*b.sign,bend);
        var thumb=hand*Vector3.forward;
        var flex=Vector3.ProjectOnPlane(-u,f).normalized;
        var twist=Vector3.ProjectOnPlane(thumb,f).normalized;
        fore.rotation=Along(f*b.sign,Vector3.Slerp(flex,twist,.25f));
        palm.rotation=hand;
    }
    protected float ArmLength(Side b)=>bones[b.fore].localPosition.magnitude+bones[b.hand].localPosition.magnitude;
    // The rotation that takes local X to x, with local Z as close to z as possible.
    static Quaternion Along(Vector3 x,Vector3 z){
        z=Vector3.ProjectOnPlane(z,x).normalized;
        return Quaternion.LookRotation(z,Vector3.Cross(z,x));
    }
    void Plant(Side b,Vector3 ankle,Quaternion sole,Vector3 pole){
        Transform a=bones[b.thigh],k=bones[b.calf],f=bones[b.foot];
        float s=root.lossyScale.x;
        var knee=Hinge(a.position,ankle,pole,k.localPosition.magnitude*s,f.localPosition.magnitude*s);
        a.rotation=Quaternion.FromToRotation(k.position-a.position,knee-a.position)*a.rotation;
        k.rotation=Quaternion.FromToRotation(f.position-k.position,ankle-k.position)*k.rotation;
        f.rotation=sole;
    }
}
