using UnityEngine;
using static UnityEngine.Mathf;

// Skënderbeu's body. Siege owns where he stands, when a blow lands and how high he
// leaps; this class only chooses frames from the motion clips to match those times.
public sealed class EagleRig {
    public readonly Transform root,sword,shield;
    readonly HeroModel model;
    readonly Transform[] bones;
    readonly HeroPose pose,mix,held;
    readonly HeroCape cape;
    readonly Mesh collar;
    readonly int hips,spine,spine2,neck,head,rightHand;
    readonly HeroModel.Clip idle,walk,run,impact;
    readonly HeroModel.Clip[] blows;
    // Pairs of (fraction of the blow, clip frame). The middle pair is the moment of contact
    // and must match Siege.contact, which decides when the damage lands.
    static readonly Vector2[][] beats={
        new Vector2[]{new(0,7),new(.24f,14),new(.476f,19.5f),new(.72f,25),new(1,31)},
        new Vector2[]{new(0,9),new(.24f,18),new(.471f,24.5f),new(.72f,30),new(1,37)},
        new Vector2[]{new(0,7),new(.17f,16),new(.4f,27),new(.69f,33),new(1,44)},
        new Vector2[]{new(0,11),new(.10f,17),new(.40f,29),new(.602f,38),new(.76f,43),new(1,56)}};
    const float headHeight=1.93f;
    float phase,time,fade,fadeTime,bank,glance;
    int playing=-2;

    public static void Preload(){HeroModel.Load("Kastrioti");HeroModel.Load("Isa");HeroModel.Load("Adem");ArmsMan.Preload();}

    public EagleRig(Valley world,Transform parent){
        root=parent;model=HeroModel.Load("Kastrioti");
        int n=model.names.Length;
        bones=new Transform[n];
        for(int i=0;i<n;i++){
            var b=bones[i]=new GameObject(model.names[i]).transform;
            int up=model.parent[i];
            b.SetParent(up<0?root:bones[up],false);
            b.localPosition=up<0?model.joint[i]:model.joint[i]-model.joint[up];
        }
        var skin=new GameObject("Kastrioti body").AddComponent<SkinnedMeshRenderer>();
        skin.transform.SetParent(root,false);
        skin.sharedMesh=model.mesh;skin.sharedMaterial=model.material;
        skin.bones=bones;skin.rootBone=bones[0];
        skin.quality=SkinQuality.Bone4;
        skin.localBounds=new Bounds(Vector3.zero,Vector3.one*5);
        hips=model.Bone("Hips");spine=model.Bone("Spine");spine2=model.Bone("Spine2");
        neck=model.Bone("Neck");head=model.Bone("Head");rightHand=model.Bone("RightHand");
        idle=model.clips["Idle"];walk=model.clips["Walk"];run=model.clips["Run"];impact=model.clips["Impact"];
        blows=new[]{model.clips["SlashA"],model.clips["SlashB"],model.clips["Spin"],model.clips["Attack"]};
        pose=new HeroPose(model.animated);mix=new HeroPose(model.animated);held=new HeroPose(model.animated);

        // The sculpted head, beard, coif and goat helmet from the portrait are kept.
        foreach(string part in new[]{"Head","Whiskers","Helm","Crest","Mail","Beard"}){
            var t=world.Part("Kastrioti"+part,root);
            t.localScale=new Vector3(.864f,.91f,.888f);
            Fix(t,head,new Vector3(0,headHeight,.012f),Quaternion.identity);
        }
        collar=Collar();
        var gorget=new GameObject("Gorget");
        gorget.AddComponent<MeshFilter>().sharedMesh=collar;
        gorget.AddComponent<MeshRenderer>().sharedMaterial=bones[head].GetComponentInChildren<MeshRenderer>().sharedMaterial;
        Fix(gorget.transform,bones[neck]?neck:spine2,Vector3.zero,Quaternion.identity);
        // In the bind pose the fists point outwards with the thumbs forward: the blade
        // leaves the thumb side and its edge faces the knuckles.
        sword=world.Part("KastriotiSabre",root);sword.localScale=Vector3.one*.93f;
        Fix(sword,rightHand,model.joint[rightHand]+new Vector3(.108f,-.042f,.035f),Quaternion.Euler(90,0,0));
        shield=world.Part("KastriotiShield",root);
        int left=model.Bone("LeftForeArm");
        Fix(shield,left,model.joint[left]+new Vector3(-.25f,.135f,.01f),Quaternion.LookRotation(Vector3.up,Vector3.forward));
        cape=new HeroCape(model,bones,root);
    }
    // Attach a rigid piece to a bone at a place given in the bind pose.
    void Fix(Transform t,int bone,Vector3 at,Quaternion turn){
        t.SetParent(bones[bone],false);
        t.localPosition=at-model.joint[bone];t.localRotation=turn;
    }
    // Steel neck guard between the breastplate and the beard.
    static Mesh Collar(){
        const int n=28;
        float[] y={1.66f,1.70f,1.74f,1.79f,1.84f,1.855f},r={.178f,.170f,.142f,.128f,.130f,.120f};
        var v=new Vector3[n*y.Length];var c=new Color32[v.Length];var tri=new int[n*(y.Length-1)*6];
        for(int j=0;j<y.Length;j++)for(int i=0;i<n;i++){
            float a=i*2*PI/n;
            v[j*n+i]=new Vector3(Sin(a)*r[j]*1.02f,y[j]-.03f*Cos(a),.02f+Cos(a)*r[j]);
            c[j*n+i]=j>=4||j==1?new Color32(150,104,50,235):new Color32(92,95,101,215);
            if(j==y.Length-1)continue;
            int k=(j*n+i)*6,b=j*n+(i+1)%n,d=j*n+i;
            tri[k]=d;tri[k+1]=d+n;tri[k+2]=b;tri[k+3]=b;tri[k+4]=d+n;tri[k+5]=b+n;
        }
        var m=new Mesh{name="Gorget",vertices=v,colors32=c,triangles=tri};
        m.RecalculateNormals();
        return m;
    }
    public void Dispose()=>Object.Destroy(collar);

