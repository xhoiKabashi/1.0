using UnityEngine;
using static UnityEngine.Mathf;

// The ram and the siege tower: their wheels, the log or the bridge, and the men who push and shoot. The parts
// come from Art/Works.py. Actor builds one of these instead of a soldier and poses it with the same numbers.
public sealed class Engine {
    public readonly bool ram;
    readonly Transform frame,arm;
    readonly Transform[] wheels=new Transform[4];
    readonly float radius;
    readonly Actor[] crew;readonly int pushers;
    readonly Vector3 rest;
    float turned,pushed;
    // Set by Siege: 0 to 1 through one blow of the ram, and how far the bridge is down.
    public float work,bridge;
    const float smallMan=1.24f;

    public Engine(Valley v,Transform parent,string role){
        ram=role=="Ram";
        frame=v.Part(role+"House",parent);arm=v.Part(ram?"RamLog":"TowerBridge",frame);rest=arm.localPosition;
        radius=ram?.92f:.80f;
        for(int i=0;i<4;i++){
            var w=wheels[i]=v.Part(role+"Wheel",parent);
            float s=i%2==0?-1:1,z=i<2?-1:1;
            w.localPosition=ram?new Vector3(s*1.62f,radius,z*2.1f):new Vector3(s*2.22f,radius,z*1.35f);
        }
        // Behind an engine two men push; two more haul inside the ram, three shoot from the tower.
        string[] men=ram?new[]{"GuardRaider","Roman","Serb","Greek"}:new[]{"Roman","GuardRaider","Serb","Serb","Serb"};
        crew=new Actor[men.Length];pushers=ram?4:2;
        for(int i=0;i<men.Length;i++){
            var a=crew[i]=new Actor(v,men[i],i<pushers?smallMan*1.04f:smallMan);
            a.root.SetParent(parent,false);float s=i%2==0?-1:1;
            a.root.localPosition=ram?new Vector3(s*(i<2?1.05f:.80f),0,i<2?-4.2f:-1.9f)
                :i<2?new Vector3(s*1.25f,0,-3.1f):new Vector3((i-3)*.95f,7.05f,i==3?.55f:-.15f);
            if(i>=pushers)a.root.GetChild(0).gameObject.SetActive(false); // no shadow on the road from up there
        }
    }
    // Where the crossbowmen's bolts and the firepots leave.
    public Vector3 Muzzle(int man)=>crew[pushers+man%Max(1,crew.Length-pushers)].Muzzle;
    // A man who pushed it outlives it by a moment.
    public Actor Release(int man){crew[man].root.SetParent(null,true);loose|=1<<man;return crew[man];}
    int loose;
    public Vector3 Top=>frame.TransformPoint(new Vector3(0,8.4f,.8f));
    public void Pose(float time,float dt,float way,float act,float jolt){
        turned=Repeat(turned+way/radius*Rad2Deg,360);
        for(int i=0;i<4;i++)wheels[i].localRotation=Quaternion.Euler(turned,0,0);
        pushed+=way;
        bool rolls=dt>0&&way/dt>.2f;
        // Heavy timber on a rough road.
        float rough=rolls?1:0;
        float blow=ram?Hammer(work):0;
        frame.localPosition=new Vector3(0,.028f*rough*Abs(Sin(pushed*1.9f)),ram&&work>.12f&&work<.3f?-.06f*(1-(work-.12f)/.18f):0);
        frame.localRotation=Quaternion.Euler((rough*.7f*Sin(pushed*1.3f)-.6f*jolt),0,rough*.8f*Sin(pushed*.9f)+jolt*.35f*Sin(time*31));
        if(ram){
            float swing=rolls?.12f*Sin(time*2.1f):blow;
            arm.localPosition=rest+new Vector3(0,.10f*swing*swing,swing);
            arm.localRotation=Quaternion.Euler(-1.6f*swing,0,0);
        }else arm.localRotation=Quaternion.Euler(Lerp(-88,16,SmoothStep(0,1,bridge)),0,0);
        for(int i=0;i<crew.Length;i++){
            if((loose>>i&1)!=0)continue;
            bool pushes=i<pushers;
            crew[i].Pose(pushes?pushed*2.73f+i:i*1.7f,pushes&&rolls?1:0,pushes?0:Clamp01(act),0,time+i*2.3f);
        }
    }
    // The log is hauled back slowly, falls forward and bounces off the doors; the blow lands at .12.
    static float Hammer(float u)=>u<=0?0:u<.12f?Lerp(-1.25f,.75f,u/.12f*(u/.12f)):u<.24f?Lerp(.75f,.1f,(u-.12f)/.12f):Lerp(.1f,-1.25f,SmoothStep(0,1,(u-.24f)/.7f));
}
