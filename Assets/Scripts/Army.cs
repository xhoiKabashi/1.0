using System;
using System.Collections;
using System.Collections.Generic;
using System.IO;
using UnityEngine;
using static UnityEngine.Mathf;

// Who marches on the gate: one army per wave, each with its own way of fighting. Every fifth wave is an air
// raid instead: drones alone, which blow themselves up at the gate. The figures come from Art/Soldiers.py (the first
// army) and Art/Armies.py.
public partial class Siege {
    // Everything is a factor on the strength of the wave, except rest (seconds between two blows)
    // and height (of the flight; soldiers have none).
    sealed class Kind {
        public string role;
        public float size=1.24f,life=1,pace=1,blow=1,rest=1.28f,height;
        public float ward=1; // the share of an arrow's damage that gets past the shield
        public bool rifle;   // shoots at the gate while it waits in the queue
        public bool crossbow; // the same, with a bolt that can be seen flying
        // The great ones (Bosses.cs): a name for the HUD, how far they reach ahead of and behind their middle,
        // how high they are, and when in a blow it lands.
        public bool great;public string title;
        public float girth,tail,crown,wind=.32f;
    }
    sealed class Legion {
        public string name,leader,flag;
        public Kind[] ranks;public Kind officer;
    }
    static readonly Kind
        guard=new(){role="Guard"},pike=new(){role="GuardPike"},raider=new(){role="GuardRaider"},
        serb=new(){role="Serb",life=.9f,crossbow=true},
        greek=new(){role="Greek",life=.85f,pace=1.1f,rest=1.1f},
        italian=new(){role="Italian",life=.8f,pace=1.35f},
        nazi=new(){role="Nazi",life=1.05f,pace=.9f,rifle=true},
        roman=new(){role="Roman",life=.95f,pace=.85f,ward=.7f},
        // One blow and the drone is gone, so it is a heavy one; two arrows at most bring it down (Hurt).
        shahed=new(){role="Shahed",size=1.15f,life=.12f,blow=1.5f,height=3.1f},
        heavyShahed=new(){role="HeavyShahed",size=1.65f,life=.2f,blow=3,height=4.2f};
    static Kind Officer(string role,float pace=1,float rest=1.28f,float ward=1,bool rifle=false)=>
        new(){role=role,size=1.92f,pace=pace,rest=rest,ward=ward,rifle=rifle};
    static readonly Legion[] Legions={
        new(){name="Osmanët",leader="OSMAN",flag="Standard",officer=Officer("Chief"),
            ranks=new[]{guard,pike,raider,pike,raider,guard,raider,guard,pike,pike}},
        new(){name="Serbët",leader="SERB",flag="StandardSerb",officer=Officer("SerbChief"),ranks=new[]{serb}},
        new(){name="Grekët",leader="GREK",flag="StandardGreek",officer=Officer("GreekChief",1.1f,1.1f),ranks=new[]{greek}},
        new(){name="Italianët",leader="ITALIAN",flag="StandardItalian",officer=Officer("ItalianChief",1.25f),ranks=new[]{italian}},
        new(){name="Nazistët",leader="NAZIST",flag="StandardNazi",officer=Officer("NaziChief",.9f,rifle:true),ranks=new[]{nazi}},
        new(){name="Romakët",leader="ROMAK",flag="StandardRoman",officer=Officer("RomanChief",.9f,ward:.8f),ranks=new[]{roman}}
    };
    bool drill,armyReview,dronesSeen;
    // Waves 5, 10, 15 and 20: no commander and no great enemy falls on them.
    const int raidEvery=5;
    bool IsRaid(int number)=>!drill&&number%raidEvery==0&&number%greatEvery!=0;
    bool Raid=>IsRaid(wave);
    string Attackers(int number)=>IsRaid(number)?"Dronët":Legions[(number-1)%Legions.Length].name;
    int RaidSize=>10+2*wave;   // 20, 30, 40 and 50 drones
    Legion Host=>drill?Legions[0]:Legions[(wave-1)%Legions.Length];
    // Two of the six armies bring their commander each time round, and every round it is two others:
    // waves 3, 6, 8, 11, 13, 16 and 21. The drill keeps to every third wave.
    bool Commander=>drill?wave%3==0:!Raid&&(wave-1)%3==2-(wave-1)/Legions.Length%3;
    // The men who push an engine and shoot from it belong to the army of the wave.
    string[] Crew=>Array.ConvertAll(Host.ranks,r=>r.role);
    Kind Muster(){
        if(Raid)return number%wedge==0?heavyShahed:shahed;
        return Host.ranks[number%Host.ranks.Length];
    }
    float Pace(Fighter e)=>e.air?10.5f+.1f*wave:(wave==1?4.85f:Min(5.8f,4.2f+.13f*wave))*(drill?1:1+.08f*(Wealth-1))*e.kind.pace;
    // The fight belongs where the viewers can see it, above the chat. So the army runs up the lower road, the
    // archers wait until it is near, and under their arrows it walks. The time to the gate stays about the same.
    const float bowReach=17;
    float Advance(Fighter e)=>drill||e.air||e.kind.great?1:Lerp(2,.45f,InverseLerp(route.length-bowReach-7,route.length-bowReach-1,e.t));
    float RangeOf(Fighter e)=>drill||e.air||e.kind.great?6:route.length-bowReach;
    float Blow(Fighter e)=>((e.boss?6700:1560)+wave*170)*e.kind.blow*Fury;
    // How hard the match is. The first waves are for learning, so that somebody without a single gift
    // lasts about five minutes; the further the gifts carry a match, the more dangerous it becomes.
    // The drill, against which the older checks were timed, keeps the plain strength of the wave.
    const int calmWaves=8;
    int Late=>Max(0,wave-calmWaves);
    float Toughness=>drill?1:Min(1,.25f+.015f*(wave-1))*(1+.2f*Late)*Pow(.84f,wave-1); // of a soldier's health; each wave brings more of them as well
    float Fury=>drill?1:Min(1,.2f+.015f*(wave-1))*(1+.2f*Late);       // of every blow at the gate
    float Pause=>drill?2.2f:Raid?Max(1.1f,3.6f-.14f*wave):Max(.9f,2.2f-.12f*Late)/Min(Wealth,1.5f); // seconds between two rows of soldiers
    void Strike(float amount)=>Strike(RoundToInt(amount));
    // Shields stop arrows, not musket balls.
    float Ward(Fighter e)=>tier>=11?1:e.kind.ward;
    // What one arrow or burst does. A drone falls to the second one at the latest, whatever the wave.
    int Hurt(Fighter e,int damage)=>e.air?Max(damage,(e.total+1)/2):RoundToInt(damage*Ward(e));
    Vector3 GateFront=>Frame.At(570,1221)+Vector3.up*1.35f;

