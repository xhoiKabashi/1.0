using UnityEngine;
using static UnityEngine.Mathf;

// Shared design coordinates for the overlay, hit area, and build checks.
public static class BattleLayout {
    public static readonly Rect Panel=new(20,190,684,172);
    // The larger panel of the pause and the result.
    public static readonly Rect Menu=new(20,190,684,290);
    public static readonly Rect Notice=new(20,370,684,52);
    // Who just gave a gift, and after it the three best. The names behind them fade while they are up.
    public static readonly Rect Gift=new(20,428,684,54);
    public static readonly Rect Pause=new(586,196,108,62);
    public static readonly Rect[] PauseToggles={new(48,354,200,88),new(260,354,200,88),new(472,354,200,88)};
    public static readonly Rect Wall=new(20,600,1040,550);
    public static readonly Rect[] Masks={
        new(0,0,1080,190),new(720,190,360,410),new(0,190,20,960),
        new(1060,600,20,550),new(0,1150,1080,770)
    };
    // What TikTok LIVE leaves clear of the host bar, the chat, the gifts and the buttons, and
    // the slightly smaller area in which the close cameras keep the faces and the blows.
    public static readonly Rect Clear=new(20,190,1040,960);
    public static readonly Rect Action=new(64,226,952,892);
    public static readonly Rect Title=new(80,1012,920,122);
    public static void Check(Rect screen){
        var fit=Frame.Fit(screen);
        Rect Pixel(Rect r)=>new(fit.x+r.x*fit.width/1080,fit.y+r.y*fit.height/1920,
                                r.width*fit.width/1080,r.height*fit.height/1920);
        foreach(var part in new[]{Panel,Menu,Notice,Gift,Pause,Wall}){
            var p=Pixel(part);
            if(p.xMin<screen.xMin-.01f||p.yMin<screen.yMin-.01f||p.xMax>screen.xMax+.01f||p.yMax>screen.yMax+.01f)
                throw new System.Exception("Battle HUD exceeds safe screen");
            foreach(var mask in Masks){
                var q=Pixel(mask);
                if(Min(p.xMax,q.xMax)-Max(p.xMin,q.xMin)>.01f&&Min(p.yMax,q.yMax)-Max(p.yMin,q.yMin)>.01f)
                    throw new System.Exception("Battle HUD intersects a reserved region");
            }
        }
        if(Panel.yMin!=190||Panel.yMax>Notice.yMin||Gift.yMin<Notice.yMax||Gift.yMax>Wall.yMin||Menu.yMax>Wall.yMin||Panel.xMax>704)
            throw new System.Exception("Battle HUD spacing");
        foreach(var part in new[]{Action,Title})
            if(part.xMin<Clear.xMin||part.yMin<Clear.yMin||part.xMax>Clear.xMax||part.yMax>Clear.yMax)
                throw new System.Exception("Close shot leaves the clear area");
        foreach(var mask in Masks)
            if((mask.yMin==0||mask.yMin==1150)&&mask.Overlaps(Clear))throw new System.Exception("Clear area under an overlay");
        foreach(var toggle in PauseToggles)
            if(toggle.xMin<Menu.xMin||toggle.xMax>Menu.xMax||toggle.yMin<Menu.yMin||toggle.yMax>Menu.yMax)
                throw new System.Exception("Pause controls exceed the pause panel");
    }
}

