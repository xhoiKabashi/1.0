using UnityEngine;
using System;
using System.IO;
using System.Collections;
using System.Collections.Generic;
using static UnityEngine.Mathf;

public partial class Siege:MonoBehaviour {
    enum Mode{Ready,March,Interval,Stand,Result}
    Mode mode;
    Valley world;
    Route route=new();
    class Fighter{
        public Actor a;
        public int lane,hp,total,number;
        public float t,phase,hit,attack,step,recoil;
        public bool boss;
        public Vector3 position=>a.root.position;
    }
    class Archer{
        public Actor a;public string name;
        public int credit,first=int.MaxValue;
        public float draw=-3,cool;
    }
    class Arrow{
        public Fighter f;public Archer archer;
        public Vector3 origin;
        public float start,time;
        public int dmg;
    }
    class Pop{
        public Vector2 point;public float at;public int damage,id;
    }
    readonly List<Fighter> army=new();
    readonly List<Archer> posts=new(),ranking=new();
    readonly List<Arrow> arrows=new();
    readonly List<Pop> pops=new();
    const float dt=1f/60;
    float clock,accum,nextSpawn,timer,noticeUntil,rain,oil,heroEnd,heroAttack,lastOrder,lastGate,autoFire;
    int wave,reserve,number,record,points,hp,maxHp,tier,orders,portrait,bestWave,serial;
    [SerializeField,Min(1)] int creditScale=10;
    readonly float[] tails=new float[3];
    bool showcase,inspecting,rideReview,heroReview,portraitView;
    float viewBlend=1,viewTime,turn,tilt,zoom;
    float transition=1;
    bool used,paused,mask,mute,held,capture,smoke;
    string user,notice="",best="";
    Actor hero,bearer;
    readonly List<Actor> squad=new();
    float squadEnd,squadNext;
    void RetireSquad(){foreach(var soldier in squad)Destroy(soldier.root.gameObject);squad.Clear();}
    void Deploy(){
        RetireSquad();squadEnd=clock+12;squadNext=clock+.65f;
        for(int i=0;i<5;i++){
            Actor bow=new Actor(world,"Bow",1.1f);bow.Rifle(true);
            bow.root.position=Frame.At(135+i*76,1352+Abs(2-i)*29);squad.Add(bow);
        }
    }
    Vector3 heroPos;
    float heroMoving;
    AudioSource sound;
    AudioClip twang,clash,drum,horn,bell;
    string review;
    int frame;
    static readonly string[] names={"Ti","Era","Lis","Luan","Drita","Besa","Ilir","Bora","Drin","Mira","Teuta","Dren","Alba","Besnik","Valon","Arta","Endri","Shpresa","Leka","Jon","Flora","Dardan","Anila","Genti","Elira","Artan","Mal","Dion","Ari","Ardi","Mali","Erion","Adelina","Kreshnik","Dori","Diell","Rozafa","Albana","Luana","Altin","Blerta","Yll"};
    static readonly int[] upgrades={0,5000,10000,15000,20000,25000,30000,40000,45000,50000,65000,80000,100000};
    static readonly int[] limits={75000,82000,90000,98000,106000,122000,126000,134000,138000,142000,148000,148000,148000};
    static readonly string[] titles={"Porta e Lisit","Shigjeta Argjendi","Breshëri Shigjetash","Shigjeta të Arta","Vaj i Nxehtë","Shigjeta Gjaku","Riparim 100%","Shigjeta Zjarri","Skënderbeu","Shigjeta të Zeza","Isa Boletini","Pushkë","Komandanti Legjendar"};
    static readonly int[] mult={1,2,2,3,3,4,4,8,8,10,10,15,15};
    static readonly float[] pct={0,.01f,.01f,.015f,.015f,.02f,.02f,.025f,.025f,.03f,.03f,.04f,.04f};
    public static int Damage(int tier,int total,bool boss)=>RoundToInt(100*mult[tier]+pct[tier]*total*(boss?.1f:1));
    public static string Reward(int at){
        if(at>=110000&&(at-110000)%15000==0)return (at-110000)%30000==0?titles[10]:titles[8];
        int i=Array.IndexOf(upgrades,at);
        return i>=0?titles[i]:at%10000==2500?"Kalorësia":at%10000==7500?"Skuadra e Lirisë":"Qeni i Sharrit";
    }
    void Awake(){
        var args=Environment.GetCommandLineArgs();showcase=Array.IndexOf(args,"-showcase")>=0;
        rideReview=Array.IndexOf(args,"-ride")>=0;
        heroReview=Array.IndexOf(args,"-kastrioti")>=0;
        capture=heroReview||showcase||rideReview||Array.IndexOf(args,"-review")>=0;smoke=Array.IndexOf(args,"-smoke")>=0;
        review=Path.Combine(Application.dataPath,"../../Review");
        if(capture||smoke){Directory.CreateDirectory(review);Time.captureFramerate=30;Application.runInBackground=true;}
        QualitySettings.vSyncCount=0;Application.targetFrameRate=capture||smoke?-1:60;
        world=new Valley();InitHud();
        sound=gameObject.AddComponent<AudioSource>();
        twang=Cue(410,.17f,.45f,1.7f);clash=Cue(1120,.13f,.18f,.11f);drum=Cue(118,.51f,.17f,1.2f);
        horn=Cue(196,1.35f,.012f,-.08f);bell=Cue(659,.73f,.009f,.015f);
        InitCharge();
        user=PlayerPrefs.GetString("Defender","Arbër");portrait=PlayerPrefs.GetInt("Face",0);
        record=PlayerPrefs.GetInt("Record",0);best=PlayerPrefs.GetString("Champion","");
        mute=PlayerPrefs.GetInt("Muted",0)==1;
        for(int i=0;i<42;i++){
            int[] row={4,2,0,3,1,5};
            int[] order={7,3,11,5,9,1,13,15,0,2,4,6,8,10,12,14};
            int col=(order[i/6]+(i%6)*3)%16;
            var a=new Actor(world,i%5==1?"Veteran":i%3==2?"Hood":"Bow",.776f+.042f*(i%3));
            a.root.position=Frame.Slot(row[i%6],col);
            a.root.rotation=Quaternion.Euler(0,180+(col-7)*3+12*Sin(i*2.87f),0);
            posts.Add(new Archer{a=a,name=i==0?user:names[i]});
        }
        ranking.AddRange(posts);ResetMatch(true);
        if(capture||smoke)StartCoroutine(Record());
    }
    AudioClip Cue(float freq,float duration,float noise,float bend){
        float[] data=new float[(int)(24000*duration)];var rng=new System.Random(9);
        for(int i=0;i<data.Length;i++){
            float t=i/24000f,x=t/duration,p=2*PI*t*freq*(1-bend*x*.45f);
            data[i]=(.55f*Sin(p)+.24f*Sin(p*2.004f)+.11f*Sin(p*3.01f)+noise*((float)rng.NextDouble()*2-1))*Min(1,t*140)*Exp(-5*x);
        }
        var clip=AudioClip.Create("Cue",data.Length,1,24000,false);clip.SetData(data,0);return clip;
    }
    void Play(AudioClip c,float volume=.4f){if(!mute&&!capture&&!smoke)sound.PlayOneShot(c,volume);}
    void Clear(){
        foreach(var e in army)Destroy(e.a.root.gameObject);
        army.Clear();arrows.Clear();pops.Clear();RetireSquad();
        if(hero!=null)Destroy(hero.root.gameObject);hero=null;
    }
    void ResetMatch(bool preview=false){
        Clear();ClearCharge();serial=points=tier=wave=orders=0;used=false;maxHp=hp=limits[0];
        lastGate=lastOrder=rain=heroEnd=-5;noticeUntil=clock=oil=autoFire=0;
        foreach(var p in posts){p.credit=0;p.a.Rifle(false);p.draw=-3;p.first=int.MaxValue;p.cool=0;}
        posts[0].name=user;
        for(int i=1;i<posts.Count;i++)posts[i].name=string.Equals(names[i],user,StringComparison.OrdinalIgnoreCase)?names[i]+" II":names[i];
        Sort();Begin();
        if(preview){
            mode=Mode.Ready;
            for(int i=0;i<8;i++)Spawn(route.length-14-i/3*4.35f);
        }else Play(horn,.59f);
    }
    void Begin(){
        mode=Mode.March;wave++;number=0;nextSpawn=clock;
        reserve=Min(128,RoundToInt(8*Pow(1.30f,Min(12,wave-1))));
        if(wave%3==0)Say("KOMANDANTI ARMIK",3);
    }
    void StartPlay(){
        user=string.IsNullOrWhiteSpace(user)?"Arbër":user.Trim();
        if(!capture&&!smoke){PlayerPrefs.SetString("Defender",user);PlayerPrefs.SetInt("Face",portrait);PlayerPrefs.Save();}
        ResetMatch();Say("Mbaj shtypur murin për të qëlluar",6);
    }
    void Spawn(float t){
        bool boss=wave%3==0&&number==1;
        var a=new Actor(world,boss?"Chief":"Guard",boss?1.92f:1.29f);
        int health=RoundToInt((boss?5000:660)*Pow(1.28f,Min(wave-1,26)));
        var e=new Fighter{a=a,t=t,total=health,hp=health,phase=number*1.87f,lane=number%3-1,boss=boss,number=number};
        if(number==0){a.flag=world.Part("Standard",a.root);bearer=a;}
        army.Add(e);reserve--;number++;Locate(e);
    }
    void Locate(Fighter e){
        e.a.root.position=route.Lane(e.t,e.lane);
        e.a.root.rotation=Quaternion.LookRotation(Vector3.Lerp(route.Forward(e.t),Vector3.forward,InverseLerp(route.length-5,route.length,e.t)));
    }
    void Say(string text,float seconds=2){notice=text;noticeUntil=clock+seconds;}
    void Award(int amount){
        int old=points;points+=amount;
        for(int at=(old/2500+1)*2500;at<=points;at+=2500){
            int i=Array.IndexOf(upgrades,at);
            Say(Reward(at));Play(bell);
            if(i>0){tier=i;hp+=limits[i]-maxHp;maxHp=limits[i];}
            if(i==2)rain=clock+5;
            if(i==6)hp=maxHp;
            if(i==11)foreach(var p in posts)p.a.Rifle(true);
            if(Reward(at)=="Kalorësia"){QueueCharge();continue;}
            if(Reward(at)=="Skuadra e Lirisë"){Deploy();continue;}
            if(i==8||i==10||i==12||i<0){
                if(hero!=null)Destroy(hero.root.gameObject);
                bool dog=Reward(at)=="Qeni i Sharrit";
                hero=new Actor(world,dog?"Hound":Reward(at)=="Skënderbeu"?"Kastrioti":"Lord",1.63f);
                heroEnd=clock+(i==12?30:i>0||Reward(at)=="Skënderbeu"?20:7);heroPos=Frame.At(482,1234);heroAttack=clock+.6f;
                if(at>=110000&&(at-110000)%15000==0)hp=Min(maxHp,hp+RoundToInt(maxHp*.15f));
            }
        }
    }
    Fighter Target(int offset=0){
        Fighter first=null;float max=-100;
        foreach(var e in army)if(e.t>6&&e.t>max){max=e.t;first=e;}
        if(first==null||offset==0)return first;
        foreach(var e in army)if(e!=first&&e.t>max-4&&--offset==0)return e;
        return first;
    }
    void Fire(Archer p,bool manual){
        p.draw=clock;p.cool=clock+.8f;
        if(manual){
            lastOrder=clock;
            if(mode==Mode.Stand){
                if(++orders>=10){hp=RoundToInt(maxHp*.15f);mode=Mode.March;foreach(var e in army)e.t=Max(0,e.t-8);Say("Porta u riparua");Play(bell);}
            }else Award(10*creditScale);
        }
        for(int j=0;j<(manual?3:1);j++){
            var e=Target(j);
            if(e==null)continue;
            arrows.Add(new Arrow{archer=p,f=e,origin=p.a.root.position+Vector3.up*1.17f,start=clock+.22f+j*.035f,time=tier>=11?.12f:.31f+.007f*(route.length-e.t),dmg=Damage(tier,e.total,e.boss)});
        }
    }
    void Sort()=>ranking.Sort((a,b)=>a.credit!=b.credit?b.credit.CompareTo(a.credit):a.first!=b.first?a.first.CompareTo(b.first):posts.IndexOf(a).CompareTo(posts.IndexOf(b)));
    void Hit(Fighter e,int amount,Archer source,Lancer lancer=null){
        if(e.hp<=0)return;
        amount=Min(amount,e.hp);e.hp-=amount;e.hit=.23f;
        if(source!=null){source.credit+=amount;if(source.first==int.MaxValue)source.first=serial++;Sort();}
        var pt=Frame.Project(e.position+Vector3.up*3.3f);
        var recent=pops.Find(p=>p.id==e.number&&clock-p.at<.16f);
        if(recent!=null){recent.damage+=amount;recent.at=clock;recent.point=pt;}
        else pops.Add(new Pop{id=e.number,point=pt,at=clock,damage=amount});Play(clash,.075f);
        if(e.hp<=0){
            army.Remove(e);
            if(e.a==bearer&&army.Count>0){
                bearer=army[0].a;bearer.flag=e.a.flag;
                bearer.flag.SetParent(bearer.root,false);
            }
            if(lancer!=null)KnockAway(e,lancer);
            else Destroy(e.a.root.gameObject);
        }
    }
    void Strike(int amount){
        if(mode!=Mode.March)return;
        lastGate=clock;hp=Max(0,hp-amount);Play(drum,.55f);
        if(hp>0)return;
        if(used){Defeat();return;}
        used=true;mode=Mode.Stand;timer=45;orders=0;
    }
    void Defeat(){ClearCharge();mode=Mode.Result;timer=5;best=ranking[0].name;Save();Play(drum);}
    void Save(){
        if(capture||smoke)return;
        PlayerPrefs.SetInt("Record",record);PlayerPrefs.SetString("Champion",best);PlayerPrefs.Save();
    }
    void Tick(){
        clock+=dt;
        if(mode==Mode.Ready)return;
        if(mode!=Mode.Result)UpdateCharge();
        pops.RemoveAll(p=>clock-p.at>.58f);
        if(mode==Mode.Result||mode==Mode.Interval){
            timer-=dt;
            if(timer<=0){if(mode==Mode.Result)ResetMatch();else Begin();}
            return;
        }
        if(mode==Mode.Stand&&(timer-=dt)<=0){Defeat();return;}
        if(reserve>0&&clock>=nextSpawn&&army.Count<48){
            int n=Min(3,Min(reserve,48-army.Count));
            for(int i=0;i<n;i++)Spawn(4.9f);
            nextSpawn=clock+2.2f;
        }
        for(int i=0;i<3;i++)tails[i]=route.length-1.09f;
        foreach(var e in army){
            int lane=e.lane+1;
            float speed=(wave==1?4.85f:Min(5.8f,4.2f+.13f*wave));
            float stride=Min(speed*dt,Max(0,tails[lane]-e.t));
            if(e.recoil>0){
                float push=Min(e.recoil,dt*7);
                e.recoil-=push;stride=-Min(push,e.t-4.9f);
            }
            e.t+=stride;e.phase+=stride*2.73f;e.step=MoveTowards(e.step,stride>0?1:0,dt*8);e.hit=Max(0,e.hit-dt);
            tails[lane]=e.t-(e.boss?4.4f:3.24f);Locate(e);
            if(e.t>=route.length-1.11f&&mode==Mode.March){
                float was=e.attack;e.attack+=dt;
                if(was<.32f&&e.attack>=.32f)Strike((e.boss?6700:1560)+wave*170);
                if(e.attack>1.28f)e.attack=0;
            }
        }
        if(mode==Mode.Result)return;
        if(held&&clock>=posts[0].cool)Fire(posts[0],true);
        if(clock>=autoFire&&Target()!=null){
            int k=1+(int)(clock*5.3f)%(posts.Count-1);
            Fire(posts[k],false);autoFire=clock+(rain>clock?.09f:.48f);
        }
        if(hero!=null){
            if(clock>heroEnd){Destroy(hero.root.gameObject);hero=null;}
            else{
                var target=Target();Vector3 dst=target!=null?target.position+Vector3.left*2.05f:Frame.At(421,1306);
                heroMoving=MoveTowards(heroMoving,Vector3.Distance(heroPos,dst)>.28f?1:0,dt*6);
                heroPos=Vector3.MoveTowards(heroPos,dst,dt*8);hero.root.position=heroPos;
                hero.root.rotation=Quaternion.LookRotation(target!=null?target.position-heroPos:Vector3.back);
                if(clock>heroAttack&&target!=null&&Vector3.Distance(dst,heroPos)<2){
                    heroAttack=clock+.92f;
                    for(int i=army.Count-1;i>=0;i--)if(Vector3.Distance(army[i].position,heroPos)<5)Hit(army[i],360*mult[tier],null);
                }
            }
        }
        if(squad.Count>0&&clock>squadEnd)RetireSquad();
        if(squad.Count>0&&clock>=squadNext&&Target()!=null){
            squadNext=clock+1.62f;
            for(int i=0;i<squad.Count;i++){
                var ally=squad[i];var f=Target(i%3);
                ally.root.rotation=Quaternion.LookRotation(f.position-ally.root.position);
                arrows.Add(new Arrow{f=f,origin=ally.root.position+Vector3.up*1.6f,start=clock+i*.09f,time=.19f,dmg=110*mult[tier]});
            }
        }
        if(tier>=4&&clock>=oil){
            oil=clock+2;for(int i=army.Count-1;i>=0;i--)if(army[i].t>route.length-5)Hit(army[i],450,null);
        }
        for(int i=arrows.Count-1;i>=0;i--){
            var a=arrows[i];
            if(a.f.hp<=0){arrows.RemoveAt(i);continue;}
            if(clock-dt<a.start&&clock>=a.start)Play(twang,.13f);
            if(clock>=a.start+a.time){Hit(a.f,a.dmg,a.archer);arrows.RemoveAt(i);}
        }
        if(reserve==0&&army.Count==0&&mode==Mode.March){
            mode=Mode.Interval;timer=5;record=Max(record,wave);bestWave=wave;best=ranking[0].name;Save();Play(bell);
        }
    }
    void Update(){
        var area=Frame.Fit(Screen.safeArea);
        world.camera.rect=new Rect(area.x/Screen.width,area.y/Screen.height,area.width/Screen.width,area.height/Screen.height);
        world.camera.aspect=9f/16;
        if(showcase&&capture&&frame>0&&(Input.GetKeyDown(KeyCode.Return)||Input.GetMouseButtonDown(0))){
            StopAllCoroutines();FinishDemo();
        }
        if(!capture&&!smoke&&!inspecting){
            if(Input.GetKeyDown(KeyCode.F1))mask=!mask;
            if(Input.GetKeyDown(KeyCode.M))Mute();
            if(Input.GetKeyDown(KeyCode.Escape)||(Input.GetKeyDown(KeyCode.P)&&mode!=Mode.Ready)){paused=!paused;sound.Pause();if(!paused)sound.UnPause();}
            if(mode==Mode.Ready&&Input.GetKeyDown(KeyCode.Return)&&!paused)StartPlay();
            if(!paused&&Input.GetKeyDown(KeyCode.F2)&&mode==Mode.March)Award(2500);
            if(!paused&&Input.GetKeyDown(KeyCode.F3)&&mode==Mode.March)Strike(maxHp);
            if(!paused&&Input.GetKeyDown(KeyCode.F4)&&mode==Mode.March){Clear();reserve=0;}
            if(!paused&&Input.GetKeyDown(KeyCode.F8)&&mode==Mode.March){
                if(hero!=null)Destroy(hero.root.gameObject);
                hero=new Actor(world,"Kastrioti",1.63f);
                heroEnd=clock+20;heroPos=Frame.At(482,1234);heroAttack=clock+.6f;Say("Skënderbeu");
            }
            if(!paused&&Input.GetKeyDown(KeyCode.F9)&&hero!=null)portraitView=!portraitView;
            if(!paused&&Input.GetKeyDown(KeyCode.F6)&&mode==Mode.March)QueueCharge();
            if(!paused&&Input.GetKeyDown(KeyCode.F7)&&((charging&&lead<=route.length+3)||waiting>0))follow=!follow;
            Vector2 pos=(new Vector2(Input.mousePosition.x,Screen.height-Input.mousePosition.y)-new Vector2(area.x,Screen.height-area.yMax))*1080/area.width;
            held=(Input.GetMouseButton(0)&&BattleLayout.Wall.Contains(pos))||Input.GetKey(KeyCode.Space);
        }
        if(!capture&&!smoke&&Input.GetKeyDown(KeyCode.F5)){
            inspecting=!inspecting;
            if(inspecting){sound.Pause();held=false;}else if(!paused)sound.UnPause();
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
        world.View(viewBlend,viewTime,turn,tilt,zoom);
        if(hero==null)portraitView=false;
        if(!inspecting&&portraitView){
            var c=world.camera;
            c.orthographic=false;c.fieldOfView=40.5f;c.nearClipPlane=.1f;
            c.transform.position=heroPos+new Vector3(6.41f,3.25f,-6.43f);
            c.transform.LookAt(heroPos+new Vector3(.18f,2.585f,0));
            c.ResetProjectionMatrix();
        }else if(!inspecting)FollowCharge();
        if(paused||inspecting||(viewBlend>.001f&&mode!=Mode.Ready&&clock>2))return;
        accum+=Min(Time.deltaTime,.15f)*(follow&&charging&&!capture?.7f:1f);
        while(accum+1e-6f>=dt){accum-=dt;Tick();}
        foreach(var e in army)e.a.Pose(e.phase,e.step,Clamp01(1-Abs(e.attack-.32f)*3.15f),e.hit/.23f,clock);
        foreach(var p in posts)p.a.Pose(0,0,Clamp01(1-Abs(clock-p.draw-.22f)*4.3f),0,clock+3*p.a.root.position.x);
        for(int i=0;i<squad.Count;i++)squad[i].Pose(0,0,Clamp01(1-Abs(clock-squadNext+1.62f-i*.09f)*5),0,clock);
        if(hero!=null){
            float cycle=heroAttack-clock;
            float attack=cycle<.14f&&cycle>0?SmoothStep(0,1,1-cycle/.14f):
                cycle>.55f?InverseLerp(.55f,.92f,cycle):0;
            hero.Pose(clock*9,heroMoving,attack,0,clock);
        }
        world.crack.gameObject.SetActive(world.opening<.01f&&hp<=maxHp*.6f);
        world.hole.gameObject.SetActive(world.opening<.01f&&hp<=maxHp*.25f);
        world.door.localPosition=Frame.At(570+Sin(clock*98)*Max(0,.2f-clock+lastGate)*18,1221);
    }
    void FinishDemo(){
        Time.timeScale=1;Time.captureFramerate=0;Application.targetFrameRate=60;Application.runInBackground=false;
        held=mask=paused=showcase=capture=false;ResetMatch(true);
    }
    void OnApplicationFocus(bool focus){if(!focus&&!capture&&!smoke&&mode!=Mode.Ready){paused=true;sound.Pause();}}
    void Mute(){mute=!mute;PlayerPrefs.SetInt("Muted",mute?1:0);sound.Stop();}
    IEnumerator Record(){
        for(int i=0;i<6;i++)yield return new WaitForEndOfFrame();
        Debug.Log("Capture "+Screen.width+" x "+Screen.height+" safe "+Screen.safeArea+" camera "+world.camera.rect);
        void Shot(string name){
            var texture=new Texture2D(Screen.width,Screen.height,TextureFormat.RGB24,false);
            var prev=RenderTexture.active;RenderTexture.active=null;
            texture.ReadPixels(new Rect(0,0,Screen.width,Screen.height),0,0);
            texture.Apply();RenderTexture.active=prev;
            File.WriteAllBytes(Path.Combine(review,name+".png"),texture.EncodeToPNG());Destroy(texture);
        }
        if(heroReview){
            StartPlay();wave=13;Begin();tier=7;points=44900;hp=maxHp=limits[tier];
            for(frame=0;frame<417;frame++){
                if(frame==170)Award(100);
                portraitView=frame>=214&&frame<343;
                yield return new WaitForEndOfFrame();
                if(frame>=143)Shot("s"+frame.ToString("D3"));
            }
            Debug.Log("Hero review complete");Application.Quit();yield break;
        }
        if(!smoke&&!rideReview){
            Shot("Start");
            inspecting=true;yield return new WaitForEndOfFrame();Shot("Citadel");
            turn=31;tilt=5;zoom=-11;
            yield return new WaitForEndOfFrame();Shot("Gatehouse");
            turn=tilt=zoom=0;inspecting=false;
        }
        StartPlay();
        for(frame=0;frame<(smoke?1410:rideReview?378:450);frame++){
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
                if(frame==1310){
                    ClearCharge();ResetMatch();Award(12500);
                    if(waiting!=2)Debug.LogError("Queue regression");
                }
                if(frame==1380){
                    ResetMatch();
                    if(charging||waiting!=0||world.opening!=0)Debug.LogError("Charge reset regression");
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
