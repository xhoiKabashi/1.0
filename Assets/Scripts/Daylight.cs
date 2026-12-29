using System.Collections.Generic;
using UnityEngine;
using UnityEngine.Rendering;
using static UnityEngine.Mathf;

public enum Hour{Day,Sunset,Night,Morning,Rain,Fog,Snow}

// The hours of the day, the weather and what lives in the valley: chimney smoke, torch fires, birds, rain and
// wind. Daylight.hlsl hands the light to every shader; here one hour slowly turns into the next.
public sealed partial class Valley {
    // The two torches at the gate, the two fires in the courtyard and the beacons on the road. The places come
    // from beacon in Art/District.py and firebasket in Art/Castle.py, which print them.
    static readonly Vector3[] lamps={
        new(-2.18f,3.05f,-.95f),new(3.85f,3.05f,-.95f),new(-8.32f,5.35f,12.20f),new(7.44f,5.35f,12.20f),
        new(1.03f,1.74f,-10.87f),new(10.25f,2.95f,-19.23f),new(-1.52f,2.70f,-17.32f),new(4.87f,2.37f,-24.88f),new(-2.42f,3.05f,-33.34f),new(12.10f,3.12f,-34.83f)
    };
    static readonly Vector3[] chimneys={new(-13.7f,14.3f,23.4f),new(-8.4f,12.9f,22.9f),new(-4.3f,12.6f,22.9f),new(.9f,15.3f,29.2f),new(-8.7f,14.3f,28.9f),new(21.3f,14.2f,23.7f)};
    // The light of every hour is in the Direction asset; here one look slowly turns into the next.
    static Direction Style=>Direction.Current;
    Direction.Look now=Style.Of(Hour.Day),before,after;
    float turning=1,turnTime=1;
    Light sunlight;
    public Hour hour{get;private set;}
    public void Daytime(Hour next,float seconds){
        if(next==hour&&seconds>0)return;
        hour=next;before=now;after=Style.Of(next);turnTime=Max(.01f,seconds);turning=seconds>0?0:1;
        if(seconds<=0){now=after;Shine(now);}
    }
    public bool Damp=>now.wet>.2f||now.snow>.2f;
    // The portrait room has its own light.
    void Relight(bool plain)=>Shine(plain?Direction.Plain:now);
    void Shine(Direction.Look k){
        k.sun=k.sun.normalized;
        Vector4 V(Color c)=>new(c.r,c.g,c.b,1);
        Shader.SetGlobalVector("_SunWay",new Vector4(k.sun.x,k.sun.y,k.sun.z,1));
        Shader.SetGlobalVector("_SunTint",V(k.light));Shader.SetGlobalVector("_SkyTint",V(k.sky));
        Shader.SetGlobalVector("_SkyTop",V(k.skyTop));Shader.SetGlobalVector("_SkyLow",V(k.skyLow));Shader.SetGlobalVector("_SkyCloud",V(k.clouds));Shader.SetGlobalVector("_Terrace",V(k.terrace));
        Shader.SetGlobalVector("_Weather",new Vector4(k.wet,k.lamps,k.wind,k.snow));
        Shader.SetGlobalVector("_Mist",new Vector4(.80f*k.sky.r,.83f*k.sky.g,.86f*k.sky.b,k.mist));
        // The light edge of the cast follows the sky. At night the moon draws it brighter, so grey armies stay clear.
        float moon=k.lamps*k.lamps;
        Shader.SetGlobalVector("_CastRim",new Vector4(.46f*Lerp(1,k.sky.r,.55f)+.22f*moon,.44f*Lerp(1,k.sky.g,.55f)+.32f*moon,.38f*Lerp(1,k.sky.b,.35f)+.46f*moon)*Style.castEdge);
        // The torches at the gate burn at every hour, the haze and the darker foreground give the picture its depth.
        var style=Style;
        Shader.SetGlobalVector("_Gate",new Vector4(style.gateLight,0,0,1));
        Shader.SetGlobalVector("_Haze",new Vector4(style.haze.x,style.haze.y,style.hazeStrength,1));
        Shader.SetGlobalVector("_HazeTint",new Vector4(style.hazeColour.r,style.hazeColour.g,style.hazeColour.b,1));
        Shader.SetGlobalVector("_Fore",new Vector4(-style.foregroundReach.x,-style.foregroundReach.y,style.foreground,1));
        Shader.SetGlobalVector("_Craft",new Vector4(style.relief,style.weathering,0,1));
        if(tint!=null){tint.postExposure.Override(k.exposure);tint.contrast.Override(k.contrast);tint.saturation.Override(k.saturation);warmth.temperature.Override(k.warmth);}
        if(paneLight)paneLight.color=new Color(1,1,1,Clamp01(k.lamps*1.5f-.15f));
        if(!sunlight)sunlight=RenderSettings.sun;
        if(sunlight)sunlight.transform.rotation=Quaternion.LookRotation(-k.sun);
        if(clouds)clouds.GetComponent<Renderer>().sharedMaterial.color=k.clouds;
        foreach(var (mat,day) in mists)mat.color=new Color(day.r*k.clouds.r,day.g*k.clouds.g,day.b*k.clouds.b,day.a);
    }

