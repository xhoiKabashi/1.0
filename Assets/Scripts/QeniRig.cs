using UnityEngine;
using static UnityEngine.Mathf;

// The Mountain Hound's articulated body. Mesh bind axes follow the export:
// local +Z is forward and the torso pivot sits at the heart of the chest.
// The rig owns no simulation; Siege.Qeni feeds it a motion snapshot every tick.
public struct QeniMotion {
    public float travel,gait;          // metres this tick, 0..1 locomotion blend
    public int mode;                   // 0 run/idle, 1 crouch, 2 leap, 3 crush, 4 feed, 5 howl
    public float action;               // 0..1 progress inside the current beat
    public float crouch,pitch,roll,yaw,bodyX,bodyZ,bob;
    public float headPitch,headYaw,jaw,headLift,headReach;
    public float tailPitch,tailYaw;
    public float shiver;               // torso shake while tearing at the kill
}

public sealed class QeniRig {
    public readonly Transform root,torso,head,jaw,tail0,tail1;
    readonly Transform[] upper=new Transform[4],lower=new Transform[4];
    readonly Vector3 bindTorso,bindHead;
    float phase;

    public QeniRig(Valley world,Transform parent){
        root=parent;
        torso=world.Part("QeniTorso",root);
        bindTorso=torso.localPosition;
        // Mesh pivots are exported in dog space. Parent with worldPositionStays so each
        // joint keeps its bind offset while every child follows its parent's rotation.
        head=world.Part("QeniHead",root);head.SetParent(torso,true);bindHead=head.localPosition;
        jaw=world.Part("QeniJaw",root);jaw.SetParent(head,true);
        tail0=world.Part("QeniTail0",root);tail0.SetParent(torso,true);
        tail1=world.Part("QeniTail1",root);tail1.SetParent(tail0,true);
        string[] names={"ForeL","ForeR","HindL","HindR"};
        for(int i=0;i<4;i++){
            upper[i]=world.Part("Qeni"+names[i]+"Upper",root);
            upper[i].SetParent(torso,true);
            lower[i]=world.Part("Qeni"+names[i]+"Lower",root);
            lower[i].SetParent(upper[i],true);
        }
        Reset();
    }

    public void Reset(){
        phase=0;
        torso.localPosition=bindTorso;torso.localRotation=Quaternion.identity;
        head.localPosition=bindHead;head.localRotation=Quaternion.identity;
        jaw.localRotation=Quaternion.identity;
        tail0.localRotation=tail1.localRotation=Quaternion.identity;
        for(int i=0;i<4;i++){upper[i].localRotation=lower[i].localRotation=Quaternion.identity;}
    }