    // The standard goes to the next man on foot; drones carry nothing.
    void PassFlag(){
        var next=army.Find(e=>!e.air&&!e.kind.great);
        if(next==null||!bearer.flag){bearer=null;return;}
        var flag=bearer.flag;bearer.flag=null;
        bearer=next.a;bearer.flag=flag;
        flag.SetParent(bearer.root,false);
    }

    // Riflemen and crossbowmen stuck in the queue shoot over the men in front of them.
    void Aim(Fighter e,float stride){
        if(stride!=0||e.t<route.length-17||mode!=Mode.March){
            // Everyone starts at his own moment, so that they never fire as one.
            if(e.shot<=0||e.shot>.64f)e.shot=-Repeat(e.number*.77f,2.2f);
            else e.shot+=dt;
            return;
        }
        float was=e.shot;e.shot+=dt;
        if(was<.32f&&e.shot>=.32f){
            var from=e.a.Muzzle;var to=GateFront+new Vector3(1.9f*Sin(e.number*2.4f),.8f*Sin(e.number*1.7f),0);
            shotsFired++;
            if(e.kind.crossbow){
                bombs.Add(new Bomb{root=TakeProj("Bolt"),from=from,to=to,born=clock,power=Blow(e)*.07f,bolt=true});
                Play(AudioCue.BowRelease,.45f);return;
            }
            wake??=new EagleEffects();wake.Shot(from,to,clock,false,ReducedMotion);
            Puff(from,(to-from).normalized*1.2f+Vector3.up*.9f,.8f);Puff(to,Vector3.up*.7f+Vector3.back,.9f);
            Play(e.boss?AudioCue.Burst:AudioCue.Revolver,.3f);
            Wound(RoundToInt(Blow(e)*.07f));
        }
        if(e.shot>3.4f)e.shot=0;
    }

