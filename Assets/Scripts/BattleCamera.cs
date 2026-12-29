using UnityEngine;
using static UnityEngine.Mathf;

public partial class Siege {
    // Follow a hero through the fight. The camera takes its axis from the road, never from
    // the character's animated facing, and holds the hero together with the front rank
    // inside the part of the picture that a live stream leaves clear.
    const float defaultPullback=1f;
    float wantedPullback=defaultPullback, pullback=defaultPullback;
    Vector3 battleAnchor, battleVelocity, battleOffset, offsetRate;
    float battleBearing, battlePitch, battleLift, yawRate, pitchRate, punch;
    float specialUntil;
    int lastSpecial;
    int cameraFrames,offscreenFrames;
    float peakHeight;
    readonly System.Collections.Generic.List<Fighter> rank=new();
    void DuelCamera(float seconds){
        if(cast!=Cast.None){CastCamera();return;}
        if(eagle==null&&shooter==null&&qeni==null)portraitView=false;
        if(!portraitView||inspecting){tracking=false;return;}
        if(eagle==null&&shooter==null){QeniCamera(seconds);return;}
        if(paused)seconds=0;
        if(!capture&&!smoke&&!paused){
            wantedPullback=Clamp(wantedPullback-.045f*Input.mouseScrollDelta.y,.84f,1.4f);
            if(Input.GetMouseButtonDown(2))wantedPullback=defaultPullback;
        }
        pullback=Lerp(pullback,wantedPullback,1-Exp(-9*seconds));
        if(eagle!=null){SwordCamera(seconds);return;}
        bool heavy=shooter.heavy;
        var hero=shooter.root.position;
        float here=gunDistance;
        float crown=4.6f*heroStep;
        // The front rank, nearest to the hero first.
        rank.Clear();
        const float reach=26;
        foreach(var f in army)if(f.hp>0&&f.t>5&&f.t<here+3&&f.t>here-reach)rank.Add(f);
        rank.Sort((a,b)=>b.t.CompareTo(a.t));
        if(rank.Count>6)rank.RemoveRange(6,rank.Count-6);
        bool opening=flourish&&rounds>0;
        int beat=volley;
        if(!tracking){
            cameraAge=0;lastSpecial=-1;specialUntil=-1;
            battleVelocity=offsetRate=Vector3.zero;
            battleLift=yawRate=pitchRate=punch=0;
        }
        cameraAge+=seconds;
        if(opening&&lastSpecial!=beat){
            lastSpecial=beat;
            specialUntil=cameraAge+(heavy?2.06f:1.83f);
        }
        bool accent=!ReducedMotion&&cameraAge<specialUntil;
        if(seconds>0)battleLift=Lerp(battleLift,accent?1:0,1-Exp(-seconds*(accent?4.2f:2.5f)));
        float lift=battleLift;
        // Look along the road from the attackers' side, so that his face is seen.
        float span=rank.Count>0?Clamp(here-rank[0].t,6,20):9;
        var axis=route.Point(here-span)-hero;
        float heading=Atan2(axis.x,-axis.z)*Rad2Deg;
        float offset=heavy?34:38;
        float side=Aside(hero),bearing=Clamp(heading-offset,-side,side);
        float pitch=41+3*lift;
        if(ReducedMotion){bearing=Clamp(heading,-34,34);pitch=41;}
        if(!tracking){battleBearing=bearing;battlePitch=pitch;}
        else if(seconds>0){
            battleBearing=SmoothDampAngle(battleBearing,bearing,ref yawRate,.8f,30,seconds);
            battlePitch=SmoothDamp(battlePitch,pitch,ref pitchRate,.5f,40,seconds);
        }
        var view=Quaternion.Euler(battlePitch,-battleBearing,0);
        var right=view*Vector3.right;
        const float fov=36;
        var clear=BattleLayout.Action;
        // The whole figure, about an eighth of the picture high. Rather let the last
        // soldiers go than make him smaller.
        float far=78*pullback,range;
        Vector3 eye;
        while(true){
            subjects.Clear();Hold(hero,right,1.5f*heroStep,0,crown);
            foreach(var f in rank)Hold(f.position,right,.8f,0,f.kind.great?6.5f:f.boss?4.9f:3.3f);
            if(rank.Count==0)subjects.Add(hero+axis.normalized*4.5f);
            eye=Compose(view,fov,clear,58*pullback,out range);
            if(range+3<=far||rank.Count==0)break;
            rank.RemoveAt(rank.Count-1);
        }
        var place=eye-hero;
        if(!tracking){tracking=true;battleAnchor=hero;battleOffset=place;}
        else if(seconds>0){
            battleAnchor=Vector3.SmoothDamp(battleAnchor,hero,ref battleVelocity,.22f,Mathf.Infinity,seconds);
            battleOffset=Vector3.SmoothDamp(battleOffset,place,ref offsetRate,.55f,30,seconds);
        }
        // Whatever the smoothing does, he himself stays clear of the overlays.
        subjects.Clear();Hold(hero,right,1.4f*heroStep,0,crown);
        eye=KeepInside(battleAnchor+battleOffset,view,fov,BattleLayout.Action);
        eye.y=Max(eye.y,world.Ground(eye.x,eye.z)+.8f);
        punch=MoveTowards(punch,0,seconds*3.4f);
        float kick=ReducedMotion?0:gunShake*.03f;
        SetLens(eye+view*Vector3.up*(kick*Sin(clock*64)),view,fov*(1-.055f*punch),.25f);
        ClearLens(hero,3,2.6f,FloorLine(clear,fov));
        CheckShot();
        ReviewShot(hero,0,crown);
    }
    // Skenderbeu dashes, turns and leaps several times a second, so his camera does not ride on him. It follows
    // a calm point on the road between him and the enemy he is going for. Small steps do not move it; before a
    // dash it already sets off for the place where he will land.
    float aimT,followT,followRate;
    Vector3 tug,tugRate;
    void SwordCamera(float seconds){
        float crown=5.1f*heroStep,raised=crown+elevation;
        float goal=stage>=0?endT:roadT;
        if(!tracking){
            cameraAge=0;lastSpecial=-1;specialUntil=-1;
            battleLift=yawRate=pitchRate=punch=followRate=0;
            aimT=followT=goal;tugRate=Vector3.zero;
        }
        cameraAge+=seconds;
        aimT=Clamp(aimT,goal-Style.heroSlack,goal+Style.heroSlack);
        if(seconds>0)followT=SmoothDamp(followT,aimT,ref followRate,Style.heroEase,26,seconds);
        if(stage==3&&lastSpecial!=swings){lastSpecial=swings;specialUntil=cameraAge+1.1f;}
        bool accent=!ReducedMotion&&cameraAge<specialUntil;
        if(seconds>0)battleLift=Lerp(battleLift,accent?1:0,1-Exp(-seconds*2.5f));
        // Look along the road from the attackers' side, so that his face is seen.
        var spot=route.Point(followT);var ahead=route.Point(followT-6);
        var axis=ahead-spot;
        float heading=Atan2(axis.x,-axis.z)*Rad2Deg,side=Aside(spot);
        float bearing=ReducedMotion?Clamp(heading,-34,34):Clamp(heading+24,-side,side);
        float pitch=40+2*battleLift;
        if(!tracking){battleBearing=bearing;battlePitch=pitch;}
        else if(seconds>0){
            battleBearing=SmoothDampAngle(battleBearing,bearing,ref yawRate,1.1f,18,seconds);
            battlePitch=SmoothDamp(battlePitch,pitch,ref pitchRate,.5f,40,seconds);
        }
        var view=Quaternion.Euler(battlePitch,-battleBearing,0);
        var right=view*Vector3.right;
        const float fov=36;
        var clear=BattleLayout.Action;
        // The spot, not the soldiers around it, makes the picture: nothing jumps when one of them falls.
        subjects.Clear();Hold(spot,right,1.5f*heroStep,0,crown);subjects.Add(ahead);
        var eye=Compose(view,fov,clear,Style.heroDistance*pullback,out _);
        // He himself stays clear of the overlays. Even in his longest dash the picture is pulled, never thrown.
        subjects.Clear();Hold(mark,right,1.9f*heroStep,0,raised);
        var pull=KeepInside(eye,view,fov,clear)-eye;
        if(!tracking)tug=pull;
        else if(seconds>0)tug=Vector3.SmoothDamp(tug,pull,ref tugRate,.16f,Mathf.Infinity,seconds);
        tracking=true;eye+=tug;
        eye.y=Max(eye.y,world.Ground(eye.x,eye.z)+.8f);
        punch=MoveTowards(punch,0,seconds*2.6f);
        // A short push on the heavy blows; otherwise the picture is steady.
        if(shake>.9f&&!ReducedMotion)punch=1;
        float kick=ReducedMotion?0:shake*.03f;
        SetLens(eye+view*Vector3.up*(kick*Sin(clock*64)),view,fov*(1-.03f*SmoothStep(0,1,punch)),.25f);
        ClearLens(mark,3,2.6f,FloorLine(clear,fov));
        CheckShot();
        ReviewShot(mark,elevation,raised);
    }
    void ReviewShot(Vector3 hero,float elevation,float raised){
        if(heroReview){
            var lens=world.camera;
            var foot=lens.WorldToViewportPoint(hero+Vector3.up*(elevation));
            var top=lens.WorldToViewportPoint(hero+Vector3.up*raised);
            cameraFrames++;
            peakHeight=Max(peakHeight,top.y-foot.y);
            var safe=BattleLayout.Clear;
            float floor=1-safe.yMax/1920,roof=1-safe.yMin/1920;
            if(foot.y<floor-.005f||top.y>roof+.005f||Min(foot.x,top.x)<safe.xMin/1080||Max(foot.x,top.x)>safe.xMax/1080||
                Min(foot.z,top.z)<lens.nearClipPlane)offscreenFrames++;
        }
    }
}
