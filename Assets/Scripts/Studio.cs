using UnityEngine;
using System;
using System.Collections.Generic;
using static UnityEngine.Mathf;

// The version for TikTok LIVE. The streamer plays it alone, by hand: aims the volleys, pours the oil, chooses who
// rides out and starts every match. The game is not connected to TikTok, so no like, follow or message moves
// anything. When a gift asks for something, the streamer reads it on the LIVE and presses the key for it. Three old
// armies march; the modern ones, the drones, Isa Boletini, Adem Jashari and the squad belong to the full game.
public partial class Siege {
#if LIVE_ONLY
    static readonly bool liveOnly=true;  // Kruje/Build Windows for TikTok LIVE: the full game cannot be reached
#else
    static readonly bool liveOnly=false;
#endif
    bool studio;
    static Legion[] oldLegions;
    Legion[] Armies=>studio?oldLegions??=new[]{Legions[0],Legions[2],Legions[5]}:Legions; // Ottomans, Greeks, Romans
    const string guardName="Roja ";      // the simulated defenders are guards with a number, not people
    string GuardName(int i)=>studio?guardName+i:names[i];

    // ---- Which of the two games it is ------------------------------------------------------------------
    // Chosen in the menu and kept. Reviews, checks and measurements always run the full game.
    void ChooseGame(){studio=!capture&&!smoke&&!benchmark&&(liveOnly||PlayerPrefs.GetInt("Studio",0)==1);}
    void SetStudio(bool on){
        if(studio==on||liveOnly||mode!=Mode.Ready)return;
        studio=on;PlayerPrefs.SetInt("Studio",on?1:0);PlayerPrefs.Save();
        if(on)CloseLive();else OpenLive();
        // The wall starts afresh: nobody from the other game stands on it.
        early.Clear();gone.Clear();
        for(int i=1;i<posts.Count;i++){
            var p=posts[i];
            p.id=null;p.simulated=true;p.gave=p.likes=0;p.name=p.given=i<names.Length?GuardName(i):"";
        }
        for(int i=names.Length;i<posts.Count;i++)posts[i].name=posts[i].given=Spare();
        ResetMatch(true);
    }

    // ---- Aiming: the volley goes to the soldiers under the mouse ----------------------------------------
    const float aimReach=240;            // so far from the mouse a soldier may be, in the design of 1080 x 1920
    Vector2 aimAt=new(540,1000);
    // The keys and buttons at the bottom of the window, where the chat covers the picture of the viewers.
    static readonly Rect board=new(20,1636,1040,264),nameBox=new(20,1644,420,84);
    bool InField(Vector2 at)=>studio?at.x>0&&at.x<1080&&at.y>500&&at.y<board.yMin-10:BattleLayout.Wall.Contains(at);
    // The soldier nearest to the mouse, or the next ones after him.
    readonly List<(float far,Fighter who)> near=new();
    Fighter Pointed(int next=0){
        near.Clear();
        foreach(var e in army){
            if(e.t<=RangeOf(e))continue;
            float far=(OnScreen(e.At(1.1f))-aimAt).magnitude;
            if(e.kind.great)far-=90; // it is as wide as a house
            if(far<aimReach)near.Add((far,e));
        }
        if(near.Count==0)return null;
        near.Sort((a,b)=>a.far.CompareTo(b.far));
        return near[next%near.Count].who;
    }
    void AimMark(){
        if(mode!=Mode.March)return;
        var e=Pointed();if(e==null)return;
        var at=OnScreen(e.At(1.1f));float r=(e.kind.great?92:e.boss?54:38)+(clock<posts[0].cool?8:0);
        for(int x=-1;x<=1;x+=2)for(int y=-1;y<=1;y+=2){
            void Bar(float left,float top,float wide,float high){
                Fill(left-2,top-2,wide+4,high+4,new Color(.05f,.03f,.05f,.7f));Fill(left,top,wide,high,Hex("FFE9B0"));
            }
            Bar(at.x+x*r-(x>0?20:0),at.y+y*r-2,20,5);
            Bar(at.x+x*r-2,at.y+y*r-(y>0?20:0),5,20);
        }
    }

