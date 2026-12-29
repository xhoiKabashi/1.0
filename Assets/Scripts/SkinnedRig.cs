using System.Collections.Generic;
using UnityEngine;
using static UnityEngine.Mathf;

// A skinned body from a HeroModel, and arms that reach for whatever the hands hold.
public abstract class SkinnedRig {
    public readonly Transform root;
    protected readonly HeroModel model;
    HeroModel outfit;                                   // whose body is shown on these bones
    protected readonly Transform[] bones;
    protected readonly HeroPose pose;
    public Transform Head=>bones[head];
    protected readonly int hips,spine,spine1,spine2,neck,head;
    protected readonly HeroModel.Clip idle;
    protected sealed class Side {
        public int shoulder,arm,fore,hand,thigh,calf,foot,toe;public float sign;
        public Quaternion grip;                         // axes of a held bar in the hand
    }
    protected readonly Side[] sides=new Side[2];        // 0 left, 1 right
    readonly SkinnedMeshRenderer skin;
    // The camera of the battle. Far from it a body is drawn with the light body, if it has one.
    public static Camera lens;
    readonly int look;
    // look: which of the slightly different sets of clothes he wears.
    protected SkinnedRig(Transform parent,string id,int look=0){
        root=parent;this.look=look;outfit=model=HeroModel.Load(id);
        int n=model.names.Length;
        var frame=Wake(id);
        if(frame!=null){
            // As it left the workshop: every bone at rest and in its full size.
            bones=frame.bones;skin=frame.skin;
            for(int i=0;i<n;i++){
                int up=model.parent[i];var b=bones[i];
                if(up<0)b.SetParent(root,false);
                b.localPosition=up<0?model.joint[i]:model.joint[i]-model.joint[up];
                b.localRotation=Quaternion.identity;b.localScale=Vector3.one;
            }
            skin.transform.SetParent(root,false);skin.SetShaderUserValue(0);
            Wear(!model.crowd);
        }else{
            bones=new Transform[n];
            for(int i=0;i<n;i++){
                var b=bones[i]=new GameObject(model.names[i]).transform;
                int up=model.parent[i];
                b.SetParent(up<0?root:bones[up],false);
                b.localPosition=up<0?model.joint[i]:model.joint[i]-model.joint[up];
            }
            skin=new GameObject(id+" body").AddComponent<SkinnedMeshRenderer>();
            skin.transform.SetParent(root,false);
            Wear(!model.crowd);
            skin.bones=bones;skin.rootBone=bones[0];skin.quality=SkinQuality.Bone4;
            skin.localBounds=new Bounds(Vector3.zero,Vector3.one*5);
        }
        this.id=id;
        pose=new HeroPose(model.animated);
        model.clips.TryGetValue("Idle",out idle);
        hips=model.Bone("Hips");spine=model.Bone("Spine");spine1=model.Bone("Spine1");
        spine2=model.Bone("Spine2");neck=model.Bone("Neck");head=model.Bone("Head");
        if(hips<0)return; // a horse
        for(int i=0;i<2;i++){
            string k=i==0?"Left":"Right";
            var b=sides[i]=new Side{sign=2*i-1,shoulder=model.Bone(k+"Shoulder"),arm=model.Bone(k+"Arm"),
                fore=model.Bone(k+"ForeArm"),hand=model.Bone(k+"Hand"),
                thigh=model.Bone(k+"UpLeg"),calf=model.Bone(k+"Leg"),foot=model.Bone(k+"Foot"),toe=model.Bone(k+"ToeBase")};
            // At rest the arm points sideways with the thumb forward.
            b.grip=Quaternion.LookRotation(Vector3.right*b.sign,Vector3.forward);
        }
    }
    // ---- The skeletons of the gone wait for the next man of the same kind ----------------------------
    // A man is some seventy objects. Only these are used again; what he does and knows is made new for everybody.
    sealed class Frame {public string id;public Transform[] bones;public SkinnedMeshRenderer skin;}
    const int mostResting=48;
    static readonly List<Frame> resting=new(); // the oldest first
    static Transform attic;
    readonly string id;bool retired;
    static Frame Wake(string id){
        if(!attic){resting.Clear();return null;} // another scene, or the game was started again in the editor
        for(int i=resting.Count-1;i>=0;i--)if(resting[i].id==id){var f=resting[i];resting.RemoveAt(i);return f;}
        return null;
    }
    // Call it right before his root is destroyed. Nobody may pose him afterwards.
    public void Retire(){
        if(retired)return;retired=true;
        if(!attic){resting.Clear();attic=new GameObject("Resting soldiers").transform;attic.gameObject.SetActive(false);}
        if(resting.Count>=mostResting){
            var old=resting[0];resting.RemoveAt(0);
            for(int i=0;i<old.bones.Length;i++)if(old.bones[i].parent==attic)Object.Destroy(old.bones[i].gameObject);
            Object.Destroy(old.skin.gameObject);
        }
        for(int i=0;i<bones.Length;i++)if(model.parent[i]<0)bones[i].SetParent(attic,false);
        skin.transform.SetParent(attic,false);
        resting.Add(new Frame{id=id,bones=bones,skin=skin});
    }
    void Wear(bool full){skin.sharedMesh=full?outfit.mesh:outfit.crowd;skin.sharedMaterial=outfit.Dressed(full,look);}
    // Other clothes on the same skeleton: the bones of both models have the same names in the same order.
    protected void Change(string id){
        var next=HeroModel.Load(id);if(next==outfit)return;
        bool full=skin.sharedMesh==outfit.mesh;outfit=next;Wear(full||!next.crowd);
    }
    // For his eyes only, without a material of his own: a blow, and how much of him has turned to dust (Hero.shader).
    uint marked;
    public void Mark(float blow,float gone){
        uint now=(uint)RoundToInt(Clamp01(blow)*255)|(uint)RoundToInt(Clamp01(gone)*255)<<8;
        if(now!=marked)skin.SetShaderUserValue(marked=now);
    }
    // The full body from about 170 pixels in a picture 1920 high; the gap keeps it from switching to and fro.
    protected void Detail(){
        if(!outfit.crowd||!lens)return;
        float high=2*lens.orthographicSize;
        if(!lens.orthographic)high=2*Tan(lens.fieldOfView*Deg2Rad*.5f)*Vector3.Distance(lens.transform.position,root.position);
        float part=2.1f*Abs(root.lossyScale.y)/Max(.01f,high);
        bool full=skin.sharedMesh==outfit.mesh;
        if(full?part<.08f:part>.09f)Wear(!full);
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
    // Put an ankle somewhere: the knee bends towards the pole. shoe turns the foot, seen from the whole figure.
    protected void Step(Side b,Vector3 ankle,Vector3 pole,Quaternion shoe){
        Transform thigh=bones[b.thigh],calf=bones[b.calf];
        float s=root.lossyScale.x;
        var a=thigh.position;
        var knee=Hinge(a,ankle,pole,calf.localPosition.magnitude*s,bones[b.foot].localPosition.magnitude*s);
        thigh.rotation=Down(knee-a,pole)*Quaternion.Inverse(Down(model.joint[b.calf]-model.joint[b.thigh],Vector3.forward));
        calf.rotation=Down(ankle-knee,pole)*Quaternion.Inverse(Down(model.joint[b.foot]-model.joint[b.calf],Vector3.forward));
        bones[b.foot].rotation=shoe;
    }
    // Local -Y along the leg, local Z to the side the knee points to.
    static Quaternion Down(Vector3 way,Vector3 front)=>Quaternion.LookRotation(Vector3.ProjectOnPlane(front,way),-way);
    protected float ArmLength(Side b)=>bones[b.fore].localPosition.magnitude+bones[b.hand].localPosition.magnitude;
    // The rotation that takes local X to x, with local Z as close to z as possible.
    static Quaternion Along(Vector3 x,Vector3 z){
        z=Vector3.ProjectOnPlane(z,x).normalized;
        return Quaternion.LookRotation(z,Vector3.Cross(z,x));
    }
}
