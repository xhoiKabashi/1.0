using System.Collections.Generic;
using UnityEngine;
using UnityEngine.Rendering;
using UnityEngine.Rendering.Universal;
using static UnityEngine.Mathf;

public sealed partial class Valley {
    void Patina(string id,List<Vector3> points,List<Color32> paint){
        bool mount=id.StartsWith("Bay")||id.StartsWith("Ivory")||id.StartsWith("Onyx");
        for(int i=0;i<points.Count;i++){
            var p=points[i];
            if(mount){
                if(id.EndsWith("Knight")){
                    float k=SmoothStep(1,.79f,InverseLerp(.68f,.93f,p.y));
                    p.x*=k;p.y=.71f+(p.y-.71f)*(p.y>.71f?.87f:1);
                }
                if(id.EndsWith("Neck")&&p.y>.59f)p.x*=.88f;
                points[i]=p;
            }
            Color col=paint[i];
            float f=.78f+PerlinNoise(p.x*16+p.y*5,p.z*11+p.y*17)*.24f;
            if(col.r>.8f&&col.g>.79f)f+=.1f;
            paint[i]=new Color(col.r*f,col.g*f*.99f,col.b*f,1);
        }
    }
    Mesh Highlands(){
        // Broad glacial valleys cut by a second set of narrow ridges.
        var v=new List<Vector3>();var indices=new List<int>();var colors=new List<Color32>();
        const int w=400,n=49;
        for(int layer=0;layer<3;layer++){
            for(int j=0;j<n;j++)for(int k=0;k<w;k++){
                float u=j/(n-1f),x=(k-w/2)*.52f;
                float q=x+6*layer;
                float a=PerlinNoise(q*.073f+44,19+layer*.75f);
                float peak=19.8f+9*a+layer*2.4f+3*Sin(q*.23f)+1.32f*Sin(.55f*q);
                float z=70+layer*13+u*16;
                float h=0,freq=.087f,gain=4.5f;
                for(int i=0;i<5;i++){
                    float f=PerlinNoise((x+122+1.95f*Sin(u*4+q*.32f))*freq,z*freq*.6f);
                    h+=gain*(.51f-Abs(2*f-1));gain*=.53f;freq*=2.08f;
                }
                float y=peak*Pow(u,.69f)+h;
                float snow=SmoothStep(0,1,InverseLerp(24,27,y+2.6f*h-1.09f*layer));
                var c=Color.Lerp(new Color(.085f,.235f,.34f),new Color(.31f,.495f,.65f),.15f*layer+.41f*u+.068f*h);
                colors.Add(Color.Lerp(c,new Color(.94f,.89f,.795f),snow));
                int b=v.Count;
                v.Add(new Vector3(x,y,z));
                if(j*k!=0){
                    indices.Add(b-w-1);indices.Add(b-1);indices.Add(b);
                    indices.Add(b);indices.Add(b-w);indices.Add(b-w-1);
                }
            }
        }
        var mesh=new Mesh(){name="Krujë highlands"};
        mesh.SetVertices(v);mesh.SetTriangles(indices,0);mesh.SetColors(colors);mesh.RecalculateNormals();return mesh;
    }
    void Dress(){
        // Treat each material family independently, leaving the pennant and
        // torch highlights as focal points against slate and damp limestone.
        var town=GameObject.Find("District")??GameObject.Find("Krujë Citadel");
        if(!town) Debug.LogWarning("District hierarchy unavailable");
        else foreach(var m in town.GetComponentsInChildren<MeshFilter>()){
            string id=m.name;
            if(id.Contains("Pines")){m.gameObject.SetActive(false);continue;}
            if(id.Contains("Hillside")){
                if(!m.sharedMesh.isReadable)continue;
                var mesh=m.mesh;
                var colors=mesh.colors32;var verts=mesh.vertices;var uv=mesh.uv;
                for(int i=0;i<colors.Length;i++){
                    var p=verts[i];float x=p.x,z=p.z;
                    float wide=PerlinNoise(x*.37f,z*.37f),fine=PerlinNoise(x*3,z*3);
                    float traffic=Exp(-Pow((uv[i].x-1.69f)*3.8f,2));
                    float verge=SmoothStep(0,1,InverseLerp(3.4f,4.6f,uv[i].x));
                    float value=.58f+.37f*wide+.21f*fine-.16f*traffic+.065f*verge;
                    var c=colors[i];c.a=(byte)Clamp(c.a*value,40,255);colors[i]=c;
                }
                mesh.colors32=colors;
                m.GetComponent<Renderer>().material.SetFloat("_Surface",1);
                continue;
            }
            if(id.Contains("Northern Alps")){
                m.sharedMesh=Highlands();continue;
            }
            if(id.Contains("Range"))continue;
            if(!m.sharedMesh.isReadable)continue;
            if(id.Contains("Meadow")){
                m.GetComponent<Renderer>().material.SetColor("_Tint",new Color(.77f,.94f,.75f));continue;
            }
            var geo=m.mesh;var pigment=geo.colors32;var v=geo.vertices;
            bool walls=id.Contains("Gate")||id.Contains("Rampart");
            for(int j=0;j<pigment.Length;j++){
                Color c=pigment[j];var p=v[j];
                float noise=PerlinNoise(p.x*1.78f+p.y*.16f,p.y*.765f+p.z*1.92f);
                float wash=PerlinNoise(p.x*.44f,p.y*.462f+p.z*.28f);
                float f=.73f+.255f*noise+.206f*wash;
                if(walls && c.g>.53f*c.r && c.b>.29f*c.r){
                    float l=c.grayscale;
                    c=Color.Lerp(c,new Color(1.02f*l,.982f*l,1.018f*l,c.a),.43f);
                    f*=.73f+.27f*SmoothStep(0,1,InverseLerp(0,2.38f,p.y));
                }else if(c.r>c.g*1.42f && c.g>.16f && c.b<.33f){
                    c=Color.Lerp(c,new Color(.66f,.23f,.125f,c.a),.32f);
                }
                if(c.g>c.r*1.04f){c.r*=.8f;c.g*=1.04f;c.b*=.95f;}
                if(c.r>c.g*2.6f && c.g<.16f && c.b<.24f){
                    c.r*=1.28f;c.g*=.95f;
                }
                pigment[j]=new Color(c.r*f,c.g*f,c.b*f,c.a);
            }
            geo.colors32=pigment;
        }
        var rock=new Material(enamel);rock.SetFloat("_Surface",0);
        Transform Detail(string name){
            var t=Part(name,null);t.GetComponent<MeshRenderer>().sharedMaterial=rock;return t;
        }
        Detail("Masonry");
        for(int i=0;i<6;i++)Detail("Underbrush"+i);
        int seed=0;
        void Pine(float x,float z,float h){
            var tree=Detail("Fir"+seed++%3);
            tree.position=new Vector3(x,.19f,z);tree.rotation=Quaternion.Euler(0,seed*77,0);tree.localScale=Vector3.one*(h/7);
        }
        Pine(-14,-14,8);Pine(-12.1f,-15,5);Pine(-14.4f,-20,6);Pine(-14,-26,4.6f);
        Pine(14,-28,7);Pine(12,-31,5);Pine(-14,-38,7);Pine(11,-41,8);Pine(6,-41,5);
        Pine(-13.5f,-5,6);Pine(13,-6,6.6f);Pine(14.6f,-12,6.3f);Pine(-11,-33,3.4f);
        var data=camera.GetUniversalAdditionalCameraData();
        data.renderPostProcessing=true;
        data.antialiasing=AntialiasingMode.FastApproximateAntialiasing;
        var volume=new GameObject("The pass · autumn").AddComponent<Volume>();
        volume.isGlobal=true;volume.priority=64;
        var profile=volume.profile;
        var grade=profile.Add<ColorAdjustments>();
        grade.postExposure.Override(.025f);grade.contrast.Override(9);grade.saturation.Override(6);
        var vignette=profile.Add<Vignette>();
        vignette.intensity.Override(.22f);vignette.smoothness.Override(.47f);
        vignette.color.Override(new Color(.009f,.016f,.03f));
        var smh=profile.Add<ShadowsMidtonesHighlights>();
        smh.shadows.Override(new Vector4(.72f,.87f,1,.009f));
        smh.highlights.Override(new Vector4(1,.923f,.764f,.018f));
        var bloom=profile.Add<Bloom>();bloom.threshold.Override(.93f);bloom.intensity.Override(.18f);
    }
}
