using UnityEngine;
using static UnityEngine.Mathf;

// Twice in a match at most, the camera rides with the bullet of a sniper: slowly out of the barrel, over the road
// and the walls, up to the silent viewer it is meant for. Whoever writes while it flies is missed by a hand.
// How often and how far apart is in the Direction asset.
public sealed partial class Valley {
    // A bullet as long as a hand, so that it can be seen: a copper jacket, a pointed nose, a boat tail.
    public Transform Bullet(){
        var copper=new Color32(226,132,66,255);var dark=new Color32(150,78,38,255);var brass=new Color32(244,190,96,255);
        (float z,float r)[] line={(-.105f,.021f),(-.080f,.029f),(-.020f,.030f),(.020f,.029f),(.055f,.022f),(.085f,.012f),(.105f,.002f)};
        var chips=new Chips();const int n=18;
        Vector3 At(int i,int k){float a=i*2*PI/n;return new Vector3(Cos(a)*line[k].r,Sin(a)*line[k].r,line[k].z);}
        for(int i=0;i<n;i++){
            chips.Face(dark,Vector3.forward*line[0].z,At(i+1,0),At(i,0));
            // The marks of the barrel show how it spins.
            for(int k=0;k<line.Length-1;k++)chips.Face(k==1&&i%3==0?dark:k>3?brass:copper,At(i,k),At(i+1,k),At(i+1,k+1),At(i,k+1));
        }
        var mesh=chips.Bake("Bullet");mesh.uv=new Vector2[mesh.vertexCount]; // bright metal, see Enamel.shader
        var metal=new Material(enamel){name="Bullet"};metal.SetFloat("_Surface",5);
        return Model(mesh,metal);
    }
}

public partial class Siege {
    sealed class Flight{
        public Sniper by;public Archer prey;public Vector3 from,to;
        public float age,length,rise,landed=-1,side;public bool hit;public Transform root;
    }
    const float outOfBarrel=.55f,firstMetre=1.1f,afterHit=1.8f;
    Flight flight;int killCams,killCamWave;
    bool KillCamDue=>!drill&&!studio&&!ReducedMotion&&!crowd&&!mask&&!CastHolds&&!portraitView&&eagle==null&&shooter==null&&qeni==null&&
        flight==null&&killCams<Style.killCams&&(killCams==0||wave-killCamWave>=Style.killCamGap);
    // Meanwhile the battle goes at a fraction of its speed.
    float FlightPace=>flight==null?1:flight.landed<0?.13f:Lerp(.22f,.75f,SmoothStep(0,1,(flight.age-flight.landed)/afterHit));
    void EndFlight(){if(flight==null)return;Destroy(flight.root.gameObject);flight=null;}

    void Follow(Sniper s){
        killCams++;killCamWave=wave;
        var f=flight=new Flight{by=s,prey=s.prey,from=s.a.Muzzle,to=s.prey.a.Chest,root=world.Bullet()};
        s.prey=null;Fire(s,f.to);
        foreach(var line in tags)if(line!=null)foreach(var t in line)t.alpha=0;
        // High enough over the heads of everybody who stands before him.
        for(int row=f.prey.row+1;row<Frame.Rows.Length;row++){
            float z=Frame.Slot(row,2).z,u=InverseLerp(f.from.z,f.to.z,z),x=Lerp(f.from.x,f.to.x,u);
            for(int i=0;i<Frame.Columns[row].Length;i++){
                var slot=Frame.Slot(row,i);if(Abs(slot.x-x)>2.2f)continue;
                f.rise=Max(f.rise,(slot.y+3.0f-Lerp(f.from.y,f.to.y,u))/(4*u*(1-u)));
            }
        }
        f.rise=Clamp(f.rise,.6f,7);
        f.length=Vector3.Distance(f.from,f.to);
        f.side=f.to.x>f.from.x?-1:1; // the camera stays on the side of the middle of the castle
    }
    Vector3 Along(Flight f,float way){float u=way/f.length;return Vector3.LerpUnclamped(f.from,f.to,u)+Vector3.up*(4*f.rise*u*(1-u));}
    Vector3 Heading(Flight f,float way)=>(Along(f,way+.05f)-Along(f,way-.05f)).normalized;

    // Whose bullet it is: his name across the picture from the shot to the fall, over his head and clear of the chat.
    void KillCard(){
        var f=flight;if(f==null||paused)return;
        bool there=posts.Contains(f.prey);
        if(f.landed<0?!there:!f.hit&&!there)return; // the streamer has just removed him
        float a=SmoothStep(0,1,f.age/.18f),since=f.landed<0?-1:f.age-f.landed;
        if(since>=0)a*=1-SmoothStep(0,1,(since-afterHit+.25f)/.25f);
        if(a<=0)return;
        Color F(Color c){c.a*=a;return c;}
        const float top=424,high=158;
        var edge=since<0||f.hit?new Color(.93f,.16f,.12f):mint;
        Fill(0,top,1080,high,F(new Color(.05f,.02f,.04f,.84f)),veilBand);
        Fill(0,top,1080,4,F(edge));Fill(0,top+high-4,1080,4,F(edge));
        float pop=since<0?1:1+.14f*Exp(-since*7);
        Text(40,top+6,1000,92,Plain(f.prey.name),80*pop,F(white));
        string what=since<0?"në shënjestër":f.hit?"u vra":"shpëtoi!";
        Text(364,top+100,400,46,what,36,F(since<0||f.hit?scarlet:mint));
        Fill(564-label.CalcSize(new GUIContent(what)).x/2-50,top+104,38,38,F(white),aimBadge);
    }

