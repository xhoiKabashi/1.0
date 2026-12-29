using UnityEngine;
using System;
using System.Collections.Generic;
using static UnityEngine.Mathf;

// A show for every gift. There are twelve, four for each size of gift, and each has a tune, a line of text, colours
// and something to see over the castle of its own; those of the middle and the big gifts have a camera as well. The
// same show never comes back before three others have been seen. Nothing here touches the battle itself.
public partial class Siege {
    enum Scene{Petals,Bells,Drums,Hearts,Fires,Dance,Cannon,Stars,Rockets,Eagle,Gold,Storm}
    enum Entry{Left,Right,Drop,Rise,Grow,Shake} // how the big letters come in
    sealed class Show{
        public Scene act;public int size;public string line;public AudioCue cue;public Entry entry;
        public Color plate,ink;
        public string[] suits; // words in the name of a TikTok gift that this show suits
        public int seen;       // the number of the gift it was last shown for
    }
    static Show S(Scene act,int size,string line,AudioCue cue,Entry entry,string plate,string ink,params string[] suits)=>
        new Show{act=act,size=size,line=line,cue=cue,entry=entry,plate=Hex(plate),ink=Hex(ink),suits=suits};
    readonly Show[] shows={
        S(Scene.Petals,0,"Trëndafila për Krujën!",AudioCue.GiftPetals,Entry.Left,"8E1F3C","FFD3DC","rose","flower","tulip","blossom","bouquet"),
        S(Scene.Bells,0,"Bien kambanat!",AudioCue.GiftBells,Entry.Drop,"7A5312","FFE9A8","bell","ring","tiktok","coin"),
        S(Scene.Drums,0,"Bjeri tupanit!",AudioCue.GiftDrums,Entry.Right,"8A3A14","FFDDB8","drum","music","microphone","guitar","gg"),
        S(Scene.Hearts,0,"Zemër për mbrojtësit!",AudioCue.GiftHearts,Entry.Grow,"A3172B","FFE1E1","heart","love","kiss","hug"),
        S(Scene.Fires,1,"U ndezën zjarret!",AudioCue.GiftFires,Entry.Rise,"7D2A0C","FFC27A","fire","sun","candle","lamp","hot"),
        S(Scene.Dance,1,"Valle në kështjellë!",AudioCue.GiftDance,Entry.Left,"5B1A52","FFD6F2","dance","party","hat","confetti","doughnut","cap"),
        S(Scene.Cannon,1,"Gjëmojnë topat!",AudioCue.GiftCannon,Entry.Shake,"33393F","F1ECE2","gun","box","hammer","bomb","cannon"),
        S(Scene.Stars,1,"Bien yjet mbi Krujë!",AudioCue.GiftStars,Entry.Drop,"1B2F5E","D6E6FF","star","galaxy","moon","night","planet","wish"),
        S(Scene.Rockets,2,"FISHEKZJARRE!",AudioCue.GiftRockets,Entry.Rise,"7A1420","FFE08A","firework","rocket","interstellar","celebration"),
        S(Scene.Eagle,2,"FLUTURON SHQIPONJA!",AudioCue.GiftEagle,Entry.Grow,"8C0F1A","FFF4E2","eagle","bird","phoenix","swan","dragon","falcon","wing"),
        S(Scene.Gold,2,"SHI I ARTË!",AudioCue.GiftGold,Entry.Drop,"8A5A0A","FFF0B8","gold","crown","diamond","treasure","money","lion","gem"),
        S(Scene.Storm,2,"RRUFEJA MBI ARMIKUN!",AudioCue.GiftStorm,Entry.Shake,"26344F","DCEBFF","thunder","lightning","car","jet","plane","universe","storm")
    };
    static readonly float[] showTime={2.8f,3.8f,5f}; // seconds, for each size; shorter while others wait
    static int SizeOf(int worth)=>worth>=5000?2:worth>=500?1:0; // up to 9 coins, up to 99, and more

