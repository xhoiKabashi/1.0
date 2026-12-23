using UnityEngine;
using static UnityEngine.Mathf;

// Shared design coordinates for the overlay, hit area, and build checks.
public static class BattleLayout {
    public static readonly Rect Panel=new(20,190,684,290);
    public static readonly Rect Notice=new(20,488,684,52);
    public static readonly Rect Pause=new(601,190,103,96);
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
        foreach(var part in new[]{Panel,Notice,Pause,Wall}){
            var p=Pixel(part);
            if(p.xMin<screen.xMin-.01f||p.yMin<screen.yMin-.01f||p.xMax>screen.xMax+.01f||p.yMax>screen.yMax+.01f)
                throw new System.Exception("Battle HUD exceeds safe screen");
            foreach(var mask in Masks){
                var q=Pixel(mask);
                if(Min(p.xMax,q.xMax)-Max(p.xMin,q.xMin)>.01f&&Min(p.yMax,q.yMax)-Max(p.yMin,q.yMin)>.01f)
                    throw new System.Exception("Battle HUD intersects a reserved region");
            }
        }
        if(Panel.yMin!=190||Panel.yMax>Notice.yMin||Notice.yMax>540||Panel.xMax>704)
            throw new System.Exception("Battle HUD spacing");
        foreach(var part in new[]{Action,Title})
            if(part.xMin<Clear.xMin||part.yMin<Clear.yMin||part.xMax>Clear.xMax||part.yMax>Clear.yMax)
                throw new System.Exception("Close shot leaves the clear area");
        foreach(var mask in Masks)
            if((mask.yMin==0||mask.yMin==1150)&&mask.Overlaps(Clear))throw new System.Exception("Clear area under an overlay");
        foreach(var toggle in PauseToggles)
            if(toggle.xMin<Panel.xMin||toggle.xMax>Panel.xMax||toggle.yMin<Panel.yMin||toggle.yMax>Panel.yMax)
                throw new System.Exception("Pause controls exceed the battle panel");
    }
}

public partial class Siege {
    Texture2D plate,noticePlate,alarmPlate,gateBadge,flagBadge,enemyBadge,cupBadge,starBadge,rankBadge,holdBadge,brassBar,ghostBar;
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
            if(h>100&&y>149)color=Color.Lerp(lower,bottom,(y-150)/140f);
            var rim=Color.Lerp(lightRim,shadeRim,v);
            for(int x=0;x<w;x++){
                int dx=Min(x,w-1-x),dy=Min(y,h-1-y);
                float d=Min(Min(dx,dy),(dx+dy-corner)*.7071f);
                Color c=d<0?Color.clear:d<1?outer:d<4?rim:d<6?outer:d<8&&!warning?upper:color;
                if(d>8&&h>100&&y>=148&&y<=150)c=Color.Lerp(shadeRim,lightRim,.41f);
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
        plate=FramePlate(684,290);noticePlate=FramePlate(684,52);alarmPlate=FramePlate(684,52,true);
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
        icon.Shape("E9A344",8,16,92,16,92,40,80,55,50,66,20,55,8,40);
        icon.Shape("183040",16,24,84,24,84,37,75,49,50,55,25,49,16,37);
        icon.Shape("FFCF6C",22,9,78,9,74,44,65,59,55,64,55,77,72,82,72,92,28,92,28,82,45,77,45,64,35,59,26,44);
        icon.Shape("FFF0AC",22,9,49,9,49,61,37,54,30,40);
        cupBadge=icon.Bake("Best wave");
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
    void Stat(int x,int w,Texture2D badge,string name,int count){
        Fill(x,294,37,37,white,badge);
        Text(x+44,289,w-103,45,name,28,quiet,-1);
        Text(x+w-60,287,60,47,count.ToString(),34,white,1);
    }
    void Ranks(){
        Text(42,346,240,33,"Mbrojtësit",27,gold,-1);
        for(int i=0;i<3;i++){
            Archer p=ranking[i];int y=381+i*29;
            Fill(43,y,26,26,medals[i],rankBadge);
            Text(43,y-2,26,29,(i+1).ToString(),20,deep);
            Text(80,y-4,150,33,p.name,25,p==posts[0]?gold:paper,-1);
            Text(229,y-4,87,33,p.credit.ToString(),25,paper,1);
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
            Fill(44,204,636,82,new Color(1f,.32f,.2f,.17f*hudFlash));
            var rim=new Color(1f,.86f,.6f,.55f*hudFlash);
            Fill(box.x+18,box.y+1,box.width-36,2,rim);
            Fill(box.x+18,box.y+box.height-3,box.width-36,2,rim);
            Fill(box.x+1,box.y+18,2,box.height-36,rim);
            Fill(box.x+box.width-3,box.y+18,2,box.height-36,rim);
        }
        if(hudHealFlash>0f)Fill(44,204,636,82,new Color(.6f,1f,.75f,.12f*hudHealFlash));
        Fill(34,197,89,89,white,gateBadge);
        Text(137,197,280,49,"Jeta e portës",39,paper,-1,true);
        int percent=Clamp(CeilToInt(100f*Clamp01(hudBar)),0,100);
        Color pct=danger?Color.Lerp(scarlet,cream,.3f*pulse):mint;
        if(hudFlash>0f)pct=Color.Lerp(pct,cream,.55f*hudFlash);
        Text(466,193,129,55,percent+"%",41,pct,1);
        Track(138,250,457,28,hudBar,hudBar<=.25f?red:hudBar<=.6f?brassBar:green,10,hudGhost,hudFlash,pulse);
        var button=BattleLayout.Pause;
        Fill(617,205,68,68,white,holdBadge);
        if(Tap(button.x,button.y,button.width,button.height)){paused=true;audio.Pause(true);}
        Stat(42,179,flagBadge,"Sulmi",wave);
        Stat(248,188,enemyBadge,"Armiq",reserve+army.Count);
        Stat(463,216,cupBadge,"Rekordi",record);
        Fill(234,297,2,29,Hex("FFE5A856"));Fill(448,297,2,29,Hex("FFE5A856"));
        Fill(334,354,2,110,Hex("FFE5A856"));
        Ranks();
        Fill(352,349,31,31,white,starBadge);
        Text(391,344,77,40,"Pikë",29,gold,-1);
        int tierBase=(points/2500)*2500;
        int shown=Clamp(RoundToInt(hudPointsShown)-tierBase,0,2500);
        Text(463,344,215,40,shown+" / 2500",28,paper,1);
        Track(354,391,324,19,shown/2500f,brassBar,5);
        Text(355,414,323,52,Reward((points/2500+1)*2500),33,cream,-1,true);
        if(hudStripKey.Length>0)DrawNotice(BattleLayout.Notice);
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
        Texture2D badge=hudStripStyle==HudNoteReward?starBadge:(alarm?enemyBadge:flagBadge);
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
        Fill(20,offset+5,42,42,new Color(.03f,.02f,.03f,.55f*alpha),disc);
        Fill(24,offset+9,34,34,new Color(1,1,1,alpha),badge);
        Text(66,offset+2,600,strip.height,hudStripText,30,new Color(deep.r,deep.g,deep.b,.72f*alpha));
        Text(66,offset,600,strip.height,hudStripText,30,new Color(ink.r,ink.g,ink.b,alpha));
        GUI.EndGroup();
    }
}
