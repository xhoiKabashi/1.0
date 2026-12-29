using UnityEngine;
using static UnityEngine.Mathf;

// The camera of the battle itself: the whole castle, and the close view of the gate while the enemy stands
// before it. The shots, times and limits are in the Direction asset. The heroes have cameras of their own
// (Director.cs, BattleCamera.cs, Qeni.cs); from those the picture glides back to this one.
public partial class Siege {
    static Direction Style=>Direction.Current;
    Direction.View shotFrom,shotNow;
    bool closeUp,shotReady;
    // The moments with a view of their own. Everything else is the battle: the whole castle, or close to the gate.
    enum Moment{None,Arrival,Victory,Defeat,Honour,Snipers,Charge}
    Moment moment;
    float hornAt=-99;bool alarmed; // when the army of this wave set out; the gate has been in danger
    float tall,shotAge,shotMove=1,shotTime=1,crowdFor,quietFor;
    // The last picture of a hero's camera, to glide back from.
    Vector3 lastEye;Quaternion lastView;float lastLens;
    bool wasClose,wasFlight;float glide=1;

    // Enemies on foot before the gate; a boss counts for a whole group.
    int AtTheGate(float reach){
        int n=0;float near=route.length-reach;
        foreach(var e in army)if(!e.air&&e.hp>0&&e.t>near)n+=e.boss||e.kind.great?Style.fightEnemies:1;
        return n;
    }
    bool CloseAllowed=>Style.useFight&&!ReducedMotion&&!crowd&&!mask&&mode==Mode.March&&!CastHolds;
    void DirectBattle(float seconds){
        var style=Style;
        if(!shotReady){shotReady=true;closeUp=false;tall=great!=null?1:0;shotNow=shotFrom=style.main;shotMove=1;shotAge=0;}
        shotAge+=seconds;
        var next=MomentNow();
        if(next!=moment){
            shotTime=next==Moment.Victory?style.victoryTime:next==Moment.Honour||next==Moment.Snipers?1.5f:next==Moment.Charge||moment==Moment.Charge?style.moveTime:style.momentMove;
            moment=next;closeUp=false;shotFrom=shotNow;shotMove=0;shotAge=0;
        }
        bool fighting=AtTheGate(style.fightReach)>=style.fightEnemies;
        crowdFor=fighting?crowdFor+seconds:0;quietFor=fighting?0:quietFor+seconds;
        bool want=closeUp;
        bool danger=hp<=maxHp*style.alarm;
        if(!CloseAllowed||moment!=Moment.None)want=false;
        else if(danger&&!alarmed){alarmed=true;want=true;if(closeUp)shotAge=0;}
        else if(!closeUp)want=crowdFor>.5f&&shotAge>=style.mainTime;
        // A viewer who comes in or sends a gift wants to see his name: back to the wall.
        else if(shotAge>=style.fightTime.x)want=quietFor<2.5f&&shotAge<style.fightTime.y&&!Greeted;
        if(want!=closeUp){closeUp=want;shotTime=style.moveTime;shotFrom=shotNow;shotMove=0;shotAge=0;}
        shotMove=ReducedMotion?1:MoveTowards(shotMove,1,seconds/shotTime);
        // A great enemy needs a wider picture; when he has fallen the camera comes nearer.
        tall=MoveTowards(tall,great!=null?1:0,seconds/style.moveTime);
        var to=style.main;
        if(closeUp){to=Direction.View.Between(style.fight,style.giant,SmoothStep(0,1,tall));to.distance*=1-style.push*SmoothStep(0,1,shotAge/Max(1,style.fightTime.y));}
        // Each of them creeps on while it lasts, so that it never looks like a photograph.
        if(moment==Moment.Arrival){to=style.arrival;to.distance*=1-1.5f*style.push*Clamp01(shotAge/style.arrivalTime.y);}
        if(moment==Moment.Victory)to=style.victory;
        if(moment==Moment.Defeat){to=style.defeat;to.distance*=1-2*style.push*Clamp01(shotAge/5);}
        if(moment==Moment.Honour)to=HonourView();
        if(moment==Moment.Snipers){to=style.snipers;to.distance*=1-style.push*Clamp01(shotAge/8);}
        if(moment==Moment.Charge)to=style.charge; // no creeping here: it stands still
        shotNow=Direction.View.Between(shotFrom,to,SmoothStep(0,1,shotMove));
    }
    Moment MomentNow(){
        var style=Style;
        if(ChargeView&&!ReducedMotion&&!crowd&&!mask&&!paused)return Moment.Charge;
        if(!style.useMoments||ReducedMotion||crowd||mask||CastHolds||paused)return paused?moment:Moment.None;
        if(Honoured)return Moment.Honour;
        if(mode==Mode.Victory)return Moment.Victory;
        if(mode==Mode.Result)return Moment.Defeat;
        if(snipers.Count>0&&clock<sniperEnd-.3f)return Moment.Snipers;
        if(mode!=Mode.March||great!=null||(wave-1)%style.arrivalEvery!=0)return Moment.None;
        float t=clock-hornAt-style.arrivalTime.x;
        // Whoever comes in or sends a gift is at the wall, and a fight at the gate matters more.
        return t>=0&&t<style.arrivalTime.y&&!Greeted&&AtTheGate(8)==0?Moment.Arrival:Moment.None;
    }
    // The names rest while the castle is far away or lost.
    bool NamesRest=>moment==Moment.Arrival||moment==Moment.Defeat||moment==Moment.Honour||flight!=null;
    bool Greeted=>posts.Exists(p=>p.lit is Lit.Join or Lit.Gift&&hudNow<p.litEnd-.25f);
    void CutToMain(){shotReady=false;moment=Moment.None;alarmed=false;wasClose=false;glide=1;}

    // After the battle camera stands: come back from the close view of a hero without a jump.
    void GlideBack(float seconds){
        bool close=portraitView||CastHolds||flight!=null;
        var c=world.camera;var t=c.transform;
        if(close){wasClose=true;wasFlight=flight!=null;lastEye=t.position;lastView=t.rotation;lastLens=c.fieldOfView;return;}
        if(wasClose){wasClose=false;glide=ReducedMotion||mode!=Mode.March&&!wasFlight?1:0;}
        if(glide>=1)return;
        glide=MoveTowards(glide,1,seconds/Style.returnTime);
        float u=SmoothStep(0,1,glide);
        float near=Lerp(.3f,c.nearClipPlane,u);
        t.SetPositionAndRotation(Vector3.Lerp(lastEye,t.position,u),Quaternion.Slerp(lastView,t.rotation,u));
        c.fieldOfView=Lerp(lastLens,c.fieldOfView,u);c.nearClipPlane=near;
    }

    // ---- From the world to the 1080 x 1920 design of the overlay ----
    Vector2 OnScreen(Vector3 at){
        var v=world.camera.WorldToViewportPoint(at);
        return v.z<=.01f?new Vector2(-999,-999):new Vector2(v.x*1080,(1-v.y)*1920);
    }
    // How large things are there, against the whole view of the castle.
    float Nearness(Vector3 at){
        var c=world.camera;float depth=c.WorldToViewportPoint(at).z;
        return depth<=.01f?1:Clamp(960/(Tan(c.fieldOfView*.5f*Deg2Rad)*depth)/39f,.8f,1.7f);
    }
}
