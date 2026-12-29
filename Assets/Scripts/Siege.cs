using UnityEngine;
using System;
using System.IO;
using System.Collections;
using System.Collections.Generic;
using static UnityEngine.Mathf;

public partial class Siege:MonoBehaviour {
    enum Mode{Ready,March,Interval,Stand,Result,Victory}
    Mode mode;
    Valley world;
    Route route=new();
    class Fighter{
        public Actor a;
        public int lane,hp,total,number;
        public float t,phase,hit,attack,step,recoil,blink=-9;
        public float terror,shot,riposte=-9,trod,trodden;public bool left;
        public bool boss,spent;
        public Kind kind;
        public bool air=>kind.height>0;
        public Vector3 position=>a.root.position;
        // A height above the feet of a soldier; on a drone always the hull.
        public Vector3 At(float height)=>position+Vector3.up*(air?.12f:kind.great?kind.crown*.42f:height);
        public Vector3 crown=>position+Vector3.up*(air?1.45f:kind.great?kind.crown:boss?5.75f:3.72f);
    }
    class Archer{
        public Actor a;public string name,given,id;public int row,place;
        public int kills,credit,first=int.MaxValue; // credit is damage and gifts; it decides between equals
        public float draw=-3,cool;
        public Vector3 from;public float walkAt,walkFor,phase; // on the way to another place
        // The big name: from when, until when (on the clock of the HUD), how big, and for what.
        public float litAt=-9,litEnd=-9,litSize=1;public Lit lit;
        public bool star; // one of the four best, on a tower
        public int likes; // on the way to the next shot
        public int gave; // points of his gifts in this match
        public float seen; // when he last did something, on viewTime
        public bool simulated; // fills the wall until a viewer needs the place
    }
    class Arrow{
        public Fighter f;public Archer archer;public Deed deed;public Rifle rifle;
        public Vector3 origin;
        public float start,time,arc=2.75f; // arc is how high it climbs above the straight line
        public int dmg,seed;
        public bool asked; // yours, or a viewer asked for it: its damage is shown
        public Barb barb;
        // Where it is heading, and the ground below. Once its target has fallen, 'lost' is the share of
        // the flight already behind it: the arrow drops on to the ground there instead of vanishing.
        public Vector3 to,ground;
        public float lost=-1;
        public Vector3 End(float u)=>lost<0?to:Vector3.Lerp(to,ground,SmoothStep(0,1,InverseLerp(lost,1,u)));
    }
    class Pop{
        public Vector3 point;public float at;public int damage,id,spot=-1; // spot: where beside the enemy it stands
    }
    readonly List<Fighter> army=new();
    readonly List<Archer> posts=new(),ranking=new();
    Vector2 pointer=new(-1,-1); // in design coordinates; stays outside in captures
    readonly List<Arrow> arrows=new();
    readonly List<Pop> pops=new();
    const float dt=1f/60;
    float clock,accum,nextSpawn,timer,noticeUntil,rain,oil,heroEnd,lastOrder,lastGate,autoFire;
    int wave,reserve,number,record,points,hp,maxHp,tier,orders,portrait,bestWave,serial;
    readonly float[] tails=new float[3];
    bool showcase,inspecting,rideReview,heroReview,qeniReview,qeniTest,portraitView,benchmark;
    float viewBlend=1,viewTime,turn,tilt,zoom;
    float transition=1;
    bool used,paused,mask,mute,held,capture,smoke,testKeys;
    string user,notice="",best="";
    Actor bearer;
    readonly AudioLayer audio=new();
    float impactShake;
    string review;
    int frame;
    static readonly string[] names={"Ti","Era","Lis","Luan","Drita","Besa","Ilir","Bora","Drin","Mira","Teuta","Dren","Alba","Besnik","Valon","Arta","Endri","Shpresa","Leka","Jon","Flora","Dardan","Anila","Genti","Elira","Artan","Mal","Dion","Ari","Ardi","Mali","Erion","Adelina","Kreshnik","Dori","Diell","Rozafa","Albana","Luana","Altin","Blerta","Yll","Gjergj","Arjeta","Burim","Vjosa","Petrit","Liridon","Majlinda","Agron","Zana","Fatos","Rina","Skënder","Valbona","Kushtrim","Arian","Donika"};
    static readonly int[] upgrades={0,5000,10000,15000,20000,25000,30000,40000,45000,50000,65000,80000,100000};
    static readonly int[] limits={75000,82000,90000,98000,106000,122000,126000,134000,138000,142000,148000,148000,148000};
    static readonly string[] titles={"Porta e Lisit","Shigjeta Argjendi","Breshëri Shigjetash","Shigjeta të Arta","Vaj i Nxehtë","Shigjeta Gjaku","Riparim 100%","Shigjeta Zjarri","Skënderbeu","Shigjeta të Zeza","Isa Boletini","Pushkë","Komandanti Legjendar"};
    static readonly int[] mult={1,2,2,3,3,4,4,8,8,10,10,15,15};
    static readonly float[] pct={0,.01f,.01f,.015f,.015f,.02f,.02f,.025f,.025f,.03f,.03f,.04f,.04f};
    public static int Damage(int tier,int total,bool boss)=>RoundToInt(100*mult[tier]+pct[tier]*total*(boss?.1f:1));
    public static string Reward(int at){
        // After the last upgrade the three heroes take turns.
        if(at>=110000&&(at-110000)%15000==0)return titles[((at-110000)/15000%3) switch{0=>10,1=>8,_=>12}];
        int i=Array.IndexOf(upgrades,at);
        return i>=0?titles[i]:at%10000==2500?"Kalorësia":at%10000==7500?"Skuadra e Lirisë":"Qeni i Sharrit";
    }
    void Awake(){
        var args=Environment.GetCommandLineArgs();showcase=Array.IndexOf(args,"-showcase")>=0;
        rideReview=Array.IndexOf(args,"-ride")>=0;
        gunReview=Array.IndexOf(args,"-isa")>=0?"Isa":Array.IndexOf(args,"-adem")>=0?"Adem":null;
        heroReview=gunReview!=null||Array.IndexOf(args,"-kastrioti")>=0;
        qeniReview=Array.IndexOf(args,"-qeni")>=0;
        int live=Array.IndexOf(args,"-live");if(live>=0&&live+1<args.Length)liveReview=args[live+1];
        qeniTest=Array.IndexOf(args,"-qenitest")>=0;
        studyCapture=Array.IndexOf(args,"-portrait")>=0;
        capture=studyCapture||liveReview!=null||heroReview||qeniReview||qeniTest||showcase||rideReview||Array.IndexOf(args,"-review")>=0;smoke=Array.IndexOf(args,"-smoke")>=0;
        benchmark=Array.IndexOf(args,"-benchmark")>=0;
        // The older checks and films were timed against the first army, without drones.
        armyReview=Array.IndexOf(args,"-armies")>=0;
        drill=!armyReview&&(capture||smoke||benchmark);capture|=armyReview;
        crowd=Array.IndexOf(args,"-crowd")>=0;capture|=crowd&&!benchmark;
        review=Path.Combine(Application.dataPath,"../../Review");
        if(capture||smoke||benchmark){Directory.CreateDirectory(review);Time.captureFramerate=30;}
        if(benchmark)Time.captureFramerate=0;
        // A live stream goes on while the streamer works in another window.
        Application.runInBackground=true;
        testKeys=Application.isEditor||Debug.isDebugBuild||Array.IndexOf(args,"-test")>=0;
        useGUILayout=false; // nothing here is laid out by Unity, so OnGUI needs no second round in every frame
        QualitySettings.vSyncCount=0;Application.targetFrameRate=capture||smoke||benchmark?-1:60;
        world=new Valley();EagleRig.Preload();InitHud();
        int at=Array.IndexOf(args,"-hour");if(at>=0&&at+1<args.Length&&Enum.TryParse(args[at+1],true,out Hour fixedHour))hourWanted=fixedHour;
        InitCharge();
        user=PlayerPrefs.GetString("Defender","Arbër");portrait=PlayerPrefs.GetInt("Face",0);
        record=PlayerPrefs.GetInt("Record",0);best=PlayerPrefs.GetString("Champion","");
        mute=PlayerPrefs.GetInt("Muted",0)==1;
        audio.Init(gameObject,mute,capture||smoke);
        audio.SetState(AudioState.Menu);
        ChooseGame();
        for(int i=0;i<names.Length;i++)if(Enlist(i==0?user:GuardName(i)))posts[^1].simulated=i>0;
        if(crowd&&benchmark)FillWall();
        ResetMatch(true);
        OpenLive();OpenKeeper();
        if(capture||smoke)StartCoroutine(Record());
        if(benchmark)StartCoroutine(Benchmark());
    }
    // Real-time stress probe for the production 60 fps budget. Uses the same
    // wave-15 formation, live HUD, live audio, hero and cavalry as play does,
    // with vsync and the frame cap off so wall time exposes actual cost.
    IEnumerator Benchmark(){
        yield return new WaitForSeconds(1.2f);
        StartPlay();
        wave=15;number=0;reserve=9999;tier=7;points=44900;hp=maxHp=limits[tier];
        autoFire=clock+.1f;nextSpawn=clock+999f;held=true;
        for(int i=0;i<46;i++)Spawn(route.length-7.2f-(i%14)*1.65f-(i/14)*.4f);
        var times=new List<float>(1800);
        float start=Time.realtimeSinceStartup;
        int gc0=GC.CollectionCount(0);long mem0=GC.GetTotalMemory(false);
        // Both counters also work in a release build. The first frame has no value yet.
        using var draws=Unity.Profiling.ProfilerRecorder.StartNew(Unity.Profiling.ProfilerCategory.Render,"Draw Calls Count");
        using var passes=Unity.Profiling.ProfilerRecorder.StartNew(Unity.Profiling.ProfilerCategory.Render,"SetPass Calls Count");
        long drawn=0,passed=0,mostDrawn=0;
        bool summoned=false,charged=false;float respawn=0,strikeAt=1.4f;
        while(Time.realtimeSinceStartup-start<15f){
            float elapsed=Time.realtimeSinceStartup-start;
            if(!summoned&&elapsed>2f){Summon();summoned=true;}
            if(!charged&&elapsed>5f){QueueCharge();charged=true;}
            if(elapsed>respawn&&army.Count<44){
                respawn=elapsed+.28f;
                for(int i=0;i<10;i++)Spawn(route.length-7.2f-(i%5)*1.3f);
            }
            if(elapsed>strikeAt&&mode==Mode.March){
                strikeAt=elapsed+1.7f;hp=Min(maxHp,hp+4000);Strike(900);
            }
            float frameDt=Time.unscaledDeltaTime;times.Add(frameDt);
            drawn+=draws.LastValue;passed+=passes.LastValue;mostDrawn=Math.Max(mostDrawn,draws.LastValue);
            if(frameDt>.02f)Debug.Log("BENCH HITCH t="+elapsed.ToString("F2",System.Globalization.CultureInfo.InvariantCulture)+" ms="+(frameDt*1000f).ToString("F0",System.Globalization.CultureInfo.InvariantCulture)+" army="+army.Count);
            yield return null;
        }
        times.Sort();
        float sum=0f;foreach(float t in times)sum+=t;
        float avg=sum/times.Count;
        int p50=RoundToInt(Clamp01(.50f)*times.Count);
        int p95=RoundToInt(Clamp01(.95f)*times.Count);
        int p99=RoundToInt(Clamp01(.99f)*times.Count);
        float ms50=times[Min(p50,times.Count-1)]*1000f,ms95=times[Min(p95,times.Count-1)]*1000f,ms99=times[Min(p99,times.Count-1)]*1000f;
        int gc=GC.CollectionCount(0)-gc0;long mem=GC.GetTotalMemory(false)-mem0;
        string report="frames="+times.Count+" avgMs="+(avg*1000f).ToString("F2",System.Globalization.CultureInfo.InvariantCulture)
            +" p50Ms="+ms50.ToString("F2",System.Globalization.CultureInfo.InvariantCulture)
            +" p95Ms="+ms95.ToString("F2",System.Globalization.CultureInfo.InvariantCulture)
            +" p99Ms="+ms99.ToString("F2",System.Globalization.CultureInfo.InvariantCulture)
            +" maxMs="+(times[^1]*1000f).ToString("F2",System.Globalization.CultureInfo.InvariantCulture)
            +" avgFps="+(1f/Max(.0001f,avg)).ToString("F1",System.Globalization.CultureInfo.InvariantCulture)
            +" drawCalls="+drawn/times.Count+" maxDrawCalls="+mostDrawn+" setPass="+passed/times.Count
            +" gc0="+gc+" gcBytes="+mem+" army="+army.Count+" screen="+Screen.width+"x"+Screen.height;
        Debug.Log("BENCHMARK "+report);
        File.WriteAllText(Path.Combine(review,"benchmark.txt"),report+Environment.NewLine);
        Application.Quit();
    }
    // Render the same mono cues on the fixed 30 fps review clock, independent of GPU readback time.
    const int firstShot=143,lastShot=562,audioRate=24000,samplesPerFrame=audioRate/30;
    float[] reviewAudio;
    void Play(AudioCue cue,float volume=1f){
        if(!mute&&!capture&&!smoke)audio.Play(cue,volume);
        if(reviewAudio!=null&&frame>=firstShot&&frame<=lastShot)
            audio.MixCue(cue,volume,reviewAudio,(frame-firstShot)*samplesPerFrame);
    }
    void WriteReviewAudio(){
        Debug.Log($"Battle camera: {cameraFrames} frames, {offscreenFrames} outside, peak height {peakHeight:P1}");
        if(cameraFrames==0||offscreenFrames!=0||peakHeight>.46f)
            Debug.LogError("Battle camera framing regression");
        audio.MixMusic(AudioState.HighIntensity,(lastShot-firstShot+1)/30f,reviewAudio,0,.88f);
        using(var writer=new BinaryWriter(File.Create(Path.Combine(review,(gunReview??"Skenderbeu")+".wav")))){
            int bytes=reviewAudio.Length*2;
            writer.Write(0x46464952);writer.Write(36+bytes); // RIFF
            writer.Write(0x45564157);writer.Write(0x20746d66); // WAVE fmt
            writer.Write(16);writer.Write((short)1);writer.Write((short)1);
            writer.Write(audioRate);writer.Write(2*audioRate);writer.Write((short)2);writer.Write((short)16);
            writer.Write(0x61746164);writer.Write(bytes); // data
            for(int i=0;i<reviewAudio.Length;i++){
                float fade=Clamp01((reviewAudio.Length-1-i)/1200f);
                writer.Write((short)(31500*fade*System.Math.Tanh(reviewAudio[i])));
            }
        }
        reviewAudio=null;
    }
    void Clear(){
        EndCast(false);followUntil=0;RetireQeni();
        foreach(var e in army)Dismiss(e.a);
        ClearRuins();calls.Clear();squadDue=false;army.Clear();arrows.Clear();quiver?.Clear();gainedAt=-9;pops.Clear();ClearBombs();RetireSquad();RetireEagle();
        RetireMarksman();RetireSnipers();
    }
    void ResetMatch(bool preview=false){
        CutToMain();
        Clear();ClearCharge();ClearDeeds();serial=points=tier=wave=orders=0;used=dronesSeen=false;maxHp=hp=limits[0];bold=touched=nextAsked=0;
        killCams=0;StartStudio();
        risen=0;risenAt=wonAt=greatFell=honoured=-99;raised=false;
        scars=0;scarAt=nextWisp=-9;nextClimb=clock=0;
        lastGate=lastOrder=rain=heroEnd=restUntil=-5;noticeUntil=clock=oil=autoFire=0;
        world.ClearMarks();presents.Clear();asked.Clear();gone.Clear();greatLeft=1;
        foreach(var p in posts){if(p.walkFor>0)Post(p,p.place);p.kills=p.credit=p.gave=0;p.star=false;p.a.Rifle(false);p.draw=-3;p.first=int.MaxValue;p.cool=0;}
        posts[0].name=user;
        for(int i=1;i<posts.Count;i++)posts[i].name=string.Equals(posts[i].given,user,StringComparison.OrdinalIgnoreCase)?posts[i].given+" II":posts[i].given;
        tagsReady=false;
        Sort();Begin();
        if(preview){
            mode=Mode.Ready;
            for(int i=0;i<8;i++)Spawn(route.length-14-i/3*4.35f);
        }else{Play(AudioCue.Horn,.85f);OpenGifts();}
    }
    void Begin(){
        RetireSnipers();
        mode=Mode.March;wave++;number=0;nextSpawn=hornAt=clock;
        world.Daytime(HourOf(wave),wave==1?0:7);
        reserve=Raid?RaidSize:Min(128,RoundToInt((drill||wave==1?8:7)*Pow(1.30f,Min(12,wave-1))));bearer=null;
        bool boss=Commander||GreatWave;
        if(wave>1)Log("Wave "+wave+", "+points+" points, "+viewers+" viewers");
        HudWaveBanner(wave,GreatWave?Great.title:boss?"KOMANDANTI "+Host.leader:Attackers(wave),boss);
        if(GreatWave)Play(AudioCue.Horn,1);
        else if(boss){Say("KOMANDANTI ARMIK",3);Play(AudioCue.Horn,.8f);}
    }
    void StartPlay(){
        StartName();GUIUtility.keyboardControl=0;
        Log("A new match");
        ResetMatch();HudNotice(studio?"Shenjo ushtarët dhe mbaj shtypur":"Mbaj shtypur murin për të qëlluar",false,6f);
    }
    void StartName(){
        user=string.IsNullOrWhiteSpace(user)?"Arbër":user.Trim();
        if(!capture&&!smoke){PlayerPrefs.SetString("Defender",user);PlayerPrefs.SetInt("Face",portrait);PlayerPrefs.Save();}
    }
    // He leaves for good; his skeleton waits for the next one.
    void Dismiss(Actor a){a.Retire();Destroy(a.root.gameObject);}
    void Spawn(float t){
        bool first=GreatWave&&number==0,boss=first||Commander&&number==1;
        // The kinds of one army march mixed; no two neighbours are quite the same height.
        var kind=first?Great:boss?Host.officer:Muster();
        var a=new Actor(world,kind.role,kind.size+(boss||kind.height>0?0:.05f*(number*5%3)),first?Crew:null);
        int health=RoundToInt((boss?5000:660)*kind.life*Pow(1.28f,Min(wave-1,26))*Toughness);
        if(first)health=GreatHealth;
        int left=first?Clamp(RoundToInt(health*greatLeft),1,health):health;
        var e=new Fighter{a=a,kind=kind,t=t,total=health,hp=left,phase=number*1.87f,lane=first?0:number%3-1,boss=boss,number=number};
        if(first){great=e;greatShown=greatLeft;greatLeft=1;greatSpot=17;}
        else if(!e.air&&number==(GreatWave?1:0)){a.flag=world.Part(Host.flag,a.root);bearer=a;}
        if(e.air){Sight(e);e.t-=rankGap*Rank(e);}
        army.Add(e);reserve--;number++;Locate(e);
    }
    void Locate(Fighter e){
        if(e.air){
            e.a.root.position=Airway(e,e.t);
            e.a.root.rotation=Quaternion.LookRotation(Heading(e));Steer(e);return;
        }
        e.a.root.position=route.Lane(e.t,e.lane);
        e.a.root.rotation=Quaternion.LookRotation(Vector3.Lerp(route.Forward(e.t),Vector3.forward,InverseLerp(route.length-5,route.length,e.t)));
    }
    void Say(string text,float seconds=2){notice=text;noticeUntil=clock+seconds;}
    void Award(int amount,Archer by=null){
        int old=points,oldHp=hp,oldTier=tier;points+=amount;
        bool mended=false;
        for(int at=(old/2500+1)*2500;at<=points;at+=2500){
            int i=Array.IndexOf(upgrades,at);
            HudReward(Prize(at));Play(AudioCue.Bell);
            if(i>0){tier=i;hp+=limits[i]-maxHp;maxHp=limits[i];}
            if(i==2)rain=clock+5;
            if(i==4)oilBy=by;
            if(i==6){hp=maxHp;mended=true;Repaired(by);}
            if(i==11)foreach(var p in posts)p.a.Rifle(true);
            if(studio){if(ChoiceAt(at))choices=Min(mostChoices,choices+1);continue;}
            if(Reward(at)=="Kalorësia"){QueueCharge(by);continue;}
            if(Reward(at)=="Skuadra e Lirisë"){Reinforce(by);continue;}
            if(i==8||i==10||i==12||i<0){
                if(Reward(at)=="Skënderbeu"){
                    Send(Cast.Skenderbeu,by);
                    if(at>=125000){hp=Min(maxHp,hp+RoundToInt(maxHp*.15f));mended=true;Repaired(by);}
                    continue;
                }
                if(Reward(at)=="Qeni i Sharrit"){
                    Send(Cast.Qeni,by);
                    continue;
                }
                Send(Reward(at)==titles[12]?Cast.Adem:Cast.Isa,by);
                if(at>=110000&&(at-110000)%15000==0){hp=Min(maxHp,hp+RoundToInt(maxHp*.15f));mended=true;Repaired(by);}
            }
        }
        Better(oldTier);
        if(hp!=oldHp)HudGateHit(oldHp,hp);
        // A gift that repairs the gate ends the last stand, and whoever it called comes at once.
        if(mended&&mode==Mode.Stand){Recover();NextCall();}
    }
    // Heroes and the hound wait for each other, so that a big gift shows every one of them. A call for
    // somebody who already waits lengthens his stay instead.
    sealed class Call{public Cast who;public float extra,since;public Deed deed;}
    readonly List<Call> calls=new();
    const float callBonus=4,callBonusMax=8;
    const float rest=6; // seconds between two of them, for the enemy to come up again
    float restUntil;
    bool squadDue;
    void Send(Cast who,Archer by=null){
        var same=calls.Find(c=>c.who==who);
        if(same!=null){same.extra=Min(callBonusMax,same.extra+callBonus);Share(same.deed,by);}
        else calls.Add(same=new Call{who=who,since=clock,deed=Share(null,by)});
        NextCall();
        if(calls.Contains(same))TellQueue(same);
    }
    void NextCall(){
        if(mode!=Mode.March)return;
        if(squadDue)Deploy();
        MakeWay();
        if(eagle!=null||shooter!=null||qeni!=null){restUntil=clock+(calls.Count>0&&!drill?shortRest:rest);return;}
        if(calls.Count==0||clock<restUntil)return;
        var next=calls[0];calls.RemoveAt(0);heroAt=clock;
        switch(next.who){
            case Cast.Skenderbeu:Summon();eagleEnd+=next.extra;break;
            case Cast.Qeni:SummonQeni();qeniUntil+=next.extra;break;
            default:CallMarksman(next.who==Cast.Adem);heroEnd+=next.extra;break;
        }
        heroDeed=next.deed;
    }
    void Reinforce(Archer by=null){
        if(squad.Count==0&&!squadDue)squadDeed=null;
        squadDeed=Share(squadDeed,by);
        if(squad.Count>0)squadEnd=Min(clock+24.4f,squadEnd+12.2f);
        else if(mode==Mode.March)Deploy();
        else squadDue=true;
    }
    Fighter Target(int offset=0){
        Fighter first=null;float max=-100;
        foreach(var e in army)if(e.t>RangeOf(e)&&e.t>max){max=e.t;first=e;}
        if(first==null||offset==0)return first;
        foreach(var e in army)if(e!=first&&e.t>max-4&&--offset==0)return e;
        return first;
    }
    void Fire(Archer p,bool manual){
        p.draw=clock;p.cool=clock+.8f;Light(p,Lit.Shot);
        if(manual){
            lastOrder=clock;
            if(mode==Mode.Stand)Hold(1,p);
            else Award(drill?100:ShotWorth);
        }
        // Your own shot is one arrow, like that of anybody on the wall; a viewer who asks for one shoots a volley.
        // In the version for TikTok LIVE yours is the volley, and it goes where you point.
        for(int j=0;j<(manual&&(drill||studio||p!=posts[0])?3:1);j++){
            var e=studio&&manual?Pointed(j):Target(j);
            if(e==null)continue;
            var barb=BarbOf(tier);
            Loose(new Arrow{archer=p,asked=manual||p==posts[0],f=e,barb=barb,arc=barb==Barb.Ball?0:2.75f,seed=shots++%997,origin=p.a.root.position+Vector3.up*(barb==Barb.Ball?1.7f:1.17f),start=clock+.22f+j*.035f,time=tier>=11?.12f:.31f+.007f*(route.length-e.t),dmg=Hurt(e,Damage(tier,e.total,e.boss))});
        }
    }
    // The gate holds again after the last stand.
    void Recover(){
        mode=Mode.March;
        foreach(var e in army)e.t=Max(0,e.t-8);
        Play(AudioCue.Bell);
    }
    int shots;
    float greatLeft=1; // after a crash the great one comes back as weak as he was
    void Loose(Arrow a){Follow(a);arrows.Add(a);}
    void Follow(Arrow a){
        a.to=a.f.At(1.94f);var p=a.f.position;
        a.ground=new Vector3(p.x,world.Ground(p.x,p.z)+.05f,p.z);
    }
    void Volley(){
        for(int i=arrows.Count-1;i>=0;i--){
            var a=arrows[i];
            if(a.lost<0){
                if(a.f.hp>0)Follow(a);
                else a.lost=Clamp((clock-a.start)/a.time,0,.8f);
            }
            if(a.rifle!=null)Crack(a);
            else if(clock-dt<a.start&&clock>=a.start){
                Play(AudioCue.BowRelease,.8f);
                if(a.barb==Barb.Ball)quiver?.Muzzle(a.origin+(a.to-a.origin).normalized*1.1f,a.to,clock,a.seed);
            }
            if(clock<a.start+a.time)continue;
            Struck(a);
            if(a.lost<0){if(a.deed!=null)HitFor(a.deed,a.f,a.dmg);else Hit(a.f,a.dmg,a.archer,shown:a.asked);}
            else if(a.rifle==null&&a.barb!=Barb.Ball)world.StickArrow(a.ground,a.ground-a.origin,a.barb);
            arrows.RemoveAt(i);
        }
    }
    void Sort(){
        viewers=0;for(int i=1;i<posts.Count;i++)if(!posts[i].simulated)viewers++;
        ranking.Sort((a,b)=>Real(a)!=Real(b)?Real(b).CompareTo(Real(a)):a.kills!=b.kills?b.kills.CompareTo(a.kills):a.credit!=b.credit?b.credit.CompareTo(a.credit):a.first!=b.first?a.first.CompareTo(b.first):posts.IndexOf(a).CompareTo(posts.IndexOf(b)));
    }
    void Hit(Fighter e,int amount,Archer source,Lancer lancer=null,bool sword=false,bool hush=false,bool shown=false){
        if(e.hp<=0)return;
        amount=Min(Slice(e,Armour(e,amount),sword,lancer,hush),e.hp);e.hp-=amount;e.hit=.23f;
        if(e.blink<-blinkRest)e.blink=1;
        e.a.Flinch(Clamp01(amount/(float)Mathf.Max(1,e.total)*2.4f));
        if(source!=null){source.credit+=amount;if(source.first==int.MaxValue)source.first=serial++;Sort();}
        if(!sword){
            // The wall shoots all the time. Only what somebody did himself, or a gift paid for, gets a number.
            if(shown||acting!=null)Tell(e.number,e.crown,amount);
            if(!hush)Play(AudioCue.ArrowImpact,.58f);
        }
        if(e.hp<=0){
            army.Remove(e);Fell(source,acting);if(studio)earned+=killWorth;
            if(e.a==bearer)PassFlag();
            if(e.kind.great)Topple(e);
            if(e.a.engine!=null){}
            else if(e.air)Wreck(e);
            else if(sword){
                var dir=e.position-mark+Vector3.back*.75f;dir.y=0;
                Drop(e,dir.normalized,true);
            }
            else if(lancer!=null)KnockAway(e,lancer);
            else{
                if(hush){
                    // The hound came down among them.
                    var away=e.position-qeniPos;away.y=0;
                    Drop(e,away.sqrMagnitude>.01f?away.normalized:Vector3.back,true);
                    return;
                }
                // Arrows, bullets and oil.
                var dir=-route.Forward(e.t);dir.y=0;dir.Normalize();
                Drop(e,dir,false);
                for(int j=0;j<4;j++)Puff(e.position+Vector3.up*.22f,new Vector3(Sin(j*2.4f)*1.3f,1.15f,Cos(j*2.4f)*1.3f),1.55f);
            }
        }
    }
    void Strike(int amount){
        if(mode!=Mode.March)return;
        lastGate=clock;Play(AudioCue.GateHit);
        var gate=Frame.At(570,1221)+Vector3.up*1.35f;
        Scatter(gate);
        for(int j=0;j<8;j++)Puff(gate+Vector3.down*.4f,new Vector3(Sin(j*2.4f)*2.1f,1.1f+Cos(j*1.7f)*1.2f,1.1f+Cos(j*2.1f)*.9f),2.1f);
        foreach(var p in posts)p.a.Flinch(Clamp01(amount/(float)Mathf.Max(1,maxHp)*2.6f));
        impactShake=Min(1f,impactShake+amount/(float)Mathf.Max(1,maxHp)*2.2f+.32f);
        Wound(amount);
    }
    // The damage alone. Rifle balls do no more than this; everything else shakes the gate too.
    void Wound(int amount){
        if(mode!=Mode.March)return;
        touched=clock;int oldHp=hp;hp=Max(0,hp-amount);HudGateHit(oldHp,hp);
        if(hp>0)return;
        if(used){Defeat();return;}
        used=true;mode=Mode.Stand;timer=45;orders=ownOrders=0;
    }
    void Defeat(){RetireMarksman();RetireEagle();RetireQeni();RetireSquad();ClearCharge();calls.Clear();squadDue=false;mode=Mode.Result;timer=ResultTime;best=ranking[0].name;Save();Play(AudioCue.GateCollapse);BreakGate();ForgetMatch();Log("The gate fell in wave "+wave+", "+points+" points");}
    void Save(){
        if(capture||smoke)return;
        PlayerPrefs.SetInt("Record",record);PlayerPrefs.SetString("Champion",best);PlayerPrefs.Save();
    }
    void Tick(){
        clock+=dt;
        if(mode==Mode.Ready)return;
        Wear();
        if(mode!=Mode.Result){UpdateCharge();UpdateBombs();}
        else{Tumble();FallTick();}
        UpdateRuins();
        pops.RemoveAll(p=>clock-p.at>popTime);
        if(mode==Mode.Victory)VictoryTick();
        HonourTick();
        GrowTick();
        if(mode==Mode.Interval||mode==Mode.Victory){Duel(true);MarksmanTick(true);UpdateQeni();Skirmish();Volley();WalkPosts();UpdateSnipers();}
        if(mode==Mode.Result||mode==Mode.Interval||mode==Mode.Victory){
            timer-=dt;
            if(timer<=0){if(mode!=Mode.Interval)ResetMatch(studio);else Begin();} // studio: back to the menu, where the streamer starts the next one
            return;
        }
        if(mode==Mode.Stand&&(timer-=dt)<=0){Defeat();return;}
        // A great one comes alone, from further down the road, and the army follows when it has passed.
        bool alone=GreatWave&&number==0,blocked=great!=null&&great.t<4.9f+great.kind.tail;
        if(reserve>0&&clock>=nextSpawn&&army.Count<(Raid?49-wedge:48)&&!blocked){
            int n=alone?1:Min(Raid?wedge:3,Min(reserve,48-army.Count));
            for(int i=0;i<n;i++)Spawn(alone?-4.5f:4.9f);
            nextSpawn=clock+Pause;
        }
        // Nobody walks into an engine that is still falling.
        float open=clock<greatFell+1.7f?greatStood:route.length-1.09f;
        for(int i=0;i<3;i++)tails[i]=open;
        foreach(var e in army){
            int lane=e.lane+1;
            float speed=Pace(e)*Advance(e);
            if(e.air){Fly(e,speed);continue;}
            if(e.kind.great)GreatTick(e);
            float stride;
            if(e.terror>0f){
                // Terror: no advance and no gate blows, only a backward scramble.
                e.terror=Max(0f,e.terror-dt);
                e.a.Terrify(1f);
                e.attack=0f;e.recoil=0f;
                stride=-Min(2.3f*dt,Max(0f,e.t-4.9f));
                e.phase+=dt*4.6f;
                e.step=MoveTowards(e.step,0f,dt*9f);
                e.hit=Max(0f,e.hit-dt);
                tails[lane]=Behind(e);Locate(e);
                continue;
            }
            stride=Min(speed*dt,Max(0,tails[lane]-e.kind.girth-e.t));
            if(e.recoil>0){
                float push=Min(e.recoil,dt*7);
                e.recoil-=push;stride=-Min(push,e.t-4.9f);
            }
            e.t+=stride;e.phase+=stride*2.73f;e.step=MoveTowards(e.step,stride>0?1:0,dt*8);e.hit=Max(0,e.hit-dt);
            tails[lane]=Behind(e);Locate(e);Tread(e,stride);
            if(e.kind.great)for(int i=0;i<3;i++)tails[i]=Min(tails[i],tails[lane]);
            if(e.t>=route.length-1.11f-e.kind.girth&&mode==Mode.March){
                float was=e.attack;e.attack+=dt;
                if(was<e.kind.wind&&e.attack>=e.kind.wind){if(e.kind.great)GreatBlow(e);else Strike(Blow(e));}
                if(e.attack>e.kind.rest)e.attack=0;
            }else if(e.kind.rifle||e.kind.crossbow)Aim(e,stride);
        }
        CrashDrones();
        if(mode==Mode.Result)return;
        if(held&&clock>=posts[0].cool&&(drill||mode==Mode.Stand||(studio?Pointed():Target())!=null))Fire(posts[0],true);
        if(clock>=autoFire&&Target()!=null){
            int k=1+(int)(clock*5.3f)%(posts.Count-1);
            for(int i=1;i<posts.Count&&posts[k].walkFor>0;i++)k=1+k%(posts.Count-1);
            Fire(posts[k],false);autoFire=clock+(rain>clock?.09f:drill?.48f:.45f);
        }
        StudioTick();CloseDeeds();NextCall();
        Duel();MarksmanTick();Climb();WalkPosts();
        UpdateQeni();
        Skirmish();
        if(!studio&&tier>=4&&clock>=oil){
            oil=clock+2;for(int i=army.Count-1;i>=0;i--)if(army[i].t>route.length-5)Hit(army[i],450,oilBy,shown:true);
        }
        AskedVolley();Embolden();
        Volley();
        if(reserve==0&&army.Count==0&&mode==Mode.March){
            GrowCastle();
            if(Story&&wave>=lastWave){Win();return;}
            mode=Mode.Interval;timer=5;record=Max(record,wave);bestWave=wave;best=ranking[0].name;Save();
            Play(AudioCue.Bell);Play(AudioCue.CrowdCheer,.8f);
            foreach(var p in posts)p.a.Cheer(1f);
            foreach(var s in squad)s.a.Cheer(1f);
            SendSnipers();
        }
    }
    // Free points, heroes and defeats, for the editor, development builds and -test. Off for a stream.
    void TestKeys(){
        if(Input.GetKeyDown(KeyCode.F1))mask=!mask;
        if(paused||mode!=Mode.March)return;
        if(Input.GetKeyDown(KeyCode.F2))Award(2500);
        if(Input.GetKeyDown(KeyCode.F3))Strike(maxHp);
        if(Input.GetKeyDown(KeyCode.F4)){Clear();reserve=0;}
        if(Input.GetKeyDown(KeyCode.I))CallMarksman(false);
        if(Input.GetKeyDown(KeyCode.J))CallMarksman(true);
        if(Input.GetKeyDown(KeyCode.U))Deploy();
        if(Input.GetKeyDown(KeyCode.N))Join(names[posts.Count%names.Length]+"_"+posts.Count);
        if(Input.GetKeyDown(KeyCode.G))Gift(posts[1+(int)(clock*7)%(posts.Count-1)].name,500);
        if(Input.GetKeyDown(KeyCode.F8))Summon();
        if(Input.GetKeyDown(KeyCode.F6))QueueCharge();
    }
    void Update(){
        var area=Frame.Fit(Screen.safeArea);
        world.camera.rect=new Rect(area.x/Screen.width,area.y/Screen.height,area.width/Screen.width,area.height/Screen.height);
        world.camera.aspect=9f/16;
        if(study){
            if(!capture&&(Input.GetKeyDown(KeyCode.Escape)||Input.GetKeyDown(KeyCode.F10)))EndStudy();
            else{StudyCamera();return;}
        }else if(!capture&&!smoke&&!studio&&!inspecting&&Input.GetKeyDown(KeyCode.F10)){BeginStudy();return;}
        if(showcase&&capture&&frame>0&&(Input.GetKeyDown(KeyCode.Return)||Input.GetMouseButtonDown(0))){
            StopAllCoroutines();FinishDemo();
        }
        if(!capture&&!smoke&&!inspecting){
            if(Input.GetKeyDown(KeyCode.M)&&!Typing&&(mode!=Mode.Ready||GUIUtility.keyboardControl==0))Mute(); // in the name field it is a letter
            if(Input.GetKeyDown(KeyCode.Escape)||(Input.GetKeyDown(KeyCode.P)&&mode!=Mode.Ready&&!Typing)){paused=!paused;audio.Pause(paused);}
            if(mode==Mode.Ready&&Input.GetKeyDown(KeyCode.Return)&&!paused){if(CanContinue){StartName();Continue();}else StartPlay();}
            if(testKeys&&!studio)TestKeys();
            ReadLive();KeepMatch(Time.unscaledDeltaTime);
            if(!paused&&Input.GetKeyDown(KeyCode.F9)&&(eagle!=null||shooter!=null||qeni!=null)){
                // During an entrance F9 skips straight to the fight.
                bool skip=CastHolds;EndCast(false);portraitView=skip||!portraitView;follow=false;followUntil=0;
            }
            if(!paused&&Input.GetKeyDown(KeyCode.F7)&&((charging&&lead<=route.length+3)||waiting>0)){follow=!follow||cast==Cast.Riders;EndCast(false);portraitView=false;}
            Vector2 pos=(new Vector2(Input.mousePosition.x,Screen.height-Input.mousePosition.y)-new Vector2(area.x,Screen.height-area.yMax))*1080/area.width;
            pointer=pos;if(studio)StudioInput(pos);
            if(Input.GetMouseButtonDown(1))AskRemove(pos);
            held=Application.isFocused&&((Input.GetMouseButton(0)&&InField(pos)&&!(Asking&&ask.Contains(pos)))||Input.GetKey(KeyCode.Space)&&!Typing);
        }
        if(benchmark)held=true;
        if(!capture&&!smoke&&Input.GetKeyDown(KeyCode.F5)){
            inspecting=!inspecting;
            if(inspecting){audio.Pause(true);held=false;}else if(!paused)audio.Pause(false);
        }
        // Capture can run much quicker or slower than real time. Keep the camera on the same clock as the recorded simulation.
        float cameraDt=(smoke||capture)?1f/30:Time.unscaledDeltaTime;
        if(!paused||inspecting)viewTime+=cameraDt;
        bool low=(mode==Mode.Ready&&!mask)||inspecting;
        transition=MoveTowards(transition,low?1f:0f,cameraDt*.71f);
        viewBlend=SmoothStep(0,1,transition);
        if(inspecting&&!capture){
            if(Input.GetMouseButton(0)){
                turn=Clamp(turn+Input.GetAxis("Mouse X")*2.2f,-19,38);
                tilt=Clamp(tilt-Input.GetAxis("Mouse Y")*1.8f,-7,23);
            }
            zoom=Clamp(zoom-Input.mouseScrollDelta.y*1.2f,-16,9);
        }else if(!inspecting){
            turn=MoveTowards(turn,0,Time.unscaledDeltaTime*44);
            tilt=MoveTowards(tilt,0,Time.unscaledDeltaTime*35);
            zoom=MoveTowards(zoom,0,Time.unscaledDeltaTime*24);
        }
        if(followUntil>0&&viewTime>=followUntil&&(eagle==null||stage<0||viewTime>followUntil+1.2f)){followUntil=0;portraitView=false;}
        ShowCastle();Burn(paused&&!inspecting?0:cameraDt);Fireworks();HeroLight(paused&&!inspecting?0:cameraDt);
        Engines();Flashes();BurningOil();
        world.Living(viewTime,paused&&!inspecting?0:cameraDt,ReducedMotion);
        ClearLens(Vector3.zero,0);
        DirectBattle(paused||inspecting?0:cameraDt);
        world.View(viewBlend,viewTime,turn,tilt,zoom,shotNow);
        if(inspecting&&bearer!=null&&bearer.flag)bearer.flag.gameObject.SetActive(true);
        if(!inspecting&&!portraitView&&paused)FollowCharge(0);
        if(paused||inspecting)DuelCamera(0);
        if(paused&&!inspecting)FlightCamera(0);
        if(paused||inspecting||(viewBlend>.001f&&mode!=Mode.Ready&&clock>2))return;
        float seconds=Min(Time.deltaTime,.15f);
        if(holdTime>0){
            float hold=Min(seconds,holdTime);holdTime-=hold;seconds-=hold*.88f;
        }
        // The shooters walk at normal speed; only their volleys are slowed down.
        if(CastHolds)seconds=0;
        seconds*=FlightPace;
        accum+=seconds*(cast==Cast.Riders?.62f:portraitView?(shooter!=null?Lerp(1,.71f,stance):.71f):follow&&charging&&!capture?.7f:1f);
        while(accum+1e-6f>=dt){accum-=dt;Tick();}
        AdvanceCast(Min(Time.deltaTime,.15f));
        DuelCamera(seconds);
        if(!portraitView&&!CastHolds)FollowCharge(seconds);
        FlightCamera(Min(Time.deltaTime,.1f));
        float alive=clock+(CastHolds?castTime:0);
        PoseSnipers(); // their lasers are drawn with the rest
        wake?.Draw(clock,world.camera,stage,stage<0?0:stepTime/duration[stage],
            mark+Vector3.up*(2.61f*heroGrowth+elevation));
        DrawArrows();
        foreach(var e in army){
            e.a.Pose(e.phase,e.step,Act(e),e.hit/.23f,alive);
            // In the time of the viewer, so that a held picture does not hold the blink.
            if(e.blink>-9){e.blink-=Time.deltaTime/blinkTime;e.a.Mark(Blink(e.blink));}
            if(e.a.flag){
                // The tall banner can cross the lens even when its bearer is far from the duel.
                e.a.flag.gameObject.SetActive(!(CastHolds||portraitView)||(eagle==null&&shooter==null&&qeni==null)||inspecting);
            }
        }
        for(int i=0;i<posts.Count;i++){
            // Sixty-seven people: whoever only waits moves on every third frame.
            var p=posts[i];
            if(Time.captureFramerate==0&&(i+Time.frameCount)%3!=0&&!(Honoured&&p==champion)&&clock-p.draw>.6f&&p.walkFor<=0)continue;
            p.a.Pose(p.phase,p.walkFor>0?1:0,p.walkFor>0?0:Clamp01(1-Abs(clock-p.draw-.22f)*4.3f),0,alive+i*1.7f);
        }
        WearCrown();
        PoseSquad();
        world.crack.gameObject.SetActive(world.opening<.01f&&hp<=maxHp*.6f);
        ShowWear();
        world.hole.gameObject.SetActive(world.opening<.01f&&hp<=maxHp*.25f);
        world.door.localPosition=Frame.At(570+Sin(clock*98)*Max(0,.2f-clock+lastGate)*18,1221);
        if(qeni!=null&&!CastHolds){
            // The legs follow the ground covered since the last picture, whatever the frame rate.
            var motion=qeniMotion;motion.travel=qeniTravel;qeniTravel=0;
            qeni.Pose(motion,clock,dt);
        }
    }
    // How far a fighter is into his blow or shot: 1 when it lands.
    float Act(Fighter e)=>e.kind.great?Clamp01(1-Abs(e.attack-e.kind.wind)/e.kind.wind):
        Clamp01(1-Min(Abs(e.attack-.32f),Abs(e.shot-.32f),Abs(clock-e.riposte-.32f))*3.15f);
    void FinishDemo(){
        Time.timeScale=1;Time.captureFramerate=0;Application.targetFrameRate=60;
        held=mask=paused=showcase=capture=false;ResetMatch(true);
    }
    void LateUpdate(){
        float udt=Time.unscaledDeltaTime;
        audio.Tick(udt);
        bool high=eagle!=null||shooter!=null||qeni!=null||charging||(mode==Mode.March&&(Commander||GreatWave)&&(army.Count>0||reserve>0));
        audio.SetState(mode==Mode.Ready?AudioState.Menu:high?AudioState.HighIntensity:AudioState.Battle);
        if(!study&&!inspecting)GlideBack(paused?0:smoke||capture?1f/30:udt);
        LayShadows();
        if(impactShake>0f){
            if(!study&&!CastHolds){
                var hard=Style.shake*(impactShake*impactShake*(ReducedMotion?Style.calmShake:1f));
                var c=world.camera.transform;
                c.position+=c.right*(Sin(clock*91f)*hard.x)+c.up*(Cos(clock*113f)*hard.y);
                c.Rotate(0,0,Sin(clock*77f)*hard.z);
            }
            impactShake=MoveTowards(impactShake,0f,udt*3.6f);
        }
    }
    void OnDestroy(){RestoreShadows();CloseKeeper();CloseLive();audio.Shutdown();}
    void Mute(){mute=!mute;PlayerPrefs.SetInt("Muted",mute?1:0);audio.SetMuted(mute);}
    // Isolated fixed-tick comparison. Thirty wave-18 attackers including the
    // commander, ten rows, no archers, oil, new spawns or player input.
    void CheckMarksmanPace(bool heavy){
        ResetMatch();wave=17;Begin();tier=heavy?12:10;maxHp=hp=limits[tier];
        held=false;nextSpawn=autoFire=oil=clock+60;
        for(int i=0;i<30;i++)Spawn(39-3.3f*(i/3));
        reserve=0;
        CallMarksman(heavy);
        float started=clock;
        int atThree=0;
        for(int i=0;i<1200&&army.Count>0&&shooter!=null;i++){
            Tick();
            if(i<180)atThree=roundCount;
        }
        if(army.Count>0||clock-started>5.5f||atThree<(heavy?21:9)||specials==0)
            Debug.LogError("Marksman pace regression");
        Debug.Log($"Pace {(heavy?"Adem":"Isa")}: clear={clock-started:F2}s remaining={army.Count} shots3s={atThree} rounds={roundCount} specials={specials} damage={gunDamage}");
        ResetMatch();
    }
    void Shot(string name){
        var texture=new Texture2D(Screen.width,Screen.height,TextureFormat.RGB24,false);
        var prev=RenderTexture.active;RenderTexture.active=null;
        texture.ReadPixels(new Rect(0,0,Screen.width,Screen.height),0,0);
        texture.Apply();RenderTexture.active=prev;
        File.WriteAllBytes(Path.Combine(review,name+".png"),texture.EncodeToPNG());Destroy(texture);
    }
    IEnumerator Record(){
        for(int i=0;i<6;i++)yield return new WaitForEndOfFrame();
        Debug.Log("Capture "+Screen.width+" x "+Screen.height+" safe "+Screen.safeArea+" camera "+world.camera.rect);
        if(qeniTest){
            // Fixed-tick probe with live archery, to cover arrow targets, reward mapping,
            // meal cleanup and expiry without waiting for a manual 12,500-point match.
            StartPlay();
            if(Reward(35000)!="Qeni i Sharrit"||Reward(5000)!=titles[1]||Reward(2500)!="Kalorësia"||Reward(7500)!="Skuadra e Lirisë")
                Debug.LogError("Qeni reward mapping regression");
            wave=14;Begin();tier=7;hp=maxHp=limits[tier];
            nextSpawn=clock+9999f;held=false;autoFire=clock;
            Spawn(route.length-10.2f);Spawn(route.length-19.4f);
            for(int i=0;i<16;i++)Spawn(route.length-11.6f-(i%4)*1.08f-(i/4)*2.85f);
            SummonQeni();
            float start=clock;bool retired=false;
            for(int step=0;step<3600&&clock-start<34f;step++){
                hp=maxHp;
                Tick();
                if(qeni==null&&(qeniMeals>0||qeniCrushes>0)){retired=true;break;}
            }
            string report="meals="+qeniMeals+" crushes="+qeniCrushes+" terrorized="+qeniTerrified
                +" army="+army.Count+" qeni="+(qeni!=null)+" meal="+(qeniMeal!=null)+" retired="+retired
                +" clock="+(clock-start).ToString("F2",System.Globalization.CultureInfo.InvariantCulture);
            report+=" bossHits="+qeniBossHits;
            Debug.Log("QENITEST "+report);
            if(qeniMeals<1||qeniCrushes<1||qeniTerrified==0||qeniBossHits<1||!retired||qeni!=null||qeniMeal!=null||army.Count==0)
                Debug.LogError("Qeni test regression");
            Application.Quit();yield break;
        }
        if(crowd){yield return CrowdReview();yield break;}
        if(armyReview){yield return ArmyReview();yield break;}
        if(studyCapture){
            BeginStudy();
            foreach(int angle in new[]{74,87,40,0,165}){
                azimuth=angle;
                yield return new WaitForEndOfFrame();
                Shot("Profile"+angle);
            }
            azimuth=30;distance=6.3f;
            yield return new WaitForEndOfFrame();Shot("Figure");
            for(int id=1;id<=2;id++){
                SelectSitter(id);
                azimuth=22;distance=2.56f;
                yield return new WaitForEndOfFrame();Shot(id==1?"IsaFace":"AdemFace");
                distance=5.63f;
                yield return new WaitForEndOfFrame();Shot(id==1?"IsaFigure":"AdemFigure");
                // Two steps of the walk from three sides, to judge hands, weapon and feet.
                for(int step=0;step<2;step++){
                    WalkSitter(id,step==0?60:78);
                    foreach(int angle in new[]{-50,10,70}){
                        azimuth=angle;distance=4.6f;
                        yield return new WaitForEndOfFrame();
                        Shot((id==1?"IsaWalk":"AdemWalk")+step+"_"+angle);
                    }
                }
            }
            EndStudy();Debug.Log("Portrait review complete");Application.Quit();yield break;
        }
        if(gunReview!=null){
            bool heavy=gunReview=="Adem";
            review=Path.Combine(review,gunReview);Directory.CreateDirectory(review);
            StartPlay();wave=17;Begin();tier=heavy?11:9;points=upgrades[tier+1]-100;hp=maxHp=limits[tier];
            nextSpawn=clock+2.8f;
            reviewAudio=new float[(lastShot-firstShot+1)*samplesPerFrame];
            for(frame=0;frame<=lastShot;frame++){
                if(frame==150)for(int i=0;i<21;i++)Spawn(16-3.3f*(i/3));
                if(frame==160){
                    Award(100);
                    if(shooter==null||shooter.heavy!=heavy)Debug.LogError("Marksman reward regression");
                }
                // After the entrance he has his full height.
                if(frame==400&&(shooter==null||Abs(shooter.root.localScale.x-heroSize)>.0001f))
                    Debug.LogError("Marksman scale regression");
                portraitView=frame>=178&&frame<514;
                yield return new WaitForEndOfFrame();
                if(frame>=firstShot)Shot("s"+frame.ToString("D3"));
            }
            WriteReviewAudio();
            Debug.Log($"{gunReview} review: {roundCount} rounds, {specials} specials, {gunDamage} damage");
            if(shooter==null||specials<1||gunDamage<=0)Debug.LogError("Marksman attack regression");
            Application.Quit();yield break;
        }
        if(heroReview){
            StartPlay();wave=13;Begin();tier=7;points=44900;hp=maxHp=limits[tier];
            // Put three tight ranks in the wide shot and two more in the close-up.
            // Only the replay stages the formation. Combat uses normal wave 14 stats.
            for(int i=0;i<9;i++)Spawn(11.6f-3.3f*(i/3));
            nextSpawn=clock+1.97f;
            reviewAudio=new float[(lastShot-firstShot+1)*samplesPerFrame];
            for(frame=0;frame<=lastShot;frame++){
                if(frame==77)for(int i=0;i<3;i++)Spawn(4.9f);
                if(frame==170)Award(100);
                if(frame==184)Debug.Log($"Opening sweep: {slashes} contacts in {swings} swing");
                // Leave a gap in the review to see the patrol and the next interception.
                if(frame==297)nextSpawn+=2.6f;
                portraitView=frame>=189&&frame<523;
                yield return new WaitForEndOfFrame();
                if(frame>=firstShot)Shot("s"+frame.ToString("D3"));
            }
            WriteReviewAudio();
            Debug.Log($"Hero review complete · {swings} moves, {slashes} hits, {finishers} finishers, {damageDone} total damage");Application.Quit();yield break;
        }
        if(liveReview!=null){yield return LiveReview();yield break;}
        if(qeniReview){
            StartPlay();wave=15;Begin();tier=7;points=44900;hp=maxHp=limits[tier];
            autoFire=nextSpawn=clock+999f;held=false;
            // One tight front rank and a second cluster behind it. No commander is
            // forced into this formation; the boss maul is covered by -qenitest.
            Spawn(route.length-10.2f);
            Spawn(route.length-19.4f);
            for(int i=0;i<16;i++)Spawn(route.length-11.6f-(i%4)*1.08f-(i/4)*2.85f);
            SummonQeni();
            var folder=Path.Combine(review,"Qeni");Directory.CreateDirectory(folder);
            void QShot(string name){
                var texture=new Texture2D(Screen.width,Screen.height,TextureFormat.RGB24,false);
                var prev=RenderTexture.active;RenderTexture.active=null;
                texture.ReadPixels(new Rect(0,0,Screen.width,Screen.height),0,0);
                texture.Apply();RenderTexture.active=prev;
                File.WriteAllBytes(Path.Combine(folder,name+".png"),texture.EncodeToPNG());Destroy(texture);
            }
            for(frame=0;frame<=839;frame++){
                // Wide opening, then F9-style close-up for the rampage, then wide again.
                portraitView=frame>=72&&qeni!=null;
                hp=maxHp;
                yield return new WaitForEndOfFrame();
                QShot("q"+frame.ToString("D3"));
            }
            Debug.Log($"Qeni review complete · meals={qeniMeals} crushes={qeniCrushes} terrorized={qeniTerrified} bossHits={qeniBossHits} army={army.Count} qeni={(qeni!=null)} clock={clock:F2} until={qeniUntil:F2} beat={qeniBeat} mode={mode}");
            if(qeniMeals<3||qeniCrushes<3||qeniTerrified==0||qeni!=null)Debug.LogError("Qeni review expectations failed");
            Application.Quit();yield break;
        }
        if(!smoke&&!rideReview){
            Shot("Start");
            inspecting=true;yield return new WaitForEndOfFrame();Shot("Citadel");
            turn=31;tilt=5;zoom=-11;
            yield return new WaitForEndOfFrame();Shot("Gatehouse");
            turn=tilt=zoom=0;inspecting=false;
        }
        StartPlay();
        Vector3 patrolStart=default;
        for(frame=0;frame<(smoke?2400:rideReview?378:450);frame++){
            if(smoke){
                if(frame==1){Award(10050);Debug.Log("Upgrade "+tier+" max HP "+maxHp);ResetMatch();}
                if(frame==8)Strike(maxHp);
                held=frame>=10&&frame<270;
                if(frame==265){if(mode!=Mode.March||orders!=10||hp!=11250)Debug.LogError("Recovery regression");Debug.Log("Recovery "+mode+" "+hp+" orders "+orders);Strike(maxHp);}
                if(frame==270){if(mode!=Mode.Result)Debug.LogError("Defeat regression");Debug.Log("Defeat "+mode);}
                if(frame==430){if(mode!=Mode.March||wave!=1||points!=0)Debug.LogError("Restart regression");Debug.Log("Restart "+mode+" "+wave+" "+points);}
                if(frame==1030){
                    ResetMatch();wave=2;reserve=0;Begin();Spawn(route.length-9);Spawn(route.length-10);Spawn(route.length-9);reserve=0;
                    Award(2500);
                }
                if(frame==1180){
                    var chief=army.Find(f=>f.boss);
                    Debug.Log($"Commander test {impacts} hits, {inflicted} damage, boss HP {chief?.hp}");
                    if(chief==null||chief.hp>=chief.total||impacts<3||impacts>9)Debug.LogError("Commander charge regression");
                }
                if(frame==1188){
                    ResetMatch();Summon();patrolStart=mark;mode=Mode.Interval;timer=5;
                }
                if(frame==1220){
                    float ends=eagleEnd;var original=eagle;int maskBefore=world.camera.cullingMask;
                    BeginStudy();StudyCamera();EndStudy();
                    if(eagle!=original||eagleEnd!=ends||study||world.camera.cullingMask!=maskBefore)
                        Debug.LogError("Portrait return regression");
                    else Debug.Log("Portrait returned to active summon");
                }
                if(frame==1250){
                    float covered=Vector3.Distance(mark,patrolStart);
                    Debug.Log($"Patrol displacement {covered:F2}");
                    if(covered<6||swings!=0)Debug.LogError("Patrol regression");
                    mode=Mode.March;autoFire=clock+10;nextSpawn=clock;
                }
                if(frame==1251){
                    Debug.Log($"Pursuit after one frame: alert {alert}, speed {roadSpeed}");
                    if(alert<=0||roadSpeed>=-5)Debug.LogError("Pursuit reaction regression");
                }
                if(frame==1307){
                    if(slashes<3)Debug.LogError("Pursuit contact regression");
                    Debug.Log($"Pursuit contacts {slashes}");
                }
                if(frame==1310){
                    ClearCharge();ResetMatch();Award(12500);
                    if(waiting!=2)Debug.LogError("Queue regression");
                }
                // Three ranks, all lanes. Suppress archery and leave one distant control.
                if(frame==1320||frame==1345){
                    ResetMatch();wave=frame==1320?13:26;Begin();tier=frame==1320?8:0;
                    autoFire=nextSpawn=clock+10;
                    for(int row=0;row<3;row++)for(int lane=0;lane<3;lane++)Spawn(42-row*3.3f);
                    Spawn(16);Summon();
                }
                if(frame==1331||frame==1368){
                    int expected=frame==1331?1:2;
                    Debug.Log($"Skanderbeg wave {wave}: {swings} swings, {slashes} contacts, {army.Count} left");
                    if(swings!=expected||army.Count!=1||army[0].number!=9||army[0].hp!=army[0].total||
                        Abs(eagle.root.localScale.x-heroSize)>.0001f)Debug.LogError("Formation clear regression");
                }
                if(frame==1380){
                    ResetMatch();
                    if(charging||waiting!=0||world.opening!=0)Debug.LogError("Charge reset regression");
                }
                if(frame==1404){ResetMatch();wave=13;Begin();tier=7;points=44900;hp=maxHp=limits[7];}
                if(frame==1574)Award(100);
                if(frame==2050){
                    Debug.Log($"Duel {swings} attacks, {slashes} hits, {finishers} finishers, {damageDone} damage");
                    if(eagle==null||finishers<1||slashes<12||damageDone==0)Debug.LogError("Duel regression");
                }
                if(frame==2380){
                    if(eagle!=null||portraitView||finishers<2||Abs(retiredAt-eagleEnd)>dt+.001f)Debug.LogError($"Hero expiry regression {retiredAt} vs {eagleEnd}");
                    ResetMatch();Summon();Summon();ResetMatch();
                    if(eagle!=null||stage!=-1)Debug.LogError("Hero reset regression");
                    Debug.Log("Hero expiry and reset checked");
                    points=109900;Award(100);
                    if(shooter==null||shooter.heavy||Abs(heroEnd-clock-20)>.001f)Debug.LogError("Isa repeat reward regression");
                    CallMarksman(true);portraitView=true;
                    if(shooter==null||!shooter.heavy||Abs(heroEnd-clock-30)>.001f)Debug.LogError("Adem swap regression");
                    BeginStudy();SelectSitter(1);SelectSitter(2);EndStudy();
                    // Check the pause and the distance wheel without advancing combat.
                    for(int j=0;j<35;j++)DuelCamera(1f/60);
                    var eye=world.camera.transform.position;
                    paused=true;DuelCamera(.1f);paused=false;
                    if(Vector3.Distance(eye,world.camera.transform.position)>.001f)Debug.LogError("Camera pause regression");
                    wantedPullback=1.4f;
                    for(int j=0;j<30;j++)DuelCamera(1f/60);
                    if(pullback<1.39f)Debug.LogError("Follow distance regression");
                    wantedPullback=pullback=defaultPullback;
                    ReducedMotion=true;shake=gunShake=1;DuelCamera(1f/60);
                    if(punch>0||Abs(world.camera.fieldOfView-36)>.001f)Debug.LogError("Reduced motion camera regression");
                    ReducedMotion=false;shake=gunShake=0;
                    heroEnd=clock+dt;
                }
                if(frame==2383){
                    if(shooter!=null||portraitView)Debug.LogError("Marksman expiry regression");
                    CallMarksman(false);Summon();
                    if(shooter!=null||eagle==null)Debug.LogError("Summon transition regression");
                    ResetMatch();
                    Debug.Log("Marksman swap and expiry checked");
                    CheckMarksmanPace(false);CheckMarksmanPace(true);
                }
                if(frame==535)ResetMatch();
                if(frame==697)Award(2500);
                if(frame==995){
                    Debug.Log($"Cavalry deployed {deployed}, exited {departed}, hits {impacts}, damage {inflicted}, gate {world.opening}, wave {wave}, mode {mode}");
                    if(deployed!=5||departed!=5||impacts<5||inflicted<=0||world.opening!=0||charging)Debug.LogError("Charge regression");
                }
            }else{
                held=frame>=386;
                if(frame==162)Award(2500);
                if(rideReview&&frame==165)follow=true;
            }
            yield return new WaitForEndOfFrame();
            if(rideReview){
                if(frame>=185)Shot("r"+frame.ToString("D3"));
            }
            else if(!smoke){Shot("f"+frame.ToString("D3"));if(frame==188)Shot("Bend");if(frame==245)Shot("Battle");
                if(frame==209||frame==247||frame==284){
                    follow=true;Time.timeScale=0;
                    yield return new WaitForEndOfFrame();Shot("Ride"+frame);
                    follow=false;Time.timeScale=1;
                }}
            else if(frame==435){Award(80000);Debug.Log("Late game tier "+tier+" squad "+squad.Count);}
        }
        if(!smoke&&!rideReview){
            mask=true;
            var oldScale=Time.timeScale;Time.timeScale=0;
            yield return new WaitForEndOfFrame();Shot("Masks");mask=false;
            paused=true;yield return new WaitForEndOfFrame();Shot("Pause");paused=false;
            int savedHp=hp;hp=Max(1,maxHp/5);
            yield return new WaitForEndOfFrame();Shot("Danger");hp=savedHp;
            Time.timeScale=oldScale;
        }
        if(showcase){FinishDemo();Debug.Log("Interactive review complete");yield break;}
        Debug.Log("Review complete");Application.Quit();
    }
}
