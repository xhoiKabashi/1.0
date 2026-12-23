using UnityEngine;
using static UnityEngine.Mathf;

// Adem Jashari and his AK-47. The rifle is a bone of its own: it is placed first, against
// the shoulder or low across the belt, and both hands go to it.
public sealed class Rifleman : MarksmanRig {
    readonly Transform rifle;
    // Places on the rifle, from the pistol grip (AdemSculpt.py lists them in millimetres).
    const float palmToWrist=.1215f;
    static readonly Vector3 muzzle=new(0,.1036f,.784f),port=new(.022f,.1226f,.157f),
        butt=new(0,.047f,-.413f),guard=new(0,.085f,0);
    const float guardNear=.285f,guardFar=.42f;
    float press,hold=guardNear;

    public Rifleman(Transform parent):base(parent,"Adem",true){rifle=bones[model.Bone("Rifle")];}
    public override Vector3 Muzzle(int i)=>rifle.TransformPoint(muzzle);
    public override Vector3 Port=>rifle.TransformPoint(port);

    public override Transform Pose(float time,float dt,float stride,float speed,float turn,float ready,float special,
                                   float leftAge,float rightAge,Vector3 aim){
        var landed=Walk(time,dt,stride,speed,turn);
        // Automatic fire: a steady push on the shoulder, and on top of it a rattle with every round.
        press=Lerp(press,rightAge<.09f?1:0,1-Exp(-dt*(rightAge<.09f?16:7)));
        float rattle=Clamp01(1-rightAge/.055f)*ready;
        float jitter=press*(.6f*Sin(time*71)+.4f*Sin(time*113));
        float breath=Sin(time*1.9f),step=Beat(.08f);
        crouch=Lerp(crouch,.012f*still+.060f*ready+.120f*special,1-Exp(-dt*9));

        // He stands sideways behind the rifle: left foot and left shoulder towards the enemy.
        float blade=Lerp(12,46,ready),ankle=model.joint[sides[0].foot].y,wide=.17f+.02f*ready+.03f*special;
        float ahead=Lerp(.07f,.21f,ready)+.05f*special,behind=Lerp(-.09f,-.25f,ready)-.07f*special;
        // Shouldering the rifle takes a short step with each foot.
        float first=.05f*Sin(PI*Clamp01(ready*2)),second=.04f*Sin(PI*Clamp01(ready*2-1));
        Legs(Lerp(.30f,.92f,ready),.10f,
            Quaternion.Euler(0,blade*.42f,0)*Quaternion.Slerp(pose.turn[hips],Quaternion.identity,.6f),
            new Vector3(0,(-.012f+.005f*breath)*still-crouch,-.01f*still+.035f*ready-.012f*press-.005f*rattle),
            new Vector3(-wide,ankle+first,ahead),new Vector3(wide,ankle+second,behind),Lerp(-9,6,ready),Lerp(16,48,ready),.24f+.12f*special);

        float yaw=blade-blade*.42f*still;
        float lean=moving+8*ready+5*special-2.5f*press+breath*.6f;
        Turn(spine,Quaternion.Euler(lean*.4f,yaw*.30f+bank*4,-bank*4));
        Turn(spine1,Quaternion.Euler(lean*.3f,yaw*.35f,.4f*jitter));
        Turn(spine2,Quaternion.Euler(lean*.3f,yaw*.35f-1.2f*press,0));
        // The left shoulder follows the hand forward.
        Turn(sides[0].shoulder,Quaternion.Euler(0,Lerp(8,24,ready),0));
        Turn(sides[1].shoulder,Quaternion.Euler(0,-6*ready,5*ready));

        // The head comes down to the sights when he shoots, and looks about when he doesn't.
        Vector3 sight=root.InverseTransformPoint(aim);
        Vector3 eye=root.InverseTransformPoint(bones[head].position)+Vector3.up*.14f;
        var gaze=sight-eye;
        float side=Clamp(Atan2(gaze.x,Max(.1f,gaze.z))*Rad2Deg,-30,30)*ready+(1-ready)*still*12*Sin(time*.7f);
        float down=Clamp(Atan2(-gaze.y,Max(.1f,new Vector2(gaze.x,gaze.z).magnitude))*Rad2Deg,-14,18)*ready;
        var look=root.rotation*Quaternion.Euler(down+8*ready+.5f*jitter+.6f*breath,side,-13*ready);
        bones[neck].rotation=Quaternion.Slerp(bones[neck].rotation,root.rotation*Quaternion.Euler(down+22*ready,side+8*ready,-10*ready),.75f);
        bones[head].rotation=Quaternion.Slerp(bones[head].rotation,look,.92f);

        // Rifle, in root space
        float draw=SmoothStep(0,1,ready);
        var chest=bones[spine2];
        var pocket=root.InverseTransformPoint(chest.TransformPoint(.172f,.205f,.105f));
        var bore=sight-(pocket+new Vector3(0,.06f,.4f));
        var level=Quaternion.LookRotation(bore.normalized)*Quaternion.Euler(-1.4f*press-.7f*rattle+.35f*jitter,.4f*jitter,-3);
        var shouldered=pocket-level*butt+level*new Vector3(0,.004f*jitter,-.012f*press-.016f*rattle);
        // Carried across the body: the stock near his right arm, the muzzle low to his left.
        // The weapon has weight, so it dips at every footfall and swings after the shoulders.
        float dip=Cos(4*PI*(phase-.09f))*moving;
        var across=Quaternion.Euler(31+1.2f*breath+2.2f*dip,-57+2.5f*step,8-2*step);
        var belly=root.InverseTransformPoint(chest.TransformPoint(.145f,-.205f,.315f))+
            new Vector3(.012f*step,.004f*breath-.011f*dip,.006f*step);
        var turnTo=Quaternion.Slerp(across,level,draw);
        var place=Vector3.Lerp(belly,shouldered,draw)+new Vector3(.02f,.02f,.09f)*Sin(draw*PI);
        rifle.SetLocalPositionAndRotation(place,turnTo);

        // Right hand on the pistol grip, which leans back a little. At rest it turns about
        // the grip until the wrist is straight.
        var gun=root.rotation*turnTo;
        var fist=gun*Quaternion.Euler(12,22*(1-draw),0);
        float s=root.lossyScale.x;
        var r=sides[1];
        Reach(r,rifle.position-fist*Vector3.forward*(palmToWrist*s),fist*Quaternion.Inverse(r.grip),
            root.rotation*Vector3.Lerp(new Vector3(.45f,-1,-.6f),new Vector3(.8f,-1,-.25f),draw));
        // Left hand under the wooden guard, as far out as the arm allows. The palm follows
        // the forearm around the wood, so the wrist never kinks.
        var l=sides[0];
        var shoulder=bones[l.arm].position;
        var pole=root.rotation*Vector3.Lerp(new Vector3(-.55f,-1,-.35f),new Vector3(-.35f,-1,.05f),draw);
        float upper=bones[l.fore].localPosition.magnitude*s,lower=bones[l.hand].localPosition.magnitude*s;
        float best=guardNear;
        for(float z=guardNear;z<=guardFar;z+=.015f)
            if((Wrist(z,Support(z))-shoulder).magnitude<(upper+lower)*.975f)best=z;
        hold=Lerp(hold,best,1-Exp(-dt*12));
        var under=Support(hold);
        Reach(l,Wrist(hold,under),under*Quaternion.Inverse(l.grip),pole);

        return landed;

        Vector3 Wrist(float z,Quaternion palm)=>rifle.TransformPoint(guard+Vector3.forward*z)-palm*Vector3.forward*(palmToWrist*s);
        Quaternion Support(float z){
            var into=new Vector3(.62f,.70f,.34f).normalized;
            for(int i=0;i<3;i++){
                var wrist=Wrist(z,gun*Palm(into));
                var line=Quaternion.Inverse(gun)*(wrist-Hinge(shoulder,wrist,pole,upper,lower)).normalized;
                // Across the barrel, with a lean along it of twenty-five degrees at most
                var side=new Vector3(Max(line.x,.05f),line.y,0).normalized;
                var straight=side+Vector3.forward*Clamp(line.z/Max(.2f,new Vector2(line.x,line.y).magnitude),-.47f,.47f);
                into=Vector3.Slerp(into,straight.normalized,.75f);
            }
            return gun*Palm(into);
        }
        static Quaternion Palm(Vector3 into)=>Quaternion.LookRotation(into,Vector3.ProjectOnPlane(Vector3.forward,into));
    }
}
