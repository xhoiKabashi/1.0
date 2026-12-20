using UnityEngine;
using static UnityEngine.Mathf;

// Bone bind axes are -Y for limbs, +Y for the blade. The export stores
// pivots independently, so the head and feet can counter the torso turn.
public sealed class EagleRig {
    public readonly Transform root,sword,shield;
    public readonly Transform body,head,belt,cloak;
    readonly Mesh cloth;
    readonly Transform beard,mail;
    readonly Vector3[] bind,deformed;
    readonly Limb[] sides=new Limb[2];
    float phase,wind,drag,bank,scan,guard;
    class Limb {
        public Transform pauldron,arm,cuff,hand,thigh,calf,boot;
    }
    public EagleRig(Valley world,Transform parent){
        root=parent;
        Transform Part(string suffix)=>world.Part("Kastrioti"+suffix,root);
        body=Part("Body");head=Part("Head");belt=Part("Belt");sword=Part("Sabre");shield=Part("Shield");cloak=Part("Cloak");
        Transform Attach(string part){
            var piece=Part(part);
            piece.SetParent(head,false);
            piece.localPosition=Vector3.zero;
            return piece;
        }
        Attach("Whiskers");Attach("Helm");Attach("Crest");mail=Attach("Mail");beard=Attach("Beard");
        foreach(string piece in new[]{"Mantle","Clasps"}){
            var garment=Part(piece);
            garment.SetParent(body,false);garment.localPosition=Vector3.zero;
        }
        body.localScale=new Vector3(.843f,1,.94f);
        belt.localScale=new Vector3(.8f,1,.92f);
        head.localScale=new Vector3(.864f,.91f,.888f);
        cloth=cloak.GetComponent<MeshFilter>().mesh;cloth.MarkDynamic();
        bind=cloth.vertices;deformed=new Vector3[bind.Length];
        cloth.bounds=new Bounds(Vector3.down,Vector3.one*6);
        for(int i=0;i<2;i++){
            string k=i==0?"L":"R";
            sides[i]=new Limb{pauldron=Part(k+"Pauldron"),arm=Part(k+"Arm"),cuff=Part(k+"Bracer"),hand=Part(k+"Hand"),
                thigh=Part(k+"Thigh"),calf=Part(k+"Greave"),boot=Part(k+"Boot")};
            sides[i].pauldron.localScale=new Vector3(.675f,.649f,.728f);
            sides[i].hand.localScale=Vector3.one*.94f;
        }
    }
    public void StandForPortrait(){
        guard=1;
        Pose(-1,0,0,0,0,1f/60,0,0,0);
        head.localRotation=Quaternion.Euler(-9,0,0);
        var grip=Quaternion.Euler(0,44,0)*Quaternion.Euler(125,0,0);
        sides[1].hand.localRotation=grip;
        sword.SetLocalPositionAndRotation(sides[1].hand.localPosition+grip*new Vector3(0,-.023f,.066f),grip);
    }
    public void Dispose(){Object.Destroy(cloth);}
    static float Ease(float t,float a,float b)=>SmoothStep(0,1,InverseLerp(a,b,t));
    static void Place(Transform bone,Vector3 a,Vector3 b,float length){
        bone.localPosition=a;
        bone.localRotation=Quaternion.FromToRotation(Vector3.down,b-a);
        bone.localScale=new Vector3(.86f,(b-a).magnitude/length,.91f);
    }
    internal static void Solve(Transform upper,Transform lower,Vector3 a,Vector3 end,Vector3 pole,float top,float bottom){
        Vector3 delta=end-a,axis=delta.normalized;
        float d=Clamp(delta.magnitude,.08f,top+bottom-.001f);
        float along=(top*top-bottom*bottom+d*d)/(2*d);
        var normal=Vector3.ProjectOnPlane(pole,axis).normalized;
        var hinge=a+axis*along+normal*Sqrt(Max(0,top*top-along*along));
        Place(upper,a,hinge,top);Place(lower,hinge,end,bottom);
    }
    public Vector3 Edge(float t)=>sword.TransformPoint(-.221f*t*t*t,.197f+1.495f*t,.013f);
    // Drive the stance phase from the distance actually travelled on the road.
    // The planted sole moves back by one step while the free boot swings forward.
    public Transform Pose(int step,float u,float run,float jump,float time,float dt,float stride,float turnDelta,float alert){
        float moving=SmoothStep(0,1,Clamp01(run*2.15f));
        float length=.294f+.127f*run;
        float cycle=Clamp(stride/(4*length*root.localScale.y),-dt*2.9f,dt*2.9f);
        bool crossing=FloorToInt(phase*2)!=FloorToInt((phase+cycle)*2);
        phase=Repeat(phase+cycle,1);
        float gait=Cos(2*PI*phase)*moving,breath=Sin(time*3.97f);
        float swing=Sin(2*PI*phase)*moving;
        float stepWeight=Cos(4*PI*phase)*moving;
        float turnRate=Clamp(turnDelta/(dt*275),-1,1);
        bank=Lerp(bank,turnRate,1-Exp(-dt*9));
        scan=Lerp(scan,15*turnRate+(1-alert)*14*Sin(time*2.35f),1-Exp(-dt*12));
        guard=MoveTowards(guard,step<0?1-alert:0,dt*8);
        float yaw=11+10*gait,lean=run*15+breath*1.2f,roll=-5*bank+2*swing;
        float duck=.055f,windup=0;
        float angle=25,altitude=55,reach=.41f,height=1.414f,across=.39f;
        float lift=0;
        if(step>=0){
            float prep=Ease(u,0,.235f),back=1-Ease(u,.7f,1);
            windup=prep*back;
            float cut=Ease(u,.235f,.715f);
            float sweep=Sin(PI*cut);
            yaw+=windup*(43-96*cut);
            angle+=windup*(82-194*cut);
            altitude+=windup*(-23-67*cut);
            height+=windup*(.36f-.57f*cut);
            reach+=windup*(.12f+.36f*sweep);
            across+=windup*(.36f-.91f*cut);
            lean+=windup*(5+12*sweep);
            roll-=windup*(11-19*cut);
            duck+=windup*(.093f+.084f*sweep);
            if(step==1){
                yaw=11+windup*(-65+94*cut);
                angle=25+windup*(-121+187*cut);
                altitude=55+windup*(-89+76*cut);
                height=1.414f+windup*(-.36f+.72f*cut);
                across=.41f+windup*(-.89f+1.16f*cut);
                roll=-roll;
            }else if(step==2){
                float spin=Ease(u,.12f,.87f);
                yaw=11+35*windup-360*spin;
                angle=25+49*windup-360*spin;
                altitude=55-52*windup+12*Sin(2*PI*spin);
                height=1.414f-.19f*windup;
                across=.41f;reach=.41f+.39f*windup;
                var p=Quaternion.Euler(0,-360*spin,0)*new Vector3(across,0,reach);
                across=p.x;reach=p.z;
                duck=.055f+.119f*windup;
                roll=6*windup;
            }else if(step==3){
                float smash=Ease(u,.413f,.634f),impact=smash*(1-Ease(u,.67f,1));
                lift=Ease(u,.074f,.35f)*(1-smash);
                yaw=11+36*lift-32*impact;lean=run*8-17*lift+36*impact;
                angle=25-13*windup;altitude=55+83*lift-82*impact;
                reach=.41f-.44f*lift+.43f*impact;across=.41f-.18f*lift-.35f*impact;
                height=1.414f+.985f*lift-.49f*impact;
                roll=2*lift;duck=.055f+.185f*impact+.13f*Sin(PI*Clamp01(u/.21f));
            }
        }
        // Relax the blade beside the thigh on patrol and lead each turn with the head.
        float free=1-windup;
        angle+=guard*20+free*(4*gait+2*breath);
        altitude+=-guard*72+free*(6*swing+1.8f*breath);
        height-=guard*.27f+free*.044f*gait;
        across+=.115f*guard;
        float airborne=Clamp01(jump/1.5f);
        float jumpUnits=jump/root.localScale.y;
        var hip=new Vector3(swing*.044f,1.027f+jumpUnits-duck-.027f*stepWeight+breath*.011f,0);
        var turn=Quaternion.Euler(0,yaw,0)*Quaternion.Euler(lean,0,roll);
        var pelvis=Quaternion.Euler(0,step==2?yaw:yaw*.43f-14*gait,0);
        belt.SetLocalPositionAndRotation(hip,pelvis);
        body.SetLocalPositionAndRotation(hip,turn);
        head.SetLocalPositionAndRotation(hip+turn*new Vector3(0,.856f,.035f),
            Quaternion.Euler(-3.5f+lean*.31f+breath*.88f,step==2?yaw:yaw*.15f+scan*free,roll*.32f));
        beard.localRotation=Quaternion.Euler(1.8f+breath*.76f-2.8f*wind,0,-bank*6);
        mail.localRotation=Quaternion.Euler(3-lean*.22f,0,-bank*4);
        for(int i=0;i<2;i++){
            var side=sides[i];float s=i*2-1;
            var thigh=hip+pelvis*new Vector3(s*.15f,-.031f,0);
            float foot=Repeat(phase+(i==0?.5f:0),1);
            float pass=Clamp01(foot*2-1);
            float liftFoot=Pow(Sin(PI*pass),2)*moving;
            float along=foot<.5f?1-4*foot:2*SmoothStep(0,1,pass)-1;
            float stance=moving*(1-windup*.78f);
            var plant=new Vector3(s*(.207f+duck*.566f-.077f*stance),.109f+jumpUnits+(.15f+.11f*run)*liftFoot,
                Lerp(-s*(.214f+.102f*windup),length*along,stance));
            if(step==2)plant=pelvis*plant;
            plant=Vector3.Lerp(plant,hip+new Vector3(s*.23f,i==0?-.509f:-.766f,i==0?.349f:-.458f),airborne);
            Solve(side.thigh,side.calf,thigh,plant,pelvis*new Vector3(.39f*s,0,1),.478f,.442f);
            side.boot.SetLocalPositionAndRotation(plant,(step==2?pelvis:Quaternion.identity)*Quaternion.Euler(airborne*36+liftFoot*(32-54*pass),s*(14-8*stance),0));
            var sh=hip+turn*new Vector3(s*.307f,.657f,0);
            side.pauldron.SetLocalPositionAndRotation(sh-Vector3.up*.029f,turn*Quaternion.Euler(-8*lift,0,s*(6+lift*17)));
            float brace=1-guard;
            Vector3 goal=i==1?new Vector3(across,height+hip.y-.968f,reach):
                sh+turn*new Vector3(-.128f-.022f*windup,
                    -.28f+.112f*brace-.04f*windup-.018f*gait*free,
                    .36f+.095f*brace-.10f*windup+.035f*swing);
            if(i==1)goal+=new Vector3(.08f*run,0,-.214f*run-.233f*gait*free);
            goal=sh+Vector3.ClampMagnitude(goal-sh,.846f);
            Solve(side.arm,side.cuff,sh,goal,turn*new Vector3(s*.924f,-.83f,-.661f),.426f,.432f);
            Quaternion wrist=i==1?Quaternion.Euler(0,angle,0)*Quaternion.Euler(90-altitude,0,0):turn*Quaternion.Euler(33,-28,-32);
            side.hand.SetLocalPositionAndRotation(goal,wrist);
            if(i==1)sword.SetLocalPositionAndRotation(goal+wrist*new Vector3(0,-.023f,.066f),wrist);
            else{
                // The shield is strapped in front of the left forearm, angled slightly
                // out from the body. It settles lower on patrol and braces while cutting.
                var face=turn*Quaternion.Euler(5+breath*1.8f+windup*5,
                    -21+guard*7+windup*7,-6+swing*3+guard*2);
                shield.SetLocalPositionAndRotation(goal+turn*new Vector3(-.018f,.032f,.098f),face);
            }
        }
        // The shoulders follow the cuirass. The hem trails in the previous
        // direction of travel and twists in the air on the whirlwind cut.
        wind=Lerp(wind,Clamp01(run+windup*.53f+airborne*.79f),dt*8);
        drag=LerpAngle(drag-turnDelta,yaw,1-Exp(-dt*6));
        cloak.SetLocalPositionAndRotation(hip+turn*new Vector3(0,.765f,-.148f),Quaternion.identity);
        for(int j=0;j<bind.Length;j++){
            Vector3 b=bind[j];float v=Clamp01(-b.y/1.52f);
            float flow=wind*v;
            b.z-=v*(.25f+.74f*wind)+v*.077f*Sin(time*8-6*v+3*b.x);
            b.x+=v*(.165f+.175f*wind)*Sin(time*5.7f-v*4.57f);
            b.y+=flow*(.74f+.16f*Sin(time*8-5*v));
            b=Quaternion.Euler(0,yaw+Clamp(DeltaAngle(yaw,drag),-88,88)*v,0)*b;
            b.y=Max(b.y,.062f-cloak.localPosition.y);
            deformed[j]=b;
        }
        cloth.vertices=deformed;cloth.RecalculateNormals();
        if(step>=0||!crossing||moving<.5f)return null;
        return sides[phase<.5f?1:0].boot;
    }
}
