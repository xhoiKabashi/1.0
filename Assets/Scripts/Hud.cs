using UnityEngine;
using static UnityEngine.Mathf;
using System.Collections.Generic;

public partial class Siege{
    Font body,title;
    Texture2D disc,navy,red,metal,green,veil,haze;
    GUIStyle label,input;
    float scale;
    static Color Hex(string str){ColorUtility.TryParseHtmlString("#"+str,out var c);return c;}
    static readonly Color gold=Hex("E7B76A"),cream=Hex("FFF1CF"),dim=Hex("DFCEAD"),deep=Hex("130F19"),dark=Hex("241925"),white=Color.white;
    Texture2D Ramp(string a,string b){
        var t=new Texture2D(1,64);t.wrapMode=TextureWrapMode.Clamp;
        for(int i=0;i<64;i++)t.SetPixel(0,i,Color.Lerp(Hex(b),Hex(a),i/63f));t.Apply();return t;
    }
    void InitHud(){
        body=Resources.Load<Font>("NotoSans-Bold");title=Resources.Load<Font>("Almendra-Bold");
        disc=new Texture2D(128,128);disc.wrapMode=TextureWrapMode.Clamp;
        for(int i=0;i<128*128;i++){
            float dx=i%128-63.5f,dy=i/128-63.5f;
            disc.SetPixel(i%128,i/128,new Color(1,1,1,Clamp01(63-Sqrt(dx*dx+dy*dy))));
        }
        disc.Apply();
        navy=Ramp("162C39","0B1724");red=Ramp("B92C20","66101D");metal=Ramp("FFE2A0","B97938");PrepareBattleHud();
        veil=Ramp("08132300","10121CFD");haze=Ramp("0517268C","09182900");
    }
    void Fill(float x,float y,float w,float h,Color c,Texture tex=null){
        if(w<=0||h<=0)return;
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
    void Text(float x,float y,float w,float h,string s,float size,Color c,int align=0,bool serif=false){
        label.font=serif?title:body;label.fontSize=RoundToInt(size);
        label.alignment=align==0?TextAnchor.MiddleCenter:align<0?TextAnchor.MiddleLeft:TextAnchor.MiddleRight;
        label.normal.textColor=c;
        float width=label.CalcSize(new GUIContent(s)).x;
        if(width>w)label.fontSize=FloorToInt(size*w/width);
        GUI.Label(new Rect(x,y,w,h),s,label);
    }
    void Panel(float x,float y,float w,float h,Texture2D tex=null){
        Fill(x-3,y+4,w+6,h+4,new Color(.044f,.028f,.04f,.64f));
        Fill(x,y,w,h,white,metal);Fill(x+3,y+3,w-6,h-6,deep);Fill(x+6,y+6,w-12,h-12,white,tex?tex:navy);
        foreach(int s in new[]{-1,1})foreach(int t in new[]{-1,1})Gem(x+w*.5f+s*(w*.5f-6),y+h*.5f+t*(h*.5f-6),7,gold);
    }
    static readonly Color[] houses={Hex("AB2227"),Hex("204D6B"),Hex("17605C"),Hex("654577")};
    void Crest(int id,float x,float y,float r,bool active){
        var trim=active?Hex("FFE4A3"):Hex("98794E");
        var ink=active?cream:dim;
        Fill(x-r-5,y-r-5,2*r+10,2*r+10,Hex("08121F"),disc);
        Fill(x-r,y-r,2*r,2*r,trim,disc);
        Fill(x-r*.925f,y-r*.925f,1.85f*r,1.85f*r,houses[id],disc);
        Vector2 P(float a,float b)=>new Vector2(x+a*r,y+b*r);
        void Stroke(float a,float b,float c,float d,float w=.102f)=>Line(P(a,b),P(c,d),r*w,ink);
        if(id==0){
            Stroke(0,-.41f,0,.44f,.16f);
            for(int s=-1;s<=1;s+=2){
                Stroke(0,-.03f,s*.54f,-.43f,.15f);
                Stroke(s*.16f,-.24f,s*.214f,-.52f);
                Stroke(s*.214f,-.52f,s*.338f,-.43f);
                for(int i=0;i<3;i++)Stroke(s*(.22f+i*.139f),-.162f-i*.091f,s*(.29f+i*.129f),.271f-.071f*i,.089f);
                Stroke(0,.262f,s*.235f,.47f);
            }
            Gem(x,y+.451f*r,.17f*r,ink);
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
            if(Tap(x-55,1589,110,112)){portrait=i;Play(bell,.19f);}
        }
        Fill(592,1598,394,96,Hex("081321BE"));Fill(592,1692,394,3,gold);
        input.fontSize=42;
        user=GUI.TextField(new Rect(608,1598,359,92),user,12,input);
        Panel(90,1748,900,115,red);
        Text(203,1745,674,115,"Fillo mbrojtjen",62,cream,0,true);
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
        Rect box=BattleLayout.Panel;
        Fill(box.x,box.y,box.width,box.height,white,plate);
        Fill(48,215,87,87,white,gateBadge);
        Text(153,198,510,69,paused?"Pauzë":"Porta ra",53,cream,-1,true);
        if(paused){
            Text(153,267,518,48,"Mbaj shtypur murin ose tastin Space",28,quiet,-1);
            Panel(50,357,296,88,red);
            Text(58,355,280,88,"Vazhdo",36,cream);
            if(Tap(50,357,296,88)){paused=false;sound.UnPause();}
            Panel(368,357,305,88);
            Text(376,355,289,88,mute?"Aktivizo zërin":"Fik zërin",31,gold);
            if(Tap(368,357,305,88))Mute();
        }else{
            Text(153,269,525,48,"Sulme të përballuara  "+(wave-1)+"    ·    Rekordi  "+record,29,gold,-1);
            Ranks();
            Fill(334,354,2,110,Hex("FFE5A856"));
            Text(347,358,330,44,"Loja rifillon pas",30,cream);
            Text(347,398,330,62,CeilToInt(timer)+" s",46,gold);
        }
    }
    void Effects(){
        ChargeEffects();
        foreach(var arrow in arrows){
            float u=(clock-arrow.start)/arrow.time;
            if(u<0||u>1||arrow.f.hp<=0)continue;
            Vector2 Curve(float t)=>Frame.Project(Vector3.LerpUnclamped(arrow.origin,arrow.f.position+Vector3.up*1.94f,t)+Vector3.up*(11*t*(1-t)));
            var a=Curve(Max(0,u-.125f));var b=Curve(u);
            Line(Curve(Max(0,u-.23f)),a,3,new Color(1,.86f,.46f,.63f));
            Line(a,b,7,Hex("8F4B16"));Line(a,b,4,Hex("FFEA91"));Gem(b.x,b.y,12,white);
        }
        foreach(var p in pops){
            float t=(clock-p.at)/.58f;if(t>1)continue;
            float x=p.point.x,y=p.point.y-50*t-22;
            Text(x-69,y-16,142,44,p.damage.ToString(),31,deep);
            Text(x-70,y-19,140,44,p.damage.ToString(),31,cream);
            for(int k=0;k<5;k++)Gem(x+Cos(5*k)*74*t,p.point.y+40+Sin(5*k)*60*t,10*(1-t),gold);
        }
        foreach(var e in army)if(e.boss||e.hp<e.total){
            var pt=Frame.Project(e.position+Vector3.up*(e.boss?5.5f:3.46f));Bar(pt.x-37,pt.y,74,12,(float)e.hp/e.total,red);
        }
        var pos=Frame.Project(posts[0].a.root.position);
        float r=27+Max(0,.3f-clock+lastOrder)*22;
        Crest(portrait,pos.x,pos.y-58,r,true);Gem(pos.x,pos.y-20,10,gold);
        if(clock<4){
            Fill(pos.x-67,pos.y-133,134,40,deep);
            Text(pos.x-63,pos.y-134,126,40,user,25,cream);
        }
    }
    void Guide(){
        foreach(Rect r in BattleLayout.Masks)Fill(r.x,r.y,r.width,r.height,deep);
        foreach(var p in Frame.Guide)Gem(p.x,p.y,15,gold);
        for(int i=0;i<96;i++){var p=Frame.Project(Frame.Slot(i/16,i%16));Gem(p.x,p.y-20,12,Color.cyan);}
        Fill(498,1085,144,3,gold);Fill(498,1227,144,3,gold);Fill(498,1085,3,145,gold);Fill(639,1085,3,145,gold);
    }
    void OnGUI(){
        if(portraitView&&!paused&&!inspecting)return;
        if(follow&&charging&&lead>=2&&!paused&&!inspecting)return;
        label??=new GUIStyle{clipping=TextClipping.Clip,richText=false,wordWrap=false};
        if(input==null){
            input=new GUIStyle(GUI.skin.textField){font=body,fontSize=32,alignment=TextAnchor.MiddleLeft};
            input.normal.background=input.hover.background=input.focused.background=input.active.background=null;
            input.normal.textColor=input.hover.textColor=input.focused.textColor=input.active.textColor=cream;
        }
        var rect=Frame.Fit(Screen.safeArea);scale=rect.width/1080;
        var save=GUI.matrix;
        GUI.matrix=Matrix4x4.TRS(new Vector3(rect.x,Screen.height-rect.yMax,0),Quaternion.identity,Vector3.one*scale);
        if(inspecting||(mode!=Mode.Ready&&viewBlend>.006f)){GUI.matrix=save;return;}
        if(mode!=Mode.Ready)Effects();
        if(paused||mode==Mode.Result)Overlay();
        else if(mode==Mode.Ready)Lobby();else MatchHud();
        if(mask)Guide();
        GUI.matrix=save;
    }
}
