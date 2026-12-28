using UnityEngine;
using static UnityEngine.Mathf;
using System.Collections.Generic;

public partial class Siege{
    Font body,title;
    Texture2D disc,navy,red,metal,green,veil,haze,veilBand;
    GUIStyle label,input;
    float scale;
    static Color Hex(string str){ColorUtility.TryParseHtmlString("#"+str,out var c);return c;}
    static readonly Color gold=Hex("E6BC7E"),cream=Hex("FFF4E2"),dim=Hex("E0D2BD"),deep=Hex("19161C"),dark=Hex("2A2126"),white=Color.white;
    Texture2D Ramp(string a,string b){
        var t=new Texture2D(1,64);t.wrapMode=TextureWrapMode.Clamp;
        for(int i=0;i<64;i++)t.SetPixel(0,i,Color.Lerp(Hex(b),Hex(a),i/63f));t.Apply();return t;
    }
    // HUD feedback state. The HUD clock follows capture/smoke at 30 fps and freezes when paused.
    bool reducedMotion;
    public bool ReducedMotion{
        get=>reducedMotion;
        set{
            if(reducedMotion==value)return;
            reducedMotion=value;hudHitAt=-999f;hudHealAt=-999f;
        }
    }
    bool HudStaged=>capture&&Time.timeScale<=0f;
    float hudNow,hudFlash,hudHealFlash;
    int hudMotionFrame=-1;
    float hudHitAt=-999f,hudHealAt=-999f,hudHitPower=1f;
    float hudBar=1f,hudGhost=1f,hudGhostHold;
    int hudSeenHp=-1,hudSeenMax=-1,hudHookTo=int.MinValue;
    bool hudHookSet;
    float hudPointsShown;int hudSeenPoints=-1;
    float hudBannerAt=-999f,hudBannerEnd=-999f;int hudBannerWave;bool hudBannerBoss;string hudBannerArmy="";
    float hudNoticeAt=-999f,hudNoticeEnd=-999f;string hudNoticeText="";bool hudNoticeAlarm,hudNoticeFell;
    float hudRewardAt=-999f,hudRewardEnd=-999f;string hudRewardText="";
    string hudLegacyText="";float hudLegacyAt=-999f,hudLegacyEnd=-999f,hudLegacyUntil=-999f;
    string hudStripKey="",hudStripText="";int hudStripStyle;float hudStripAt=-999f,hudStripEnd=float.PositiveInfinity;bool hudStripEvent;
    // Event hooks for Siege.cs. If a hook is never wired, the HUD still polls hp, Pikë and Say().
    public void HudGateHit(int oldHp,int newHp){
        float now=hudNow,max=Max(1,maxHp);
        float oldR=Clamp01((float)oldHp/max),newR=Clamp01((float)newHp/max);
        // Only wait for a change the HUD has not observed yet; a late hook still flashes.
        hudHookTo=newHp;hudHookSet=hp!=newHp||hudSeenHp!=newHp;
        if(newHp<oldHp){
            hudGhost=Max(hudGhost,oldR);
            hudGhostHold=ReducedMotion?.20f:.42f;
            hudHitAt=now;
            hudHitPower=Clamp01(.55f+(oldHp-newHp)/max*2.2f);
            hudHealAt=-999f;
        }else if(newHp>oldHp){
            hudGhost=Max(hudGhost,newR);hudGhostHold=0f;
            hudHealAt=now;hudHitAt=-999f;
        }
    }
    public void HudWaveBanner(int wave,string army,bool boss=false,float seconds=0f){
        float now=hudNow;
        hudBannerAt=now;hudBannerEnd=now+(seconds>0f?seconds:boss?3.2f:2.8f);
        hudBannerWave=wave;hudBannerBoss=boss;hudBannerArmy=army;
    }
    public void HudNotice(string text,bool alarm=false,float seconds=2.8f){
        if(string.IsNullOrEmpty(text))return;
        float now=hudNow;
        hudNoticeAt=now;hudNoticeEnd=now+Max(.4f,seconds);hudNoticeText=text;hudNoticeAlarm=alarm;hudNoticeFell=false;
    }
    public void HudReward(string text,float seconds=3f){
        if(string.IsNullOrEmpty(text))return;
        float now=hudNow;
        hudRewardAt=now;hudRewardEnd=now+Max(.4f,seconds);
        hudRewardText=text.StartsWith("Shpërblim")||text.StartsWith("Shperblim")?text:"Shpërblim · "+text;
    }
    void InitHud(){
        body=Resources.Load<Font>("NotoSans-Bold");title=Resources.Load<Font>("Almendra-Bold");
        disc=new Texture2D(128,128);disc.wrapMode=TextureWrapMode.Clamp;
        for(int i=0;i<128*128;i++){
            float dx=i%128-63.5f,dy=i/128-63.5f;
            disc.SetPixel(i%128,i/128,new Color(1,1,1,Clamp01(63-Sqrt(dx*dx+dy*dy))));
        }
        disc.Apply();
        navy=Ramp("253640","172631");red=Ramp("A83A34","6B2327");metal=Ramp("F1D5A0","AE7C45");PrepareBattleHud();
        veil=Ramp("08132300","10121CFD");haze=Ramp("0517268C","09182900");veilBand=Texture2D.whiteTexture;
        // Capture and smoke runs stay deterministic; the pause toggle persists for real play.
        ReducedMotion=!capture&&!smoke&&PlayerPrefs.GetInt("ReducedMotion",0)==1;
    }
    void Fill(float x,float y,float w,float h,Color c,Texture tex=null){
        if(w<=0||h<=0||Event.current.type!=EventType.Repaint)return;
        GUI.color=c;GUI.DrawTexture(new Rect(x,y,w,h),tex?tex:Texture2D.whiteTexture);GUI.color=white;
    }
    void Line(Vector2 a,Vector2 b,float w,Color c){
        var m=GUI.matrix;
        GUI.matrix=m*Matrix4x4.TRS(a,Quaternion.Euler(0,0,Atan2(b.y-a.y,b.x-a.x)*Rad2Deg),Vector3.one)*Matrix4x4.Translate(-a);
        Fill(a.x,a.y-w*.5f,Vector2.Distance(a,b),w,c);
        GUI.matrix=m;
    }
    void Gem(float x,float y,float w,Color c){
        var m=GUI.matrix;GUI.matrix=m*Matrix4x4.TRS(new(x,y,0),Quaternion.Euler(0,0,45),Vector3.one)*Matrix4x4.Translate(new(-x,-y,0));Fill(x-w/2,y-w/2,w,w,c);GUI.matrix=m;
    }
    // How wide a text is, measured once.
    readonly Dictionary<(string,int,bool),float> widths=new();
    readonly GUIContent words=new();
    float Wide(string s,int size,bool serif){
        if(widths.TryGetValue((s,size,serif),out float w))return w;
        if(widths.Count>600)widths.Clear();
        return widths[(s,size,serif)]=label.CalcSize(words).x;
    }
    void Text(float x,float y,float w,float h,string s,float size,Color c,int align=0,bool serif=false){
        if(Event.current.type!=EventType.Repaint)return;
        words.text=s;
        label.font=serif?title:body;label.fontSize=RoundToInt(size);
        label.alignment=align==0?TextAnchor.MiddleCenter:align<0?TextAnchor.MiddleLeft:TextAnchor.MiddleRight;
        label.normal.textColor=c;
        float width=Wide(s,label.fontSize,serif);
        if(width>w)label.fontSize=FloorToInt(size*w/width);
        GUI.Label(new Rect(x,y,w,h),words,label);
    }
    void Panel(float x,float y,float w,float h,Texture2D tex=null){
        Fill(x-3,y+4,w+6,h+4,new Color(.044f,.028f,.04f,.64f));
        Fill(x,y,w,h,white,metal);Fill(x+3,y+3,w-6,h-6,deep);Fill(x+6,y+6,w-12,h-12,white,tex?tex:navy);
        foreach(int s in new[]{-1,1})foreach(int t in new[]{-1,1})Gem(x+w*.5f+s*(w*.5f-6),y+h*.5f+t*(h*.5f-6),7,gold);
    }
    static readonly Color[] houses={Hex("C8272B"),Hex("2C5670"),Hex("2C6762"),Hex("665077")};
    void Crest(int id,float x,float y,float r,bool active){
        var trim=active?Hex("FFE4A3"):Hex("98794E");
        var ink=active?cream:dim;
        Fill(x-r-5,y-r-5,2*r+10,2*r+10,Hex("08121F"),disc);
        Fill(x-r,y-r,2*r,2*r,trim,disc);
        Fill(x-r*.925f,y-r*.925f,1.85f*r,1.85f*r,houses[id],disc);
        Vector2 P(float a,float b)=>new Vector2(x+a*r,y+b*r);
        void Stroke(float a,float b,float c,float d,float w=.102f)=>Line(P(a,b),P(c,d),r*w,ink);
        if(id==0){
            // Black on red, as on the flag.
            float w=.84f*r;Fill(x-w,y-w,2*w,2*w,Hex(active?"150C10":"2A1A1C"),Emblem.Eagle);
        }else if(id==1){
            for(int s=-1;s<=1;s+=2){
                Stroke(s*.43f,-.491f,-s*.464f,.539f);
                Stroke(-s*.461f,.184f,-s*.149f,.444f);
                Gem(x+s*.43f*r,y-.49f*r,.154f*r,ink);
            }
        }else if(id==2){
            for(int j=0;j<8;j++){
                float a=j*PI/4;
                Stroke(.35f*Cos(a),.35f*Sin(a),.64f*Cos(a),.64f*Sin(a),.09f);
            }
            Fill(x-r*.245f,y-r*.245f,r*.49f,r*.49f,ink,disc);
        }else{
            Fill(x-.58f*r,y-.064f*r,1.16f*r,.5f*r,ink);
            for(int s=-1;s<=1;s++)Fill(x+(s*.443f-.138f)*r,y-r*(s==0?.533f:.354f),.276f*r,.5f*r,ink);
            Fill(x-.13f*r,y+.092f*r,.26f*r,.378f*r,houses[id]);
        }
    }
    bool Tap(float x,float y,float w,float h)=>GUI.Button(new Rect(x,y,w,h),GUIContent.none,GUIStyle.none);
    void Lobby(){
        Fill(0,0,1080,510,white,haze);
        Fill(0,1268,1080,650,white,veil);
        Fill(0,1918,1080,2,Hex("081323"));
        Line(new(302,109),new(482,109),3,gold);
        Line(new(598,109),new(778,109),3,gold);
        Gem(302,109,9,gold);Gem(778,109,9,gold);
        Crest(portrait,540,109,46,true);
        Text(37,144,1006,177,"MBRO KRUJËN",118,Hex("0B0A0C"),0,true);
        Text(37,139,1006,177,"MBRO KRUJËN",118,Hex("F6DFB0"),0,true);
        Fill(88,1526,904,2,Hex("D7BB8599"));
        Text(94,1541,430,43,"STEMA",26,gold,-1);
        Text(591,1541,401,43,"EMRI YT",26,gold,-1);
        for(int i=0;i<4;i++){
            float x=140+i*115;
            Crest(i,x,1646,i==portrait?51:43,i==portrait);
            if(Tap(x-55,1589,110,112)){portrait=i;Play(AudioCue.UiClick,.8f);}
        }
        Fill(592,1598,394,96,Hex("081321BE"));Fill(592,1692,394,3,gold);
        input.fontSize=42;
        user=GUI.TextField(new Rect(608,1598,359,92),user,12,input);
        GameChoice();ContinueButton();
        Panel(90,1748,900,115,CanContinue?null:red);
        Text(203,1745,674,115,CanContinue?"Ndeshje e re":"Fillo mbrojtjen",62,cream,0,true);
        for(int s=-1;s<=1;s+=2){
            Fill(s<0?146:813,1804,122,2,gold);
            Gem(540+s*271,1804,11,gold);
        }
        if(Tap(90,1748,900,115))StartPlay();
    }
    void Bar(float x,float y,float w,float h,float ratio,Texture2D texture){
        Fill(x,y,w,h,Hex("74543B"));Fill(x+2,y+2,w-4,h-4,deep);
        Fill(x+4,y+4,(w-8)*Clamp01(ratio),h-8,white,texture);
    }
    void Overlay(){
        Rect box=BattleLayout.Menu;
        Fill(box.x,box.y,box.width,box.height,white,menuPlate);
        Fill(48,215,87,87,white,gateBadge);
        Text(153,198,510,69,paused?"Pauzë":mode==Mode.Victory?"Kështjella fitoi":"Porta ra",53,cream,-1,true);
        if(paused){
            Text(153,267,518,48,rested?"2 minuta pa lojtar: kliko Vazhdo":studio?"Shenjo ushtarët dhe mbaj shtypur":"Mbaj shtypur murin ose tastin Space",28,quiet,-1);
            if(studio)CameraPlace();
            Rect resume=BattleLayout.PauseToggles[0],voice=BattleLayout.PauseToggles[1],motion=BattleLayout.PauseToggles[2];
            Panel(resume.x,resume.y,resume.width,resume.height,red);
            Text(resume.x,resume.y-2,resume.width,resume.height,"Vazhdo",34,cream);
            if(Tap(resume.x,resume.y,resume.width,resume.height)){paused=false;audio.Pause(false);}
            Panel(voice.x,voice.y,voice.width,voice.height);
            Text(voice.x,voice.y-2,voice.width,voice.height,mute?"Aktivizo zërin":"Fik zërin",28,gold);
            if(Tap(voice.x,voice.y,voice.width,voice.height))Mute();
            Panel(motion.x,motion.y,motion.width,motion.height);
            Text(motion.x,motion.y+10,motion.width,28,"LËVIZJA",18,gold);
            Text(motion.x,motion.y+36,motion.width,44,ReducedMotion?"E reduktuar":"Normale",28,ReducedMotion?cream:quiet);
            if(ReducedMotion)Fill(motion.x+24,motion.y+motion.height-11,motion.width-48,2,gold);
            if(Tap(motion.x,motion.y,motion.width,motion.height)){
                ReducedMotion=!ReducedMotion;
                if(!capture&&!smoke){PlayerPrefs.SetInt("ReducedMotion",ReducedMotion?1:0);PlayerPrefs.Save();}
            }
        }else{
            Text(153,269,525,48,"Sulme të përballuara  "+(mode==Mode.Victory?wave:wave-1)+"    ·    Rekordi  "+record,29,gold,-1);
            Ranks(347);
            Fill(408,354,2,110,Hex("FFE5A856"));
            Text(420,352,264,44,studio?"Menuja hapet pas":"Loja rifillon pas",31,cream);
            Text(420,394,264,76,CeilToInt(timer)+" s",64,gold);
        }
    }
    void UpdateHudMotion(float dt){
        float now=hudNow;
        float life=Clamp01((float)hp/Max(1,maxHp));
        if(hudSeenHp<0||hudSeenMax<0){
            hudSeenHp=hp;hudSeenMax=maxHp;hudBar=life;hudGhost=life;hudGhostHold=0f;
        }else if(hp!=hudSeenHp||maxHp!=hudSeenMax){
            float oldLife=hudSeenMax>0?Clamp01((float)hudSeenHp/hudSeenMax):life;
            bool hooked=hudHookSet&&hp==hudHookTo;
            if(!hooked){
                // Polling fallback: keep the number honest and still show what was just lost.
                hudBar=life;
                if(life<oldLife-.0005f){
                    if(HudStaged)hudGhost=life;
                    else{
                        hudGhost=Max(hudGhost,oldLife);
                        hudGhostHold=ReducedMotion?.20f:.42f;
                        hudHitAt=now;
                        hudHitPower=Clamp01(.55f+(oldLife-life)*1.8f);
                        hudHealAt=-999f;
                    }
                }else if(life>oldLife+.0005f){
                    hudGhost=Max(hudGhost,life);hudHealAt=now;hudHitAt=-999f;
                }
            }
            hudSeenHp=hp;hudSeenMax=maxHp;hudHookSet=false;
        }
        if(ReducedMotion){
            hudBar=life;
            if(hudGhost<life)hudGhost=life;
        }else{
            hudBar=hudBar<life?Min(life,hudBar+dt*2.4f):Max(life,hudBar-dt*2.8f);
        }
        if(hudGhostHold>0f)hudGhostHold=Max(0f,hudGhostHold-dt);
        else hudGhost=MoveTowards(hudGhost,life,dt*(ReducedMotion?3.2f:1.7f));
        hudGhost=Clamp01(Max(hudGhost,hudBar));
        float hitAge=now-hudHitAt;
        hudFlash=hitAge>=0f&&hitAge<.36f?Clamp01(1f-hitAge/.36f)*hudHitPower*(ReducedMotion?.35f:1f):0f;
        float healAge=now-hudHealAt;
        hudHealFlash=healAge>=0f&&healAge<.45f?Clamp01(1f-healAge/.45f)*(ReducedMotion?.25f:1f):0f;
        if(hudSeenPoints<0||points<hudSeenPoints||points/2500!=hudSeenPoints/2500||ReducedMotion){
            hudPointsShown=points;
        }else if(points!=hudSeenPoints){
            hudPointsShown=Lerp(hudPointsShown,points,1f-Exp(-12f*dt));
            if(Abs(points-hudPointsShown)<.6f)hudPointsShown=points;
        }
        hudSeenPoints=points;
        UpdateHudStrip(now,life);
    }
    void UpdateHudStrip(float now,float life){
        float exitDur=ReducedMotion?.10f:.22f;
        bool danger=life<=.25f;
        if(!string.IsNullOrEmpty(notice)&&noticeUntil>clock){
            if(notice!=hudLegacyText||noticeUntil>hudLegacyUntil+.001f)hudLegacyAt=now;
            hudLegacyText=notice;hudLegacyUntil=noticeUntil;
            hudLegacyEnd=now+Max(0f,noticeUntil-clock);
        }
        bool legacy=!string.IsNullOrEmpty(notice)&&noticeUntil>clock;
        string key=null,text="";int style=HudNoteInfo;float end=float.PositiveInfinity;bool isEvent=false,urgent=false;
        if(mode==Mode.Stand){
            key="stand";style=HudNoteAlarm;
            text=StandText;
        }else if(mode==Mode.Interval&&snipers.Count>0){
            // Nothing is written while they aim. During the kill cam the name stands large in its place, see KillCard.
            if(flight==null&&(sniperAims==0||sniperWho.Length>0)){key="snipers"+sniperKills+sniperWho;text=SniperText;}
            else hudStripEnd=Min(hudStripEnd,now); // and what still stands there from the wave goes
        }else if(mode==Mode.Interval){
            key="interval";style=danger?HudNoteAlarm:HudNoteInfo;
            text="Sulmi "+(wave+1)+" · "+Attackers(wave+1)+" · "+CeilToInt(timer)+" s";
        }else if(mode==Mode.March){
            float best=float.NegativeInfinity;
            if(now<hudBannerEnd){
                float score=hudBannerAt*100f+(hudBannerBoss?3f:1f);
                if(score>best){
                    best=score;key="wave:"+hudBannerAt.ToString("R");
                    text="Sulmi "+hudBannerWave+" · "+hudBannerArmy;
                    style=hudBannerBoss?HudNoteBoss:HudNoteWave;end=hudBannerEnd;
                    isEvent=true;urgent=hudBannerBoss;
                }
            }
            if(now<hudNoticeEnd){
                float score=hudNoticeAt*100f+(hudNoticeAlarm?4f:0f);
                if(score>best){
                    best=score;key="notice:"+hudNoticeAt.ToString("R");
                    text=hudNoticeText;style=hudNoticeAlarm?HudNoteAlarm:hudNoticeFell?HudNoteFell:HudNoteInfo;end=hudNoticeEnd;
                    isEvent=true;urgent=hudNoticeAlarm;
                }
            }
            if(now<hudRewardEnd){
                float score=hudRewardAt*100f+2f;
                if(score>best){
                    best=score;key="reward:"+hudRewardAt.ToString("R");
                    text=hudRewardText;style=HudNoteReward;end=hudRewardEnd;
                    isEvent=true;urgent=false;
                }
            }
            // Let an ending banner finish its exit before a persistent message takes over.
            bool exitingEvent=key==null&&hudStripEvent&&hudStripKey.Length>0&&now>=hudStripEnd&&now<hudStripEnd+exitDur;
            // Low gate health outranks routine banners and rewards; alarm and boss warnings outrank it.
            if(HudStaged&&danger){
                key="danger";text="Porta në rrezik!";style=HudNoteAlarm;end=float.PositiveInfinity;isEvent=false;
            }else if(danger&&(key==null||!urgent)){
                if(!exitingEvent){key="danger";text="Porta në rrezik!";style=HudNoteAlarm;end=float.PositiveInfinity;isEvent=false;}
            }else if(key==null&&legacy&&!exitingEvent){
                key="legacy:"+hudLegacyAt.ToString("R");
                text=hudLegacyText;
                style=hudLegacyText.Contains("KOMANDANT")||hudLegacyText.Contains("rrezik")?HudNoteAlarm:HudNoteInfo;
                end=hudLegacyEnd;
            }
        }
        // Let a timed banner finish its exit before falling back to a persistent message.
        bool keep=hudStripEvent&&hudStripKey.Length>0&&now<hudStripEnd+exitDur;
        if(key!=null){
            if(key!=hudStripKey){
                hudStripKey=key;hudStripText=text;hudStripStyle=style;hudStripAt=now;hudStripEnd=end;hudStripEvent=isEvent;
            }else{
                hudStripText=text;hudStripStyle=style;hudStripEnd=end;hudStripEvent=isEvent;
            }
        }else if(!keep&&hudStripKey.Length>0){
            if(float.IsPositiveInfinity(hudStripEnd))hudStripEnd=now;
            if(now>=hudStripEnd+exitDur){hudStripKey="";hudStripEvent=false;}
        }
    }
    // The damage that is told: at most three numbers at once, and never one on a name.
    const int mostPops=3;
    const float popTime=.8f,popAdd=.45f,popRise=30;
    const int popSize=30,sweepSize=34;
    // id -1 is a whole sweep of the sword. Blows on the same enemy add up in one number; when three are up,
    // further damage joins the youngest, so that none is lost.
    void Tell(int id,Vector3 point,int amount){
        var p=pops.Find(o=>o.id==id&&clock-o.at<popAdd);
        if(p==null&&pops.Count>=mostPops){if(id==-1)pops.RemoveAt(0);else p=pops[^1];}
        if(p!=null)p.damage+=amount;
        else pops.Add(new Pop{id=id,point=point,at=clock,damage=amount});
    }
    // Where a number may stand, from the crown of the enemy: how far to the side, and how far down.
    static readonly (float side,float down)[] spots={(0,-58),(54,12),(-54,12),(54,74),(-54,74),(0,120),(54,136),(-54,136),
        (120,-10),(-120,-10),(120,60),(-120,60),(0,185),(120,130),(-120,130),(190,30),(-190,30),(190,100),(-190,100),(260,60),(-260,60)};
    readonly List<Rect> damageLabels=new(),taken=new();
    void Numbers(){
        damageLabels.Clear();if(pops.Count==0)return;
        taken.Clear();
        foreach(var row in tags)if(row!=null)foreach(var t in row)if(t.alpha>.01f)taken.Add(t.box);
        foreach(var (_,box) in big)taken.Add(box);
        taken.Add(PanelNow);if(NoticeUp)taken.Add(BattleLayout.Notice);if(GiftUp)taken.Add(BattleLayout.Gift);
        // The red arrows of the three who are nearest to the gate.
        foreach(var e in leaders)if(e.hp>0){var at=OnScreen(e.crown);float k=Nearness(e.crown);taken.Add(new Rect(at.x-46*k,at.y-50*k,92*k,64*k));}
        var clear=BattleLayout.Clear;
        foreach(var p in pops){
            float t=(clock-p.at)/popTime;if(t>1)continue;
            bool sweep=p.id==-1;
            string number=p.damage.ToString();
            int size=sweep?sweepSize:popSize;
            float wide=number.Length*size*.62f+10,high=size+8;
            var from=OnScreen(p.point);if(from.y<-60)continue;
            // Over the enemy, or beside him, or in front of him: the first place that is free all the way up.
            bool Free(int spot,out Rect box){
                var (side,down)=spots[spot];
                float x=side==0?0:side+Sign(side)*wide/2;
                box=new Rect(Clamp(from.x+x,clear.xMin+wide/2,clear.xMax-wide/2)-wide/2,from.y+down-high,wide,high);
                var way=new Rect(box.x,box.y-popRise,wide,high+popRise);
                if(way.yMin<clear.yMin||way.yMax>1900)return false; // the road goes on under the chat
                foreach(var r in taken)if(way.Overlaps(r))return false;
                foreach(var r in damageLabels)if(way.Overlaps(r))return false;
                return true;
            }
            if(p.spot<0||!Free(p.spot,out var box)){
                int spot=0;while(!Free(spot,out box))if(++spot==spots.Length)break;
                if(spot==spots.Length)continue; // no room: rather no number than one on a name
                p.spot=spot;
            }
            damageLabels.Add(new Rect(box.x,box.y-popRise,wide,high+popRise));
            float y=box.y-popRise*(1-(1-t)*(1-t)),alpha=Clamp01((1-t)*4);
            var ink=sweep?gold:cream;ink.a=alpha;var edge=deep;edge.a=alpha;
            Text(box.x+2,y+3,wide,high,number,size,edge);
            Text(box.x-1,y-1,wide,high,number,size,edge);
            Text(box.x,y,wide,high,number,size,ink);
        }
    }
    void Effects(){
        ChargeEffects();
        if(Event.current.type==EventType.Repaint)Numbers();
        foreach(var e in army)if(e.boss||e.hp<e.total){
            if(e.kind.great)continue; // it has a bar of its own
            var pt=OnScreen(e.crown);float k=Nearness(e.crown);if(leaders.Contains(e))continue;Bar(pt.x-37*k,pt.y,74*k,12,(float)e.hp/e.total,red);
        }
        Leaders();
    }
    // The three who are nearest to the gate: a red arrow over each, big enough for a phone.
    readonly List<Fighter> leaders=new();
    Texture2D threat;
    void Leaders(){
        leaders.Clear();
        if(mode!=Mode.March||NamesRest)return;
        foreach(var e in army){
            if(e.hp<=0||e.kind.great||e.t<=RangeOf(e))continue;
            int i=leaders.Count;while(i>0&&leaders[i-1].t<e.t)i--;
            if(i<3)leaders.Insert(i,e);
            if(leaders.Count>3)leaders.RemoveAt(3);
        }
        threat??=Arrowhead();
        foreach(var e in leaders){
            var at=OnScreen(e.crown);float k=Nearness(e.crown),bob=ReducedMotion?0:4*Sin(hudNow*6+e.number);
            Bar(at.x-46*k,at.y-4,92*k,17,(float)e.hp/e.total,red);
            Fill(at.x-21*k,at.y-44*k-bob,42*k,34*k,Color.white,threat);
        }
    }
    static Texture2D Arrowhead(){
        const int w=84,h=68;
        var t=new Texture2D(w,h,TextureFormat.RGBA32,false){wrapMode=TextureWrapMode.Clamp};
        Color rim=new(.13f,.02f,.03f),fill=new(.94f,.16f,.13f),shine=new(1,.48f,.36f);
        for(int y=0;y<h;y++)for(int x=0;x<w;x++){
            // How far inside the triangle, in pixels; its tip is at the bottom.
            float side=(y*(w*.5f/h)-Abs(x+.5f-w*.5f))*.85f,inside=Min(side,h-1-y);
            var c=inside<8?rim:y>h-20?shine:fill;c.a=Clamp01(inside);
            t.SetPixel(x,y,c);
        }
        t.Apply();return t;
    }
    // A gold mark over your own archer. The crest itself stands beside your name (WallNames.cs).
    void OwnMark(){
        var pos=OnScreen(posts[0].a.root.position+Vector3.up*2.2f);
        if(!BattleLayout.Wall.Contains(pos))return;
        Gem(pos.x,pos.y,17,deep);Gem(pos.x,pos.y,12,gold);
    }
    void Guide(){
        foreach(Rect r in BattleLayout.Masks)Fill(r.x,r.y,r.width,r.height,deep);
        foreach(var g in Frame.Guide){var p=OnScreen(Frame.At(g.x,g.y));Gem(p.x,p.y,15,gold);}
        for(int row=0;row<Frame.Rows.Length;row++)for(int i=0;i<Frame.Columns[row].Length;i++){var p=OnScreen(Frame.Slot(row,i));Gem(p.x,p.y,12,Color.cyan);}
        float top=OnScreen(new Vector3(.83f,4.9f,0)).y;
        Fill(498,top,144,3,gold);Fill(498,top+142,144,3,gold);Fill(498,top,3,145,gold);Fill(639,top,3,145,gold);
    }
    void OnGUI(){
        if(study)return;
        bool entrance=cast!=Cast.None&&!paused&&!inspecting;
        if(portraitView&&!entrance&&!paused&&!inspecting)return;
        if(follow&&charging&&lead>=-5&&!entrance&&!paused&&!inspecting)return;
        label??=new GUIStyle{clipping=TextClipping.Clip,richText=false,wordWrap=false};
        if(input==null){
            input=new GUIStyle(GUI.skin.textField){font=body,fontSize=32,alignment=TextAnchor.MiddleLeft};
            input.normal.background=input.hover.background=input.focused.background=input.active.background=null;
            input.normal.textColor=input.hover.textColor=input.focused.textColor=input.active.textColor=cream;
        }
        var rect=Frame.Fit(Screen.safeArea);scale=rect.width/1080;
        var save=GUI.matrix;
        GUI.matrix=Matrix4x4.TRS(new Vector3(rect.x,Screen.height-rect.yMax,0),Quaternion.identity,Vector3.one*scale);
        if(entrance){CastTitle();GUI.matrix=save;return;}
        if(inspecting||(mode!=Mode.Ready&&viewBlend>.006f)){GUI.matrix=save;return;}
        if(hudMotionFrame!=Time.frameCount&&!paused){
            hudMotionFrame=Time.frameCount;
            float dt=capture||smoke?1f/30f:Clamp(Time.unscaledDeltaTime,0f,.1f);
            hudNow+=dt;UpdateHudMotion(dt);
        }
        if(mode!=Mode.Ready&&mode!=Mode.Victory){WallNames();if(!Honoured)OwnMark();Effects();}
        if(mode==Mode.Victory&&!paused&&!Honoured)VictoryScreen();
        if(paused||!Honoured&&(mode==Mode.Result||mode==Mode.Victory))Overlay();
        else if(mode==Mode.Ready)Lobby();else if(!Honoured)MatchHud();
        HonourCard();KillCard();RemoveCard();LiveNote();
        if(mask)Guide();
        GUI.matrix=save;
    }
}
