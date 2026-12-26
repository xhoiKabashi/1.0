using UnityEngine;
using static UnityEngine.Mathf;

// How a soldier dies. A fall is a handful of poses: where the hips, hands and feet are at a moment, in
// the soldier's own size, with the ground at zero and the gate ahead of him (+z). The limbs are bent to
// reach those places, so the same falls fit every man, his coat and his gear.
public enum Fall {Back,Knees,Face,Side,Thrown,Flung}

public sealed partial class ArmsMan {
    sealed class Key {
        public float t,ease=1;                      // ease above 1 gathers speed, like something that drops
        public Vector3 hip,pelvis,bend,nod;         // place of the hips; turn of the hips, back and head
        public Vector3 handL,handR,footL,footR;
        public float flat;                          // 1: the soles are on the ground
    }
    static Vector3 V(float x,float y,float z)=>new(x,y,z);
    static readonly Key[][] falls={
        // Back: the blow stops him, he sits down on nothing and lands on his shoulders.
        new Key[]{
            new(){t=.15f,hip=V(.02f,.93f,-.10f),pelvis=V(-14,8,0),bend=V(-20,14,4),nod=V(22,0,0),handL=V(-.50f,1.34f,.36f),handR=V(.56f,1.22f,.30f),footL=V(-.17f,.13f,.12f),footR=V(.18f,.13f,-.34f),flat=1},
            new(){t=.40f,ease=1.3f,hip=V(.03f,.52f,-.50f),pelvis=V(-46,6,0),bend=V(4,4,0),nod=V(24,0,0),handL=V(-.74f,1.02f,-.20f),handR=V(.76f,.78f,-.48f),footL=V(-.19f,.17f,.20f),footR=V(.20f,.13f,-.06f),flat=.6f},
            new(){t=.60f,ease=1.5f,hip=V(.03f,.15f,-.74f),pelvis=V(-88,4,0),bend=V(-2,0,0),nod=V(-6,0,0),handL=V(-.86f,.16f,-1.10f),handR=V(.72f,.30f,-1.54f),footL=V(-.24f,.34f,.02f),footR=V(.24f,.13f,-.26f),flat=.2f},
            new(){t=.86f,hip=V(.03f,.13f,-.76f),pelvis=V(-90,3,0),bend=V(0,0,0),nod=V(0,32,8),handL=V(-.84f,.05f,-1.02f),handR=V(.70f,.05f,-1.72f),footL=V(-.27f,.09f,.08f),footR=V(.42f,.10f,-.24f)}},
        // Knees: his legs give way, he kneels for a breath with his hands on the wound, then falls on his face.
        new Key[]{
            new(){t=.20f,hip=V(0,.82f,-.04f),pelvis=V(6,0,0),bend=V(22,-6,0),nod=V(20,0,0),handL=V(-.12f,1.16f,.28f),handR=V(.16f,1.10f,.30f),footL=V(-.17f,.13f,.10f),footR=V(.18f,.13f,-.24f),flat=1},
            new(){t=.46f,ease=1.5f,hip=V(0,.50f,-.02f),pelvis=V(-4,4,0),bend=V(26,-4,0),nod=V(10,0,0),handL=V(-.10f,.80f,.24f),handR=V(.14f,.74f,.26f),footL=V(-.18f,.10f,-.46f),footR=V(.20f,.10f,-.50f)},
            new(){t=.80f,hip=V(.02f,.47f,-.06f),pelvis=V(0,8,3),bend=V(34,2,5),nod=V(26,6,0),handL=V(-.12f,.62f,.26f),handR=V(.26f,.40f,.24f),footL=V(-.18f,.10f,-.50f),footR=V(.20f,.10f,-.53f)},
            new(){t=1.10f,ease=1.9f,hip=V(.05f,.20f,.24f),pelvis=V(74,10,0),bend=V(6,0,0),nod=V(-12,20,0),handL=V(-.52f,.08f,.94f),handR=V(.46f,.10f,.70f),footL=V(-.18f,.10f,-.44f),footR=V(.22f,.12f,-.46f)},
            new(){t=1.32f,hip=V(.05f,.15f,.28f),pelvis=V(87,10,0),bend=V(0,0,0),nod=V(-6,48,0),handL=V(-.54f,.05f,.98f),handR=V(.50f,.05f,.50f),footL=V(-.20f,.08f,-.54f),footR=V(.26f,.08f,-.56f)}},
        // Face: he runs on for a step that he no longer controls and goes down over it.
        new Key[]{
            new(){t=.16f,hip=V(0,.88f,.16f),pelvis=V(16,-6,0),bend=V(22,-8,0),nod=V(-8,0,0),handL=V(-.36f,1.10f,.62f),handR=V(.42f,1.06f,.46f),footL=V(-.16f,.13f,.42f),footR=V(.18f,.22f,-.36f),flat=.6f},
            new(){t=.40f,ease=1.2f,hip=V(.02f,.56f,.52f),pelvis=V(44,-4,0),bend=V(18,0,0),nod=V(-24,0,0),handL=V(-.38f,.72f,1.18f),handR=V(.44f,.70f,1.10f),footL=V(-.17f,.13f,.34f),footR=V(.19f,.14f,-.12f),flat=.2f},
            new(){t=.62f,ease=1.6f,hip=V(.03f,.18f,.74f),pelvis=V(84,-4,0),bend=V(-6,0,0),nod=V(-20,0,0),handL=V(-.40f,.07f,1.50f),handR=V(.42f,.08f,1.42f),footL=V(-.20f,.26f,.02f),footR=V(.22f,.16f,-.06f)},
            new(){t=.88f,hip=V(.03f,.15f,.78f),pelvis=V(88,-6,0),bend=V(0,0,0),nod=V(-4,-46,0),handL=V(-.56f,.05f,1.70f),handR=V(.46f,.05f,1.02f),footL=V(-.24f,.08f,-.02f),footR=V(.20f,.08f,-.07f)}},
        // Side: hit in the shoulder, he turns round himself and folds up on his side.
        new Key[]{
            new(){t=.16f,hip=V(.06f,.92f,-.06f),pelvis=V(-4,34,-6),bend=V(-8,34,-8),nod=V(6,-20,0),handL=V(-.30f,1.36f,.42f),handR=V(.62f,1.20f,-.22f),footL=V(-.15f,.13f,.16f),footR=V(.20f,.13f,-.24f),flat=1},
            new(){t=.42f,ease=1.3f,hip=V(.22f,.54f,-.16f),pelvis=V(6,58,-38),bend=V(16,14,-10),nod=V(10,0,-10),handL=V(.18f,.92f,.42f),handR=V(.92f,.62f,.02f),footL=V(-.14f,.13f,.16f),footR=V(.12f,.13f,-.16f),flat=.4f},
            new(){t=.64f,ease=1.6f,hip=V(.40f,.19f,-.18f),pelvis=V(4,30,-84),bend=V(18,0,0),nod=V(12,0,6),handL=V(1.00f,.22f,.46f),handR=V(1.36f,.08f,.30f),footL=V(-.24f,.24f,.22f),footR=V(-.34f,.10f,-.04f)},
            new(){t=.90f,hip=V(.42f,.16f,-.18f),pelvis=V(-6,26,-88),bend=V(20,0,0),nod=V(16,0,-6),handL=V(1.02f,.08f,.40f),handR=V(1.46f,.05f,.36f),footL=V(-.12f,.16f,.32f),footR=V(-.32f,.07f,.10f)}},
        // Thrown: lifted off his feet, folded round the blow, and down on his back with his heels last.
        new Key[]{
            new(){t=.10f,hip=V(0,1.02f,-.08f),pelvis=V(-16,0,0),bend=V(34,0,0),nod=V(20,0,0),handL=V(-.34f,1.24f,.66f),handR=V(.38f,1.16f,.64f),footL=V(-.18f,.30f,.30f),footR=V(.20f,.22f,.10f)},
            new(){t=.32f,hip=V(0,.92f,-.24f),pelvis=V(-58,0,8),bend=V(26,0,0),nod=V(14,0,0),handL=V(-.58f,1.24f,.34f),handR=V(.62f,1.30f,.16f),footL=V(-.26f,.92f,.52f),footR=V(.24f,.66f,.54f)},
            new(){t=.54f,ease=1.4f,hip=V(0,.17f,-.40f),pelvis=V(-98,0,4),bend=V(4,0,0),nod=V(22,0,0),handL=V(-.88f,.22f,-.92f),handR=V(.90f,.34f,-.86f),footL=V(-.28f,.72f,.26f),footR=V(.28f,.50f,.34f)},
            new(){t=.72f,hip=V(0,.19f,-.40f),pelvis=V(-86,0,0),bend=V(-6,0,0),nod=V(-14,0,0),handL=V(-.88f,.06f,-1.02f),handR=V(.82f,.16f,-1.24f),footL=V(-.30f,.16f,.42f),footR=V(.30f,.30f,.30f)},
            new(){t=.96f,hip=V(0,.13f,-.40f),pelvis=V(-90,0,0),bend=V(0,0,0),nod=V(0,-38,0),handL=V(-.86f,.05f,-1.04f),handR=V(.74f,.05f,-1.32f),footL=V(-.32f,.08f,.40f),footR=V(.40f,.09f,.26f)}},
        // Flung: already down, he is thrown aside by the hound and comes to rest again.
        new Key[]{
            new(){t=.12f,hip=V(0,.62f,-.76f),pelvis=V(-70,0,14),bend=V(-24,0,0),nod=V(-24,0,0),handL=V(-.70f,.40f,-1.30f),handR=V(.66f,.34f,-1.36f),footL=V(-.22f,.28f,-.16f),footR=V(.24f,.36f,-.24f)},
            new(){t=.36f,hip=V(0,.56f,-.76f),pelvis=V(-96,0,-10),bend=V(-14,0,0),nod=V(-14,0,0),handL=V(-.82f,.66f,-1.20f),handR=V(.84f,.52f,-1.34f),footL=V(-.28f,.70f,.02f),footR=V(.26f,.46f,.02f)},
            new(){t=.56f,ease=1.5f,hip=V(0,.17f,-.76f),pelvis=V(-90,0,0),bend=V(4,0,0),nod=V(12,0,0),handL=V(-.80f,.16f,-1.40f),handR=V(.86f,.10f,-1.02f),footL=V(-.28f,.32f,.02f),footR=V(.36f,.20f,-.08f)},
            new(){t=.80f,hip=V(0,.13f,-.76f),pelvis=V(-90,0,0),bend=V(0,0,0),nod=V(0,34,0),handL=V(-.76f,.05f,-1.52f),handR=V(.84f,.05f,-.96f),footL=V(-.30f,.08f,.06f),footR=V(.44f,.09f,-.16f)}}
    };
    // When the body meets the ground, for the dust; and when it lies still.
    public static float Impact(Fall kind)=>kind switch{Fall.Knees=>1.08f,Fall.Thrown=>.52f,Fall.Flung=>.54f,_=>.60f};
    public static float Length(Fall kind)=>falls[(int)kind][^1].t;

