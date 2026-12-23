using UnityEngine;
using static UnityEngine.Mathf;

// Isa Boletini and his two revolvers. The upper body is built every tick, because Siege
// decides where he aims and when he fires.
public sealed class Gunslinger : MarksmanRig {
    readonly Transform[] guns=new Transform[2];
    const float gunScale=.80f;
    // The trigger guard, about which a revolver spins on the finger.
    static readonly Vector3 trigger=new(0,.045f,.055f);
    float lastReady,sway;

    public Gunslinger(Valley world,Transform parent):base(parent,"Isa",false){
        for(int i=0;i<2;i++){
            guns[i]=world.Part(i==0?"IsaLGun":"IsaRGun",root);
            guns[i].localScale=Vector3.one*gunScale;
            guns[i].SetParent(bones[sides[i].hand],false);
        }
    }
    public override Vector3 Muzzle(int i)=>guns[i].TransformPoint(0,.111f,.437f);

    // Sharp rise and a soft return, as the wrist takes the shot.
    static float Kick(float t)=>t<0||t>.42f?0:t<.035f?t/.035f:Pow(1-(t-.035f)/.385f,2.4f);

    public override Transform Pose(float time,float dt,float stride,float speed,float turn,float ready,float special,
                                   float leftAge,float rightAge,Vector3 aim){
        var landed=Walk(time,dt,stride,speed,turn);
        float left=Kick(leftAge),right=Kick(rightAge),both=Max(left,right);
        float breath=Sin(time*2.1f);
        sway=Lerp(sway,special*Sin(time*9.5f),1-Exp(-dt*14));
        crouch=Lerp(crouch,.012f*still+.075f*ready+.075f*special,1-Exp(-dt*11));

        // A shooter's stance when he stops: the feet apart and flat, the left one leading.
        float wide=.185f+.045f*special,ankle=model.joint[sides[0].foot].y;
        Legs(Lerp(.22f,.86f,ready),.088f,Quaternion.Slerp(pose.turn[hips],Quaternion.identity,.55f),
            new Vector3(.035f*sway,(-.012f+.006f*breath)*still-crouch,-.01f*still-.018f*both),
            new Vector3(-wide,ankle,.15f),new Vector3(wide,ankle,-.17f),-6,24,.24f+.25f*special);

        // Each shot travels from the wrist through the shoulder into the waist.
        float twist=11*(right-left)*(-1)+7*sway;
        float lean=1+moving+5*ready+4*special-7*both+breath*.7f;
        Turn(spine,Quaternion.Euler(lean*.45f,twist*.30f+bank*5,-bank*5-2*sway));
        Turn(spine1,Quaternion.Euler(lean*.30f,twist*.35f,-1.5f*sway));
        Turn(spine2,Quaternion.Euler(lean*.25f,twist*.35f,0));
        Vector3 sight=root.InverseTransformPoint(aim);
        Vector3 eye=root.InverseTransformPoint(bones[head].position)+Vector3.up*.17f;
        var gaze=sight-eye;
        float yaw=Clamp(Atan2(gaze.x,Max(.1f,gaze.z))*Rad2Deg,-35,35)*ready+(1-ready)*still*13*Sin(time*.8f);
        float pitch=Clamp(Atan2(-gaze.y,Max(.1f,new Vector2(gaze.x,gaze.z).magnitude))*Rad2Deg,-14,18)*ready;
        var look=root.rotation*Quaternion.Euler(pitch+3*ready-3*both,yaw,-3*sway);
        bones[neck].rotation=Quaternion.Slerp(bones[neck].rotation,look,.45f);
        bones[head].rotation=Quaternion.Slerp(bones[head].rotation,look,.9f);

        bool drawing=ready>lastReady+.0001f,stowing=ready<lastReady-.0001f;
        lastReady=ready;
        for(int i=0;i<2;i++){
            var b=sides[i];float g=b.sign;
            float kick=i==1?right:left,other=i==1?left:right;
            // The right gun leads, the left follows a beat later.
            float draw=i==1?SmoothStep(0,1,InverseLerp(0,.82f,ready)):SmoothStep(0,1,InverseLerp(.18f,1,ready));
            Vector3 sh=root.InverseTransformPoint(bones[b.arm].position);
            // The arm swings with the opposite leg and bends a little on its way forward.
            float swing=g*Beat(.03f);
            var low=sh+new Vector3(g*(.135f-.02f*moving),-.70f+.05f*Max(0,swing)+.012f*Abs(swing),.055f+.17f*swing+.01f*breath);
            // Two straight arms, staggered; the gun that has just fired comes back while the other goes out.
            var high=sh+new Vector3(-g*(.085f-.10f*special),-.035f+.035f*special*g*sway,.545f-.055f*special+(i==0?.02f:-.02f)+.028f*other);
            var at=Vector3.Lerp(low,high,draw)+new Vector3(g*.13f*Sin(draw*PI),.05f*Sin(draw*PI),0);
            at+=new Vector3(g*.012f,.105f*kick,-.135f*kick);
            var line=sight-at-Vector3.up*(.111f*gunScale);
            var level=Quaternion.LookRotation(line.normalized)*Quaternion.Euler(-31*kick,g*2*kick,-g*(26*special+5*kick));
            var carry=Quaternion.Euler(76-20*swing,g*9,-g*7);
            var gun=root.rotation*Quaternion.Slerp(carry,level,draw);
            // The hand sits a little behind the grip.
            var palm=gun*Quaternion.Inverse(b.grip);
            float s2=root.lossyScale.x;
            var wrist=root.TransformPoint(at)-gun*Vector3.forward*(.1215f*s2);
            Reach(b,wrist,palm,root.rotation*new Vector3(g*Lerp(Lerp(.16f,.55f,draw),.75f,special),-1,Lerp(-.75f,-.25f,draw)));
            // Spin on the trigger finger: once when drawing for a crossfire, twice when putting away.
            float twirl=0;
            if(drawing)twirl=special>.02f?-360*(1-draw):0;
            else if(stowing)twirl=720*SmoothStep(0,1,1-ready);
            var spin=Quaternion.Euler(twirl,0,0);
            guns[i].localRotation=b.grip*spin;
            guns[i].localPosition=b.grip*(Vector3.forward*.1215f+(trigger-spin*trigger)*gunScale);
        }
        return landed;
    }
}