    // The windows of the keep and the town light up in the evening. Art/Castle.py and Art/District.py paint
    // every opening in one of these colours; a warm pane goes in front of most of them.
    static readonly int[] openings={0x2b2529,0x2e2730,0x372632};
    readonly List<Vector3> panes=new();
    Material paneLight;
    void Panes(Mesh mesh){
        if(!mesh.isReadable)return;
        var v=mesh.vertices;var n=mesh.normals;var c=mesh.colors32;var t=mesh.triangles;
        if(c.Length==0)return;
        for(int i=0;i<t.Length;i+=3){
            int a=t[i];
            if(n[a].z>-.9f||System.Array.IndexOf(openings,(c[a].r<<16)|(c[a].g<<8)|c[a].b)<0)continue;
            for(int j=0;j<3;j++)panes.Add(v[t[i+j]]+Vector3.back*.03f);
        }
    }
    void LightWindows(){
        if(panes.Count==0)return;
        var c=new Color32[panes.Count];var t=new int[panes.Count];
        for(int i=0;i<t.Length;i++){
            t[i]=i;var p=panes[i-i%3];
            // Somebody is at home behind two windows in three; brighter at the sill, where the candle stands.
            float home=Hash((int)Floor(p.x*1.1f)*7+(int)Floor(p.z*.5f)*13);
            c[i]=Color.Lerp(new Color(1,.62f,.24f,home<.67f?1:0),new Color(1,.86f,.52f,home<.67f?1:0),Hash(i-i%3+3));
        }
        var mesh=new Mesh{name="Lit windows",indexFormat=IndexFormat.UInt32};
        mesh.vertices=panes.ToArray();mesh.colors32=c;mesh.triangles=t;mesh.RecalculateBounds();
        paneLight=new Material(Shader.Find("Sprites/Default")){name="Lit windows",renderQueue=2720};
        var r=Model(mesh,paneLight).GetComponent<MeshRenderer>();r.shadowCastingMode=ShadowCastingMode.Off;r.receiveShadows=false;
        panes.Clear();
    }