    // ---- Drones -------------------------------------------------------------------------------
    // They come like rockets, in triangles of five behind a big one: over the fields in wild curves, down to where a
    // lance, a sword and the hound reach them, up once more, and from there straight into the doors. The way does not
    // follow the road; t only says how far along it a drone is, like that of a soldier.
    const int wedge=5;
    const float rankGap=2.5f,wingGap=2.35f,gateGap=1f; // metres between the ranks, and across: in flight, at the doors
    const float diveFrom=.74f;                         // the part of the way after which they dive
    static int Rank(Fighter e)=>(e.number%wedge+1)/2;
    static int Side(Fighter e)=>e.number%wedge==0?0:e.number%2==e.number/wedge%2?-1:1;
    float Along(float t)=>(t-4.9f)/(route.length-5.8f);
    // The way of a whole triangle. Every one flies another.
    Vector3 Course(int flock,float t){
        float u=Along(t),left=1-u;
        float swing=(flock%2==0?1:-1)*(4.2f+1.6f*Sin(flock*2.4f))*SmoothStep(0,1,left/.34f);
        float x=GateFront.x+2.4f*Clamp01(left*1.6f)+swing*Sin(2*PI*(1.3f+.2f*Sin(flock*1.7f))*u+flock*.9f);
        float y=4.3f+1.5f*Sin(2*PI*1.7f*u+flock*1.3f)+3.6f*SmoothStep(0,1,InverseLerp(.45f,diveFrom,u));
        y=Lerp(y,1.5f,Pow(InverseLerp(diveFrom,1,u),1.35f));
        return new Vector3(x,y,Lerp(-47,-.7f,Min(u,1))+Min(0,u)*46);
    }
    Vector3 Bearing(int flock,float t){var way=Course(flock,t+.5f)-Course(flock,t-.5f);way.y=0;return way.normalized;}
    Vector3 Airway(Fighter e,float t){
        int flock=e.number/wedge;float u=Along(t);
        var across=Vector3.Cross(Vector3.up,Bearing(flock,t));
        // Closer together at the doors, and none of them holds quite still.
        float wide=Side(e)*Rank(e)*Lerp(wingGap,gateGap,SmoothStep(0,1,InverseLerp(diveFrom,1,u))),loose=1-Clamp01(u);
        return Course(flock,t)+across*(wide+.32f*loose*Sin(clock*5.3f+e.phase))+Vector3.up*(.26f*loose*Sin(clock*6.7f+e.phase*2));
    }
    Vector3 Heading(Fighter e)=>Bearing(e.number/wedge,e.t);
    // The flame of the engine and the smoke it leaves along the way, for every picture.
    static readonly Color engineGlow=new(1,.55f,.16f,.7f),engineSmoke=new(.80f,.80f,.82f,.34f);
    const int trail=15;
    // The flash in the middle of an explosion.
    readonly List<(Vector3 at,float size,float born)> flashes=new();
    const float flashTime=.32f;
    void Flashes(){
        flashes.RemoveAll(f=>clock-f.born>flashTime||clock<f.born);
        foreach(var f in flashes){
            float u=(clock-f.born)/flashTime,r=(.7f+1.5f*Sqrt(u))*f.size,left=1-u;
            world.Spark(f.at,r,r,Valley.Hot(1,.60f-.25f*u,.20f-.12f*u,(ReducedMotion?.35f:.75f)*left*left));
        }
    }
    void Engines(){
        foreach(var e in army)if(e.air){
            float s=e.a.root.localScale.x,burn=Along(e.t)>diveFrom?1.5f:1;
            for(int k=trail-1;k>=0;k--){
                var at=Airway(e,e.t-1.4f*s-.27f*k*burn);
                if(k<5){float r=(.36f-.05f*k)*s*burn;var ink=k<2?Valley.Hot(1,.55f,.16f,engineGlow.a):engineGlow;ink.a*=1-.14f*k;world.Spark(at,r,r,ink);}
                else{float r=(.16f+.034f*k)*s;var ink=engineSmoke;ink.a*=1-(k-5f)/(trail-5);world.Spark(at,r,r,ink);}
            }
        }
    }
    void Sight(Fighter e){
        if(Rank(e)==0)Play(AudioCue.Drone,.9f); // one sound for each triangle
        if(!dronesSeen&&mode==Mode.March)HudNotice("Dronë në qiell!",true,2.4f);
        dronesSeen=true;
    }
    // Along their way and into the gate, where they blow themselves up.
    void Fly(Fighter e,float speed){
        // A plane cannot be pushed back: a hit only holds it up for a moment.
        if(e.recoil>0){e.recoil-=dt;speed*=.6f;}
        speed*=1+1.1f*SmoothStep(0,1,InverseLerp(diveFrom,.9f,Along(e.t)));
        e.t+=speed*dt;e.hit=Max(0,e.hit-dt);Locate(e);
        if(e.t>=route.length-.9f)e.spent=true;
    }
    // Nose along the way, wings into the turn.
    void Steer(Fighter e){
        int flock=e.number/wedge;
        var way=Course(flock,e.t+.5f)-Course(flock,e.t-.5f);
        e.a.dive=-Atan2(way.y,Sqrt(way.x*way.x+way.z*way.z))*Rad2Deg;
        e.a.bank=Clamp(-2.4f*Vector3.SignedAngle(Bearing(flock,e.t-1),Bearing(flock,e.t+1),Vector3.up),-58,58);
    }
    void CrashDrones(){
        for(int i=army.Count-1;i>=0;i--){
            var e=army[i];if(!e.spent)continue;
            army.RemoveAt(i);e.hp=0; // arrows in flight lose their target
            Blast(e.position,.8f*e.kind.size);Destroy(e.a.root.gameObject);
            dronesCrashed++;Strike(Blow(e));
        }
    }
    void Wreck(Fighter e){
        var t=e.a.root;t.GetChild(0).gameObject.SetActive(false);
        var way=Heading(e);
        falling.Add(new Fallen{root=t,start=t.position,direction=(way+Vector3.right*(e.number%2==0?.6f:-.6f)).normalized,
            facing=t.rotation,time=clock,scale=t.localScale.x,wreck=true,
            ground=Max(0,world.Ground(t.position.x+way.x*3,t.position.z+way.z*3))});
        Blast(e.position,.6f);
    }
    static readonly Color flame=new(1,.55f,.18f),soot=new(.30f,.28f,.28f);
    void Blast(Vector3 at,float size=1){
        for(int j=0;j<12;j++){
            var way=new Vector3(Sin(j*2.4f),.35f+.8f*Abs(Cos(j*1.7f)),Cos(j*2.4f));
            Puff(at,way*(3.4f*size),(j<6?2.1f:2.7f)*size,j<6?flame:soot);
        }
        flashes.Add((at,size,clock));
        Scatter(at);world.Scorch(at,1.5f*size);
        wake??=new EagleEffects();wake.Burst(at,clock);
        Play(AudioCue.ThunderSlam,.4f*size);
    }
    // What flies at the gate: the bombs of the siege tower and the bolts of the crossbows.
    struct Bomb {public Transform root;public Vector3 from,to;public float born,power;public bool bolt;}
    readonly List<Bomb> bombs=new();
    const float bombFall=.62f,boltFlight=.30f;
    void UpdateBombs(){
        for(int i=bombs.Count-1;i>=0;i--){
            var b=bombs[i];float u=(clock-b.born)/(b.bolt?boltFlight:bombFall);
            var to=b.to;
            if(b.bolt){
                b.root.position=Vector3.Lerp(b.from,to,u)+Vector3.up*(.5f*Sin(PI*Clamp01(u)));
                b.root.rotation=Quaternion.LookRotation(to-b.from+Vector3.up*(1.6f*Cos(PI*Clamp01(u))));
                b.root.localScale=Vector3.one*1.5f;
                if(u<1)continue;
                bombs.RemoveAt(i);PoolProj(b.root,true);
                Puff(to,Vector3.up*.7f+Vector3.back,.6f);Wound(RoundToInt(b.power));
                continue;
            }
            b.root.position=new Vector3(Lerp(b.from.x,to.x,u),Lerp(b.from.y,to.y,u*u),Lerp(b.from.z,to.z,u));
            b.root.rotation=Quaternion.Euler(-65*Clamp01(u),0,0);
            b.root.localScale=Vector3.one*1.6f;
            if(u<1)continue;
            bombs.RemoveAt(i);PoolProj(b.root,false);
            Blast(to,.8f);Strike(b.power);
        }
    }
    // Pool bolts and drone bombs to avoid mid-battle GameObject churn.
    readonly Stack<Transform> boltPool=new(),bombPool=new();
    Transform TakeProj(string name){
        var pool=name=="Bolt"?boltPool:bombPool;
        while(pool.Count>0){var t=pool.Pop();if(t){t.gameObject.SetActive(true);return t;}}
        return world.Part(name,null);
    }
    void PoolProj(Transform t,bool bolt){
        if(!t)return;t.gameObject.SetActive(false);
        var pool=bolt?boltPool:bombPool;
        if(pool.Count<32)pool.Push(t);else Destroy(t.gameObject);
    }
    void ClearBombs(){foreach(var b in bombs)PoolProj(b.root,b.bolt);bombs.Clear();}