    // ---- What the streamer can order ------------------------------------------------------------------
    enum Order {Skenderbeu,Riders,Hound,Oil,Repair,Wave}
    static readonly string[] orderName={"Skënderbeu","Kalorësia","Qeni","Vaji","Riparo","Sulm +"};
    static readonly KeyCode[] orderKey={KeyCode.Alpha1,KeyCode.Alpha2,KeyCode.Alpha3,KeyCode.Alpha4,KeyCode.Alpha5,KeyCode.Alpha6};
    const int mostChoices=9,killWorth=100;    // points for every enemy who falls
    const float oilReach=8,oilShare=.7f,oilRest=25,oilRestLate=15,waveRest=25,repairShare=.35f;
    int choices;                             // how many of the first three, or repairs, may still be ordered
    int earned;float oilReady,waveReady;
    // A gift that asks for something: the next order is the viewer's. It costs no choice, and what it beats counts for him.
    bool wish;string typed="";
    bool Typing=>studio&&mode!=Mode.Ready&&GUIUtility.keyboardControl!=0;
    static bool Costs(Order o)=>o!=Order.Oil&&o!=Order.Wave;
    // Points still bring better arrows; where the full game sends a hero, the streamer gets a choice.
    static bool ChoiceAt(int at){int i=Array.IndexOf(upgrades,at);return i<0||i==8||i==10||i==12;}
    string Prize(int at)=>studio&&ChoiceAt(at)?"Zgjedhje +1":Reward(at);
    void StartStudio(){choices=1;earned=0;pouredAt=-9;oilReady=waveReady=0;wish=false;idle=0;rested=false;}
    void StudioTick(){
        if(earned==0)return;
        int all=earned;earned=0;Award(all);
    }
    // Whether the battle allows it now, apart from choices and rests.
    bool Fits(Order o)=>o switch{
        Order.Repair=>mode==Mode.Stand||mode==Mode.March&&hp<maxHp,
        Order.Oil=>mode==Mode.March&&army.Exists(InOil),
        Order.Wave=>mode==Mode.March&&number>0,
        _=>Fighting
    };
    float Rest(Order o)=>o==Order.Oil?oilReady-clock:o==Order.Wave?waveReady-clock:0;
    bool Can(Order o)=>Fits(o)&&(wish||(Costs(o)?choices>0:Rest(o)<=0));
    void Give(Order o){
        if(!studio||paused||!Can(o)){Play(AudioCue.UiClick,.5f);return;}
        var by=posts[0];
        if(wish){
            by=PutOnWall()??by;
            Log("Wish: "+o+" for "+Clean(by.name));
            if(by!=posts[0]){Light(by,Lit.Gift);by.a.Cheer(1);}
        }else if(Costs(o))choices--;
        wish=false;
        switch(o){
            case Order.Skenderbeu:Send(Cast.Skenderbeu,by);break;
            case Order.Hound:Send(Cast.Qeni,by);break;
            case Order.Riders:QueueCharge(by);break;
            case Order.Oil:Pour(by);break;
            case Order.Repair:Mend(by);break;
            case Order.Wave:MoreEnemies();break;
        }
    }
    bool InOil(Fighter e)=>!e.air&&e.t>route.length-oilReach;
    void Pour(Archer by){
        oilReady=clock+(tier>=4?oilRestLate:oilRest);
        var deed=Share(null,by);
        for(int i=army.Count-1;i>=0;i--){
            var e=army[i];if(!InOil(e))continue;
            HitFor(deed,e,CeilToInt(e.total*(e.kind.great?.05f:e.boss?oilShare*.4f:oilShare)));
        }
        pouredAt=clock;Play(AudioCue.ThunderSlam,.45f);
        for(int j=0;j<18;j++)Puff(route.Lane(route.length-.8f-j%6*1.1f,j%3-1)+Vector3.up*.4f,new Vector3(Sin(j*2.4f),1.8f,-.6f),2.6f,soot);
        impactShake=Max(impactShake,.25f);
        if(deed.felled>0)Report(deed);
    }
    // It burns on the road in front of the gate for a moment.
    float pouredAt=-9;const float burnTime=1.7f;
    void BurningOil(){
        float age=clock-pouredAt;if(age<0||age>burnTime)return;
        float strong=SmoothStep(0,1,age/.12f)*(1-SmoothStep(0,1,(age-burnTime*.45f)/(burnTime*.55f)));
        for(int j=0;j<45;j++){
            float lick=Repeat(age*1.9f+j*.37f,1),wide=(1.15f-.75f*lick)*(ReducedMotion?.8f:1);
            var at=route.Lane(route.length-.7f-j%9*.85f,0)+new Vector3((j%5-2)*.95f+.25f*Sin(j*2.4f+age*5),.25f+1.9f*lick,0);
            world.Spark(at,wide,wide*1.35f,Valley.Hot(1,.58f-.34f*lick,.16f-.10f*lick,(ReducedMotion?.35f:.6f)*strong*(1-lick)));
        }
    }
    void Mend(Archer by){
        Repaired(by);
        if(mode==Mode.Stand){Hold(Needed,null);NextCall();return;}
        int old=hp;hp=Min(maxHp,hp+RoundToInt(maxHp*repairShare));HudGateHit(old,hp);
    }
    void MoreEnemies(){
        waveReady=clock+waveRest;
        int more=Min(24,6+wave);reserve+=more;
        HudNotice("Sulm shtesë: +"+more+" "+Host.name,true,3);Play(AudioCue.Horn,.8f);
    }
    // The name in the box goes onto the wall, in the place of a guard.
    Archer PutOnWall(){
        string name=Clean(typed).Trim();
        if(name.Length==0)return null;
        typed="";GUIUtility.keyboardControl=0;
        return Join(name)?Viewer(name):null;
    }

