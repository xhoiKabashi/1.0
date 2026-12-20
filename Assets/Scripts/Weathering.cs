using System.IO;
using UnityEngine;
using UnityEngine.Rendering;
using System.Collections.Generic;
using static UnityEngine.Mathf;
public sealed partial class Valley {
    // A translucent detail pass over the opaque, sunlit geometry. Only its
    // surface microstructure is baked. The base pass still receives shadows.
    readonly Dictionary<string,Material> finishes=new();
    readonly Dictionary<Mesh,Mesh> costume=new();
    Material Finish(string key){
        if(finishes.TryGetValue(key,out var stored))return stored;
        var image=new Texture2D(2,2,TextureFormat.RGBA32,true);
        var path=Path.Combine(Application.streamingAssetsPath,"Materials",key+".jpg");
        if(!image.LoadImage(File.ReadAllBytes(path)))throw new IOException(path);
        image.wrapMode=TextureWrapMode.Repeat;image.filterMode=FilterMode.Trilinear;
        image.anisoLevel=6;image.name=key;image.mipMapBias=-.42f;
        if(key!="sky"){
            // Shade small cracks from the local lightness gradient and
            // normalize the scan for the underlying painted material.
            var src=image.GetPixels32();int w=image.width,h=image.height;
            var dst=new Color32[src.Length];var lum=new float[src.Length];
            float avg=0;
            for(int i=0;i<src.Length;i++){
                var s=src[i];lum[i]=(s.r*.27f+s.g*.59f+s.b*.14f)/255;avg+=lum[i];
            }
            avg/=src.Length;
            for(int y=0;y<h;y++)for(int x=0;x<w;x++){
                int i=x+y*w;
                float dx=lum[(x+1)%w+y*w]-lum[(x+w-1)%w+y*w];
                float dy=lum[x+(y+1)%h*w]-lum[x+(y+h-1)%h*w];
                float relief=Clamp(1-(dx+dy)*.83f,.62f,1.46f);
                float l=lum[i];
                float strength=key=="rusty_metal_02"?1.38f:1.14f;
                float grain=Clamp01(.615f+strength*(l/avg-1)*.55f)*relief;
                var value=new Color(grain,grain,grain);
                if(key=="rocky_terrain_02"||key=="forest_ground_04"||key=="rocky_terrain_03"){
                    Color original=src[i];value=Color.Lerp(value,original*(.56f/avg)*relief,.48f);
                }
                value.a=1;dst[i]=value;
            }
            image.SetPixels32(dst);image.Apply(true,true);
        }
        var mat=new Material(Shader.Find("Sprites/Default")){name=key,mainTexture=image};
        mat.renderQueue=key=="sky"?2502:2510;
        finishes[key]=mat;return mat;
    }
    Transform RenderDetail(Transform source,Mesh mesh,string key){
        var layer=Model(mesh,Finish(key),source);
        var r=layer.GetComponent<MeshRenderer>();
        r.shadowCastingMode=ShadowCastingMode.Off;r.receiveShadows=false;
        return layer;
    }
    static Vector2 Projection(Vector3 p,Vector3 n){
        float x=Abs(n.x),y=Abs(n.y),z=Abs(n.z);
        if(y>Max(x,z))return new Vector2(p.x,p.z);
        if(x>z)return new Vector2(p.z,p.y);
        return new Vector2(p.x,p.y);
    }
    void Overlay(MeshFilter source,string key,float tile,float opacity,int surface=0){
        var mesh=source.sharedMesh;
        var v=mesh.vertices;var normals=mesh.normals;var rgb=mesh.colors32;var original=mesh.uv;
        var uv=new Vector2[v.Length];var colors=new Color32[v.Length];
        bool ground=surface==1||surface==2;
        var sun=new Vector3(.77f,1,-.47f).normalized;
        for(int i=0;i<v.Length;i++){
            var p=v[i];var n=normals[i];
            Color c=rgb[i];
            float ao=c.a;
            float alpha=opacity;
            var q=ground?new Vector2(p.x,p.z):Projection(p,n);
            uv[i]=q/tile;
            float l=Max(0,Vector3.Dot(n,sun));
            if(ground){
                float d=original[i].x+.76f*(PerlinNoise(p.x*1.72f,p.z*1.72f)-.5f);
                float wild=SmoothStep(0,1,InverseLerp(3.17f,4.32f,d));
                float variation=PerlinNoise(p.x*.44f,p.z*.44f);
                if(surface==1){
                    c=Color.Lerp(new Color(.63f,.488f,.34f),new Color(.96f,.79f,.6f),variation);
                    alpha*=1-wild;
                }else{
                    c=Color.Lerp(new Color(.19f,.32f,.21f),new Color(.59f,.65f,.29f),variation);
                    alpha*=wild;
                }
                c*=.84f+ao*.25f;
            }else{
                float sat=Max(c.r,c.b,c.g)-Min(c.r,c.g,c.b);
                float light=Clamp(.64f+.68f*l,.51f,1.24f)*(.54f+ao*.55f);
                if(surface==5){
                    uv[i]=new Vector2(p.x,p.y+p.z*.38f)/tile;
                    light=1.03f;
                }
                if(surface==3)alpha*=1-InverseLerp(.13f,.32f,sat);
                if(surface==4)alpha*=InverseLerp(.18f,.34f,sat);
                c*=light*1.21f;
            }
            c.a=alpha;colors[i]=c;
            v[i]+=n*(ground?.009f:.004f);
        }
        var geo=new Mesh{name=key+" detail",indexFormat=IndexFormat.UInt32};
        geo.vertices=v;geo.uv=uv;geo.colors32=colors;geo.triangles=mesh.triangles;
        RenderDetail(source.transform,geo,key);
    }
    void Scans(MeshFilter src){
        string name=src.name;
        if(name.Contains("Hillside")){
            Overlay(src,"forest_ground_04",4.1f,.65f,1);
            Overlay(src,"rocky_terrain_02",5.72f,.68f,2);
        }else if(name.Contains("Gate")||name.Contains("Ramparts")){
            Overlay(src,"castle_wall_slates",4.25f,.56f,3);
        }else if(name.Contains("Town")||name.Contains("Keep")){
            Overlay(src,"rough_plaster_broken",2.96f,.54f,3);
            Overlay(src,"weathered_brown_planks",2.1f,.49f,4);
        }else if(name.Contains("Supply")||name.Contains("rail"))Overlay(src,"weathered_brown_planks",1.94f,.62f);
        else if(name.Contains("outcrops"))Overlay(src,"rock_face",2.87f,.72f);
    }
    // Reuse local UVs and pigment modulation for every instance of a given kit.
    void Worn(Transform t,Mesh mesh,string id){
        if(id.Contains("Door")){Overlay(t.GetComponent<MeshFilter>(),"weathered_brown_planks",2,.57f);return;}
        if(!(id.Contains("Body")||id.Contains("Knight")||id.Contains("Right")||id.Contains("Left")||id.Contains("Barrel")||id.Contains("Toe")||id.Contains("Heel")||id=="Standard"))return;
        if(!costume.TryGetValue(mesh,out var copy)){
            var v=mesh.vertices;var n=mesh.normals;var rgb=mesh.colors32;var uv=new Vector2[v.Length];
            for(int i=0;i<v.Length;i++){
                var p=v[i];Color c=rgb[i];uv[i]=Projection(p,n[i])/.68f;
                float f=1.37f+.225f*n[i].y;
                float a=(c.b>=c.r*.87f)?.44f:.29f;
                rgb[i]=new Color(c.r*f,c.g*f,c.b*f,a);
                v[i]+=n[i]*.0019f;
            }
            copy=new Mesh{name=id+" wear",indexFormat=IndexFormat.UInt32};
            copy.vertices=v;copy.uv=uv;copy.colors32=rgb;copy.triangles=mesh.triangles;
            costume[mesh]=copy;
        }
        RenderDetail(t,copy,"rusty_metal_02");
    }
    void Mist(){
        // Light scattered through the valley between the watchtowers and peaks.
        const int w=512,h=128;
        var field=new Texture2D(w,h,TextureFormat.RGBA32,true);
        field.wrapMode=TextureWrapMode.Clamp;
        for(int j=0;j<h;j++)for(int i=0;i<w;i++){
            float u=i/(w-1f),v=j/(h-1f);
            float density=.67f*PerlinNoise(11*u,4*v)+.24f*PerlinNoise(25*u,11*v)+.09f*PerlinNoise(79*u,17*v);
            float edge=Sin(PI*v)*Sin(PI*u);
            field.SetPixel(i,j,new Color(.96f,.94f,.9f,Clamp01(density*edge)));
        }
        field.Apply();
        var plane=Quad("Valley mist",new(-1,1,0),new(1,1,0),new(-1,-1,0),new(1,-1,0),0,1,1,0);
        plane.colors=new[]{Color.white,Color.white,Color.white,Color.white};
        for(int j=0;j<4;j++){
            var mat=new Material(Shader.Find("Sprites/Default")){mainTexture=field,renderQueue=2740-j};
            mat.color=j>1?new Color(.79f,.862f,.928f,.68f):new Color(1,.811f,.572f,.28f);
            var fog=Model(plane,mat);
            fog.position=new Vector3(j%2==0?-6:7,j>1?17:10,11+j*14);
            fog.localScale=new Vector3(j>1?89:39,7+j*1.67f,1);
            fog.GetComponent<MeshRenderer>().shadowCastingMode=ShadowCastingMode.Off;
        }
    }
    void Flare(){
        const int size=128;
        var tex=new Texture2D(size,size,TextureFormat.RGBA32,false);
        for(int j=0;j<size;j++)for(int i=0;i<size;i++){
            float u=Vector2.Distance(new Vector2(i,j),new Vector2(63.5f,63.5f))/63.5f;
            tex.SetPixel(i,j,new Color(1,.43f+.39f*Exp(-u*8),.09f+.4f*Exp(-u*8),.84f*Pow(1-Clamp01(u),4.8f)));
        }
        tex.Apply();var mat=new Material(Shader.Find("Sprites/Default")){mainTexture=tex};
        var m=Quad("Torch haze",new(-1,1,0),new(1,1,0),new(-1,-1,0),new(1,-1,0),0,1,1,0);
        m.colors=new[]{Color.white,Color.white,Color.white,Color.white};
        for(int j=-1;j<=1;j+=2){
            var go=Model(m,mat);
            go.position=new Vector3(.833f+j*3.014f,3.04f,-1.08f);
            go.gameObject.AddComponent<TorchBloom>().cameraTarget=camera.transform;
        }
    }
    Transform clouds;
    void Weather(){
        var m=Quad("Kloofendal sky",new(-1,1,0),new(1,1,0),new(-1,-1,0),new(1,-1,0),.335f,.68f,.645f,.42f);
        m.uv=new[]{new Vector2(.361f,.753f),new Vector2(.704f,.753f),new Vector2(.361f,.036f),new Vector2(.704f,.036f)};
        m.colors=new[]{Color.white,Color.white,Color.white,Color.white};
        clouds=RenderDetail(camera.transform,m,"sky");
        Flare();Mist();
        var effect=camera.gameObject.AddComponent<CloudLayer>();effect.sky=clouds;
    }
}
public sealed class TorchBloom:MonoBehaviour{
    public Transform cameraTarget;
    void LateUpdate(){
        transform.rotation=cameraTarget.rotation;
        transform.localScale=Vector3.one*(2.1f+.37f*Sin(Time.time*13+transform.position.x)+.19f*Cos(Time.time*21));
    }
}
public sealed class CloudLayer:MonoBehaviour{
    public Transform sky;
    void LateUpdate(){
        var lens=GetComponent<Camera>();
        float d=lens.farClipPlane-3;
        float half=(lens.projectionMatrix.m33-lens.projectionMatrix.m32*d)/lens.projectionMatrix.m11;
        // A small UV shift lets the clouds drift with the camera orbit.
        float yaw=DeltaAngle(0,lens.transform.eulerAngles.y);
        sky.GetComponent<Renderer>().sharedMaterial.mainTextureOffset=new Vector2(yaw*.0013f+.00049f*Time.time,0);
        sky.localPosition=new Vector3(0,0,d);
        sky.localScale=new Vector3(half*lens.aspect*1.02f,half*1.02f,1);
    }
}
