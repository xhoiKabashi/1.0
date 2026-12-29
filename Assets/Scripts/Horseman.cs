using UnityEngine;
using static UnityEngine.Mathf;

// The war horse of the castle cavalry (Art/Hero/HorseRig.py). It has no clips: the gallop is worked out here,
// so that a hoof on the ground stays where it is however fast the horse goes.
public sealed class Warhorse : SkinnedRig {
    // One leap in rig units, and how long a hoof stands, as a part of it.
    public const float leap=4.7f,stand=.2f;
    // Fore left, fore right, hind left, hind right: when each comes down.
    public static float Lands(int leg)=>(leg<2?.42f:0)+.134f*(leg%2);
    readonly int barrel,rump,low,high,skull,rein;
    readonly int[] tail=new int[4];readonly int[] stirrup=new int[2];
    readonly int[][] legs=new int[4][];
    readonly Transform[] hoof=new Transform[4];
    public Transform Hoof(int leg)=>hoof[leg];
    public Transform Back=>bones[barrel];
    public Transform Rein=>bones[rein];
    public Transform Stirrup(int side)=>bones[stirrup[side]];
    // A place on the resting horse, carried by its back.
    public Vector3 On(Vector3 place)=>bones[barrel].TransformPoint(place-model.joint[barrel]);