    public void Pose(in QeniMotion m,float time,float dt){
        // A hound's bound covers roughly 1.75 body lengths per cycle. Root scale keeps
        // the cadence locked to ground speed whether it stalks or charges.
        float scale=Max(.01f,root.localScale.x);
        phase=Repeat(phase+m.travel/(1.75f*scale),1f);
        float p=phase*2*PI;
        float g=Clamp01(m.gait);
        float fL=Sin(p),fR=Sin(p+.23f),hL=Sin(p+PI+.19f),hR=Sin(p+PI-.12f);
        float foreFront=-31f*g,hindFront=-30f*g;
        float fl=foreFront*fL,fr=foreFront*fR,hl=hindFront*hL,hr=hindFront*hR;
        float fll=24f*g*Max(0f,-fL)+5f*g,flr=24f*g*Max(0f,-fR)+5f*g;
        float hll=21f*g*Max(0f,-hL)+8f*g,hlr=21f*g*Max(0f,-hR)+8f*g;
        float bob=g*(.035f+.04f*Abs(Sin(p))),pitch=-6.5f*g*Sin(p),roll=2.2f*g*Sin(p+.45f);
        float headPitch=0,headYaw=0,jawOpen=3f,headLift=0,headReach=0;
        float tailPitch=-4f+Sin(time*1.7f)*4f,tailYaw=Sin(time*1.15f)*7f;
        // The pose beats override the gait while planted. `action` drives only secondary
        // motion (shake, heave, jaw chomp); impact timing belongs to Siege.
        switch(m.mode){
            case 1: // coiled crouch before the pounce
                fl=-18f;fr=-16f;hl=17f;hr=19f;
                fll=flr=35f;hll=hlr=29f;
                tailPitch=-24f;tailYaw=Sin(time*7f)*12f;
                break;
            case 2: // airborne, forelegs reaching, hind legs driving
                fl=fr=-56f;hl=hr=46f;
                fll=flr=12f;hll=hlr=8f;
                tailPitch=10f;tailYaw=Sin(time*6f)*5f;
                break;
            case 3: // crush: legs braced wide under the landing
                fl=-12f;fr=-13f;hl=17f;hr=15f;
                fll=21f;flr=23f;hll=25f;hlr=24f;
                tailPitch=-26f;tailYaw=Sin(time*9f)*14f;
                break;
            case 4: { // feed: braced, shoulders working, head buried in the kill
                fl=-10f;fr=-11f;hl=15f;hr=14f;
                fll=18f;flr=19f;hll=22f;hlr=21f;
                tailPitch=-22f+10f*Sin(time*9f);
                tailYaw=Sin(time*16f)*28f;
                break;
            }
            case 5: // howl: chest up, forelegs planted, muzzle to the sky
                fl=4f;fr=4f;hl=9f;hr=9f;
                fll=flr=7f;hll=hlr=12f;
                tailPitch=-31f;tailYaw=Sin(time*3.4f)*9f;
                break;
        }
        // Idle breathing and tail sway keep the stalk alive between beats.
        float idle=(1f-g);
        bob+=idle*(.012f*Sin(time*2.15f)+.006f*Sin(time*3.7f+1f));
        roll+=idle*1.4f*Sin(time*.73f);
        pitch+=idle*1.1f*Sin(time*1.24f+.6f);
        headPitch+=m.headPitch+(m.mode==0?idle*3.2f*Sin(time*.83f):0);
        headYaw+=m.headYaw+(m.mode==0?idle*8f*Sin(time*.61f+.4f):0);
        jawOpen+=m.jaw;
        tailPitch+=m.tailPitch;tailYaw+=m.tailYaw;
        if(m.mode==0)tailYaw+=Sin(time*1.15f)*7f;
        torso.localPosition=bindTorso+new Vector3(m.bodyX,m.bob-m.crouch+bob,m.bodyZ);
        torso.localRotation=Quaternion.Euler(m.pitch+pitch,m.yaw,m.roll+roll+m.shiver*Sin(time*58f));
        head.localPosition=bindHead+new Vector3(0,headLift+m.headLift,headReach+m.headReach);
        head.localRotation=Quaternion.Euler(headPitch,headYaw,m.shiver*6f*Sin(time*54f+1f));
        jaw.localRotation=Quaternion.Euler(-jawOpen,0,0);
        tail0.localRotation=Quaternion.Euler(tailPitch,tailYaw,0);
        tail1.localRotation=Quaternion.Euler(tailPitch*.55f+Sin(time*5.2f)*4f,tailYaw*1.15f,0);
        upper[0].localRotation=Quaternion.Euler(fl,0,0);lower[0].localRotation=Quaternion.Euler(fll,0,0);
        upper[1].localRotation=Quaternion.Euler(fr,0,0);lower[1].localRotation=Quaternion.Euler(flr,0,0);
        upper[2].localRotation=Quaternion.Euler(hl,0,0);lower[2].localRotation=Quaternion.Euler(hll,0,0);
        upper[3].localRotation=Quaternion.Euler(hr,0,0);lower[3].localRotation=Quaternion.Euler(hlr,0,0);
    }
}