    // Soft round sprites that face the camera, all in one mesh.
    sealed class Cloudlet {
        public readonly Mesh mesh;readonly Vector3[] at;readonly Color[] ink;readonly Vector4[] uv;readonly int room;int used;
        public Vector3 right,up;
        public Cloudlet(string name,int count){
            room=count;at=new Vector3[count*4];ink=new Color[count*4];
            uv=new Vector4[count*4];var tri=new int[count*6];
            for(int i=0;i<count;i++){
                uv[i*4]=new(0,0);uv[i*4+1]=new(1,0);uv[i*4+2]=new(0,1);uv[i*4+3]=new(1,1);
                int k=i*4,j=i*6;tri[j]=k;tri[j+1]=k+2;tri[j+2]=k+1;tri[j+3]=k+1;tri[j+4]=k+2;tri[j+5]=k+3;
            }
            mesh=new Mesh{name=name};mesh.MarkDynamic();mesh.vertices=at;mesh.SetUVs(0,uv);mesh.colors=ink;mesh.triangles=tri;
            mesh.bounds=new Bounds(Vector3.zero,Vector3.one*400);
        }
        // kind and own: see Plume.shader. 0 is a soft dot.
        public void Put(Vector3 p,float wide,float high,Color c,float kind=0,float own=0)=>Put(p,right*wide,up*high,c,kind,own);
        public void Put(Vector3 p,Vector3 a,Vector3 b,Color c,float kind=0,float own=0){
            if(used>=room)return;
            int k=used++*4;
            for(int j=k;j<k+4;j++){uv[j].z=kind;uv[j].w=own;}
            at[k]=p-a-b;at[k+1]=p+a-b;at[k+2]=p-a+b;at[k+3]=p+a+b;ink[k]=ink[k+1]=ink[k+2]=ink[k+3]=c;
        }
        public void Send(){
            for(int k=used*4;k<at.Length;k++){at[k]=Vector3.zero;ink[k]=default;}
            used=0;mesh.vertices=at;mesh.SetUVs(0,uv);mesh.colors=ink; // not colors32: the heart of a flame is brighter than 1
        }
    }
    const int puffs=9;
    Cloudlet air;
    Transform showers;Material streaks;
    const float fallHeight=20,fallSpeed=27;
    Mesh flock;Vector3[] wings;const int birds=9;
    Renderer flockView;