    public Warhorse(Transform parent,int look):base(parent,"Warhorse",look){
        barrel=model.Bone("Barrel");rump=model.Bone("Rump");low=model.Bone("NeckLow");high=model.Bone("NeckHigh");
        skull=model.Bone("Skull");rein=model.Bone("Rein");
        for(int i=0;i<4;i++)tail[i]=model.Bone("Tail"+i);
        for(int i=0;i<4;i++){
            string k=i%2==0?"Left":"Right";
            legs[i]=System.Array.ConvertAll(i<2?new[]{"ForeUpper","ForeShin","ForeHoof"}:new[]{"HindThigh","HindGaskin","HindShin","HindHoof"},b=>model.Bone(b+k));
            hoof[i]=bones[legs[i][^1]];
            if(i<2)stirrup[i]=model.Bone("Stirrup"+k);
        }
    }
    // stride: leaps so far. bank: how far it leans into a bend.
    public void Pose(float stride,float bank){
        Detail();
        float p=stride*PI*2,rise=Cos(p+.92f);
        var b=bones[barrel];
        b.localPosition=model.joint[barrel]+Vector3.up*(-.075f+rise*.042f);
        b.localRotation=Quaternion.Euler(3.4f*Sin(p),0,bank);
        // The back works: the croup tucks under as the hind legs reach forward.
        bones[rump].localRotation=Quaternion.Euler(-5*Cos(p-.5f)-1,0,0);
        float nod=Sin(p-.7f);
        bones[low].localRotation=Quaternion.Euler(13+4.5f*nod-rise*2,1.2f*rise,0);
        bones[high].localRotation=Quaternion.Euler(4+3.5f*nod,0,0);
        bones[skull].localRotation=Quaternion.Euler(-20-6*nod,0,0);
        for(int i=0;i<4;i++){
            float want=i==0?46+7*rise:-9+13*Sin(p-1.1f*i);
            bones[tail[i]].localRotation=Quaternion.Euler(want,0,Sin(p*.5f-i*.8f)*(4+3*i));
        }
        for(int i=0;i<2;i++)bones[stirrup[i]].localRotation=Quaternion.Inverse(b.localRotation)*Quaternion.Euler(4*Sin(p-1),0,i==0?-14:14); // pressed outwards by the boot
        for(int i=0;i<4;i++)Leg(i,Repeat(stride-Lands(i),1));
    }
    static Quaternion Pitch(float a)=>Quaternion.Euler(a,0,0);
    void Leg(int n,float phase){
        bool front=n<2;var bone=legs[n];int last=bone.Length-1;
        Vector3 J(int i)=>model.joint[bone[i]];
        // Where the hoof stands midway under its joint. Behind, it stands a little further forward.
        var fetlock=J(last);float middle=front?fetlock.z+.02f:fetlock.z+.24f,half=leap*stand*.5f;
        var toe=new Vector3(0,-fetlock.y,front?.085f:.10f);      // from the fetlock to the ground under the toe
        float tilt,z,y=0;
        if(phase<stand){
            float u=phase/stand;
            z=middle+half-leap*phase;
            tilt=u<.18f?Lerp(-9,0,u/.18f):46*Pow(InverseLerp(.62f,1,u),1.5f);
        }else{
            float u=(phase-stand)/(1-stand),v=1-u;
            // It leaves the ground still going back and comes down already going back.
            float from=-half,to=half,push=-1.15f,pull=-.85f;
            z=middle+v*v*(1+2*u)*from+u*u*(3-2*u)*to+u*v*v*push-u*u*v*pull;
            float fold=Sin(PI*Pow(u,.78f));
            y=(front?.36f:.30f)*fold*fold+(front?.05f:.03f)*Sin(PI*u);
            tilt=Lerp(46,-9,SmoothStep(0,1,u))+(front?66:52)*Sin(PI*Pow(u,.72f));
        }
        // It turns over the toe, and over the heel as it lands.
        var pivot=tilt<0?new Vector3(0,toe.y,-.05f):toe;
        var at=new Vector3(fetlock.x,fetlock.y+y,z)+pivot-Pitch(tilt)*pivot;
        var body=front?bones[barrel]:bones[rump];int joint=front?barrel:rump;
        var top=root.InverseTransformPoint(body.TransformPoint(J(0)-model.joint[joint]));
        if(front){
            // The shoulder blade slides on the ribs.
            top.z+=Clamp((z-middle)*.32f,-.16f,.16f);top.y+=.03f*y;
            Two(bone[0],bone[1],J(0),J(1),J(2),top,ref at,Vector3.forward);
        }else{
            // The thigh follows the foot; hock and stifle fold together.
            var rest=J(1)-J(0);float swing=Clamp((z-middle)*-34-y*62,-46,20)-6;
            var stifle=top+Pitch(swing)*rest;
            var gap=at-stifle;float long1=(J(2)-J(1)).magnitude,long2=(J(3)-J(2)).magnitude,most=(long1+long2)*.992f;
            if(gap.magnitude>most){
                // Reach further from the hip before the leg goes straight.
                for(int k=0;k<8&&(at-stifle).magnitude>most;k++){swing+=z<middle?3:-3;stifle=top+Pitch(swing)*rest;}
            }
            Set(bone[0],top,rest,stifle-top);
            Two(bone[1],bone[2],J(1),J(2),J(3),stifle,ref at,Vector3.back);
        }
        bones[bone[last]].localPosition=at;bones[bone[last]].localRotation=Pitch(tilt);
    }
    void Set(int bone,Vector3 at,Vector3 rest,Vector3 now){
        bones[bone].localPosition=at;bones[bone].localRotation=Quaternion.FromToRotation(rest,now);
    }
    // Two bones from a to at. Where the leg is too short, the foot gives way.
    void Two(int upper,int lower,Vector3 a,Vector3 b,Vector3 c,Vector3 top,ref Vector3 at,Vector3 pole){
        float one=(b-a).magnitude,two=(c-b).magnitude;
        var way=at-top;if(way.magnitude>(one+two)*.997f)at=top+way.normalized*((one+two)*.997f);
        var bend=Hinge(top,at,pole,one,two);
        Set(upper,top,b-a,bend-top);Set(lower,bend,c-b,at-bend);
    }
}

// The man on it (Art/Hero/RiderRig.py), with a lance or with his sabre drawn.
public sealed class Horseman : SkinnedRig {
    const float palmToWrist=.117f;
    readonly Warhorse horse;
    readonly Transform lance,sabre,scabbard,hilt;
    readonly int[] flag=new int[3];
    readonly HeroCape cape;
    readonly bool blade;readonly float own;
    float cut;Vector3 was;Quaternion tilt=Quaternion.identity;
    // The point of the lance, or of the sabre.
    public Vector3 Point=>blade?sabre.TransformPoint(0,0,.8f):lance.TransformPoint(0,0,2.1f);

