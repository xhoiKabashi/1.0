using System.Collections.Generic;
using UnityEngine;
using static UnityEngine.Mathf;

// The castle shows how the gate is doing. At three quarters, half and a quarter of its life stone
// breaks out round the arch, falls and lies there, and smoke rises from the holes. A repair clears it.
public sealed partial class Valley {
    public const int Scars=3;
    static readonly float[] scarAt={.75f,.5f,.25f};
    public static int ScarsAt(float life){int n=0;foreach(float f in scarAt)if(life<=f)n++;return n;}
    // Where stone breaks out: right of the middle of the gate, up, the face of the wall there, and how
    // wide. Between the arch, the banners and the galleries, so that nothing hides them.
    static readonly Vector4[][] holes={
        new[]{new Vector4(2.62f,3.9f,-.19f,.50f),new Vector4(-4.6f,1.75f,-.97f,.72f)},
        new[]{new Vector4(-2.7f,3.2f,-.19f,.52f),new Vector4(4.55f,1.6f,-.97f,.78f),new Vector4(7.9f,2.3f,-.72f,.85f)},
        new[]{new Vector4(2.68f,2.7f,-.19f,.50f),new Vector4(-2.62f,4.4f,-.19f,.48f),new Vector4(-7.4f,2.3f,-.60f,.95f)}
    };
    static readonly Color32[] stone={new(196,184,166,255),new(182,169,150,255),new(160,149,133,255),new(143,133,119,255)};
    readonly Transform[] torn=new Transform[Scars],rubble=new Transform[Scars];
    ParticleSystem smoke;
    static float Hash(int n){float f=Sin(n*12.9898f)*43758.547f;return f-Floor(f);}