    // ---- Which one ------------------------------------------------------------------------------------
    int showNumber;
    const int others=3; // so many others come between two times of the same show
    static bool Suits(Show s,string kind){
        if(string.IsNullOrEmpty(kind))return false;
        // Whole words, so that "Corgi Hat" is a hat and "Chat" is not.
        foreach(var word in kind.ToLowerInvariant().Split(' ','-','_','\''))foreach(var w in s.suits)if(word==w||word==w+"s")return true;
        return false;
    }
    bool Fresh(Show s)=>s.seen==0||showNumber+1-s.seen>others;
    Show Choose(int size,string kind){
        Show best=null;
        foreach(var s in shows)if(s.size==size&&Fresh(s)&&Suits(s,kind)){best=s;break;}
        // Otherwise the one that has not been seen for longest; at the start of a match any of them.
        if(best==null)foreach(var s in shows)
            if(s.size==size&&(best==null||s.seen<best.seen||s.seen==0&&best.seen==0&&Chance(showNumber*13+(int)s.act+(int)(viewTime*10)%97)>.5f))best=s;
        best.seen=++showNumber;return best;
    }

    // ---- One after the other ---------------------------------------------------------------------------
    // Several gifts of one viewer that wait together add up. The bigger ones come before the smaller ones.
    sealed class Present{public string name,kind;public int worth,size;public float at=-1,grew=-9,was;public Show show;public bool flown;public Vector3 spot;}
    readonly List<Present> presents=new();
    float flownAt=-99,stageUntil=-99;
    // A hero or the riders wait until the gift that called them has been thanked for, and nobody rides into a flight of the camera.
    bool Staging=>!drill&&(clock<stageUntil||GiftFlies);
    void Thank(string name,int worth,string kind=null)=>Thank(name,worth,SizeOf(worth),kind);
    // A worth of 0 shows no number: for a gift that brings no points, and for the test key.
    void Thank(string name,int worth,int size,string kind){
        if(size>0&&!drill&&mode==Mode.March&&clock>stageUntil+2)stageUntil=clock+showTime[size]+.2f;
        var same=presents.Find(g=>g.name==name&&(g.at<0||g.size>=size&&(presents.Count>1||hudNow-g.at<1.2f)));
        if(same!=null){
            same.worth+=worth;same.grew=hudNow;if(same.at<0){same.kind=kind??same.kind;same.size=Max(size,Max(same.size,SizeOf(same.worth)));Queue(same);}
            else same.at=Max(same.at,hudNow-showTime[same.show.size]*.5f);
            return;
        }
        if(presents.Count>=8){int least=1;for(int i=2;i<presents.Count;i++)if(presents[i].size<presents[least].size||presents[i].size==presents[least].size&&presents[i].worth<presents[least].worth)least=i;presents.RemoveAt(least);}
        Queue(new Present{name=name,kind=kind,worth=worth,size=size,grew=hudNow});
    }
    void Queue(Present g){
        presents.Remove(g);
        int i=presents.Count;while(i>0&&presents[i-1].at<0&&presents[i-1].size<g.size)i--;
        presents.Insert(i,g);
    }
    Present Shown=>presents.Count>0&&presents[0].at>=0?presents[0]:null;
    float Stay(Present g){
        float all=showTime[g.show.size];
        return presents.Count<2?all:g.show.size==0?presents.Count>3||presents[1].size>0?1.1f:1.7f:presents.Count>3?all*.6f:all*.8f;
    }
    // The HUD has the stage: no hero is on his way in, and nobody is followed.
    bool StageFree=>!CastHolds&&cast==Cast.None&&!portraitView&&flight==null&&!rideLock&&!(follow&&charging)&&(mode==Mode.March||mode==Mode.Interval||mode==Mode.Stand);
    bool ShowFlies=>Style.useGiftCamera&&!ReducedMotion&&!crowd&&!mask&&Style.useMoments&&mode!=Mode.Stand;
    // Every frame while the game runs, before the sparks are drawn.
    void RunGifts(){
        if(paused||presents.Count==0)return;
        // Whoever rides out has the picture; the show goes on afterwards from where it was.
        if(!StageFree){if(Shown is Present held)held.at=hudNow-held.was;return;}
        var g=presents[0];
        if(g.at>=0&&hudNow-g.at>Stay(g)){
            if(g.flown)flownAt=hudNow;
            presents.RemoveAt(0);if(presents.Count==0)return;
            g=presents[0];
        }
        if(g.at<0){
            g.at=hudNow;g.was=0;g.show=Choose(g.size,g.kind);
            g.spot=GiverSpot(g);
            // The picture does not fly about all the time: a middle gift waits its turn, a big one hardly.
            g.flown=ShowFlies&&g.show.size>0&&snipers.Count==0&&hudNow-flownAt>(g.show.size==2?Style.giftRest*.3f:Style.giftRest)
                &&(g.show.size==2||hp>maxHp*Style.alarm);
            Play(g.show.cue);
        }
        float age=hudNow-g.at;Perform(g,age,g.was);g.was=age;
    }
    Vector3 GiverSpot(Present g){
        var p=posts.Find(o=>o.name==g.name);
        return p!=null?p.a.root.position:Frame.At(570,1221)+new Vector3(0,5,1);
    }
    // For the test key: the next show, without a gift.
    void Rehearse(){
        var s=shows[0];foreach(var o in shows)if(o.seen<s.seen)s=o;
        presents.Clear();flownAt=-99;
        Thank(posts[1+showNumber*7%(posts.Count-1)].name,0,s.size,s.suits[0]);
    }

