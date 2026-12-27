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
        bool sword=eagle!=null, heavy=!sword&&shooter.heavy;
        var hero=sword?mark:shooter.root.position;
        float here=sword?roadT:gunDistance;
        float crown=(sword?5.1f:4.6f)*heroStep;
        // The front rank, nearest to the hero first.
        rank.Clear();
        float reach=sword?9:26;
        foreach(var f in army)if(!f.air&&f.hp>0&&f.t>5&&f.t<here+3&&f.t>here-reach)rank.Add(f);
        rank.Sort((a,b)=>b.t.CompareTo(a.t));
        if(rank.Count>6)rank.RemoveRange(6,rank.Count-6);
        bool opening=sword?stage==3:flourish&&rounds>0;
        int beat=sword?swings:volley;
        if(!tracking){
            cameraAge=0;lastSpecial=-1;specialUntil=-1;
            battleVelocity=offsetRate=Vector3.zero;
            battleLift=yawRate=pitchRate=punch=0;
        }
        cameraAge+=seconds;
        if(opening&&lastSpecial!=beat){
            lastSpecial=beat;
            specialUntil=cameraAge+(sword?1.1f:heavy?2.06f:1.83f);
        }
        bool accent=!ReducedMotion&&cameraAge<specialUntil;
        if(seconds>0)battleLift=Lerp(battleLift,accent?1:0,1-Exp(-seconds*(accent?4.2f:2.5f)));
        float lift=battleLift;
        // Look along the road from the attackers' side, so that his face is seen.
        float span=sword?6:rank.Count>0?Clamp(here-rank[0].t,6,20):9;
        var axis=route.Point(here-span)-hero;
        float heading=Atan2(axis.x,-axis.z)*Rad2Deg;
        float offset=sword?24:heavy?34:38;
        float side=Aside(hero),bearing=Clamp(heading+(sword?offset:-offset),-side,side);
        float pitch=(sword?40:41)+3*lift;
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
        float raised=sword?crown+elevation:crown;
        while(true){
            subjects.Clear();Hold(hero,right,1.5f*heroStep,0,raised);
            foreach(var f in rank)Hold(f.position,right,.8f,0,f.kind.great?6.5f:f.boss?4.9f:3.3f);
            if(rank.Count==0)subjects.Add(hero+axis.normalized*4.5f);
            eye=Compose(view,fov,clear,58*pullback,out range);
            if(range+3<=far||rank.Count==0)break;
            rank.RemoveAt(rank.Count-1);
        }
        var place=eye-hero;
        if(!tracking){tracking=true;battleAnchor=hero;battleOffset=place;}
        else if(seconds>0){
            // In a dash, look where he will land.
            var lead=sword&&stage>=0?Vector3.Lerp(hero,route.Point(endT),.6f):hero;
            battleAnchor=Vector3.SmoothDamp(battleAnchor,lead,ref battleVelocity,sword?.10f:.22f,Mathf.Infinity,seconds);
            battleOffset=Vector3.SmoothDamp(battleOffset,place,ref offsetRate,.55f,30,seconds);
        }
        // Whatever the smoothing does, he himself stays clear of the overlays.
        subjects.Clear();Hold(hero,right,(sword?(stage>=0?2.7f:1.9f):1.4f)*heroStep,0,raised);
        eye=KeepInside(battleAnchor+battleOffset,view,fov,BattleLayout.Action);
        eye.y=Max(eye.y,world.Ground(eye.x,eye.z)+.8f);
        punch=MoveTowards(punch,0,seconds*3.4f);
        float kick=ReducedMotion?0:sword?shake*.05f:gunShake*.03f;
        // A short push on the heavy blows; otherwise the picture is steady.
        if(sword&&shake>.9f&&!ReducedMotion)punch=1;
        SetLens(eye+view*Vector3.up*(kick*Sin(clock*64)),view,fov*(1-.055f*punch),.25f);
        ClearLens(hero,3,2.6f,FloorLine(clear,fov));
        CheckShot();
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