public partial class Siege {
    Texture2D plate,menuPlate,topPlate,noticePlate,alarmPlate,giftPlate,gateBadge,starBadge,rankBadge,holdBadge,brassBar,ghostBar;
    static readonly Color[] medals={Hex("F3C978"),Hex("C9D2DC"),Hex("D49A72")};
    static readonly Color paper=Hex("FFF5E6"),quiet=Hex("E2D5C0"),mint=Hex("B8E4C4"),scarlet=Hex("F6A58C");
    // Notice strip treatments: ordinary info, alarm, reward, wave start and boss warning.
    const int HudNoteInfo=0,HudNoteAlarm=1,HudNoteReward=2,HudNoteWave=3,HudNoteBoss=4;
    // Rasterize the enamel badges once. Vertex lists are in a 100-unit square.
    sealed class Insignia {
        const int N=200;
        readonly Color32[] pixels=new Color32[N*N];
        public void Shape(string ink,params int[] xy){
            Color32 c=Hex(ink);
            var cuts=new float[xy.Length/2];
            for(int y=0;y<N;y++){
                float row=(y+.5f)*100/N;
                int n=0;
                for(int i=0;i<xy.Length;i+=2){
                    int j=(i+2)%xy.Length;
                    int a=xy[i+1],b=xy[j+1];
                    if((a>row)==(b>row))continue;
                    cuts[n++]=(xy[i]+(row-a)*(xy[j]-xy[i])/(b-a))*N/100f;
                }
                System.Array.Sort(cuts,0,n);
                for(int i=0;i+1<n;i+=2)
                    for(int x=Max(0,RoundToInt(cuts[i]));x<Min(N,RoundToInt(cuts[i+1]));x++)
                        pixels[(N-1-y)*N+x]=c;
            }
        }
        public Texture2D Bake(string id){
            var t=new Texture2D(N,N,TextureFormat.RGBA32,true){name=id,wrapMode=TextureWrapMode.Clamp,filterMode=FilterMode.Trilinear};
            t.SetPixels32(pixels);t.Apply(true,true);return t;
        }
    }
    Texture2D FramePlate(int w,int h,bool warning=false){
        var t=new Texture2D(w,h,TextureFormat.RGBA32,true){name="Bevel",wrapMode=TextureWrapMode.Clamp};
        // Warm ink-slate and antique gold: dark enough for cream text, without
        // the near-black panel fighting the softer daylight scene.
        Color top=Hex(warning?"963629":"2B3A44"),bottom=Hex(warning?"5E1C22":"19252F");
        Color outer=Hex("101A22"),lightRim=Hex("E4C38E"),shadeRim=Hex("987049");
        Color upper=Hex("5B4F46"),lower=Hex("23313B");
        int corner=h>100?16:10;
        for(int y=0;y<h;y++){
            float v=(float)y/(h-1);
            Color color=Color.Lerp(top,bottom,Min(1,v*1.45f));
            if(h>200&&y>149)color=Color.Lerp(lower,bottom,(y-150)/140f);
            var rim=Color.Lerp(lightRim,shadeRim,v);
            for(int x=0;x<w;x++){
                int dx=Min(x,w-1-x),dy=Min(y,h-1-y);
                float d=Min(Min(dx,dy),(dx+dy-corner)*.7071f);
                Color c=d<0?Color.clear:d<1?outer:d<4?rim:d<6?outer:d<8&&!warning?upper:color;
                if(d>8&&h>200&&y>=148&&y<=150)c=Color.Lerp(shadeRim,lightRim,.41f);
                if(d>8){
                    float noise=Mathf.PerlinNoise(x*.061f,y*.45f);
                    float stripe=.84f+.22f*noise+.07f*Mathf.Cos(x*.017f);
                    c=new Color(c.r*stripe,c.g*stripe,c.b*stripe,.966f);
                    if(dx<21&&dy<21&&Mathf.Abs(dx+dy-31)<2)c=rim;
                }
                t.SetPixel(x,h-1-y,c);
            }
        }
        t.Apply(true,true);return t;
    }
    void PrepareBattleHud(){
        plate=FramePlate(684,172);menuPlate=FramePlate(684,290);topPlate=FramePlate(684,54);noticePlate=FramePlate(684,52);alarmPlate=FramePlate(684,52,true);giftPlate=Ramp("FFD98A","D9932F");
        brassBar=Ramp("F0D197","B27F42");ghostBar=Ramp("F08E76","8C3A34");
        green=Ramp("9AD9B0","3A7F63");
        var icon=new Insignia();
        icon.Shape("040C16",0,8,50,0,100,8,95,61,83,80,50,100,17,80,5,61);
        icon.Shape("FFD887",3,9,50,2,97,9,92,59,80,77,50,96,20,77,8,59);
        icon.Shape("9D1724",8,13,50,7,92,13,87,58,76,74,50,90,24,74,13,58);
        icon.Shape("D83B2B",8,13,50,7,50,90,24,74,13,58);
        icon.Shape("FBE4AF",19,24,28,24,28,32,35,32,35,24,44,24,44,39,56,39,56,24,65,24,65,32,72,32,72,24,81,24,81,41,77,45,77,63,81,67,81,70,59,70,59,55,55,50,50,48,45,50,41,55,41,70,19,70,19,67,23,63,23,45,19,41);
        icon.Shape("996235",28,46,35,46,35,57,28,57);
        icon.Shape("996235",65,46,72,46,72,57,65,57);
        gateBadge=icon.Bake("Fortified gate");
        icon=new Insignia();
        icon.Shape("FFCB5F",50,0,65,32,100,37,75,62,81,97,50,80,19,97,25,62,0,37,35,32);
        icon.Shape("FFF3AE",50,0,50,53,0,37,35,32);
        starBadge=icon.Bake("Team points");
        icon=new Insignia();
        icon.Shape("FFFFFF",50,0,98,23,93,76,50,100,7,76,2,23);
        rankBadge=icon.Bake("Rank");
        icon=new Insignia();
        icon.Shape("E9BE73",24,0,76,0,100,24,100,76,76,100,24,100,0,76,0,24);
        icon.Shape("15212E",25,5,75,5,95,25,95,75,75,95,25,95,5,75,5,25);
        icon.Shape("384C58",26,9,74,9,91,26,91,74,74,91,26,91,9,74,9,26);
        icon.Shape("FFF0CB",30,27,44,27,44,73,30,73);
        icon.Shape("FFF0CB",56,27,70,27,70,73,56,73);
        holdBadge=icon.Bake("Pause");
    }
    void Track(float x,float y,float w,float h,float ratio,Texture fill,int divisions,float ghost=-1f,float flash=0f,float pulse=0f){
        ratio=Clamp01(ratio);
        ghost=Max(ratio,Clamp01(ghost<0f?ratio:ghost));
        if(pulse>0f)Fill(x-4,y-4,w+8,h+8,new Color(1f,.32f,.22f,.18f+.22f*pulse));
        Fill(x,y,w,h,Color.Lerp(Hex("91754C"),Hex("FFE2A0"),.65f*flash));
        Fill(x+2,y+2,w-4,h-4,Hex("16232C"));
        float inner=w-8;
        // Delayed red ghost: the slice of bar just lost, with a bright leading edge.
        if(ghost>ratio+.0005f){
            float gx=x+4+inner*ratio,gl=inner*(ghost-ratio);
            Fill(gx,y+4,gl,h-8,white,ghostBar);
            if(gl>4f)Fill(gx+gl-2,y+4,2,h-8,new Color(1f,.92f,.8f,.9f));
            Fill(gx,y+4,gl,2,new Color(1f,.9f,.78f,.5f));
        }
        float length=inner*ratio;
        Fill(x+4,y+4,length,h-8,white,fill);
        Fill(x+4,y+4,length,2,Hex("FFFCDE8B"));
        if(flash>0f)Fill(x+4,y+4,length,h-8,new Color(1f,.95f,.82f,.32f*flash));
        for(int i=1;i<divisions;i++)Fill(x+3+inner*i/divisions,y+4,2,h-8,Hex("0B1A2675"));
    }
    // Everything here is read on a phone, where the whole picture is as wide as three fingers: few words, big
    // figures. At 390 points across, the smallest letters are still 11 points high.
    void Stat(int x,int w,string name,string count){
        Text(x,258,100,50,name,34,quiet,-1);
        Text(x+100,255,w-100,55,count,48,white,1);
    }
    // 1 234 567 does not fit beside a name; 1,2 M does.
    static string Short(int n)=>n>=1000000?$"{n/1000000},{n/100000%10} M":n>=100000?n/1000+"k":n>=10000?$"{n/1000},{n/100%10}k":n.ToString();
    void Ranks(){
        for(int i=0;i<3;i++){
            Archer p=ranking[i];int y=347+i*42;
            Text(34,y-3,38,44,(i+1).ToString(),35,medals[i]);
            Text(82,y-3,206,44,p.name,35,p==posts[0]?gold:paper,-1);
            Text(290,y-3,106,44,Short(p.credit),35,i==0?gold:paper,1);
        }
    }
    // The three best stand in one line below the panel only when it matters: between two waves, and for a moment
    // after a gift. They take the place of the gift card, so the two are never up together.
    const float topStay=5;
    float hudTopEnd=-999f,hudTop;
    bool TopWanted=>presents.Count==0&&ranking[0].credit>0&&(mode==Mode.Interval||hudNow<hudTopEnd);
    void UpdateTop(float dt){
        if(presents.Count>0)hudTopEnd=hudNow+topStay;
        hudTop=ReducedMotion||HudStaged?(TopWanted?1:0):MoveTowards(hudTop,TopWanted?1:0,dt*5);
    }
    void TopThree(Rect at){
        if(hudTop<=0||presents.Count>0)return;
        Fill(at.x,at.y,at.width,at.height,new Color(1,1,1,hudTop),topPlate);
        Color A(Color c){c.a*=hudTop;return c;}
        for(int i=0;i<3;i++){
            Archer p=ranking[i];float x=at.x+22+i*220;
            Text(x,at.y-1,30,at.height,(i+1).ToString(),36,A(medals[i]),-1);
            Text(x+32,at.y-1,176,at.height,Plain(p.name),34,A(p==posts[0]?gold:paper),-1);
        }
    }
    void MatchHud(){
        var box=BattleLayout.Panel;
        Fill(box.x,box.y,box.width,box.height,white,plate);
        float life=Clamp01((float)hp/Max(1,maxHp));
        bool danger=life<=.25f;
        float pulse=danger?(ReducedMotion?.4f:.5f+.5f*Sin(hudNow*7.4f)):0f;
        if(hudFlash>0f){
            // Recent-hit glow: tint the health band and light the panel rim.
            Fill(30,198,664,60,new Color(1f,.32f,.2f,.17f*hudFlash));
            var rim=new Color(1f,.86f,.6f,.55f*hudFlash);
            Fill(box.x+18,box.y+1,box.width-36,2,rim);
            Fill(box.x+18,box.y+box.height-3,box.width-36,2,rim);
            Fill(box.x+1,box.y+18,2,box.height-36,rim);
            Fill(box.x+box.width-3,box.y+18,2,box.height-36,rim);
        }
        if(hudHealFlash>0f)Fill(30,198,664,60,new Color(.6f,1f,.75f,.12f*hudHealFlash));
        Fill(34,199,58,58,white,gateBadge);
        Track(102,205,440,46,hudBar,hudBar<=.25f?red:hudBar<=.6f?brassBar:green,10,hudGhost,hudFlash,pulse);
        // The pause button is for whoever plays, not for those who watch: it takes the place of the
        // percentage while the pointer is on the panel.
        var button=BattleLayout.Pause;
        if(box.Contains(pointer)){
            Fill(button.center.x-29,button.center.y-29,58,58,white,holdBadge);
            if(Tap(button.x,button.y,button.width,button.height)){paused=true;audio.Pause(true);}
        }else{
            int percent=Clamp(CeilToInt(100f*Clamp01(hudBar)),0,100);
            Color pct=danger?Color.Lerp(scarlet,cream,.3f*pulse):mint;
            if(hudFlash>0f)pct=Color.Lerp(pct,cream,.55f*hudFlash);
            // The one number that everybody watches; it jumps with every blow.
            float jump=ReducedMotion?0:hudFlash*7;
            Text(546,196-jump*.5f,144,62+jump,percent+"%",56+jump,pct,1);
        }
        Stat(36,300,"Sulmi",Story?wave+"/"+lastWave:wave.ToString());
        Stat(390,300,"Armiq",(reserve+army.Count).ToString());
        int tierBase=(points/2500)*2500;
        int shown=Clamp(RoundToInt(hudPointsShown)-tierBase,0,2500);
        Fill(36,315,36,36,white,starBadge);
        Text(82,310,290,46,Reward((points/2500+1)*2500),38,gold,-1,true);
        Track(390,320,300,26,shown/2500f,brassBar,1);
        // While a great enemy fights, its bar comes back after a moment, whatever message is still running.
        bool read=hudNow-hudStripAt>1.8f;
        if(great!=null&&great.t>greatSpotShown&&(hudStripKey.Length==0||read))GreatBar(BattleLayout.Notice);
        else if(hudStripKey.Length>0)DrawNotice(BattleLayout.Notice);
        TopThree(BattleLayout.Gift);
        GiftCard(BattleLayout.Gift);
    }
    const float greatSpotShown=8;
    void GreatBar(Rect at){
        float life=(float)great.hp/Max(1,great.total);
        greatShown=ReducedMotion||greatShown<life?life:MoveTowards(greatShown,life,.012f);
        Fill(at.x,at.y,at.width,at.height,white,alarmPlate);
        Fill(at.x+10,at.y+8,at.width-20,at.height-16,Hex("120A10"));
        float inner=at.width-26;
        Fill(at.x+13,at.y+11,inner*greatShown,at.height-22,Hex("FFE2B4"));
        Fill(at.x+13,at.y+11,inner*life,at.height-22,white,greatRed??=Ramp("F2573C","A31624"));
        Text(at.x+15,at.y+1,inner,at.height,great.kind.title,37,new Color(.06f,.01f,.03f,.9f),0,true);
        Text(at.x+13,at.y-1,inner,at.height,great.kind.title,37,cream,0,true);
    }
    Texture2D greatRed;
    // ---- Gifts: the name and what it was worth, for a moment, in letters nobody can miss. Several gifts of one
    // viewer in a row add up on one card; the others wait their turn, a little shorter the more of them there are.
    sealed class Present{public string name;public int worth;public float at=-1,grew=-9;}
    readonly System.Collections.Generic.List<Present> presents=new();
    void Thank(string name,int worth){
        var same=presents.Find(g=>g.name==name);
        if(same!=null){
            same.worth+=worth;same.grew=hudNow;
            if(same.at>=0)same.at=Max(same.at,hudNow-.4f);
            return;
        }
        if(presents.Count>=8){int least=1;for(int i=2;i<presents.Count;i++)if(presents[i].worth<presents[least].worth)least=i;presents.RemoveAt(least);}
        presents.Add(new Present{name=name,worth=worth,grew=hudNow});
    }
    void GiftCard(Rect at){
        if(presents.Count==0)return;
        var g=presents[0];if(g.at<0)g.at=hudNow;
        float stay=presents.Count>3?1.1f:presents.Count>1?1.7f:2.8f,age=hudNow-g.at;
        if(age>stay){presents.RemoveAt(0);return;}
        float enter=ReducedMotion?1:SmoothStep(0,1,age/.16f),leave=1-SmoothStep(0,1,(age-stay+.18f)/.18f),a=enter*leave;
        float bump=ReducedMotion?0:Max(0,1-(hudNow-g.grew)/.3f);
        Color F(Color c){c.a*=a;return c;}
        float x=at.x-(1-enter)*60;
        Fill(x,at.y,at.width,at.height,F(Hex("2A0D12")));
        Fill(x+3,at.y+3,at.width-6,at.height-6,F(white),giftPlate);
        if(bump>0)Fill(x+3,at.y+3,at.width-6,at.height-6,F(new Color(1,1,1,.6f*bump)));
        Text(x+18,at.y-1,402,at.height,Plain(g.name),42,F(deep),-1);
        Text(x+424,at.y-1-bump*3,248,at.height,"+"+g.worth,46+bump*7,F(Hex("7C0F1C")),1);
    }
    void DrawNotice(Rect strip){
        if(hudStripKey.Length==0||hudStripText.Length==0)return;
        float now=hudNow,age=Max(0f,now-hudStripAt);
        float exitDur=ReducedMotion?.10f:.22f;
        float enterDur=ReducedMotion?.08f:hudStripStyle==HudNoteBoss?.28f:.20f;
        float enter=Clamp01(age/enterDur);
        float exit=float.IsPositiveInfinity(hudStripEnd)?0f:Clamp01((now-hudStripEnd)/exitDur);
        bool staged=HudStaged&&hudStripKey=="danger";
        if(staged){enter=1f;exit=0f;}
        float alpha=enter*(1f-exit);
        if(alpha<=.001f)return;
        // Keep the strip inside BattleLayout.Notice: the group clips it, so slides never spill.
        float offset=ReducedMotion||staged?0f:(1f-SmoothStep(0f,1f,enter))*14f-exit*12f;
        bool alarm=hudStripStyle==HudNoteAlarm||hudStripStyle==HudNoteBoss;
        Texture2D frame=alarm?alarmPlate:noticePlate;
        Color ink=hudStripStyle==HudNoteReward?gold:cream;
        GUI.BeginGroup(strip);
        Fill(0,offset,strip.width,strip.height,new Color(1,1,1,alpha),frame);
        if(alarm){
            float beat=ReducedMotion?.45f:.5f+.5f*Sin(now*7.6f);
            Fill(14,offset+8,strip.width-28,strip.height-16,new Color(1f,.42f,.24f,.18f*beat*alpha));
            float flash=ReducedMotion||staged?0f:Clamp01(1f-age/.42f);
            if(flash>0f)Fill(14,offset+8,strip.width-28,strip.height-16,new Color(1f,.92f,.72f,.26f*flash*alpha));
        }else if(hudStripStyle==HudNoteWave||hudStripStyle==HudNoteReward){
            Fill(14,offset+8,strip.width-28,strip.height-16,new Color(1f,.82f,.5f,.09f*alpha));
        }
        Text(20,offset+2,strip.width-40,strip.height,hudStripText,38,new Color(deep.r,deep.g,deep.b,.72f*alpha));
        Text(20,offset,strip.width-40,strip.height,hudStripText,38,new Color(ink.r,ink.g,ink.b,alpha));
        GUI.EndGroup();
    }
}