    // ---- The camera -----------------------------------------------------------------------------------
    // For DirectBattle (CameraWork.cs). It goes home a little before the letters do.
    bool GiftFlies=>Shown is Present g&&g.flown&&hudNow-g.at<Stay(g)-.35f;
    Direction.View GiftView(){
        var g=presents[0];float age=hudNow-g.at;
        var v=Style.GiftView((int)g.show.act-(int)Scene.Fires);
        if(g.show.act==Scene.Gold)v.at+=g.spot; // up to the giver himself
        v.yaw+=(v.yaw<0?1:-1)*.9f*age;v.distance*=1-Style.push*Clamp01(age/5);
        return v;
    }

    // ---- What is seen over the castle -------------------------------------------------------------------
    static readonly Color rose=new(.88f,.13f,.24f),blush=new(1,.60f,.66f),coin=new(1,.80f,.30f),pale=new(1,.95f,.80f);
    static readonly Vector3[] battlements={new(-12.2f,7.6f,-.6f),new(-7.2f,6.6f,-1.2f),new(-2.6f,7.6f,-1.2f),new(4.2f,7.6f,-1.2f),new(8.8f,6.6f,-1.2f),new(12.9f,7.6f,-.6f)};
    static readonly Vector3 keep=new(2,19,17);
    void CheerRow(int part,int of,float how=.9f){for(int i=part;i<posts.Count;i+=of)posts[i].a.Cheer(how);}
    void Perform(Present g,float age,float was){
        bool calm=ReducedMotion;float all=showTime[g.show.size];
        // It comes in softly and is gone when the letters go.
        float on=SmoothStep(0,1,age/.25f)*(1-SmoothStep(0,1,(age-Stay(g)+.5f)/.5f));
        bool At(float t)=>was<t&&age>=t;
        switch(g.show.act){
            case Scene.Petals:
                for(int i=0;i<(calm?80:230);i++){
                    float fall=Repeat(Chance(i)+age*(.16f+.07f*Chance(i+300)),1),x=Lerp(-14,15,Chance(i+100))+1.1f*Sin(age*2.1f+i),z=Lerp(-11,8,Chance(i+200));
                    float turn=Abs(Cos(age*3.4f+i*1.7f)),s=.36f+.20f*Chance(i+400);
                    Ink(new Vector3(x,21*(1-fall),z),s*(.35f+.65f*turn),s,i%3==0?blush:rose,on*Min(1,Min(fall,1-fall)*9));
                }
                break;
            case Scene.Bells:
                // Four strokes, each a golden ring that opens over a tower.
                for(int k=0;k<4;k++){
                    float t=age-.52f*k;if(At(.52f*k+.02f))CheerRow(k,4,.7f);
                    if(t<0||t>1.3f)continue;
                    var from=k%2==0?new Vector3(k==0?-12:12.9f,9.5f,0):new Vector3(k==1?-2.6f:4.2f,10,-1);
                    float r=.6f+5.4f*(1-Exp(-3*t)),left=1-t/1.3f;
                    for(int ring=0;ring<2;ring++)for(int i=0;i<64;i++){
                        float a=i*2*PI/64;var at=from+new Vector3(Cos(a)*r,Sin(a)*r*.92f,-.5f-.1f*ring);
                        if(ring==0)Ink(at,.62f,.62f,new Color(.62f,.28f,.05f),on*left*.8f);else Ink(at,.34f,.34f,i%4==0?pale:coin,on*left);
                    }
                }
                break;
            case Scene.Drums:
                for(int k=0;k<drumBeats.Length;k++){
                    if(At(drumBeats[k]+.02f)){
                        CheerRow(k%3,3);
                        for(int j=0;j<10;j++)Puff(new Vector3(.8f,.3f,-5)+new Vector3(Sin(j*.63f)*1.2f,0,Cos(j*.63f)*1.2f),new Vector3(Sin(j*.63f)*3.2f,.5f,Cos(j*.63f)*2.4f),1.3f);
                    }
                    float t=age-drumBeats[k];if(t<0||t>.55f)continue;
                    // The ground answers: a ring that runs out over the road.
                    float r=1.5f+16*t;
                    for(int i=0;i<72;i++){float a=i*2*PI/72;Ink(new Vector3(.8f+Cos(a)*r,.6f,-6+Sin(a)*r*1.3f),.50f,.32f,i%3==0?pale:new Color(1,.62f,.22f),on*(1-t/.55f));}
                }
                break;
            case Scene.Hearts:
                for(int k=0;k<(calm?4:8);k++){
                    float u=Repeat(age*.42f+k*.37f,1),beat=1+.14f*Sin(age*9+k),big=(1.25f+.6f*Chance(k+7))*beat;
                    var mid=new Vector3(-12.5f+3.5f*k+.6f*Sin(age*1.6f+k*2),3.2f+13*u,-2.5f);
                    Heart(mid,big,on*Min(1,Min(u*6,(1-u)*4)));
                }
                break;
            case Scene.Fires:
                // From the left to the right, one tower takes the fire from the other.
                for(int k=0;k<battlements.Length;k++){
                    float t=age-.32f*k;if(At(.32f*k+.02f))for(int i=k;i<posts.Count;i+=battlements.Length)posts[i].a.Cheer(.8f);
                    if(t<0)continue;
                    float lit=on*SmoothStep(0,1,t/.25f)*(1+.5f*Exp(-3*t));
                    for(int j=0;j<16;j++){
                        float u=Repeat(age*(1.0f+.4f*Chance(j))+j/16f,1),s=(1-u*.8f)*.52f;
                        var at=battlements[k]+new Vector3(((j%5)-2)*.20f*(1-u)+.16f*Sin(age*7+j*2),2.9f*u,-.1f);
                        world.Spark(at,s*.6f,s*1.4f,Color.Lerp(Valley.Hot(1,.46f,.13f,.6f*lit),new Color(1,.28f,.05f,.12f*lit),u));
                    }
                }
                break;
            case Scene.Dance:
                // The wave runs along the wall, there and back, under paper of every colour.
                for(int i=0;i<posts.Count;i++){
                    float turn=(posts[i].a.root.position.x+15)/30;
                    for(int k=0;k<3;k++)if(At(.15f+k*1.1f+.8f*(k%2==0?turn:1-turn)))posts[i].a.Cheer(1);
                }
                for(int i=0;i<(calm?80:260);i++){
                    float t=age-.4f*Chance(i+9),u=t/3.4f;if(u<0||u>1)continue;
                    float side=i%2==0?-1:1;
                    var at=new Vector3(side*13.5f-side*(3+13*Chance(i))*(1-Exp(-1.7f*t)),7+(10+5*Chance(i+50))*(1-Exp(-2.4f*t))-2.3f*t*t*(.5f+.5f*Chance(i+70)),-2+9*Chance(i+90));
                    float flip=Abs(Sin(age*(6+3*Chance(i+20))+i));
                    Ink(at,.34f,.09f+.27f*flip,paperInk[i%paperInk.Length],on*(1-u*u));
                }
                break;
            case Scene.Cannon:
                for(int k=0;k<shotAt.Length;k++){
                    var mouth=battlements[gunTower[k]]+new Vector3(0,-1.1f,-.8f);
                    if(At(shotAt[k])){
                        impactShake=Max(impactShake,.28f);CheerRow(k,shotAt.Length,.8f);
                        for(int j=0;j<14;j++)Puff(mouth,new Vector3(Sin(j*2.4f)*1.7f,1+.8f*Cos(j*1.7f),-3.6f-2*Chance(j)),2.4f+Chance(j+4),new Color(.88f,.87f,.84f));
                    }
                    float t=age-shotAt[k];if(t<0||t>2)continue;
                    if(t<.16f)world.Spark(mouth+Vector3.back*.8f,1.5f+3*t,1.2f+3*t,Valley.Hot(1,.62f,.24f,.75f*(1-t/.16f)));
                    for(int j=0;j<16;j++){
                        float r=.7f+1.5f*Sqrt(t)*(1+.4f*Chance(j));var at=mouth+new Vector3(Sin(j*2.4f)*r+.5f*t,.4f*Cos(j*1.9f)*r+1.3f*t,-1.5f-2.2f*(1-Exp(-3*t))-r*.5f*Chance(j+2));
                        Ink(at,.6f+.9f*Sqrt(t),.5f+.8f*Sqrt(t),new Color(.86f,.85f,.82f),on*.55f*(1-t/2));
                    }
                }
                break;
            case Scene.Stars:
                for(int i=0;i<70;i++){
                    var at=new Vector3(Lerp(-24,26,Chance(i)),Lerp(17,31,Chance(i+40)),24);
                    float glint=.35f+.65f*Abs(Sin(age*(2+2*Chance(i+80))+i)),s=.26f+.18f*Chance(i+7);
                    Ink(at,s,s,pale,on*glint);
                }
                for(int k=0;k<(calm?5:14);k++){
                    float t=(age-.22f*k)/.95f;if(t<0||t>1.25f)continue;
                    var from=new Vector3(Lerp(-6,27,Chance(k+3)),Lerp(27,33,Chance(k+13)),22);var way=new Vector3(-17,-11.5f,0);
                    for(int j=0;j<22;j++){
                        float back=t-j*.016f;if(back<0||back>1)continue;
                        float thin=1-j/22f;
                        Ink(from+way*back,(j==0?1.0f:.60f)*thin+.08f,(j==0?1.0f:.60f)*thin+.08f,j<3?Color.white:new Color(.72f,.86f,1),on*thin*(1-back*back*.6f));
                    }
                }
                break;
            case Scene.Rockets:
                for(int k=0;k<(calm?4:9);k++){
                    float up=.05f+k*.40f;
                    if(At(up+climb))Play(AudioCue.ThunderSlam,.12f);
                    Rocket(k+3,age-up);
                }
                if(At(1.1f)||At(2.4f)||At(3.6f))CheerRow(0,1,1);
                break;
            case Scene.Eagle:
                Eagle(age,on);
                if(At(.9f)||At(2.6f))CheerRow(0,1,1);
                break;
            case Scene.Gold:
                if(At(.55f)||At(1.9f)||At(3.2f))foreach(var p in posts)if(p.name==g.name||p.row==0)p.a.Cheer(1);
                for(int i=0;i<(calm?90:300);i++){
                    float fall=Repeat(Chance(i)+age*(.34f+.14f*Chance(i+60)),1),far=5.5f*Sqrt(Chance(i+120)),a=i*2.4f;
                    var at=g.spot+new Vector3(Cos(a)*far,8.5f*(1-fall)-.3f,Sin(a)*far*.5f-.6f);
                    float flip=Abs(Sin(age*(5+4*Chance(i+30))+i)),s=.105f+.055f*Chance(i+90);
                    Ink(at,s*(.25f+.75f*flip),s,flip>.8f?pale:coin,on*Min(1,Min(fall,1-fall)*8));
                }
                // And a ring of light that goes round his feet and up.
                for(int i=0;i<26;i++){float u=Repeat(age*.5f+i/26f,1),a=i*1.9f+age*3;Ink(g.spot+new Vector3(Cos(a)*.95f,3.1f*u,Sin(a)*.95f-.1f),.075f,.075f,pale,on*Sin(PI*u));}
                break;
            case Scene.Storm:Storm(age,was,on);break;
        }
    }
    static readonly Color[] paperInk={new(.90f,.14f,.16f),new(1,.80f,.28f),new(.98f,.96f,.90f),new(.20f,.62f,.45f),new(.25f,.50f,.86f)};
    static readonly float[] drumBeats={0,.42f,.63f,.84f,1.26f,1.68f};
    static readonly float[] shotAt={.30f,.95f,1.60f,2.05f};static readonly int[] gunTower={0,5,2,3};
    void Ink(Vector3 at,float wide,float high,Color ink,float alpha){if(alpha<=.01f)return;ink.a=alpha;world.Spark(at,wide,high,ink);}
    void Heart(Vector3 mid,float big,float alpha){
        if(alpha<=.01f)return;
        for(int ring=0;ring<3;ring++){
            float r=big*(1-.32f*ring);int n=22-6*ring;
            for(int i=0;i<n;i++){
                float a=i*2*PI/n,s=Sin(a);
                var at=mid+new Vector3(s*s*s,(13*Cos(a)-5*Cos(2*a)-2*Cos(3*a)-Cos(4*a))/16,0)*r;
                Ink(at,.36f*big,.36f*big,ring==0?new Color(.72f,.04f,.12f):new Color(.96f,.16f,.24f),alpha);
            }
        }
    }
    // The black eagle of the flag on a red glow. It climbs from behind the keep, spreads its wings and beats them.
    Vector2[] eagleDots;
    void Eagle(float age,float on){
        eagleDots??=Emblem.Dots(48);
        float open=SmoothStep(0,1,age/1.1f),beat=ReducedMotion?0:Sin(age*4.2f)*(.35f+.65f*(1-Clamp01((age-1)/1.2f))),size=7.4f*Lerp(.45f,1,open);
        var mid=new Vector3(.8f,Lerp(12,25,open),21);
        for(int i=0;i<26;i++){
            float a=i*2.4f,r=size*1.0f*Sqrt((i+.5f)/26);
            Ink(mid+new Vector3(Cos(a)*r,Sin(a)*r,1.2f),4.2f*open+.5f,4.2f*open+.5f,new Color(.80f,.05f,.09f),on*.62f);
        }
        float dot=size*2/48*1.35f;
        foreach(var d in eagleDots){
            // The wings bend, the body stays.
            float far=Max(0,Abs(d.x)-.18f),bend=1-.22f*far*(1-beat);
            Ink(mid+new Vector3(d.x*bend,d.y+.34f*far*beat,0)*size,dot,dot,new Color(.05f,.03f,.05f),on);
        }
    }
    // Dark clouds, and lightning into the road among the enemy. No flash fills the picture.
    void Storm(float age,float was,float on){
        for(int i=0;i<34;i++)
            Ink(new Vector3(Lerp(-19,20,Chance(i))+1.4f*age,16+4.5f*Chance(i+31),Lerp(-10,16,Chance(i+61))),5.2f,2.4f,new Color(.15f,.17f,.24f),on*.62f);
        for(int k=0;k<5;k++){
            float at=.45f+k*.72f,t=age-at;
            var foot=route.Point(route.length-4-4.6f*(k*2%5));
            if(was<at&&age>=at){
                impactShake=Max(impactShake,ReducedMotion?0:.22f);if(k%2==0)CheerRow(k%3,3,.8f);
                for(int j=0;j<12;j++)Puff(foot+Vector3.up*.2f,new Vector3(Sin(j*2.4f)*3,1.3f+Cos(j*1.7f),Cos(j*2.4f)*3),2.2f,j%3==0?new Color(.7f,.85f,1):new Color(.55f,.52f,.50f));
            }
            if(t<0||t>.55f)continue;
            // It stands for a moment and fades, without flicker.
            float left=t<.10f?1:1-(t-.10f)/.45f;var from=foot+new Vector3(3-6*Chance(k),21,3);const int steps=46;
            for(int i=0;i<=steps;i++){
                float u=i/(float)steps,j=Floor(u*9),v=u*9-j,sway=Lerp(Chance(k*31+(int)j)-.5f,Chance(k*31+(int)j+1)-.5f,v)*Sin(PI*Clamp01(u*1.02f));
                var p=Vector3.Lerp(from,foot,u)+new Vector3(3.4f*sway,0,0);
                Ink(p,1.05f,.95f,new Color(.34f,.50f,1),on*left*.55f);Ink(p,.36f,.52f,Color.white,on*left);
            }
        }
    }