    // ---- Review -------------------------------------------------------------------------------
    // -armies: every army in turn at a defended gate and then an air raid, two pictures each in Review/Armies,
    // and a check that the kinds, the commanders, the rifles and the drones all do their work.
    int shotsFired,dronesCrashed;
    IEnumerator ArmyReview(){
        var folder=Path.Combine(review,"Armies");Directory.CreateDirectory(folder);review=folder;
        for(int k=0;k<=Legions.Length;k++){
            StartPlay();
            // A turn of this army with its commander, late enough to hurt the gate.
            bool raid=k==Legions.Length;
            wave=raid?raidEvery:k+1;while(!raid&&(wave<9||!Commander))wave+=Legions.Length;
            string title=raid?"Drones":Legions[k].flag;
            wave--;Begin();tier=6;hp=maxHp=limits[tier]*4;
            var seen=new HashSet<string>();int start=hp;
            for(int i=0;i<21&&reserve>0;i++)Spawn(30-3.3f*(i/3));
            int tested=wave,gateFrame=raid?120:200;
            for(frame=0;frame<420;frame++){
                if(wave==tested)foreach(var e in army)seen.Add(e.kind.role);
                if(frame==40||frame==gateFrame){yield return new WaitForEndOfFrame();Shot(title+(frame==40?"March":"Gate"));}
                else yield return null;
            }
            bool whole=raid?seen.SetEquals(new[]{"Shahed","HeavyShahed"}):seen.Contains(Host.officer.role)&&!seen.Contains("Shahed")&&Array.TrueForAll(Host.ranks,r=>seen.Contains(r.role));
            Debug.Log($"Army {Attackers(tested)}: wave {tested}, {string.Join(" ",seen)}, gate lost {start-hp}");
            if(!whole||hp>=start)Debug.LogError("Army regression "+Attackers(tested));
        }
        Debug.Log($"Army review complete: {shotsFired} shots, {dronesCrashed} drones crashed");
        if(shotsFired==0||dronesCrashed==0)Debug.LogError("Army weapons regression");
        Application.Quit();
    }
}
