using UnityEngine;
using static UnityEngine.Mathf;

// The two hand targets of the machine gun are sockets on one rigid transform.
// Revolvers get separate aim and recoil curves. The feet and elbows are solved
// after the weight transfer, so lowering the pelvis doesn't lift the soles.
public sealed class MarksmanRig {
    public readonly Transform root;
    public readonly bool heavy;
    readonly Transform jacket,head,sash,drape;
    readonly Mesh cloth;
    readonly Vector3[] rest,flow;
    readonly float[] weights;
    sealed class Side { public Transform arm,cuff,hand,thigh,calf,boot,gun; }
    readonly Side[] limbs=new Side[2];
    float phase,lag,wind;
    public MarksmanRig(Valley world,Transform parent,bool automatic){
        root=parent;heavy=automatic;
        Transform Part(string k)=>world.Part((heavy?"Adem":"Isa")+k,root);
        jacket=Part("Jacket");head=Part("Head");sash=Part("Sash");drape=Part("Drape");
        head.localScale=new Vector3(.92f,.945f,.945f);
        cloth=drape.GetComponent<MeshFilter>().mesh;
        cloth.MarkDynamic();rest=cloth.vertices;flow=new Vector3[rest.Length];
        weights=new float[rest.Length];
        for(int i=0;i<weights.Length;i++)weights[i]=Clamp01(-rest[i].y/(heavy?1.28f:.26f));
        cloth.bounds=new Bounds(Vector3.down*.5f,Vector3.one*5);
        for(int i=0;i<2;i++){
            string k=i==0?"L":"R";
            limbs[i]=new Side{arm=Part(k+"Arm"),cuff=Part(k+"Cuff"),hand=Part(k+"Hand"),
                thigh=Part(k+"Thigh"),calf=Part(k+"Calf"),boot=Part(k+"Boot"),
                gun=heavy&&i==0?null:Part(k+"Gun")};
        }
    }
    public void Dispose()=>Object.Destroy(cloth);
    public Vector3 Muzzle(int i)=>limbs[i].gun.TransformPoint(0,heavy?.134f:.111f,heavy?1.04f:.437f);
    public Vector3 Port=>limbs[1].gun.TransformPoint(.088f,.163f,.024f);
    static float Kick(float t,float rate){
        float x=Clamp01(t*rate);
        return Sin(PI*Pow(x,.58f))*(1-x)*1.55f;
    }
    public Transform Pose(float time,float dt,float stride,float speed,float turn,float ready,float special,
                          float leftAge,float rightAge,Vector3 aim){
        float gait=SmoothStep(0,1,Clamp01(speed/3.6f));
        float old=phase;
        phase=Repeat(phase+stride/(1.48f*root.localScale.x),1);
        float wave=phase*PI*2,swing=Sin(wave)*gait,breath=Sin(3.51f*time);
        float left=Kick(leftAge,6.2f),right=Kick(rightAge,heavy?18f:6.2f);
        float recoil=Max(left,right),brace=heavy?special:0;
        float twist=heavy?15*ready:13*(left-right)+8*special*Sin(time*8);
        float yaw=twist+9*gait*Cos(wave);
        float lean=8*gait+ready*(heavy?9:4)+6*brace-5*recoil+breath*.9f;
        float roll=2*swing+Clamp(-turn,-5,5)+3*(left-right);
        var body=Quaternion.Euler(lean,yaw,roll);
        var pelvis=Quaternion.Euler(0,twist*.42f-7*gait*Cos(wave),0);
        float sink=.049f*ready+.186f*brace+.074f*special;
        var hip=new Vector3(.037f*swing+.061f*special,.993f+.009f*breath-.032f*gait*Cos(wave*2)-sink,.054f*ready-.032f*recoil);
        sash.SetLocalPositionAndRotation(hip,pelvis);
        jacket.SetLocalPositionAndRotation(hip,body);
        Vector3 sight=root.InverseTransformPoint(aim);
        var gaze=sight-(hip+Vector3.up*1.05f);
        float pitch=Atan2(-gaze.y,Max(.1f,gaze.z))*Rad2Deg;
        float glance=Atan2(gaze.x,Max(.1f,gaze.z))*Rad2Deg;
        head.SetLocalPositionAndRotation(hip+body*new Vector3(0,heavy?.829f:.812f,.035f),
            Quaternion.Euler(-3+ready*Clamp(pitch,0,17)*.65f-2.8f*recoil,
                ready*Clamp(glance,-29,29)+(1-ready)*11*Sin(time*2),roll*.45f));
        for(int i=1;i>=0;i--){
            var b=limbs[i];float sign=2*i-1;
            float p=Repeat(phase+(i==0?.5f:0),1);
            float t=Clamp01(p*2-1),lift=Sin(t*PI)*gait;
            float z=p<.5f?1-4*p:2*SmoothStep(0,1,t)-1;
            var ankle=new Vector3(sign*Lerp(.242f,.151f,gait),.106f+.194f*lift,
                Lerp(-sign*.19f, .37f*z,gait));
            EagleRig.Solve(b.thigh,b.calf,hip+pelvis*new Vector3(sign*.145f,-.04f,0),ankle,
                new Vector3(.42f*sign,0,1),.478f,.442f);
            b.boot.SetLocalPositionAndRotation(ankle,Quaternion.Euler(lift*(38-63*t),sign*(13-7*gait),0));
            var sh=hip+body*new Vector3(sign*.308f,.65f,0);
            Vector3 hand;
            Quaternion rot;
            if(heavy&&i==0){
                var rifle=limbs[1].gun;
                rot=rifle.localRotation*Quaternion.Euler(0,0,88);
                hand=rifle.localPosition+rifle.localRotation*new Vector3(-.029f,.05f,.418f);
            }else{
                float kick=i==1?right:left;
                float draw=heavy?ready:(i==1?ready:SmoothStep(0,1,InverseLerp(.11f,.85f,ready)));
                var low=hip+new Vector3(sign*(heavy?.22f:.371f),heavy?.344f:.156f,
                    (heavy?.34f:.202f)+.118f*sign*swing);
                // On the crossfire wind-up the guns clear the sash outwards,
                // then converge on the target in alternating arcs.
                if(!heavy)low.x+=sign*.066f*special;
                var high=heavy?sh+new Vector3(-.092f,-.126f,.353f):
                    sh+new Vector3(-sign*.062f,-.029f+.05f*special,.786f-.071f*special);
                hand=Vector3.Lerp(low,high,draw)+new Vector3(sign*.097f*Sin(draw*PI),.085f*kick,-.097f*kick);
                var line=sight-hand-Vector3.up*(heavy?.134f:.111f);
                var aimRot=Quaternion.LookRotation(line.normalized)*Quaternion.Euler(-kick*(heavy?3.5f:24),0,
                    heavy?-3:sign*(special*28+kick*11));
                if(!heavy){
                    float fan=Sin(draw*PI)*special;
                    hand.x+=sign*.208f*fan;
                    aimRot*=Quaternion.Euler(-22*fan,sign*46*fan,sign*33*fan);
                }
                var carry=heavy?Quaternion.Euler(26,-38,1):Quaternion.Euler(74,sign*22,sign*8);
                rot=Quaternion.Slerp(carry,aimRot,draw);
                b.gun.SetLocalPositionAndRotation(hand,rot);
            }
            EagleRig.Solve(b.arm,b.cuff,sh,hand,body*new Vector3(sign*.78f,-1,-.63f),.426f,.432f);
            b.hand.SetLocalPositionAndRotation(hand,rot);
        }
        // Inertia increases below the shoulders. The collar follows the
        // jacket rigidly, while the weighted hem lags on turns and on arrest.
        lag=Lerp(Clamp(lag-turn,-40,40),yaw,1-Exp(-dt*6));
        wind=Lerp(wind,gait+special*.33f,1-Exp(-dt*7));
        drape.SetLocalPositionAndRotation(heavy?hip+body*Vector3.up*.69f:hip,Quaternion.Euler(0,heavy?yaw:twist*.42f,0));
        float k=heavy?1:.22f;
        for(int j=0;j<rest.Length;j++){
            var v=rest[j];float f=weights[j],a=(lag-yaw)*Deg2Rad*f;
            float x=v.x*Cos(a)+v.z*Sin(a);
            v.z=v.z*Cos(a)-v.x*Sin(a)-f*k*(.106f+.39f*wind+.051f*Sin(7*time-5*f+x*4));
            v.x=x+f*k*.08f*Sin(5*time-4*f);
            v.y+=k*f*f*(.21f*wind+.05f*Sin(7*time-4*f+x*4));
            flow[j]=v;
        }
        cloth.vertices=flow;cloth.RecalculateNormals();
        return gait>.55f&&((old<.5f)!=(phase<.5f))?limbs[phase<.5f?1:0].boot:null;
    }
}
