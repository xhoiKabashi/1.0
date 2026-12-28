using UnityEngine;
using System.Collections.Generic;
using static UnityEngine.Mathf;

// The best defender of a match. When it is over, won or lost, the camera goes up to him, a crown comes down on
// his head and his name stands alone on the screen. He wears the crown until somebody else earns it.
public sealed partial class Valley {
    // A golden ring with ten points and red stones, open at the top. In metres, round the middle of a head.
    public Transform Crown(){
        var gold=new Color32(255,196,58,255);var deep=new Color32(196,128,28,255);var ruby=new Color32(196,22,36,255);
        var chips=new Chips();const int n=20;const float wide=.170f,low=.078f;
        Vector3 At(int i,float r,float y){float a=i*2*PI/n;return new Vector3(Sin(a)*r,y,Cos(a)*r);}
        for(int i=0;i<n;i++){
            Vector3 a=At(i,wide,0),b=At(i+1,wide,0),c=At(i+1,wide*1.05f,low),d=At(i,wide*1.05f,low);
            chips.Face(gold,a,b,c,d);chips.Face(deep,d*.94f+Vector3.up*(low*.06f),c*.94f+Vector3.up*(low*.06f),b*.94f,a*.94f);
            chips.Face(gold,d,c,c*.94f+Vector3.up*(low*.06f),d*.94f+Vector3.up*(low*.06f));
            if(i%2!=0)continue;
            var top=At(i+1,wide*1.18f,i%4==0?.205f:.160f);var end=At(i+2,wide*1.05f,low);
            chips.Face(gold,d,end,top);chips.Face(deep,end*.95f,d*.95f,top);
            var mid=At(i+1,wide*1.07f,low*.5f);Vector3 side=(At(i+2,1,0)-At(i,1,0)).normalized*.017f,up=Vector3.up*.021f;
            chips.Face(ruby,mid-side,mid+up,mid+side,mid-up);
            chips.Face(ruby,mid-side,mid-up,mid+side,mid+up);
        }
        var mesh=chips.Bake("Crown");
        mesh.uv=new Vector2[mesh.vertexCount]; // bright metal, see Enamel.shader
        var metal=new Material(enamel){name="Crown"};metal.SetFloat("_Surface",5);
        return Model(mesh,metal);
    }
}

public partial class Siege {
    const float fallen=5,honourTime=5,honourAt=9; // the broken gate first; and after the fireworks of a victory
    Archer champion;                              // who wears it
    Transform crown;float honoured=-99;           // when it began, on the clock of the match
    bool Honoured=>champion!=null&&posts.Contains(champion)&&clock-honoured<30&&(mode==Mode.Result||mode==Mode.Victory);
    // Seconds that the end of a lost match lasts.
    float ResultTime=>fallen+(!drill&&ranking[0].kills>0?honourTime:0);
    void HonourTick(){
        if(drill||clock-honoured<30||ranking[0].kills<=0)return;
        if(mode==Mode.Victory?clock-wonAt<honourAt:mode!=Mode.Result||timer>honourTime)return;
        honoured=clock;champion=ranking[0];honourFace=Vector3.zero;
        crown??=world.Crown();
        if(champion.walkFor>0)Post(champion,champion.place);
        Play(AudioCue.Crown);Log("Best defender: "+champion.name+", "+champion.kills);
    }
    void WearCrown(){
        if(crown==null)return;
        var head=champion!=null&&posts.Contains(champion)?champion.a.Head:null;
        crown.gameObject.SetActive(head!=null&&mode!=Mode.Ready);
        if(head==null)return;
        float u=ReducedMotion||mode!=Mode.Result&&mode!=Mode.Victory?1:Clamp01((clock-honoured-.55f)/.95f);
        // It comes down slowly and turns; at the end it sits a little askew, as crowns do.
        float down=1-(1-u)*(1-u),size=head.lossyScale.x;
        crown.position=head.position+head.rotation*new Vector3(0,.165f*size,.012f*size)+Vector3.up*(.95f*(1-down));
        crown.rotation=Quaternion.Slerp(Quaternion.Euler(0,360*(1-down),0),head.rotation*Quaternion.Euler(-7,0,4),SmoothStep(0,1,(u-.6f)/.4f));
        crown.localScale=Vector3.one*size;
        if(!Honoured||champion.a==null)return;
        // He raises his arms as soon as it sits.
        if(clock-honoured>1.5f&&Repeat(clock-honoured-1.5f,1.5f)<dt*2)champion.a.Cheer(1);
        float shine=clock-honoured-1.5f;
        if(shine>=0&&shine<1.1f&&!ReducedMotion)for(int i=0;i<10;i++){
            float a=i*.6283f+shine,r=(.12f+.55f*Sqrt(shine))*size;
            world.Spark(crown.position+new Vector3(Cos(a)*r,.08f+Sin(a)*r,-.05f),.10f*(1.1f-shine),.10f*(1.1f-shine),new Color(1,.86f,.45f,1.1f-shine));
        }
    }
    // His face and shoulders, over the card with his name.
    Direction.View HonourView(){
        var man=champion.a;float size=man.root.lossyScale.y,age=Max(0,clock-honoured);
        var face=man.Head?man.Head.position:man.root.position+Vector3.up*(2*size);
        // The head nods and turns; the camera does not.
        face=new Vector3(man.root.position.x,Lerp(honourFace.y,face.y,honourFace==Vector3.zero?1:.02f),man.root.position.z);
        honourFace=face;
        return new Direction.View{at=face+Vector3.up*(.10f*size),screen=new Vector2(540,560),pitch=7,
            yaw=Clamp(DeltaAngle(180,man.root.eulerAngles.y),-24,24)+6-2.2f*age,lens=24,distance=(8.2f-.18f*age)*size};
    }
    Vector3 honourFace;
    void HonourCard(){
        if(!Honoured||paused)return;
        float age=clock-honoured,a=SmoothStep(0,1,(age-.5f)/.35f);if(a<=0)return;
        Color F(Color c){c.a*=a;return c;}
        Fill(0,944,1080,206,F(new Color(.05f,.02f,.04f,.80f)),veilBand);
        Fill(0,944,1080,4,F(gold));Fill(0,1146,1080,4,F(gold));Gem(540,946,18*a,F(gold));
        Text(60,956,960,50,"Mbrojtësi më i mirë",36,F(cream),0,true);
        float pop=ReducedMotion?1:1+.16f*Exp(-Max(0,age-1.5f)*6)*(age>1.5f?1:0);
        Text(40,996,1000,96,Plain(champion.name),82*pop,F(Hex("FFD77C")));
        Text(60,1092,960,46,champion.kills+(champion.kills==1?" armik i mundur":" armiq të mundur")+"   ·   "+CeilToInt(timer)+" s",34,F(cream));
    }
}