    void Live(){
        var mat=PlumeMaterial();
        if(mat){
            air=new Cloudlet("Smoke and fires",chimneys.Length*puffs+(lamps.Length-2)*3+2+wisps+beams+mostBillows+mostSparks);
            var t=Model(air.mesh,mat);var r=t.GetComponent<MeshRenderer>();r.shadowCastingMode=ShadowCastingMode.Off;r.receiveShadows=false;
        }
        Rainfall();Snowfall();Flock();InitMarks();Raise();
        var places=new Vector4[10];
        for(int i=0;i<10;i++)places[i]=new Vector4(lamps[i].x,lamps[i].y,lamps[i].z,i<2?1.1f:i<4?.75f:1.25f);
        Shader.SetGlobalVectorArray("_Lamps",places);
        Shine(now);
    }
    // Two layers of streaks fall as one piece and take turns, so rain costs nothing per frame.
    void Rainfall(){
        const int n=620;
        var v=new Vector3[n*4];var c=new Color32[n*4];var uv=new Vector2[n*4];var t=new int[n*6];
        for(int i=0;i<n;i++){
            var foot=new Vector3((Hash(i*5+1)-.5f)*52,Hash(i*5+2)*fallHeight,Lerp(-46,34,Hash(i*5+3))+6);
            float tall=1.0f+1.1f*Hash(i*5+4),thin=.017f+.012f*Hash(i*5);
            var top=foot+new Vector3(tall*.13f,tall,0);int k=i*4,j=i*6;
            v[k]=foot-Vector3.right*thin;v[k+1]=foot+Vector3.right*thin;v[k+2]=top-Vector3.right*thin;v[k+3]=top+Vector3.right*thin;
            c[k]=c[k+1]=new Color32(214,228,240,120);c[k+2]=c[k+3]=new Color32(214,228,240,20);
            t[j]=k;t[j+1]=k+2;t[j+2]=k+1;t[j+3]=k+1;t[j+4]=k+2;t[j+5]=k+3;
        }
        var mesh=new Mesh{name="Rain",vertices=v,colors32=c,uv=uv,triangles=t};mesh.RecalculateBounds();
        streaks=new Material(Shader.Find("Sprites/Default")){name="Weather rain",renderQueue=2760};
        showers=new GameObject("Rain").transform;
        for(int k=0;k<2;k++){
            var layer=Model(mesh,streaks,showers);layer.localPosition=Vector3.up*(k*fallHeight);
            var r=layer.GetComponent<MeshRenderer>();r.shadowCastingMode=ShadowCastingMode.Off;r.receiveShadows=false;
        }
        showers.gameObject.SetActive(false);
    }
    // Flakes fall the same way, slower, and drift from side to side.
    Transform snowfall;Material flakes;const float drift=3.4f;
    void Snowfall(){
        var soft=PlumeMaterial();if(!soft)return;
        const int n=520;
        var v=new Vector3[n*4];var c=new Color32[n*4];var uv=new Vector2[n*4];var t=new int[n*6];
        for(int i=0;i<n;i++){
            var at=new Vector3((Hash(i*7+1)-.5f)*52,Hash(i*7+2)*fallHeight,Lerp(-46,34,Hash(i*7+3))+6);
            float s=.085f+.085f*Hash(i*7+4);int k=i*4,j=i*6;
            v[k]=at+new Vector3(-s,-s,0);v[k+1]=at+new Vector3(s,-s,0);v[k+2]=at+new Vector3(-s,s,0);v[k+3]=at+new Vector3(s,s,0);
            uv[k]=new(0,0);uv[k+1]=new(1,0);uv[k+2]=new(0,1);uv[k+3]=new(1,1);
            c[k]=c[k+1]=c[k+2]=c[k+3]=new Color32(250,252,255,235);
            t[j]=k;t[j+1]=k+2;t[j+2]=k+1;t[j+3]=k+1;t[j+4]=k+2;t[j+5]=k+3;
        }
        var mesh=new Mesh{name="Snow",vertices=v,colors32=c,uv=uv,triangles=t};mesh.RecalculateBounds();
        flakes=new Material(soft){name="Atmosphere motes",renderQueue=2760};
        snowfall=new GameObject("Snow").transform;
        for(int k=0;k<2;k++){
            var layer=Model(mesh,flakes,snowfall);layer.localPosition=Vector3.up*(k*fallHeight);
            var r=layer.GetComponent<MeshRenderer>();r.shadowCastingMode=ShadowCastingMode.Off;r.receiveShadows=false;
        }
        snowfall.gameObject.SetActive(false);
    }
    // Banks of fog that crawl over the moat and the meadow, low, so that they hide no one's head.
    const int wisps=16;
    void Wisps(float seconds){
        if(now.mist<.05f)return;
        for(int i=0;i<wisps;i++){
            float wide=5.5f+4*Hash(i+70),span=48+wide*2,x=Repeat(seconds*(.35f+.35f*Hash(i+71))+span*Hash(i+72),span)-span*.5f;
            float z=Lerp(-44,-3,Hash(i*3+73)),side=Clamp01(1-Abs(x)/(span*.5f));
            air.Put(new Vector3(x,.7f+.5f*Hash(i+74),z),wide,1.25f+.7f*Hash(i+75),new Color(.90f,.92f,.94f,.30f*now.mist*Min(1,side*4)));
        }
    }
    // The low sun of the morning and the evening shines in soft beams over the town. They stand behind the last
    // terrace, so that no name and no soldier is ever under them.
    const int beams=4;const float beamPlace=24,beamInk=.34f;
    void Beams(float seconds){
        if(now.beams<.02f)return;
        var way=new Vector3(now.sun.x,Max(now.sun.y,.62f*Abs(now.sun.x)),0).normalized; // steep enough to cross the roofs
        var across=new Vector3(-way.y,way.x,0);
        var ink=Color.Lerp(now.light*(1/Max(.01f,now.light.maxColorComponent)),new Color(1,.94f,.80f),.5f);
        for(int i=0;i<beams;i++){
            float wide=1.3f+1.1f*Hash(i+90),breath=.78f+.22f*Sin(seconds*(.16f+.05f*i)+i*2.1f);
            ink.a=beamInk*now.beams*breath;
            air.Put(new Vector3(-15+10.5f*i+2*Hash(i+94)+.5f*Sin(seconds*.07f+i),15,beamPlace+.3f*i),way*23,across*wide,ink);
        }
    }
    // Light, fire and fireworks that the battle asks for: they are drawn with the next picture.
    const int mostSparks=1300;
    readonly List<(Vector3 at,float wide,float high,Color ink,float kind,float own)> sparks=new(mostSparks);
    public void Spark(Vector3 at,float wide,float high,Color ink,float kind=0,float own=0){if(sparks.Count<mostSparks)sparks.Add((at,wide,high,ink,kind,own));}
    // What Plume.shader draws: a flame, and a billow of smoke of this age, 0 to 1.
    const float Flame=1;
    static float Billow(float age)=>2+Clamp(age,0,.99f);
    public void Glow(Vector3 at,Color tint,float strength){
        Shader.SetGlobalVector("_Glow",new Vector4(at.x,at.y,at.z,strength));
        Shader.SetGlobalVector("_GlowTint",new Vector4(tint.r,tint.g,tint.b,1));
    }
    // The heart of a flame: above 1, so that it glows (Plume.shader and the bloom).
    public static Color Hot(float r,float g,float b,float a){float k=Style.fire;return new Color(r*k,g*k,b*k,a);}
    // A fire that eats at the castle, with the dark smoke over it.
    public void Blaze(Vector3 at,float size,float strength,float seconds,int seed){
        if(strength<=.02f)return;
        Spark(at+Vector3.up*(.5f*size),1.9f*size,1.7f*size,new Color(1,.46f,.13f,.42f*strength*(.9f+.1f*Sin(seconds*13+seed))));
        for(int k=0;k<8;k++){
            // Smoke that has just left the fire is lit by it.
            float u=Repeat(seconds*(.30f+.04f*Hash(seed+k))+k/8f,1),s=(.60f+1.35f*u)*size;
            var ink=Color.Lerp(new Color(.42f,.20f,.10f),new Color(.17f,.15f,.16f),Min(1,u*4));ink.a=.48f*strength*Min(1,u*7)*(1-u);
            Spark(at+new Vector3((1.4f*now.wind+.5f)*u*u*size+.3f*Sin(seconds+k*2+seed)*u,(1.0f+3.8f*u)*size,.1f),s,s,ink,Billow(u),Hash(seed+k*5));
        }
        for(int k=0;k<6;k++){
            // Tall ones behind, low ones in front, none like its neighbour.
            float s=(k<3?.80f+.45f*Hash(seed+k*3):.42f+.25f*Hash(seed+k*3))*size;
            Spark(at+new Vector3(((k%3-1)*.36f+(k<3?0:.20f)+.22f*(Hash(seed+k*13)-.5f))*size,.82f*s,-.05f*k),.74f*s,s,Hot(.62f,.27f,.06f,.78f*strength),Flame,Hash(seed+k)*9+k);
        }
        for(int k=0;k<5;k++){
            float u=Repeat(seconds*(.55f+.3f*Hash(seed+k*7))+Hash(seed+k),1),s=.045f*size*(1-.6f*u);
            Spark(at+new Vector3((.8f*(Hash(seed+k*11)-.5f)+.5f*now.wind*u+.12f*Sin(seconds*5+k*2))*size,(.8f+2.4f*u)*size,-.1f),s,s,Hot(1,.50f,.14f,strength*(1-u)));
        }
    }
    // The smoke out of the holes in the wall (Damage.cs).
    const int mostBillows=40;
    readonly List<(Vector3 at,Vector3 way,float size,float life,float age,float own,Color ink)> billows=new(mostBillows);
    void Smoulders(float dt){
        for(int i=billows.Count-1;i>=0;i--){
            var b=billows[i];b.age+=dt;float u=b.age/b.life;
            if(u>=1){billows.RemoveAt(i);continue;}
            billows[i]=b;var ink=b.ink;ink.a*=Min(1,u*6)*(1-u);float s=b.size*(.38f+.62f*u);
            air.Put(b.at+b.way*b.age+Vector3.right*(.5f*now.wind*u*u),s,s,ink,Billow(u),b.own);
        }
    }
    void Flock(){
        // Beak, tail, left and right side, left and right wing tip, the front and the back of the wings.
        wings=new Vector3[birds*8];var c=new Color32[birds*8];var up=new Vector3[birds*8];var t=new List<int>();
        for(int i=0;i<birds;i++){
            int k=i*8;for(int j=0;j<8;j++){c[k+j]=new Color32(34,32,37,255);up[k+j]=Vector3.up;}
            foreach(int j in new[]{0,3,2, 2,3,1, 6,2,4, 2,7,4, 6,5,3, 3,5,7})t.Add(k+j);
        }
        flock=new Mesh{name="Birds"};flock.MarkDynamic();flock.vertices=wings;flock.colors32=c;flock.normals=up;flock.uv=new Vector2[birds*8];
        flock.triangles=t.ToArray();flock.bounds=new Bounds(Vector3.zero,Vector3.one*400);
        var feather=new Material(enamel);feather.SetFloat("_Surface",0);
        flockView=Model(flock,feather).GetComponent<MeshRenderer>();flockView.shadowCastingMode=ShadowCastingMode.Off;
    }
    // Six crows wheel over the town; three more cross the valley now and then.
    Vector3 Flight(int i,float t){
        if(i<6){
            float a=t*(.21f+.012f*i)+i*.62f+(i%2)*.5f,r=1+.13f*Sin(t*.31f+i*2);
            return new Vector3(-3.5f+10.5f*r*Cos(a),15.2f+1.1f*Sin(t*.37f+i*1.3f)+.5f*(i%3),29+4.2f*r*Sin(a));
        }
        float u=Repeat(t+6,46)-6,side=(int)Floor((t+6)/46)%2==0?1:-1;
        var flight=new Vector3(side*(-24+u*4.6f),9.5f+.4f*Sin(t*.9f+i),-19+u*.7f);
        return flight+(i-7)*new Vector3(-side*.9f*Abs(i-7),.15f,1.3f);
    }
    public void Living(float seconds,float dt,bool calm){
        if(turning<1){
            turning=Min(1,turning+dt/turnTime);
            now=Direction.Look.Between(before,after,SmoothStep(0,1,turning));Shine(now);
        }
#if UNITY_EDITOR
        // A change in the Inspector shows at once.
        else{now=Style.Of(hour);Shine(now);}
#endif
        if(air!=null){
            var lens=camera.transform;air.right=lens.right;air.up=lens.up;
            var grey=new Color(.86f*now.sky.r,.86f*now.sky.g,.88f*now.sky.b);
            for(int i=0;i<chimneys.Length;i++)for(int k=0;k<puffs;k++){
                float life=8.5f+1.5f*Hash(i),u=Repeat(seconds/life+(k+.4f*Hash(i*9+k))/puffs+Hash(i+40),1);
                float lean=(1.6f+2.2f*now.wind)*u*u;
                var p=chimneys[i]+new Vector3(lean+.28f*u*Sin(seconds*.6f+k*2.1f+i),.1f+5.2f*u*(1-.25f*u),.2f);
                float size=.26f+1.05f*u;grey.a=.66f*Min(1,u*9)*(1-u)*(1-.5f*now.wet);
                air.Put(p,size*1.25f,size*1.18f,grey,Billow(u),Hash(i*9+k));
            }
            for(int i=0;i<2;i++)air.Put(lamps[i]+Vector3.up*.16f,.30f,.50f,Hot(1,.52f,.15f,.85f),Flame,i*.37f); // the torches at the gate
            float fire=Clamp01(now.lamps*2.6f);
            if(fire>.02f)for(int i=2;i<lamps.Length;i++){
                float big=i<4?1.15f:1;
                air.Put(lamps[i],1.55f*big,1.55f*big,new Color(1,.50f,.16f,.30f*fire*(.92f+.08f*Sin(seconds*11+i))));
                air.Put(lamps[i]+Vector3.up*(.36f*big),.46f*big,.66f*big,Hot(1,.50f,.14f,.80f*fire),Flame,i*.37f);
                air.Put(lamps[i]+Vector3.up*(.20f*big),.36f*big,.44f*big,Hot(1,.56f,.18f,.70f*fire),Flame,i*.37f+.5f);
            }
            Beams(seconds);Wisps(seconds);
            Smoulders(dt);
            foreach(var s in sparks)air.Put(s.at,s.wide,s.high,s.ink,s.kind,s.own);
            sparks.Clear();air.Send();
        }
        bool pours=now.wet>.02f&&!calm;
        if(showers.gameObject.activeSelf!=pours)showers.gameObject.SetActive(pours);
        if(pours){
            showers.SetPositionAndRotation(Vector3.down*Repeat(seconds*fallSpeed,fallHeight),Quaternion.Euler(0,camera.transform.eulerAngles.y,0));
            streaks.color=new Color(1,1,1,now.wet);
        }
        bool snows=now.snow>.02f&&!calm&&snowfall;
        if(snowfall&&snowfall.gameObject.activeSelf!=snows)snowfall.gameObject.SetActive(snows);
        if(snows){
            snowfall.SetPositionAndRotation(new Vector3(1.1f*Sin(seconds*.5f),-Repeat(seconds*drift,fallHeight),.4f*Cos(seconds*.37f)),Quaternion.Euler(0,camera.transform.eulerAngles.y,0));
            flakes.color=new Color(1,1,1,now.snow);
        }
        // Birds sleep at night and hide from the rain and the snow.
        bool flies=now.wet+now.snow+now.mist<.3f&&now.lamps<.7f&&!calm;
        flockView.enabled=flies;
        if(flies){
            for(int i=0;i<birds;i++){
                var p=Flight(i,seconds);var way=(Flight(i,seconds+.1f)-p).normalized;
                var side=Vector3.Cross(Vector3.up,way).normalized;
                float beat=Sin(seconds*(8.5f+i*.35f)+i*2),glide=SmoothStep(0,1,.5f+1.2f*Sin(seconds*.7f+i*1.9f));
                var lift=Vector3.up*(Lerp(.10f,.30f*beat,glide)+.04f);int k=i*8;const float s=.80f;
                wings[k]=p+way*(.32f*s);wings[k+1]=p-way*(.36f*s);wings[k+2]=p-side*(.07f*s);wings[k+3]=p+side*(.07f*s);
                wings[k+4]=p-side*(.80f*s)-way*(.16f*s)+lift*s;wings[k+5]=p+side*(.80f*s)-way*(.16f*s)+lift*s;
                wings[k+6]=p+way*(.15f*s);wings[k+7]=p-way*(.09f*s);
            }
            flock.vertices=wings;
        }
        Settle(dt);
    }
}

public partial class Siege {
    Hour? hourWanted; // -hour night, for pictures and tests
    // Two waves for each part of the day, so that even a short match sees the evening and the night. The great
    // enemies come out of the fog, over the snow and by night, where the fireworks of the victory belong.
    static readonly Hour[] hours={Hour.Day,Hour.Day,Hour.Sunset,Hour.Sunset,Hour.Night,Hour.Night,Hour.Fog,
        Hour.Morning,Hour.Rain,Hour.Rain,Hour.Day,Hour.Sunset,Hour.Snow,Hour.Snow,
        Hour.Morning,Hour.Day,Hour.Rain,Hour.Fog,Hour.Sunset,Hour.Night,Hour.Night};
    Hour HourOf(int number)=>hourWanted??(drill||capture?Hour.Day:hours[(Max(1,number)-1)%hours.Length]);
}
