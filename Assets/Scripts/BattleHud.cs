using UnityEngine;
using static UnityEngine.Mathf;

// Shared design coordinates for the overlay, hit area, and build checks.
public static class BattleLayout {
    public static readonly Rect Panel=new(20,190,684,290);
    public static readonly Rect Notice=new(20,488,684,52);
    public static readonly Rect Pause=new(601,190,103,96);
    public static readonly Rect Wall=new(20,600,1040,550);
    public static readonly Rect[] Masks={
        new(0,0,1080,190),new(720,190,360,410),new(0,190,20,960),
        new(1060,600,20,550),new(0,1150,1080,770)
    };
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
    }
}

public partial class Siege {
    Texture2D plate,noticePlate,alarmPlate,gateBadge,flagBadge,enemyBadge,cupBadge,starBadge,rankBadge,holdBadge,brassBar;
    static readonly Color[] medals={Hex("FFCE69"),Hex("CBD6E3"),Hex("D7946A")};
    static readonly Color paper=Hex("FFF8E9"),quiet=Hex("E5D6BC"),mint=Hex("ACF5C1"),scarlet=Hex("FF9B79");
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
        Color top=Hex(warning?"9E2E1E":"203042"),bottom=Hex(warning?"5F1420":"0C141F");
        Color outer=Hex("060F1A"),lightRim=Hex("EBC584"),shadeRim=Hex("84542D");
        Color upper=Hex("52463E"),lower=Hex("15202D");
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
        brassBar=Ramp("FFD88E","B87325");
        green=Ramp("8AE3A1","21825A");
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
    void Track(float x,float y,float w,float h,float ratio,Texture fill,int divisions){
        Fill(x,y,w,h,Hex("91754C"));
        Fill(x+2,y+2,w-4,h-4,Hex("050F17"));
        float length=(w-8)*Clamp01(ratio);
        Fill(x+4,y+4,length,h-8,white,fill);
        Fill(x+4,y+4,length,2,Hex("FFFCDE8B"));
        for(int i=1;i<divisions;i++)Fill(x+3+(w-8)*i/divisions,y+4,2,h-8,Hex("0B1A2675"));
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
        float life=Clamp01((float)hp/maxHp);
        bool danger=life<=.25f;
        Fill(34,197,89,89,white,gateBadge);
        Text(137,197,280,49,"Jeta e portës",39,paper,-1,true);
        Text(466,193,129,55,CeilToInt(100*life)+"%",41,danger?scarlet:mint,1);
        Track(138,250,457,28,life,danger?red:life<=.6f?brassBar:green,10);
        var button=BattleLayout.Pause;
        Fill(617,205,68,68,white,holdBadge);
        if(Tap(button.x,button.y,button.width,button.height)){paused=true;sound.Pause();}
        Stat(42,179,flagBadge,"Sulmi",wave);
        Stat(248,188,enemyBadge,"Armiq",reserve+army.Count);
        Stat(463,216,cupBadge,"Rekordi",record);
        Fill(234,297,2,29,Hex("FFE5A856"));Fill(448,297,2,29,Hex("FFE5A856"));
        Fill(334,354,2,110,Hex("FFE5A856"));
        Ranks();
        Fill(352,349,31,31,white,starBadge);
        Text(391,344,77,40,"Pikë",29,gold,-1);
        Text(463,344,215,40,(points%2500)+" / 2500",28,paper,1);
        Track(354,391,324,19,points%2500/2500f,brassBar,5);
        Text(355,414,323,52,Reward((points/2500+1)*2500),33,cream,-1,true);
        string msg=mode==Mode.Stand?"Qëndresa   "+orders+"/10     ·     "+CeilToInt(timer)+" s":mode==Mode.Interval?"Sulmi "+(wave+1)+"   ·   "+CeilToInt(timer)+" s":danger?"Porta në rrezik!":noticeUntil>clock?notice:"";
        if(msg.Length==0)return;
        var strip=BattleLayout.Notice;
        Fill(strip.x,strip.y,strip.width,strip.height,white,danger?alarmPlate:noticePlate);
        Text(38,strip.y,648,strip.height,msg,29,cream);
    }
}
