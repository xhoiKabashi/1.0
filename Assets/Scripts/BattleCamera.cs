using UnityEngine;
using static UnityEngine.Mathf;

public partial class Siege {
    // Frame a stretch of battlefield. The camera takes its axis from the road
    // and the front rank, never from the character's animated facing.
    const float defaultPullback=1.13f;
    float wantedPullback=defaultPullback, pullback=defaultPullback;
    Vector3 battleAnchor, battleVelocity;
    float battleBearing, battlePitch, battleDistance, battleSpan, battleLift;
    float yawRate, pitchRate, rangeRate, spanRate;
    float specialUntil;
    int lastSpecial;
    int cameraFrames,offscreenFrames,reverseFrames;
    float peakHeight;
    float cutAt,cutBearing,cutSpan;
    bool downrange;
    void DuelCamera(float seconds){
        if(eagle==null&&shooter==null&&qeni==null)portraitView=false;
        if(!portraitView||inspecting){tracking=false;return;}
        if(eagle==null&&shooter==null){QeniCamera(seconds);return;}
        if(paused)seconds=0;
        if(!capture&&!smoke&&!paused){
            wantedPullback=Clamp(wantedPullback-.045f*Input.mouseScrollDelta.y,.94f,1.4f);
            if(Input.GetMouseButtonDown(2))wantedPullback=defaultPullback;
        }
        pullback=Lerp(pullback,wantedPullback,1-Exp(-9*seconds));
        bool sword=eagle!=null, heavy=!sword&&shooter.heavy;
        var hero=sword?mark:shooter.root.position;
        float here=sword?roadT:gunDistance;
        var foe=Target();
        float gap=foe==null?(sword?5:8):here-foe.t;
        // Ease the bracket between ranks. Holding a little empty road when
        // a target falls keeps the next wave in view without lens pumping.
        float span=sword?Clamp(gap+1,4,8):Clamp(gap+.9f,5,18);
        bool opening=sword?stage==3:flourish&&rounds>0;
        int beat=sword?swings:volley;
        if(!tracking){
            cameraAge=0;downrange=false;lastSpecial=-1;specialUntil=-1;
            battleSpan=span;battleVelocity=Vector3.zero;
            battleLift=yawRate=pitchRate=rangeRate=spanRate=0;
        }
        cameraAge+=seconds;
        if(opening&&lastSpecial!=beat){
            lastSpecial=beat;
            cutAt=cameraAge+.21f;
            specialUntil=cameraAge+(sword?1.1f:heavy?2.06f:1.83f);
        }
        bool accent=!ReducedMotion&&cameraAge<specialUntil;
        if(seconds>0){
            battleSpan=SmoothDamp(battleSpan,span,ref spanRate,.42f,15,seconds);
            battleLift=Lerp(battleLift,accent?1:0,1-Exp(-seconds*(accent?4.2f:2.5f)));
        }
        float lift=battleLift;
        var opposite=route.Point(here-battleSpan);
        var axis=opposite-hero;
        float heading=Atan2(axis.x,-axis.z)*Rad2Deg;
        // Slide across the entrance once, then let the road do the panning.
        float reveal=ReducedMotion?0:1-SmoothStep(0,1,cameraAge/2.6f);
        float offset=sword?39-14*lift:heavy?14-3*lift:17-4*lift;
        offset+=reveal*6;
        float bearing=Clamp(heading+(sword?offset:-offset),-54,55);
        float pitch=sword?26+17*lift:heavy?28+9*lift:25+7*lift;
        pitch+=reveal*7;
        if(ReducedMotion){pitch=sword?34:38;bearing=Clamp(heading,-34,34);}
        if(!tracking){
            battleBearing=bearing;battlePitch=pitch;
        }else if(seconds>0){
            battleBearing=SmoothDampAngle(battleBearing,bearing,ref yawRate,.73f,32,seconds);
            battlePitch=SmoothDamp(battlePitch,pitch,ref pitchRate,.4f,45,seconds);
        }
        var view=Quaternion.Euler(battlePitch,-battleBearing,0);
        var right=view*Vector3.right;
        var forward=view*Vector3.forward;
        // Reserve space for a full sword arc or the outside lanes of a burst.
        // A longer sight line needs extra width and extra foreground depth.
        float across=Abs(Vector3.Dot(axis,right));
        float along=Abs(Vector3.Dot(axis,forward));
        float baseRange=sword?20.9f+4.6f*lift:18.1f+axis.magnitude*.32f+2.2f*lift;
        float distance=Max(baseRange,(across*.44f+2.24f)/.19f+along*.39f);
        distance=Min(distance+2.1f*reveal,sword?29:38);
        if(ReducedMotion)distance=sword?25:32;
        // Aim between the feet and the chest of each subject. Hold above
        // the landing site during a leap, rather than tracking its apex.
        float weight=sword?.37f:.43f;
        var framing=hero+axis*weight+Vector3.up*(sword?1.93f+.95f*lift:1.42f);
        if(sword&&stage>=0){
            var landing=route.Point(endT);
            framing+=Vector3.ClampMagnitude(landing-hero,5)*.42f;
        }
        if(!tracking){
            tracking=true;battleAnchor=framing;battleDistance=distance;
        }else if(seconds>0){
            battleAnchor=Vector3.SmoothDamp(battleAnchor,framing,ref battleVelocity,
                sword?.196f:.34f,Mathf.Infinity,seconds);
            battleDistance=SmoothDamp(battleDistance,distance,ref rangeRate,.49f,13,seconds);
        }
        // Enforce a safe margin after a fast interception, without binding
        // either the yaw or the camera roll to the pose.
        if(seconds>0){
            var delta=hero+Vector3.up*2.2f-battleAnchor;
            var up=view*Vector3.up;
            float width=.128f*battleDistance;
            float height=.204f*battleDistance;
            float x=Vector3.Dot(delta,right),y=Vector3.Dot(delta,up);
            battleAnchor+=right*(x-Clamp(x,-width,width))+up*(y-Clamp(y,-height,height));
        }
        float kick=ReducedMotion?0:sword?shake*.061f:gunShake*.041f;
        var lens=world.camera;
        lens.orthographic=false;lens.nearClipPlane=.25f;lens.fieldOfView=39;
        lens.transform.SetPositionAndRotation(battleAnchor-forward*(battleDistance*pullback)+
            (view*Vector3.up)*(kick*Sin(clock*64)),view);
        // Cut on the wind-up, then hold past the last impact. Keep the
        // gunner on the left of the composition in both views. Continue
        // tracking the master shot off screen so the return cut is clean.
        bool insert=!sword&&accent&&cameraAge>=cutAt&&(rounds>0||clock-Max(shotL,shotR)<.24f);
        if(insert&&!downrange){
            cutBearing=heading+(heavy?10:14);
            cutSpan=Clamp(battleSpan,5,16);
        }
        downrange=insert;
        if(insert){
            float u=SmoothStep(0,1,InverseLerp(cutAt,specialUntil,cameraAge));
            float rise=heavy?42+8*u:49-9*u;
            var shot=Quaternion.Euler(rise,180-cutBearing,0);
            var lane=route.Point(here-cutSpan)-hero;
            // As the first rank falls, lead the next one into the top
            // of the frame instead of swinging the camera at each target.
            var mid=hero+lane*(.35f+.062f*u)+Vector3.up*1.89f;
            float range=(17.4f+lane.magnitude*.56f+(heavy?1-u:u)*2+1.4f*u)*pullback;
            var direction=shot*Vector3.forward;
            // The parapet may be behind the actor at the final bend.
            float depth=Vector3.Dot(hero+Vector3.up*2.4f-mid,direction)+range;
            lens.nearClipPlane=Max(.25f,depth-3.5f);
            lens.transform.SetPositionAndRotation(mid-direction*range+shot*Vector3.up*(kick*Sin(clock*64)),shot);
        }
        lens.ResetProjectionMatrix();
        if(heroReview){
            // Check the projected full standing height, including the leap.
            var foot=lens.WorldToViewportPoint(hero+Vector3.up*elevation);
            var crown=lens.WorldToViewportPoint(hero+Vector3.up*(elevation+(sword?5.5f:4.8f)));
            cameraFrames++;
            if(insert)reverseFrames++;
            peakHeight=Max(peakHeight,crown.y-foot.y);
            if(foot.y<0||crown.y>1||foot.x<0||foot.x>1||crown.x<0||crown.x>1||
                Min(foot.z,crown.z)<lens.nearClipPlane)offscreenFrames++;
        }
    }
}
