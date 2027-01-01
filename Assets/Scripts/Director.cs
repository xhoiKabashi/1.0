using UnityEngine;
using System.Collections.Generic;
using static UnityEngine.Mathf;

// The film side of the battle: how a shot is framed, and the entrances of the heroes.
// The game is streamed on TikTok LIVE, which covers the top of the picture with the host
// and the viewers and the lower part with the chat, the gifts and the buttons. A shot is
// therefore composed for the clear rectangle between them, never for the whole frame.
public partial class Siege {
    // Subjects of the shot being composed, in world space.
    readonly List<Vector3> subjects=new();
    static readonly int lensSubject=Shader.PropertyToID("_LensSubject"),lensRange=Shader.PropertyToID("_LensRange"),
        lensEye=Shader.PropertyToID("_LensEye"),lensUp=Shader.PropertyToID("_LensUp"),lensForward=Shader.PropertyToID("_LensForward");

    // The nearest camera position, for a given direction and lens, from which every subject
    // falls inside a rectangle of the 1080 x 1920 design. Solved exactly: each edge of the
    // rectangle is a plane through the camera that all the subjects must lie behind.
    Vector3 Compose(Quaternion view,float fov,Rect area,float nearest,out float range){
        float ty=Tan(fov*.5f*Deg2Rad),tx=ty*9/16;
        float x0=(area.xMin/540-1)*tx,x1=(area.xMax/540-1)*tx;
        float y0=(1-area.yMax/960)*ty,y1=(1-area.yMin/960)*ty;
        float left=float.MaxValue,right=float.MinValue,low=float.MaxValue,high=float.MinValue,front=float.MaxValue;
        var inverse=Quaternion.Inverse(view);
        foreach(var s in subjects){
            var p=inverse*s;
            left=Min(left,p.x-x0*p.z);right=Max(right,p.x-x1*p.z);
            low=Min(low,p.y-y0*p.z);high=Max(high,p.y-y1*p.z);
            front=Min(front,p.z);
        }
        float back=Max(Max((right-left)/(x1-x0),(high-low)/(y1-y0)),nearest-front);
        range=back+front;
        return view*new Vector3((right-x1*back+left-x0*back)*.5f,(high-y1*back+low-y0*back)*.5f,-back);
    }
    // An upright box around someone, as the camera sees it.
    void Hold(Vector3 at,Vector3 across,float half,float from,float to){
        subjects.Add(at-across*half+Vector3.up*from);subjects.Add(at+across*half+Vector3.up*from);
        subjects.Add(at-across*half+Vector3.up*to);subjects.Add(at+across*half+Vector3.up*to);
    }
    // Move a smoothed camera sideways until the subjects are back inside the rectangle.
    Vector3 KeepInside(Vector3 eye,Quaternion view,float fov,Rect area){
        float ty=Tan(fov*.5f*Deg2Rad),tx=ty*9/16;
        float x0=(area.xMin/540-1)*tx,x1=(area.xMax/540-1)*tx;
        float y0=(1-area.yMax/960)*ty,y1=(1-area.yMin/960)*ty;
        float l=0,r=0,d=0,u=0;
        var inverse=Quaternion.Inverse(view);
        foreach(var s in subjects){
            var p=inverse*(s-eye);float z=Max(.5f,p.z);
            l=Min(l,p.x-x0*z);r=Max(r,p.x-x1*z);d=Min(d,p.y-y0*z);u=Max(u,p.y-y1*z);
        }
        return eye+view*new Vector3(l+r,d+u,0);
    }
    // How far round a camera may swing, in degrees. Close to the gate it stays in front, for
    // from the side these high cameras would look past the end of the castle.
    static float Aside(Vector3 at)=>Lerp(60,20,InverseLerp(-24,-9,at.z));
    void SetLens(Vector3 eye,Quaternion view,float fov,float near=.2f){
        var c=world.camera;
        c.orthographic=false;c.nearClipPlane=near;c.farClipPlane=260;c.fieldOfView=fov;
        c.transform.SetPositionAndRotation(eye,view);
        c.ResetProjectionMatrix();
    }
    // Keep the view of a subject open (LensVeil.hlsl). Soldiers dissolve when they stand on the
    // line of sight, scenery when it is nearer than the margin and would cover him; what lies
    // below his feet in the picture stays.
    void ClearLens(Vector3 at,float radius,float margin=2.6f,float floor=-10,float ranks=3.2f){
        Shader.SetGlobalVector(lensSubject,new Vector4(at.x,at.y+1.9f,at.z,radius));
        Shader.SetGlobalVector(lensRange,new Vector4(margin,floor,ranks,0));
        // Called once the camera stands: the shadow pass has no other way to know where it is.
        var eye=world.camera.transform;
        Shader.SetGlobalVector(lensEye,eye.position);
        Shader.SetGlobalVector(lensUp,eye.up);
        Shader.SetGlobalVector(lensForward,eye.forward);
    }
    static float FloorLine(Rect area,float fov)=>(1-area.yMax/960)*Tan(fov*.5f*Deg2Rad)-.004f;