    // ---- The letters ----------------------------------------------------------------------------------
    // Where they stand: a strip under the panel, or the foot of the picture while the camera flies.
    static readonly Rect giftBand=new(0,944,1080,206);
    bool GiftUp=>Shown!=null&&StageFree;
    Rect GiftBox=>Shown.flown?giftBand:BattleLayout.Gift;
    void GiftLook(Present g,out float enter,out float alpha,out float bump){
        float age=hudNow-g.at,stay=Stay(g);
        enter=ReducedMotion?1:SmoothStep(0,1,age/.22f);alpha=enter*(1-SmoothStep(0,1,(age-stay+.2f)/.2f));
        bump=ReducedMotion?0:Max(0,1-(hudNow-g.grew)/.3f);
    }
    void GiftCard(Rect at){
        var g=Shown;if(g==null||g.flown)return;
        GiftLook(g,out float enter,out float a,out float bump);
        Color F(Color c){c.a*=a;return c;}
        var k=g.show;float away=1-enter,age=hudNow-g.at;
        float x=at.x+(k.entry==Entry.Left?-60:k.entry==Entry.Right?60:0)*away+(k.entry==Entry.Shake&&!ReducedMotion?7*Sin(age*70)*Exp(-age*7):0);
        float y=at.y+(k.entry==Entry.Drop?-26:k.entry==Entry.Rise?26:0)*away;
        const int top=54;
        Fill(x,y,at.width,at.height,F(Hex("1A0A10")));
        Fill(x+3,y+3,at.width-6,top-6,F(white),giftPlate);
        if(bump>0)Fill(x+3,y+3,at.width-6,top-6,F(new Color(1,1,1,.6f*bump)));
        Fill(x+3,y+3,54,top-6,F(k.plate));Fill(x+9,y+6,42,42,F(white),starBadge);
        Text(x+68,y-1,352,top,Plain(g.name),42,F(deep),-1);
        if(g.worth>0)Text(x+424,y-1-bump*3,248,top,"+"+g.worth,46+bump*7,F(Hex("7C0F1C")),1);
        Fill(x+3,y+top,at.width-6,at.height-top-3,F(k.plate));
        float grow=k.entry==Entry.Grow&&!ReducedMotion?1+.25f*Exp(-age*6)*Cos(age*13):1;
        Text(x+12,y+top-3,at.width-24,at.height-top,k.line,38*grow,F(k.ink),0,true);
    }
    void GiftTitle(){
        var g=Shown;if(g==null||!g.flown||!StageFree)return;
        GiftLook(g,out float enter,out float a,out float bump);
        Color F(Color c){c.a*=a;return c;}
        var k=g.show;float away=1-enter,age=hudNow-g.at,b=giftBand.y;
        float x=(k.entry==Entry.Left?-220:k.entry==Entry.Right?220:0)*away+(k.entry==Entry.Shake?16*Sin(age*62)*Exp(-age*5):0);
        float y=(k.entry==Entry.Drop?-90:k.entry==Entry.Rise?70:0)*away,grow=k.entry==Entry.Grow?1+.35f*Exp(-age*5)*Cos(age*12):1;
        var ground=k.plate;ground.a=.86f;
        Fill(0,b,1080,giftBand.height,F(ground),veilBand);
        Fill(0,b,1080,4,F(k.ink));Fill(0,b+giftBand.height-4,1080,4,F(k.ink));Gem(540,b+2,18*a,F(k.ink));
        // What happens in the colour of the show; under it who gave it, and what it was worth.
        float size=(k.size==2?82:76)*grow;
        Text(x+4,b+15+y,1080,104,k.line,size,F(new Color(.05f,.02f,.04f,.85f)),0,true);
        Text(x,b+10+y,1080,104,k.line,size,F(k.ink),0,true);
        string who=Brief(g.name,620,54);
        Text(70,b+116,700,76,who,54,F(cream),-1);if(g.worth>0)Text(700,b+114-bump*4,310,76,"+"+g.worth,56+bump*8,F(Hex("FFD77C")),1);
    }
}
