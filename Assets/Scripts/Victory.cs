using UnityEngine;
using static UnityEngine.Mathf;

// Whoever beats the siege tower and everyone behind it has won: fireworks over the castle,
// cheers, the names of the three best, and then a new match.
public partial class Siege {
    const float victoryTime=15,readTime=6.5f;
    float wonAt=-99;
    void Win(){
        // The whole castle in view: the last enemy can fall while the horsemen are still riding out.
        EndCast();
        mode=Mode.Victory;timer=victoryTime;wonAt=clock;calls.Clear();squadDue=false;
        record=Max(record,wave);bestWave=wave;best=ranking[0].name;Save();ForgetMatch();Log("Won with "+points+" points");
        hp=maxHp;Play(AudioCue.Horn,1);Play(AudioCue.CrowdCheer,1);
    }
    void VictoryTick(){
        float age=clock-wonAt;
        // Everybody jumps, in waves along the wall.
        for(int i=0;i<posts.Count;i++)if(Floor((age-dt+i*.07f)/1.15f)<Floor((age+i*.07f)/1.15f))posts[i].a.Cheer(1);
        if(Floor((age-dt)/3.2f)<Floor(age/3.2f)&&age<victoryTime-2)Play(AudioCue.CrowdCheer,.8f);
        for(int k=0;k<rockets;k++){
            float at=Launch(k)+climb;
            if(age-dt<at&&age>=at)Play(AudioCue.ThunderSlam,.22f+.12f*Chance(k));
            if(age-dt<at-climb&&age>=at-climb)Play(AudioCue.BowRelease,.5f);
        }
    }
    static float Chance(int k)=>Repeat(Sin(k*12.9898f)*43758.547f,1);
    // ---- Fireworks: each rocket climbs from a tower and bursts into a ball of sparks that fall and fade.
    const int rockets=36,rays=64;const float climb=.75f,glowing=1.7f;
    static float Launch(int k)=>.25f+k*.34f+.2f*Chance(k+50);
    static readonly Color[] blaze={new(1,.80f,.30f),new(1,.24f,.20f),new(1,.95f,.82f),new(1,.56f,.16f),new(.52f,.86f,1)};
    float burstGlow;Color burstTint=goldLight;Vector3 burstSpot;
    void Fireworks(){
        burstGlow=0;RunGifts();
        if(mode!=Mode.Victory){return;}
        float age=clock-wonAt;
        for(int k=0;k<rockets;k++)Rocket(k,age-Launch(k));
    }
    // One rocket, so many seconds after it was lit. A big gift lights some as well (GiftShow.cs).
    void Rocket(int k,float t){
        if(t<0||t>climb+glowing)return;
        var from=new Vector3(k%2==0?-12.6f+2*Chance(k):12.6f-2*Chance(k),7,0);
        // In front of the castle, over the heads of the archers.
        var to=new Vector3(Lerp(-12.5f,12.5f,Repeat(k*.382f+.1f*Chance(k+9),1)),Lerp(14.5f,21.5f,Chance(k+20)),-5);
        var ink=blaze[k%blaze.Length];
        if(t<climb){
            for(int j=0;j<6;j++){
                float u=Max(0,t/climb-j*.035f),e=1-(1-u)*(1-u);
                world.Spark(Vector3.Lerp(from,to,e),.24f,.36f,new Color(1,.86f,.55f,.9f*(1-j/6f)));
            }
            return;
        }
        float v=(t-climb)/glowing,wide=(k%3==0?7.4f:5.6f)*(1-Exp(-4.2f*v)),left=1-v*v;
        if(v<.35f){
            float flash=1-v/.35f;
            world.Spark(to,3.4f*(1+v),3.4f*(1+v),new Color(ink.r,ink.g,ink.b,.8f*flash));
            if(flash>burstGlow){burstGlow=1.5f*flash;burstTint=ink;burstSpot=new Vector3(to.x,to.y-4,to.z);}
        }
        for(int i=0;i<rays;i++){
            // Even over a sphere, seen from the front.
            float h=1-2*(i+.5f)/rays,r=Sqrt(1-h*h),a=i*2.39996f+k;
            var way=new Vector3(Cos(a)*r,h,0);float reach=wide*(.92f+.08f*Sin(i*7f));
            for(int tail=0;tail<(ReducedMotion?1:2);tail++){
                float back=1-tail*.13f;
                var p=to+way*(reach*back)+Vector3.down*(2.6f*v*v*back);
                float glint=v>.55f&&(i+(int)(t*14))%3==0?.35f:1;
                world.Spark(p,.42f-.18f*v-.12f*tail,.42f-.18f*v-.12f*tail,Color.Lerp(Color.white,ink,Min(1,v*4+tail*.5f))*new Color(1,1,1,left*glint*(1-tail*.45f)));
            }
        }
    }
    void VictoryScreen(){
        float age=clock-wonAt;
        // Halfway through, the letters step aside for the fireworks; the panel keeps the names.
        float a=SmoothStep(0,1,age/.45f)*(1-SmoothStep(0,1,(age-readTime)/.8f));if(a<=0)return;
        Color Faded(Color c){c.a*=a;return c;}
        float pop=ReducedMotion?1:1+.22f*Exp(-age*5)*Cos(age*16);
        Fill(0,560,1080,250,Faded(new Color(.05f,.02f,.04f,.62f)),veilBand);
        float size=172*pop;
        Text(6,578,1080,170,"FITORE!",size,Faded(new Color(.05f,.02f,.03f,.9f)),0,true);
        Text(0,570,1080,170,"FITORE!",size,Faded(Hex("FFD77C")),0,true);
        Text(0,742,1080,48,"Kështjella u mbrojt: "+lastWave+" sulme",36,Faded(cream));
        float w=330*a;Fill(540-w,734,w*2,4,Faded(scarlet));Gem(540,736,16*a,Faded(gold));
        // The three best, large enough for the whole stream to read.
        for(int i=0;i<3;i++){
            float show=SmoothStep(0,1,(age-1.1f-i*.45f)/.4f)*Min(1,a);if(show<=0)continue;
            float y=838+i*92,x=150+(1-show)*60;
            Color k(Color c){c.a*=show;return c;}
            Fill(x,y,780,80,k(new Color(.07f,.05f,.08f,.86f)));Fill(x,y,8,80,k(medals[i]));Fill(x,y+77,780,3,k(medals[i]));
            Fill(x+24,y+10,60,60,k(medals[i]),rankBadge);Text(x+24,y+8,60,60,(i+1).ToString(),40,k(deep));
            Text(x+106,y+2,440,74,Brief(ranking[i].name,440,i==0?48:42),i==0?48:42,k(i==0?gold:cream),-1);
            Fill(x+710,y+16,48,48,k(white),skullBadge);Text(x+560,y+2,138,74,ranking[i].kills.ToString(),i==0?46:40,k(cream),1);
        }
    }
}