    // Every close shot reports whether its subject stayed in the clear part of the picture.
    int shotFrames,coveredFrames;
    float worstMargin=1;
    void CheckShot(){
        if(!capture)return;
        shotFrames++;
        float margin=1;
        foreach(var s in subjects){
            var v=world.camera.WorldToViewportPoint(s);
            float x=v.x*1080,y=(1-v.y)*1920;
            var clear=BattleLayout.Clear;
            margin=Min(margin,Min(Min(x-clear.xMin,clear.xMax-x),Min(y-clear.yMin,clear.yMax-y))/1080);
            if(v.z<=0)margin=-1;
        }
        worstMargin=Min(worstMargin,margin);
        if(margin<-.002f)coveredFrames++;
    }

    // ---- Entrances ----
    // Two shots each: out of the gate, then a new angle as the weapon comes up. Always the
    // whole figure, an eighth of the picture high, seen from well above, and a push of a fifth at most:
    // the drama is in the angle and the movement, not in the size. The battle holds its
    // breath meanwhile, so the gate is never hit unseen. The riders are the exception:
    // their entrance is the charge itself.
    enum Cast { None,Skenderbeu,Isa,Adem,Qeni,Riders,Boss }
    struct Cut {
        public float yaw0,yaw1;      // camera angle off the hero's face, in degrees
        public float pitch0,pitch1;
        public float fov,high,half;  // the box round the figure, in world units
        public float size0,size1;    // its height in the picture, of 1920
    }
    static readonly string[] castName={"","Skënderbeu","Isa Boletini","Adem Jashari","Qeni i Sharrit","Kalorësia",""};
    static readonly float[] castCut={0,1.45f,1.55f,1.5f,1.15f,0,1.5f},castLength={0,3.15f,3.3f,3.2f,2.75f,0,3.4f};
    static readonly Cut[,] cuts={
        {default,default},
        // The commander: down the road from above; then a crane that sinks from the towers while
        // it swings round him and the sabre goes up.
        {new Cut{yaw0=14,yaw1=6,pitch0=38,pitch1=35,fov=34,high=4.9f,half=1.5f,size0=205,size1=245},
         new Cut{yaw0=32,yaw1=12,pitch0=50,pitch1=37,fov=34,high=6.6f,half=1.8f,size0=275,size1=325}},
        // The gunslinger: from one side as he strolls out; then from the other.
        {new Cut{yaw0=-32,yaw1=-20,pitch0=41,pitch1=36,fov=34,high=4.6f,half=1.5f,size0=195,size1=230},
         new Cut{yaw0=30,yaw1=14,pitch0=38,pitch1=34,fov=34,high=4.6f,half=1.6f,size0=205,size1=245}},
        // The rifleman: watched from high up like a scout would; then across from the verge.
        {new Cut{yaw0=16,yaw1=26,pitch0=50,pitch1=42,fov=34,high=4.6f,half=1.5f,size0=195,size1=230},
         new Cut{yaw0=-19,yaw1=-5,pitch0=40,pitch1=35,fov=34,high=4.6f,half=1.6f,size0=205,size1=245}},
        // The hound: from above across the road, then round it as it howls.
        {new Cut{yaw0=30,yaw1=18,pitch0=41,pitch1=37,fov=34,high=3.9f,half=2f,size0=165,size1=200},
         new Cut{yaw0=-20,yaw1=-6,pitch0=45,pitch1=36,fov=34,high=5.1f,half=2.7f,size0=225,size1=265}},
        {default,default},
        // The great enemy: looked down upon from ahead as it comes on, then from low behind it, with the castle
        // it wants beyond.
        {new Cut{yaw0=28,yaw1=14,pitch0=52,pitch1=47,fov=36,high=9f,half=3.4f,size0=430,size1=520},
         new Cut{yaw0=-160,yaw1=-149,pitch0=20,pitch1=17,fov=40,high=9f,half=3.4f,size0=470,size1=540}}
    };
    Cast cast;
    float castTime,castStep,castEnd=-100,followUntil;
    int castSound;
    readonly float[] castLast={-100,-100,-100,-100,-100,-100,-100};
    bool CastHolds=>cast!=Cast.None&&cast!=Cast.Riders;