    sealed class Chips {
        readonly List<Vector3> v=new(),n=new();readonly List<Color32> c=new();readonly List<int> t=new();
        public void Face(Color32 ink,params Vector3[] p){
            var normal=Vector3.Cross(p[1]-p[0],p[2]-p[0]).normalized;int at=v.Count;
            foreach(var q in p){v.Add(q);n.Add(normal);c.Add(ink);}
            for(int i=2;i<p.Length;i++){t.Add(at);t.Add(at+i-1);t.Add(at+i);}
        }
        // A block with knocked corners.
        public void Stone(Vector3 at,float size,int seed,Color32 ink){
            var turn=Quaternion.Euler(Hash(seed)*50-25,Hash(seed+1)*360,Hash(seed+2)*50-25);
            var p=new Vector3[8];
            for(int i=0;i<8;i++){
                var q=new Vector3((i&1)*2-1,((i>>1&1)*2-1)*.68f,((i>>2&1)*2-1)*.82f);
                p[i]=at+turn*(q*(size*.5f*(.72f+.4f*Hash(seed*8+i))));
            }
            foreach(var f in new[]{new[]{0,2,3,1},new[]{5,7,6,4},new[]{4,6,2,0},new[]{1,3,7,5},new[]{2,6,7,3},new[]{4,0,1,5}})
                Face(ink,p[f[0]],p[f[1]],p[f[2]],p[f[3]]);
        }
        public Mesh Bake(string name){
            var m=new Mesh{name=name};m.SetVertices(v);m.SetNormals(n);m.SetColors(c);m.SetTriangles(t,0);
            m.SetUVs(0,v.ConvertAll(_=>new Vector2(1,0)));m.RecalculateBounds();return m;
        }
    }
    void Scar(){
        var rock=new Material(enamel);rock.SetFloat("_Surface",0);
        float mid=Frame.At(570,1221).x;
        for(int s=0;s<Scars;s++){
            var chips=new Chips();
            for(int k=0;k<holes[s].Length;k++){
                var h=holes[s][k];int seed=s*100+k*17+3;
                var at=new Vector3(mid+h.x,h.y,h.z-.03f);
                const int n=11;
                var rim=new Vector3[n];
                for(int i=0;i<n;i++){
                    float a=-i*2*PI/n;rim[i]=at+new Vector3(Cos(a),Sin(a)*.86f,0)*(h.w*(.68f+.5f*Hash(seed+i)));
                }
                // The rubble core shows round the darkness of the hole.
                for(int i=0;i<n;i++)chips.Face(new Color32(122,101,80,255),at,rim[i],rim[(i+1)%n]);
                for(int i=0;i<n;i++){
                    var q=at+Vector3.back*.02f;
                    chips.Face(new Color32(38,31,30,255),q,q+(rim[i]-at)*.74f,q+(rim[(i+1)%n]-at)*.74f);
                }
                for(int i=0;i<4;i++){
                    // Cracks run on through the wall.
                    float a=Hash(seed+30+i)*.9f+i*PI/2,reach=h.w*(1.5f+.9f*Hash(seed+40+i));
                    Vector3 way=new(Cos(a),Sin(a),0),side=new Vector3(-way.y,way.x,0)*.045f;
                    var knee=at+way*(h.w+reach*.35f)+side*2.2f;
                    var ink=new Color32(52,42,39,255);
                    chips.Face(ink,at+way*(h.w*.7f)+side,knee+side*.6f,knee-side*.6f,at+way*(h.w*.7f)-side);
                    chips.Face(ink,knee+side*.6f,at+way*(h.w+reach),knee-side*.6f);
                }
                for(int i=0;i<3;i++)
                    chips.Stone(at+new Vector3((i-1)*h.w*.62f,-h.w*(.78f-.12f*Abs(i-1)),-.02f),h.w*.46f,seed+60+i,stone[(k+i)%3]);
            }
            torn[s]=Model(chips.Bake("Broken stone "+s),rock);
            // It lies at the foot of the towers, clear of the three lanes.
            var pile=new Chips();int count=9+3*s;
            for(int i=0;i<count;i++){
                int seed=s*200+i*7+11;float side=i%2==0?1:-1,size=.24f+.16f*s*Hash(seed+5)+.24f*Hash(seed);
                float x=side*(2.5f+1.75f*Hash(seed+1)),z=-.75f-(1.0f+.3f*s)*Hash(seed+2);
                pile.Stone(new Vector3(mid+x,size*.26f,z),size,seed,stone[i%4]);
            }
            rubble[s]=Model(pile.Bake("Fallen stone "+s),rock);
        }
        smoke=Motes("Gate smoke",90,1,1,1,1,1,new Color(1,1,1,.62f),Vector3.zero,0,.35f);
        var emission=smoke.emission;emission.enabled=false;
        var swell=smoke.sizeOverLifetime;swell.size=new ParticleSystem.MinMaxCurve(1,AnimationCurve.EaseInOut(0,.35f,1,1));
        Scarred(0,0);
    }
    // How many of the three stages show; fall is how far the newest stones still are above the ground.
    public void Scarred(int stages,float fall){
        for(int s=0;s<Scars;s++){
            torn[s].gameObject.SetActive(s<stages);rubble[s].gameObject.SetActive(s<stages);
            rubble[s].localPosition=Vector3.up*(s==stages-1?fall:0);
        }
    }
    public Vector3 Hole(int stage,int k){
        var h=holes[stage][k%holes[stage].Length];return new Vector3(Frame.At(570,1221).x+h.x,h.y,h.z-.15f);
    }
    public void Smoulder(Vector3 at,float strength,int seed){
        smoke.Emit(new ParticleSystem.EmitParams{
            position=at,velocity=new Vector3(.25f+.5f*Hash(seed),1.05f+.5f*Hash(seed+1),-.25f),
            startSize=1.3f+.9f*strength*Hash(seed+2),startLifetime=1.5f+.7f*Hash(seed+3),
            startColor=Color.Lerp(new Color(.52f,.49f,.47f,.55f),new Color(.23f,.21f,.21f,.8f),strength)
        },1);
    }
}

public partial class Siege {
    int scars,wisps;float scarAt=-9,nextWisp;
    // Once per tick: compare the wall with the life of the gate.
    void Wear(){
        int now=Valley.ScarsAt((float)hp/Max(1,maxHp));
        if(now>scars){
            scarAt=clock;Play(AudioCue.GateHit,.6f);
            for(int s=scars;s<now;s++)for(int k=0;k<3;k++){
                var at=world.Hole(s,k);
                for(int j=0;j<4;j++)Puff(at,new Vector3(Sin(j*2.4f+k)*1.6f,.6f-.5f*j,-1.2f),1.9f);
            }
        }
        scars=now;
        if(scars==0||clock<nextWisp)return;
        nextWisp=clock+(ReducedMotion?.5f:.26f)/scars;wisps++;
        // Every hole takes its turn; near the end small flames lick out of them.
        int from=wisps%scars;var hole=world.Hole(from,wisps/scars);
        world.Smoulder(hole,(scars-1)*.5f,wisps*5);
        if(scars==Valley.Scars&&wisps%2==0)Puff(hole,new Vector3(.2f*Sin(wisps),1.5f,-.1f),.85f,flame);
    }
    void ShowWear(){
        float u=Clamp01((clock-scarAt)/.5f);
        world.Scarred(scars,3.1f*(1-u*u));
    }
}