    public Vector3 Edge(float t)=>sword.TransformPoint(-.221f*t*t*t,.197f+1.495f*t,.013f);

    static float Frame(Vector2[] keys,float u){
        for(int i=1;i<keys.Length;i++)
            if(u<=keys[i].x)return Lerp(keys[i-1].y,keys[i].y,InverseLerp(keys[i-1].x,keys[i].x,u));
        return keys[^1].y;
    }
    void Apply(float jump){
        for(int i=0;i<model.animated;i++)bones[i].localRotation=pose.turn[i];
        bones[hips].localPosition=model.joint[hips]+pose.hip+Vector3.up*jump;
    }
    // Rotate a bone about axes of the whole figure, after its clip rotation.
    void Turn(int bone,Quaternion q){
        var world=root.rotation*q*Quaternion.Inverse(root.rotation);
        bones[bone].rotation=world*bones[bone].rotation;
    }
    public void StandForPortrait(){
        // At ease: weight on both legs, sabre lowered, shield carried in front of the hip.
        for(int i=0;i<pose.turn.Length;i++)pose.turn[i]=Quaternion.identity;
        pose.hip=Vector3.zero;
        mix.Sample(idle,0);
        for(int i=0;i<pose.turn.Length;i++)
            if(model.names[i].Contains("HandThumb")||model.names[i].Contains("HandIndex")||model.names[i].Contains("HandPinky"))pose.turn[i]=mix.turn[i];
        void Set(string b,float x,float y,float z)=>pose.turn[model.Bone(b)]=Quaternion.Euler(x,y,z);
        Set("RightShoulder",0,0,-6);Set("LeftShoulder",0,0,6);
        Set("RightArm",0,8,-62);Set("LeftArm",50,-6,58);
        Set("RightForeArm",0,-20,-6);Set("LeftForeArm",0,70,0);
        Set("RightHand",0,30,0);
        Set("LeftUpLeg",0,0,-3);Set("RightUpLeg",0,0,3);
        Apply(0);
        // Seen this close, the eagle on the shield should stand upright.
        shield.rotation=Quaternion.LookRotation(shield.forward,root.up);
        cape.Reset();
        for(int i=0;i<150;i++)cape.Step(i/60f,1f/60,0);
    }
    // The sabre held up at arm's length, seen by the whole wall.
    void Salute(float up){
        void Point(int bone,Vector3 now,Vector3 want)=>bones[bone].rotation=
            Quaternion.Slerp(Quaternion.identity,Quaternion.FromToRotation(now,root.rotation*want),up)*bones[bone].rotation;
        int arm=model.Bone("RightArm"),fore=model.Bone("RightForeArm");
        Point(arm,bones[fore].position-bones[arm].position,new Vector3(.62f,.78f,.12f));
        Point(fore,bones[rightHand].position-bones[fore].position,new Vector3(.20f,.97f,.12f));
        Point(rightHand,sword.up,new Vector3(-.10f,.99f,.05f));
        Turn(head,Quaternion.Euler(-7*up,6*up,0));
    }
    // Returns the boot that has just landed, for dust and footsteps.
    public Transform Pose(int step,float u,float pace,float jump,float now,float dt,float stride,float turnDelta,float alert,float salute=0,float hurt=-1){
        float s=root.localScale.y;
        time+=dt;
        if(step!=playing){
            // Carry the old pose into the new action instead of cutting.
            if(playing!=-2){held.Copy(pose);fadeTime=step>=0?.052f:.17f;fade=fadeTime;}
            playing=step;
        }
        Transform landed=null;
        if(step>=0){
            pose.Sample(blows[step],Frame(beats[step],u));
            phase=0;
        }else{
            float speed=pace*4.22f;
            float strideMix=SmoothStep(0,1,InverseLerp(1.9f,3.7f,speed));
            float length=Lerp(walk.speed*(walk.frames-1),run.speed*(run.frames-1),strideMix)/30;
            float old=phase;
            phase=Repeat(phase+Clamp(stride/s/length,-2.5f*dt,2.5f*dt),1);
            pose.Sample(walk,phase*(walk.frames-1));
            mix.Sample(run,phase*(run.frames-1));pose.Blend(mix,strideMix);
            float still=1-SmoothStep(0,1,InverseLerp(.12f,.95f,speed));
            mix.Sample(idle,Repeat(time*30,idle.frames-1));pose.Blend(mix,still);
            if(still<.5f&&FloorToInt(old*2)!=FloorToInt(phase*2))
                landed=bones[model.Bone(phase<.5f?"LeftFoot":"RightFoot")];
        }
        if(hurt>=0){
            // The blow that he takes on the shield: 0 to 1 through the clip.
            mix.Sample(impact,hurt*(impact.frames-1));
            pose.Blend(mix,Min(SmoothStep(0,1,hurt/.10f),1-SmoothStep(0,1,(hurt-.72f)/.28f)));
        }
        if(fade>0){
            float w=fade/fadeTime;pose.Blend(held,w*w*(3-2*w));
            fade=Max(0,fade-dt);
        }
        Apply(jump/s);
        // Lean into corners and let the head lead the turn.
        float rate=step>=0?0:Clamp(turnDelta/(dt*275),-1,1);
        bank=Lerp(bank,rate,1-Exp(-dt*8));
        glance=Lerp(glance,step>=0?0:rate*24+(1-alert)*17*Sin(now*.83f),1-Exp(-dt*7));
        Turn(spine,Quaternion.Euler(0,bank*7,-bank*7));
        Turn(neck,Quaternion.Euler(0,glance*.45f,0));
        Turn(head,Quaternion.Euler(0,glance*.55f,0));
        if(salute>0)Salute(salute);
        cape.Step(now,dt,Clamp01(pace*.8f+(step>=0?.35f:0)));
        return landed;
    }
}
