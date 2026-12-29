using UnityEngine;
using static UnityEngine.Mathf;

// Shared design coordinates for the overlay, hit area, and build checks.
public static class BattleLayout {
    // The battle panel and the two strips below it are drawn at 684 wide and shown this much smaller, from their
    // upper left corner, so that the castle has room around them.
    public const float Compact=.85f;
    public static readonly Vector2 Corner=new(20,190);
    public static Rect Shown(Rect r)=>new(Corner.x+(r.x-Corner.x)*Compact,Corner.y+(r.y-Corner.y)*Compact,r.width*Compact,r.height*Compact);
    public static readonly Rect PanelArt=new(20,190,684,258),NoticeArt=new(20,456,684,52),GiftArt=new(20,512,684,54),PauseArt=new(586,196,108,62);
    public static readonly Rect Panel=Shown(PanelArt);
    // The larger panel of the pause and the result.
    public static readonly Rect Menu=new(20,190,684,290);
    public static readonly Rect Notice=Shown(NoticeArt);
    // Who just gave a gift. The names behind it fade while it is up.
    public static readonly Rect Gift=Shown(GiftArt);
    public static readonly Rect Pause=Shown(PauseArt);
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
        if(Panel.yMin!=190||Panel.yMax>Notice.yMin||Notice.yMax>540||Gift.yMin<Notice.yMax||Gift.yMax>Wall.yMin||Menu.yMax>Wall.yMin||Panel.xMax>704)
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
    Texture2D plate,menuPlate,noticePlate,alarmPlate,giftPlate,gateBadge,flagBadge,enemyBadge,starBadge,skullBadge,aimBadge,rankBadge,holdBadge,brassBar,ghostBar;
    static readonly Color[] medals={Hex("F3C978"),Hex("C9D2DC"),Hex("D49A72")};
    static readonly Color paper=Hex("FFF5E6"),quiet=Hex("E2D5C0"),mint=Hex("B8E4C4"),scarlet=Hex("F6A58C");
    // Notice strip treatments: ordinary info, alarm, reward, wave start and boss warning.
    const int HudNoteInfo=0,HudNoteAlarm=1,HudNoteReward=2,HudNoteWave=3,HudNoteBoss=4,HudNoteFell=5;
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
    Texture2D FramePlate(int w,int h,bool warning=false,int split=149){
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
            if(h>100&&y>split)color=Color.Lerp(lower,bottom,(y-split-1)/140f);
            var rim=Color.Lerp(lightRim,shadeRim,v);
            for(int x=0;x<w;x++){
                int dx=Min(x,w-1-x),dy=Min(y,h-1-y);
                float d=Min(Min(dx,dy),(dx+dy-corner)*.7071f);
                Color c=d<0?Color.clear:d<1?outer:d<4?rim:d<6?outer:d<8&&!warning?upper:color;
                if(d>8&&h>100&&y>=split-1&&y<=split+1)c=Color.Lerp(shadeRim,lightRim,.41f);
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
        plate=FramePlate(684,258,false,117);menuPlate=FramePlate(684,290);noticePlate=FramePlate(684,52);alarmPlate=FramePlate(684,52,true);giftPlate=Ramp("FFD98A","D9932F");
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
        icon.Shape("FFF1C4",13,8,23,8,23,94,13,94);
        icon.Shape("E9503E",25,13,90,13,74,36,90,59,25,59);
        icon.Shape("FFC977",26,13,87,13,83,20,26,20);
        flagBadge=icon.Bake("Wave pennant");
        icon=new Insignia();
        icon.Shape("FFD18A",4,4,27,10,79,65,67,77,12,25);
        icon.Shape("FFF1CE",96,4,90,26,34,79,21,66,74,10);
        icon.Shape("DE9756",7,60,15,52,48,85,40,93,29,83,15,97,4,86,18,72);
        icon.Shape("DE9756",93,60,85,52,52,85,60,93,71,83,85,97,96,86,82,72);
        enemyBadge=icon.Bake("Crossed swords");
        icon=new Insignia();
        icon.Shape("FFCB5F",50,0,65,32,100,37,75,62,81,97,50,80,19,97,25,62,0,37,35,32);
        icon.Shape("FFF3AE",50,0,50,53,0,37,35,32);
        starBadge=icon.Bake("Team points");
        // Enemies beaten: a plain, friendly skull, without bones, blood or anything of a uniform.
        icon=new Insignia();
        icon.Shape("FFF5E6",95,41,93,51,89,60,82,68,72,74,62,78,50,79,38,78,28,74,18,68,11,60,7,51,5,41,7,31,11,22,18,14,27,8,38,4,50,3,62,4,72,8,82,14,89,22,93,31);
        icon.Shape("FFF5E6",26,66,74,66,74,90,68,96,32,96,26,90);
        icon.Shape("DCC9AE",26,80,74,80,74,90,68,96,32,96,26,90);
        icon.Shape("1B2730",44,49,43,54,40,58,36,61,31,62,26,61,22,58,19,54,18,49,19,44,22,40,26,37,31,36,36,37,40,40,43,44);
        icon.Shape("1B2730",82,49,81,54,78,58,74,61,69,62,64,61,60,58,57,54,56,49,57,44,60,40,64,37,69,36,74,37,78,40,81,44);
        icon.Shape("1B2730",50,58,58,72,42,72);
        icon.Shape("1B2730",39,82,43,82,43,97,39,97);
        icon.Shape("1B2730",57,82,61,82,61,97,57,97);
        skullBadge=icon.Bake("Enemies beaten");
        // The sight of a sniper.
        icon=new Insignia();
        icon.Shape("3A0508",50,2,69,6,84,16,94,31,98,50,94,69,84,84,69,94,50,98,31,94,16,84,6,69,2,50,6,31,16,16,31,6);
        icon.Shape("FF4A3A",50,8,66,11,80,20,89,34,92,50,89,66,80,80,66,89,50,92,34,89,20,80,11,66,8,50,11,34,20,20,34,11);
        icon.Shape("3A0508",50,20,61,22,71,29,78,39,80,50,78,61,71,71,61,78,50,80,39,78,29,71,22,61,20,50,22,39,29,29,39,22);
        icon.Shape("FFF1E0",45,4,55,4,55,40,45,40);icon.Shape("FFF1E0",45,60,55,60,55,96,45,96);
        icon.Shape("FFF1E0",4,45,40,45,40,55,4,55);icon.Shape("FFF1E0",60,45,96,45,96,55,60,55);
        aimBadge=icon.Bake("Sniper sight");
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
    void Stat(int x,int w,int label,string name,string count){
        Text(x,256,label,49,name,33,quiet,-1);
        Text(x+label+4,252,w-label-4,55,count,48,white,1);
    }
    // 1 234 567 does not fit beside a name; 1,2 M does.
    static string Short(int n)=>n>=1000000?$"{n/1000000},{n/100000%10} M":n>=100000?n/1000+"k":n>=10000?$"{n/1000},{n/100%10}k":n.ToString();
    void Ranks(int top){
        ranksAt=top;
        for(int i=0;i<3;i++){
            Archer p=ranking[i];int y=top+i*42;
            Fill(34,y+1,38,38,medals[i],rankBadge);
            Text(34,y-1,38,40,(i+1).ToString(),29,deep);
            Text(82,y-3,206,44,Brief(p.name,206,35),35,p==posts[0]?gold:paper,-1);
            Text(280,y-3,80,44,Short(p.kills),35,i==0?gold:paper,1);Fill(366,y+4,32,32,white,skullBadge);
        }
    }
    void MatchHud(){
        var full=GUI.matrix;const float k=BattleLayout.Compact;
        GUI.matrix=full*Matrix4x4.TRS(BattleLayout.Corner*(1-k),Quaternion.identity,new Vector3(k,k,1));
        BattlePanel();
        GUI.matrix=full;
        if(studio){AimMark();OrderBoard();}
    }
    void BattlePanel(){
        var box=BattleLayout.PanelArt;
        Fill(box.x,box.y,box.width,box.height,white,plate);
        float life=Clamp01((float)hp/Max(1,maxHp));
        bool danger=life<=.25f;
        float pulse=danger?(ReducedMotion?.4f:.5f+.5f*Sin(hudNow*7.4f)):0f;
        if(hudFlash>0f){
            // Recent-hit glow: tint the health band and light the panel rim.
            Fill(30,198,664,58,new Color(1f,.32f,.2f,.17f*hudFlash));
            var rim=new Color(1f,.86f,.6f,.55f*hudFlash);
            Fill(box.x+18,box.y+1,box.width-36,2,rim);
            Fill(box.x+18,box.y+box.height-3,box.width-36,2,rim);
            Fill(box.x+1,box.y+18,2,box.height-36,rim);
            Fill(box.x+box.width-3,box.y+18,2,box.height-36,rim);
        }
        if(hudHealFlash>0f)Fill(30,198,664,58,new Color(.6f,1f,.75f,.12f*hudHealFlash));
        // The bar and its number say it all.
        Track(36,205,506,46,hudBar,hudBar<=.25f?red:hudBar<=.6f?brassBar:green,10,hudGhost,hudFlash,pulse);
        // The pause button is for whoever plays, not for those who watch: it takes the place of the
        // percentage while the pointer is on the panel.
        var button=BattleLayout.PauseArt;
        if(BattleLayout.Panel.Contains(pointer)){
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
        Stat(36,210,92,"Sulmi",Story?wave+"/"+lastWave:wave.ToString());
        Stat(272,194,100,"Armiq",(reserve+army.Count).ToString());
        Stat(492,200,132,"Rekordi",record.ToString());
        Fill(258,262,2,36,Hex("FFE5A856"));Fill(478,262,2,36,Hex("FFE5A856"));
        Fill(404,318,2,118,Hex("FFE5A856"));
        Ranks(315);
        int tierBase=(points/2500)*2500;
        int shown=Clamp(RoundToInt(hudPointsShown)-tierBase,0,2500);
        // The next team reward: its name fills the column, and the bar below it carries the points.
        Text(412,311,280,68,Prize((points/2500+1)*2500),54,gold,0,true);
        Track(412,383,280,54,shown/2500f,brassBar,5);
        Text(414,384,280,54,shown+" / 2500",40,deep);Text(412,382,280,54,shown+" / 2500",40,white);
        // While a great enemy fights, its bar comes back after a moment, whatever message is still running.
        bool read=hudNow-hudStripAt>1.8f;
        if(great!=null&&great.t>greatSpotShown&&(hudStripKey.Length==0||read))GreatBar(BattleLayout.NoticeArt);
        else if(hudStripKey.Length>0)DrawNotice(BattleLayout.NoticeArt);
        GiftCard(BattleLayout.GiftArt);
    }
    const float greatSpotShown=8;
    void GreatBar(Rect at){
        float life=(float)great.hp/Max(1,great.total);
        greatShown=ReducedMotion||greatShown<life?life:MoveTowards(greatShown,life,.012f);
        Fill(at.x,at.y,at.width,at.height,white,alarmPlate);
        Fill(at.x+8,at.y+5,42,42,white,enemyBadge);
        Fill(at.x+58,at.y+8,at.width-70,at.height-16,Hex("120A10"));
        float inner=at.width-76;
        Fill(at.x+61,at.y+11,inner*greatShown,at.height-22,Hex("FFE2B4"));
        Fill(at.x+61,at.y+11,inner*life,at.height-22,white,greatRed??=Ramp("F2573C","A31624"));
        Text(at.x+62,at.y+1,inner,at.height,great.kind.title,37,new Color(.06f,.01f,.03f,.9f),0,true);
        Text(at.x+60,at.y-1,inner,at.height,great.kind.title,37,cream,0,true);
    }
    Texture2D greatRed;
    // ---- Gifts: the name and what it was worth, for a moment, in letters nobody can miss. Several gifts of one
    // viewer in a row add up on one card; the others wait their turn, a little shorter the more of them there are.
    sealed class Present{public string name;public int worth;public float at=-1,grew=-9;}
    readonly System.Collections.Generic.List<Present> presents=new();
    float thankedAt=-9;
    void Thank(string name,int worth){
        // Three sizes: up to 9 coins, up to 99, and more. A shower of small ones does not rattle.
        if(worth>=500||hudNow-thankedAt>.25f){thankedAt=hudNow;Play(worth>=5000?AudioCue.GiftBig:worth>=500?AudioCue.GiftMiddle:AudioCue.GiftSmall);}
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
        Fill(x+3,at.y+3,54,at.height-6,F(Hex("9A1B26")));Fill(x+9,at.y+6,42,42,F(white),starBadge);
        Text(x+68,at.y-1,352,at.height,Plain(g.name),42,F(deep),-1);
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
        Texture2D badge=hudStripStyle==HudNoteReward?starBadge:hudStripStyle==HudNoteFell?skullBadge:snipers.Count>0?aimBadge:(alarm?enemyBadge:flagBadge);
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
        Fill(14,offset+3,46,46,new Color(.03f,.02f,.03f,.55f*alpha),disc);
        Fill(18,offset+7,38,38,new Color(1,1,1,alpha),badge);
        Text(66,offset+2,606,strip.height,hudStripText,38,new Color(deep.r,deep.g,deep.b,.72f*alpha));
        Text(66,offset,606,strip.height,hudStripText,38,new Color(ink.r,ink.g,ink.b,alpha));
        GUI.EndGroup();
    }
}