    readonly Key at=new();
    HeroPose last_;
    Vector3 gripPlace,shieldPlace;Quaternion gripTurn,shieldTurn;
    bool dying;Fall dies;
    Loose dropped,shed;
    // Something that has left his hands: it flies on for a moment and then lies on the ground.
    struct Loose {public bool free;public Vector3 at,speed;public Quaternion turn;public float spin;}

    // Take the pose he is in as the beginning of a fall.
    void Begin(Fall kind){
        dying=true;dies=kind;last_??=new HeroPose(model.animated);
        for(int i=0;i<model.animated;i++)last_.turn[i]=bones[i].localRotation;
        last_.hip=bones[hips].localPosition;
        var r=bones[sides[1].hand];var l=bones[sides[0].hand];
        if(!dropped.free){gripPlace=r.InverseTransformPoint(weapon.position);gripTurn=Quaternion.Inverse(r.rotation)*weapon.rotation;}
        if(shield&&!shed.free){shieldPlace=l.InverseTransformPoint(shield.position);shieldTurn=Quaternion.Inverse(l.rotation)*shield.rotation;}
    }
    // age: seconds since the blow. mirror: the same fall to the other side.
    public void Die(Fall kind,float age,float dt,bool mirror,float time){
        Detail();
        if(!dying||dies!=kind)Begin(kind);
        var keys=falls[(int)kind];
        if(age<=keys[^1].t+dt||!dropped.free||dropped.speed!=Vector3.zero||shed.speed!=Vector3.zero){
            Mix(keys,age,mirror);
            Lay(SmoothStep(0,1,age/keys[0].t));
            Release(ref dropped,weapon,sides[1],gripPlace,gripTurn,age>.22f,dt,1);
            if(shield)Release(ref shed,shield,sides[0],shieldPlace,shieldTurn,age>.34f,dt,-1);
        }
        cape?.Step(time,dt,0);
    }
    void Mix(Key[] keys,float t,bool mirror){
        int k=0;while(k<keys.Length-1&&keys[k].t<t)k++;
        Key b=keys[k],a=keys[Max(0,k-1)];
        float u=k==0?1:Clamp01(InverseLerp(a.t,b.t,t));
        // A drop gathers speed; everything else starts and ends softly.
        u=b.ease>1?Pow(u,b.ease):SmoothStep(0,1,u);
        Vector3 L(Vector3 p,Vector3 q)=>Vector3.Lerp(p,q,u);
        at.hip=L(a.hip,b.hip);at.pelvis=L(a.pelvis,b.pelvis);at.bend=L(a.bend,b.bend);at.nod=L(a.nod,b.nod);
        at.handL=L(a.handL,b.handL);at.handR=L(a.handR,b.handR);at.footL=L(a.footL,b.footL);at.footR=L(a.footR,b.footR);
        at.flat=Lerp(a.flat,b.flat,u);
        if(!mirror)return;
        static Vector3 F(Vector3 v)=>new(-v.x,v.y,v.z);
        static Vector3 E(Vector3 v)=>new(v.x,-v.y,-v.z);
        at.hip=F(at.hip);at.pelvis=E(at.pelvis);at.bend=E(at.bend);at.nod=E(at.nod);
        (at.handL,at.handR)=(F(at.handR),F(at.handL));(at.footL,at.footR)=(F(at.footR),F(at.footL));
    }
    void Lay(float whole){
        for(int i=0;i<model.animated;i++)bones[i].localRotation=Quaternion.identity;
        bones[hips].localPosition=at.hip;bones[hips].localRotation=Quaternion.Euler(at.pelvis);
        var third=Quaternion.Euler(at.bend/3);
        bones[spine].localRotation=third;bones[spine1].localRotation=third;bones[spine2].localRotation=third;
        var half=Quaternion.Euler(at.nod/2);
        bones[neck].localRotation=half;bones[head].localRotation=half;
        var trunk=bones[hips].rotation;
        for(int i=0;i<2;i++){
            var b=sides[i];
            // Knees bend forward, as the hips see it; the soles find the ground or hang from the shin.
            Step(b,root.TransformPoint(i==0?at.footL:at.footR),trunk*new Vector3(b.sign*.25f,0,1),Quaternion.identity);
            var hang=bones[b.calf].rotation*Quaternion.Euler(28,0,0);
            var sole=root.rotation*Quaternion.Euler(0,14*b.sign,0);
            bones[b.foot].rotation=Quaternion.Slerp(hang,sole,at.flat);
            Fling(b,root.TransformPoint(i==0?at.handL:at.handR));
        }
        if(whole<1){
            for(int i=0;i<model.animated;i++)bones[i].localRotation=Quaternion.Slerp(last_.turn[i],bones[i].localRotation,whole);
            bones[hips].localPosition=Vector3.Lerp(last_.hip,at.hip,whole);
        }
        // Nothing of him goes through the road.
        float deep=0;
        void Above(int bone,float gap)=>deep=Max(deep,gap-root.InverseTransformPoint(bones[bone].position).y);
        Above(hips,.12f);Above(spine2,.13f);Above(head,.10f);
        foreach(var b in sides){Above(b.calf,.07f);Above(b.foot,.05f);Above(b.fore,.05f);Above(b.hand,.03f);}
        if(deep>0)bones[hips].localPosition+=Vector3.up*Min(deep,.4f);
    }
    // An arm that nobody controls any more: the elbow hangs, and the hand follows the forearm.
    void Fling(Side b,Vector3 hand){
        float s=root.lossyScale.x;
        var arm=bones[b.arm].position;
        var pole=bones[spine2].rotation*new Vector3(b.sign*.5f,-.6f,-.5f)+Vector3.down*.4f;
        Reach(b,hand,bones[spine2].rotation,pole);
        bones[b.hand].localRotation=Quaternion.Euler(0,0,-16*b.sign);
    }
    void Release(ref Loose thing,Transform t,Side b,Vector3 place,Quaternion turn,bool open,float dt,float side){
        var hand=bones[b.hand];
        var pos=hand.TransformPoint(place);var rot=hand.rotation*turn;
        if(!thing.free){
            if(thing.at!=Vector3.zero&&dt>0)thing.speed=(pos-thing.at)/dt;
            thing.at=pos;thing.turn=rot;
            t.SetPositionAndRotation(pos,rot);
            if(open){thing.free=true;thing.speed=Vector3.ClampMagnitude(thing.speed,3.5f)+Vector3.up*1.4f+root.right*(side*.8f);thing.spin=150*side;}
            return;
        }
        if(thing.speed==Vector3.zero)return;
        float floor=root.position.y+.09f;
        thing.speed+=Vector3.down*(18*dt);thing.at+=thing.speed*dt;
        thing.turn=Quaternion.AngleAxis(thing.spin*dt,Vector3.up)*thing.turn;
        // It turns flat as it comes down.
        var along=thing.turn*Vector3.forward;var level=new Vector3(along.x,0,along.z);
        if(t==shield){var face=thing.turn*Vector3.forward;level=face.y<0?Vector3.down:Vector3.up;along=face;}
        if(level.sqrMagnitude>.0001f)thing.turn=Quaternion.Slerp(Quaternion.identity,Quaternion.FromToRotation(along,level),1-Exp(-dt*11))*thing.turn;
        // A gun or a blade lies on its side.
        if(t!=shield){
            var top=thing.turn*Vector3.up;var flat=new Vector3(top.x,0,top.z);
            if(flat.sqrMagnitude<.0001f)flat=thing.turn*Vector3.right;
            thing.turn=Quaternion.Slerp(Quaternion.identity,Quaternion.FromToRotation(top,flat),1-Exp(-dt*9))*thing.turn;
        }
        if(thing.at.y<=floor){
            thing.at.y=floor;
            thing.speed=new Vector3(thing.speed.x*.75f,0,thing.speed.z*.75f);
            if(thing.speed.sqrMagnitude<.05f&&Vector3.Angle(along,level)<2)thing.speed=Vector3.zero;
        }
        t.SetPositionAndRotation(thing.at,thing.turn);
    }
}