    // ---- Every frame: keys, and a pause when nobody plays ------------------------------------------------
    const float mostIdle=120;                // seconds without mouse or keys
    float idle;bool rested;Vector3 mouseWas;
    void StudioInput(Vector2 at){
        bool moved=(Input.mousePosition-mouseWas).sqrMagnitude>9;mouseWas=Input.mousePosition;
        idle=moved||Input.anyKey?0:idle+Time.unscaledDeltaTime;
        if(!paused)rested=false;
        if(InField(at)&&!(Asking&&ask.Contains(at)))aimAt=at;
        if(mode==Mode.Ready)return;
        if(Input.GetMouseButtonDown(0)&&!nameBox.Contains(at))GUIUtility.keyboardControl=0;
        if(Typing){if(Input.GetKeyDown(KeyCode.Return)&&!wish)PutOnWall();return;}
        if(!paused&&Fighting){
            if(idle>mostIdle){paused=rested=true;audio.Pause(true);Log("Paused: nobody plays");return;}
            if(Input.GetKeyDown(KeyCode.Tab))wish=!wish;
            for(int i=0;i<orderKey.Length;i++)if(Input.GetKeyDown(orderKey[i]))Give((Order)i);
        }
    }

    // ---- The picture ----------------------------------------------------------------------------------
    static readonly Rect cameraPlace=new(728,200,320,290); // nothing of the HUD is ever drawn here
    void CameraPlace(){
        var r=cameraPlace;var c=new Color(gold.r,gold.g,gold.b,.8f);
        Fill(r.x,r.y,r.width,r.height,Hex("08132180"));Fill(r.x,r.y,r.width,3,c);Fill(r.x,r.yMax-3,r.width,3,c);Fill(r.x,r.y,3,r.height,c);Fill(r.xMax-3,r.y,3,r.height,c);
        Text(r.x+10,r.center.y-24,r.width-20,48,"Vendi i kamerës",32,cream);
    }
    void GameChoice(){
        if(!liveOnly)for(int i=0;i<2;i++){
            float x=90+i*455;bool on=studio==(i==1);
            Panel(x,1284,445,82,on?red:null);
            Text(x+10,1281,425,82,i==0?"Loja e plotë":"Për TikTok LIVE",38,on?cream:dim,0,true);
            if(Tap(x,1284,445,82)&&!on){SetStudio(i==1);Play(AudioCue.UiClick,.8f);}
        }
        if(studio&&!CanContinue)Text(90,1400,900,60,"Ti shenjon, zgjedh heroin dhe nis çdo ndeshje",34,cream);
    }
    void OrderBoard(){
        if(!Fighting)return;
        Fill(nameBox.x,nameBox.y,nameBox.width,nameBox.height,Hex("081321E0"));Fill(nameBox.x,nameBox.yMax-3,nameBox.width,3,gold);
        input.fontSize=34;
        typed=GUI.TextField(new Rect(nameBox.x+16,nameBox.y,nameBox.width-32,nameBox.height-4),typed,24,input);
        if(typed.Length==0&&!Typing)Text(nameBox.x+16,nameBox.y-2,nameBox.width-32,nameBox.height,"Emri i shikuesit",32,dim,-1);
        Panel(452,1644,260,84);Text(462,1641,240,84,"Shto në mur",32,typed.Length>0?gold:dim);
        if(Tap(452,1644,260,84))PutOnWall();
        Panel(724,1644,336,84,wish?red:null);Text(734,1641,316,84,wish?"Dëshirë: zgjidh…":"Dëshirë  (Tab)",32,wish?cream:gold);
        if(Tap(724,1644,336,84))wish=!wish;
        for(int i=0;i<orderName.Length;i++){
            var o=(Order)i;bool can=Can(o);float x=20+i*175;
            Panel(x,1740,165,156,can?red:null);
            Text(x+6,1744,153,40,(i+1).ToString(),30,can?gold:dim);
            Text(x+10,1782,145,54,orderName[i],29,can?cream:dim,0,true);
            float rest=Rest(o);
            string state=wish?"dëshirë":Costs(o)?"× "+choices:rest>0?CeilToInt(rest)+" s":o==Order.Oil&&!can?"te porta":"gati";
            Text(x+6,1838,153,44,state,28,can?cream:dim);
            if(Tap(x,1740,165,156))Give(o);
        }
    }
}