    public Horseman(Transform parent,Warhorse horse,bool blade,int look,float own):base(parent,"Rider",look){
        this.horse=horse;this.blade=blade;this.own=own;
        lance=bones[model.Bone("Lance")];sabre=bones[model.Bone("Sabre")];
        scabbard=bones[model.Bone("Case")];hilt=bones[model.Bone("Hilt")];
        for(int i=0;i<3;i++)flag[i]=model.Bone("Flag"+i);
        // What he left at home, and the hilt that is now in his hand.
        if(blade){lance.localScale=Vector3.zero;hilt.localScale=Vector3.zero;}else sabre.localScale=Vector3.zero;
        Transform Rest(string name,Vector3 place){
            var t=new GameObject(name).transform;t.SetParent(horse.Back,false);t.position=horse.On(place);return t;
        }
        Transform a=Rest("Cape rest, saddle",new Vector3(0,1.20f,.02f)),b=Rest("Cape rest, croup",new Vector3(0,1.16f,-.62f));
        cape=new HeroCape(model,bones,root,.06f,(a,b,.41f)){trail=34,firm=.8f};
    }
    // raised: how far the lance is up, 0 to 1. thrust: how near the enemy is, 0 to 1.
    public void Pose(float stride,float bank,float time,float dt,float raised,float thrust){
        Detail();
        float p=stride*PI*2,rise=Cos(p+.92f),s=root.lossyScale.x;
        for(int i=0;i<model.animated;i++)bones[i].localRotation=Quaternion.identity;
        if(blade){
            // Blow after blow while there is somebody to hit.
            if(thrust>.05f||cut>0){cut+=dt/.62f;if(cut>=1)cut=thrust>.05f?cut-1:0;}
        }
        float up=blade?Sin(PI*Clamp01(cut/.42f)):0,down=blade?SmoothStep(0,1,InverseLerp(.30f,.58f,cut))*(1-SmoothStep(0,1,InverseLerp(.68f,1,cut))):0;
        // He sits in the saddle, gives with the hips and leans into the blow.
        var seat=horse.On(new Vector3(0,1.735f,-.045f));
        bones[hips].position=seat+root.up*(.012f*rise*s);
        var rock=horse.Back.localRotation;
        bones[hips].rotation=root.rotation*Quaternion.Slerp(Quaternion.identity,rock,.6f)*Quaternion.Euler(8,0,0);
        float lean=5+rise*2.2f+thrust*7+7*down,yaw=blade?20*up*(1-down)-24*down:-16*thrust*(1-raised)-6;
        Turn(spine,Quaternion.Euler(lean*.35f,yaw*.3f,-bank*.4f));
        Turn(spine1,Quaternion.Euler(lean*.35f,yaw*.35f,0));
        Turn(spine2,Quaternion.Euler(lean*.3f,yaw*.35f,0));
        // Boots in the stirrups, knees outside the flaps of the saddle.
        for(int i=0;i<2;i++){
            var b=sides[i];float side=b.sign;
            var shoe=root.rotation*Quaternion.Euler(-9,side*13,0);
            var ball=horse.Stirrup(i).TransformPoint(new Vector3(side*-.055f,-.325f,0));
            var ankle=ball-shoe*(new Vector3(0,-model.joint[b.foot].y,.115f)*s);
            Step(b,ankle,root.rotation*new Vector3(side*.80f,.10f,1),shoe);
        }
        var chest=root.InverseTransformPoint(bones[spine2].position);
        // The left hand has the reins.
        var fist=root.rotation*Quaternion.LookRotation(new Vector3(.34f,-.16f,.92f),new Vector3(.25f,1,.1f));
        tilt=Quaternion.Euler(0,0,bank*.75f);               // in a bend his hands lean with him
        var hand=root.TransformPoint(chest+tilt*new Vector3(-.10f,-.325f+.012f*rise,.42f-chest.z+.012f*Sin(p-.7f)));
        Reach(sides[0],hand-fist*Vector3.forward*(palmToWrist*s),fist*Quaternion.Inverse(sides[0].grip),root.rotation*tilt*new Vector3(-1.2f,-.8f,-.3f));
        horse.Rein.position=hand;
        if(blade)Sabre(chest,up,down,rise);else Lance(chest,raised,thrust,rise,p,time);
        // The scabbard lies along his thigh, away from the blanket.
        scabbard.localRotation=Quaternion.Euler(-14+3*rise,0,0)*Quaternion.Euler(0,0,-26);
        // He keeps his eyes on the road.
        bones[head].rotation=Quaternion.Slerp(bones[head].rotation,root.rotation*Quaternion.Euler(6+2*rise,0,0),.8f);
        cape.Carry((root.position-was)*.70f);was=root.position;
        cape.Step(time,dt,.16f+.10f*rise);
    }
    void Lance(Vector3 chest,float raised,float thrust,float rise,float p,float time){
        // Upright beside him on the road; under his arm, level, when it matters. Through the gate it stays low.
        float level=raised*(1-SmoothStep(0,1,thrust));
        var place=chest+tilt*Vector3.Lerp(new Vector3(.40f,-.37f,.20f),new Vector3(.50f,-.34f,.25f),level);
        float angle=Lerp(6-4*thrust,56,level)+1.2f*rise;
        var way=tilt*Quaternion.Euler(-angle,Lerp(-.5f,5,level),0)*Vector3.forward;
        lance.SetLocalPositionAndRotation(place,Quaternion.LookRotation(way,Vector3.up));
        Grip(lance,Vector3.zero,Vector3.Lerp(new Vector3(.8f,-.9f,-.7f),new Vector3(.9f,-1,-.35f),level));
        // The flag streams back and goes round the shaft as the lance comes down.
        var wind=Quaternion.Inverse(lance.rotation)*(root.rotation*new Vector3(.36f,-.50f,-1));
        float round=Atan2(wind.x,-wind.y)*Rad2Deg;
        bones[flag[0]].localRotation=Quaternion.Euler(0,0,round+7*Sin(time*9+own));
        bones[flag[1]].localRotation=Quaternion.Euler(0,0,16*Sin(time*11-1.3f+own));
        bones[flag[2]].localRotation=Quaternion.Euler(0,0,24*Sin(time*11-2.6f+own));
    }
    void Sabre(Vector3 chest,float up,float down,float rise){
        var place=Vector3.Lerp(new Vector3(.43f,-.20f,.34f),new Vector3(.42f,.34f,.06f),up*(1-down));
        place=chest+tilt*Vector3.Lerp(place,new Vector3(.52f,-.30f,.40f),down);
        var way=Vector3.Lerp(new Vector3(.10f,.80f,.50f+.05f*rise),new Vector3(.16f,.66f,-.60f),up*(1-down));
        way=Vector3.Lerp(way,new Vector3(.34f,-.26f,1),down);
        sabre.SetLocalPositionAndRotation(place,tilt*Quaternion.LookRotation(way,Vector3.Lerp(Vector3.back,Vector3.up,down)));
        Grip(sabre,Vector3.zero,new Vector3(.9f,-1,-.45f));
    }
    // The right hand round a shaft or a hilt. The palm follows the forearm, so that the wrist never kinks.
    void Grip(Transform held,Vector3 spot,Vector3 pole){
        var b=sides[1];float s=root.lossyScale.x;
        var arm=bones[b.arm].position;var place=held.TransformPoint(spot);var turn=held.rotation;pole=root.rotation*pole;
        float top=bones[b.fore].localPosition.magnitude*s,low=bones[b.hand].localPosition.magnitude*s;
        var into=Vector3.ProjectOnPlane(Quaternion.Inverse(turn)*(place-arm),Vector3.forward).normalized;
        for(int i=0;i<4;i++){
            var wrist=place-turn*into.normalized*(palmToWrist*s);
            var line=Quaternion.Inverse(turn)*(wrist-Hinge(arm,wrist,pole,top,low)).normalized;
            float wide=new Vector2(line.x,line.y).magnitude;
            if(wide<.05f)break;
            into=Vector3.Slerp(into.normalized,new Vector3(line.x/wide,line.y/wide,Clamp(line.z/wide,-.84f,.84f)).normalized,.8f);
        }
        var palm=turn*Quaternion.LookRotation(into,Vector3.ProjectOnPlane(Vector3.forward,into));
        Reach(b,place-palm*Vector3.forward*(palmToWrist*s),palm*Quaternion.Inverse(b.grip),pole);
    }
}