    void Enter(Cast who){
        if(smoke||study||inspecting||mode==Mode.Ready||mode==Mode.Result||mode==Mode.Stand||mode==Mode.Victory)return;
        // Gifts can call the same hero again and again. Once in a while is an event.
        if(viewTime-castEnd<3||viewTime-castLast[(int)who]<(who==Cast.Riders?30:18))return;
        castLast[(int)who]=viewTime;
        cast=who;castTime=castStep=0;castSound=0;
        portraitView=follow=tracking=false;followUntil=0;
        if(CastHolds&&who!=Cast.Boss)foreach(var p in posts)p.a.Cheer(1f);
        CastPose(0);
    }
    void EndCast(bool watch=true){
        if(cast==Cast.None)return;
        bool held=CastHolds,foe=cast==Cast.Boss;
        cast=Cast.None;castEnd=viewTime;castTime=0;tracking=false;
        ClearLens(Vector3.zero,0);
        if(!held)return;
        if(foe){if(great!=null)Locate(great);return;}
        if(!charging)world.Gate(0);
        // Everyone back on the mark where the battle left them, and at full height.
        if(CastHero!=null)CastHero.localScale=Vector3.one*heroSize;
        if(eagle!=null)eagle.root.SetPositionAndRotation(mark,Quaternion.LookRotation(look));
        if(shooter!=null)shooter.root.SetPositionAndRotation(FiringPoint(),Quaternion.Euler(0,gunYaw,0));
        if(qeni!=null)PlaceQeni(0);
        // Stay close for the first blows, then hand the picture back to the battle.
        if(watch&&mode==Mode.March&&hp>maxHp*.25f){portraitView=true;followUntil=viewTime+4.6f;}
    }
    Transform CastHero=>eagle!=null?eagle.root:shooter?.root;
    Transform CastRoot=>cast==Cast.Skenderbeu?eagle?.root:cast==Cast.Qeni?qeni?.root:cast==Cast.Boss?great?.a.root:shooter?.root;
    // Walk the entrance forward. The figures move on the spot of the film, not of the battle.
    void AdvanceCast(float seconds){
        if(cast==Cast.None)return;
        if(!CastHolds){
            castTime+=seconds;
            if(!charging||lead>route.length-3)EndCast();
            return;
        }
        if(CastRoot==null){EndCast(false);return;}
        castStep+=seconds;
        while(castStep+1e-6f>=dt){castStep-=dt;castTime+=dt;CastPose(dt);}
        if(castTime>=castLength[(int)cast])EndCast();
    }
    // Where the figure stands and which way it looks. The first shot goes straight out of the
    // gate; the second is at the place where the battle will pick the hero up.
    void CastPlace(float t,out Vector3 at,out Vector3 ahead,out float speed){
        float cut=castCut[(int)cast];
        if(cast==Cast.Boss){
            // It walks up to the place where the battle left it.
            speed=Pace(great);float road=great.t-speed*Max(0,castLength[(int)cast]-t);
            at=route.Lane(road,great.lane);ahead=route.Forward(road);return;
        }
        bool dog=cast==Cast.Qeni;
        speed=dog?4.6f:strollPace;
        if(t<cut){
            ahead=Vector3.back;
            at=Frame.At(570,1221)+Vector3.forward*2.1f+ahead*(speed*t);
            return;
        }
        ahead=cast==Cast.Skenderbeu?look:Quaternion.Euler(0,dog?qeniYaw:gunYaw,0)*Vector3.forward;
        at=cast==Cast.Skenderbeu?mark:dog?qeniPos:FiringPoint();
        // The last step before he stops.
        const float settle=.42f;
        float left=Clamp01(1-(t-cut)/settle);
        at-=ahead*(speed*settle*.5f*left*left);
        speed*=left;
    }
    void Cue(int number,float at,AudioCue cue,float volume){
        if(castSound==number&&castTime>=at){castSound++;Play(cue,volume);}
    }
    void CastPose(float step){
        var root=CastRoot;
        if(root==null)return;
        float t=castTime,cut=castCut[(int)cast],now=clock+t;
        if(cast==Cast.Boss){BossPose(t,cut,step);return;}
        // The doors are shut again behind him by the second shot, out of the way of the lens.
        world.Gate(t<cut?SmoothStep(0,1,t/.55f):0);
        CastPlace(t,out var at,out var ahead,out float speed);
        CastPlace(Max(0,t-step),out var before,out _,out _);
        float stride=t-step<cut&&t>=cut?speed*step:(at-before).magnitude;
        root.SetPositionAndRotation(at,Quaternion.LookRotation(ahead));
        // The arch is lower than a hero at full height: he comes through it a little smaller
        // and has his size a few steps outside.
        if(cast!=Cast.Qeni)root.localScale=Vector3.one*(heroSize*Lerp(1/heroStep,1,t<cut?SmoothStep(0,1,InverseLerp(-1.6f,-4.6f,at.z)):1));
        float up=t<cut?0:SmoothStep(0,1,(t-cut-.35f)/.55f);
        var aim=at+ahead*13+Vector3.up*(2.3f*heroStep);
        Transform foot=null;
        if(cast==Cast.Skenderbeu){
            // He plants his feet and raises the sabre to the wall.
            foot=eagle.Pose(-1,0,speed/(4.22f*heroStep),0,now,Max(step,.0001f),stride,0,1,t<cut?0:SmoothStep(0,1,(t-cut-.3f)/.55f));
            Cue(0,cut+.45f,AudioCue.HeroSwing,.9f);
        }else if(cast==Cast.Qeni){
            QeniEntrance(t,cut,step,stride,speed);
        }else{
            foot=shooter.Pose(now,Max(step,.0001f),stride,speed,0,up,cast==Cast.Isa?up*.35f:0,10,10,aim);
            Cue(0,cut+.38f,AudioCue.HeroSwing,.62f);
        }
        if(foot!=null){Puff(foot.position,Vector3.up*.3f,.42f);Play(AudioCue.Footstep,.42f);}
        if(step>0&&dust.particleCount>0)dust.Simulate(step,false,false,false);
    }
    void BossPose(float t,float cut,float step){
        CastPlace(t,out var at,out var ahead,out float speed);
        great.a.root.SetPositionAndRotation(at,Quaternion.LookRotation(ahead));
        great.phase+=speed*step*2.73f;great.step=1;
        Cue(0,.05f,AudioCue.Horn,1f);Cue(1,cut+.1f,AudioCue.ThunderSlam,.8f);
        // Every step throws up dust.
        const float pace=.5f;
        if(step>0&&Floor(t/pace)>Floor((t-step)/pace)){
            Play(AudioCue.GateHit,.45f);
            for(int j=0;j<6;j++)Puff(at+great.a.root.right*(Floor(t/pace)%2==0?1.2f:-1.2f)+Vector3.up*.2f,new Vector3(Sin(j*1.05f)*2.4f,1.1f,Cos(j*1.05f)*2.4f),2.2f);
        }
        if(step>0&&dust.particleCount>0)dust.Simulate(step,false,false,false);
    }
    void QeniEntrance(float t,float cut,float step,float stride,float speed){
        qeniMotion=default;
        qeniMotion.tailPitch=-12;
        if(t<cut+.4f){
            qeniMotion.gait=.62f*speed/4.6f;qeniMotion.travel=stride;
            qeniMotion.headPitch=9;qeniMotion.jaw=9;qeniMotion.crouch=.06f;
        }else{
            float u=t-cut-.4f,up=SmoothStep(0,1,u/.34f)*(1-SmoothStep(0,1,(u-1.0f)/.25f));
            qeniMotion.mode=5;
            qeniMotion.pitch=-13*up;qeniMotion.headPitch=Lerp(4,-50,up);qeniMotion.headLift=.06f*up;
            qeniMotion.jaw=Lerp(9,36,up)+3*up*Sin(t*23);qeniMotion.tailPitch=-30*up-8;qeniMotion.crouch=.04f;
            Cue(0,cut+.5f,AudioCue.HoundRoar,1f);
        }
        if(qeniShadow)qeniShadow.position=new Vector3(qeni.root.position.x,.021f,qeni.root.position.z);
        qeni.Pose(qeniMotion,clock+t,Max(step,.0001f));
    }
    void CastCamera(){
        if(cast==Cast.Riders||CastRoot==null)return;
        float cut=castCut[(int)cast];
        int part=castTime<cut?0:1;
        var c=cuts[(int)cast,part];
        float u=part==0?castTime/cut:(castTime-cut)/(castLength[(int)cast]-cut);
        u=ReducedMotion?1:1-(1-u)*(1-u); // the push starts at once and settles
        CastPlace(castTime,out var at,out var ahead,out _);
        // Frame the hound at the middle of its body.
        if(cast==Cast.Qeni)at+=ahead*.35f;
        float face=Atan2(ahead.x,ahead.z)*Rad2Deg;
        float yaw=face+180+Lerp(c.yaw0,c.yaw1,u),pitch=Lerp(c.pitch0,c.pitch1,u);
        // A taller hero fills more of the picture; the camera does not back away from him.
        float grown=cast==Cast.Qeni?1:cast==Cast.Boss?great.kind.crown/9.4f:heroStep;
        float size=Lerp(c.size0,c.size1,u)*grown;
        var area=new Rect(110,BattleLayout.Title.yMin-34-size,860,size); // he stands on his name
        Vector3 eye;Quaternion view;
        do{
            view=Quaternion.Euler(pitch,yaw,0);
            subjects.Clear();Hold(at,view*Vector3.right,c.half*grown,0,c.high*grown);
            eye=Compose(view,c.fov,area,5,out _);
            pitch+=.5f;
        }while(pitch<60&&!world.Sight(eye,at));
        SetLens(eye,view,c.fov,.2f);
        ClearLens(at,5f,part==0?4.2f:2.6f,FloorLine(area,c.fov));
        CheckShot();
    }
    // Record one summon exactly as a viewer of the ordinary game sees it: the battle, the
    // entrance, the first blows and the way back. -live kastrioti|isa|adem|qeni|kaloresia
    string liveReview;
    System.Collections.IEnumerator LiveReview(){
        bool sword=liveReview=="kastrioti",ride=liveReview=="kaloresia",dog=liveReview=="qeni";
        StartPlay();wave=13;Begin();tier=8;hp=maxHp=limits[tier];nextSpawn=clock+2.2f;
        for(int i=0;i<18;i++)Spawn((sword?26:dog||ride?30:24)-3.3f*(i/3));
        review=System.IO.Path.Combine(review,"Live-"+liveReview);System.IO.Directory.CreateDirectory(review);
        int entrance=0,close=0;
        for(frame=0;frame<330;frame++){
            if(frame==30){
                if(ride)QueueCharge();else if(sword)Summon();else if(dog)SummonQeni();else CallMarksman(liveReview=="adem");
            }
            yield return new WaitForEndOfFrame();
            if(cast!=Cast.None)entrance++;else if(portraitView)close++;
            if(ride&&ChargeView){
                subjects.Clear();
                foreach(var r in riders)if(r.root.gameObject.activeSelf&&r.distance>0&&r.distance<route.length-3)subjects.Add(r.root.position+Vector3.up*1.6f);
                if(subjects.Count>0)CheckShot();
            }
            Shot("l"+frame.ToString("D3"));
        }
        Debug.Log($"Live review: {liveReview} entrance {entrance} close {close} frames, {coveredFrames} of {shotFrames} under the overlays, margin {worstMargin*1080:F0}");
        // The fixed cavalry shot shows the entire road including the lower chat zone; hero shots must stay clear.
        if(entrance<30||(!ride&&coveredFrames>0))Debug.LogError("Live framing regression");
        CheckEntrances();
        Application.Quit();
    }
    // An entrance can be paused, skipped, replaced and cut off by a new match at any moment.
    void CheckEntrances(){
        void Ready(){ResetMatch();castEnd=-100;for(int i=0;i<castLast.Length;i++)castLast[i]=-100;}
        void Expect(bool good,string what){if(!good)Debug.LogError("Entrance regression: "+what);}
        Ready();Summon();
        float started=clock;var home=mark;
        Expect(cast==Cast.Skenderbeu,"starts");
        for(int i=0;i<40;i++)AdvanceCast(1f/30);
        Expect(world.opening>.9f&&clock==started,"holds the battle");
        for(int i=0;i<70;i++)AdvanceCast(1f/30);
        Expect(cast==Cast.None&&world.opening==0&&portraitView&&(eagle.root.position-home).magnitude<.001f,"hands over");
        Summon();Expect(cast==Cast.None,"is not repeated at once");
        Ready();CallMarksman(false);AdvanceCast(.5f);CallMarksman(true);
        Expect(cast==Cast.Adem&&shooter.heavy,"is replaced by the next hero");
        AdvanceCast(.5f);SummonQeni();ResetMatch();
        Expect(cast==Cast.None&&shooter==null&&qeni==null&&world.opening==0&&!portraitView,"ends with the match");
        Ready();SummonQeni();AdvanceCast(.5f);EndCast(false);
        Expect(!portraitView&&(qeni.root.position-qeniPos).magnitude<.001f,"can be skipped");
        Ready();CallMarksman(false);AdvanceCast(.5f);bool small=shooter.root.localScale.x<heroSize-.1f;EndCast(false);
        Expect(small&&Abs(shooter.root.localScale.x-heroSize)<.0001f,"leaves him at full height");
        ResetMatch();Debug.Log("Entrances checked");
    }
    // The name, inside the clear area and off the face.
    void CastTitle(){
        float length=cast==Cast.Riders?2.6f:castLength[(int)cast],from=cast==Cast.Riders?.35f:castCut[(int)cast]+.25f;
        float a=SmoothStep(0,1,(castTime-from)/.28f)*(1-SmoothStep(0,1,(castTime-length+.22f)/.2f));
        if(a<=.003f)return;
        var t=BattleLayout.Title;
        float slide=ReducedMotion?0:(1-a)*26;
        Color Faded(Color c){c.a*=a;return c;}
        string name=cast==Cast.Boss?great.kind.title:castName[(int)cast];
        Text(t.x+4,t.y+5+slide,t.width,92,name,88,Faded(new Color(.03f,.02f,.04f,.85f)),0,true);
        Text(t.x,t.y+slide,t.width,92,name,88,Faded(paper),0,true);
        float w=250*a;
        Fill(540-w,t.y+104,w*2,5,Faded(Hex("C8252C")));
        Gem(540,t.y+106,17*a,Faded(Hex("F3C978")));
    }
}