    // On real time, after the ticks: the battle is slow, the bullet has a clock of its own.
    void FlightCamera(float seconds){
        var f=flight;if(f==null)return;
        f.age+=seconds;
        float air=Clamp(f.length/24,1.5f,2.4f),x=Clamp01((f.age-outOfBarrel)/air);
        float way=f.age<outOfBarrel?firstMetre*f.age/outOfBarrel:Lerp(firstMetre,f.length,.5f*x+.5f*SmoothStep(0,1,x));
        if(f.landed<0&&x>=1){
            f.landed=f.age;f.hit=posts.Contains(f.prey)&&Silent(f.prey);
            if(f.hit)Fell(f.prey,Heading(f,f.length-.1f),true);
            else{
                // He has written while it was on its way.
                var by=f.to+Vector3.right*(f.side*.9f)+Vector3.forward*.5f;
                wake??=new EagleEffects();wake.Burst(by,clock);Scatter(by);Play(AudioCue.ArrowImpact);
                if(posts.Contains(f.prey))Spared(f.prey);
            }
        }
        if(f.landed>=0&&f.age-f.landed>afterHit){EndFlight();return;}
        if(x>.9f&&f.landed<0&&!Silent(f.prey))f.to+=Vector3.right*(f.side*seconds*3.5f);
        var at=Along(f,way);var ahead=Heading(f,way);
        f.root.gameObject.SetActive(f.landed<0);
        f.root.SetPositionAndRotation(at,Quaternion.LookRotation(ahead)*Quaternion.Euler(0,0,1300*f.age));
        // Beside the muzzle at first, then close behind the bullet, and at last it stops a few steps before him.
        float join=SmoothStep(0,1,(f.age-.40f)/.8f),stop=SmoothStep(0,1,(way-f.length+9)/8);
        float back=Lerp(Lerp(4.5f,.66f,join),5.3f,stop),aside=Lerp(Lerp(1.25f,.13f,join),1.1f,stop),up=Lerp(Lerp(1.75f,.13f,join),.9f,stop);
        var mount=way-back;var right=Vector3.Cross(Vector3.up,ahead).normalized;
        var eye=(mount<0?f.from+Heading(f,0)*mount:Along(f,mount))+right*(f.side*aside)+Vector3.up*up;
        eye.y=Max(eye.y,1.1f);
        var sight=Vector3.Lerp(at+ahead*Lerp(-.9f,1.2f,join)+Vector3.up*(.95f*(1-join)),f.to+Vector3.up*.05f,stop);
        float lens=Lerp(Lerp(40,46,join),40,stop);
        // The middle of what TikTok leaves clear lies above the middle of the picture.
        SetLens(eye,Quaternion.LookRotation(sight-eye)*Quaternion.Euler(lens*.07f,0,0),lens,.06f);
        ClearLens(sight+Vector3.down*1.9f,1.2f,1.4f);
        wake??=new EagleEffects();
        if(f.landed>=0){
            // Seen from so near the large sparks would hide him: a ring and a few short strokes.
            float t=(f.age-f.landed)/.45f;if(t>=1||!f.hit)return;
            wake.Ring(f.to-ahead*.35f,ahead,.12f+.75f*Sqrt(t),.8f*(1-t));
            for(int k=0;k<9;k++){
                var ray=(right*Cos(k*.7f)+Vector3.Cross(ahead,right)*Sin(k*.7f)-ahead*.4f)*(.7f+.3f*Sin(k*2.4f));
                wake.Streak(f.to-ahead*.35f+ray*(.75f*Sqrt(t)),f.to-ahead*.35f+ray*(.75f*t),.012f,.004f,1-t,.2f*(1-t));
            }
            return;
        }
        // Its wake in the air: a pale line and rings that open.
        for(int k=0;k<7;k++){
            float a=way-.10f-k*.55f,b=a-.55f;if(b<0)break;
            wake.Streak(Along(f,a),Along(f,b),.012f+.007f*k,.019f+.007f*k,.42f*(1-k/7f),.42f*(1-(k+1)/7f));
        }
        for(int k=0;k<5;k++){
            float place=(Floor(way/.9f)-k)*.9f,gap=way-place;if(place<.2f)break;
            wake.Ring(Along(f,place),Heading(f,place),.03f+.075f*Sqrt(gap),.5f*Clamp01(1-gap/4.2f));
        }
    }
}
