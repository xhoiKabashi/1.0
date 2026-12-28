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
    static Shader scanShader;
    Material Finish(string key){
        if(finishes.TryGetValue(key,out var stored))return stored;
        var image=new Texture2D(2,2,TextureFormat.RGBA32,true);
        var path=Path.Combine(Application.streamingAssetsPath,"Materials",key+".jpg");
        if(!image.LoadImage(File.ReadAllBytes(path)))throw new IOException(path);
        image.wrapMode=TextureWrapMode.Repeat;image.filterMode=FilterMode.Trilinear;
        image.anisoLevel=6;image.name=key;image.mipMapBias=-.42f;
        Texture2D normal=null;
        if(key!="sky"){
            // Shade small cracks from the local lightness gradient and
            // normalize the scan for the underlying painted material.
            var src=image.GetPixels32();int w=image.width,h=image.height;
            var dst=new Color32[src.Length];var lum=new float[src.Length];
            var nrm=new Color32[src.Length];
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
            // Derive a normal map from the scan's luminance so stone, timber
            // and steel catch the same directional sun as the opaque meshes.
            float reliefStrength=key=="castle_wall_slates"?2.5f:key=="rusty_metal_02"?1.5f:key=="weathered_brown_planks"?1.9f:2.1f;
            for(int y=0;y<h;y++)for(int x=0;x<w;x++){
                int i=x+y*w;
                float dx=(lum[(x+1)%w+y*w]-lum[(x+w-1)%w+y*w])*reliefStrength;
                float dy=(lum[x+(y+1)%h*w]-lum[x+(y+h-1)%h*w])*reliefStrength;
                float inv=1/Mathf.Sqrt(dx*dx+dy*dy+1);
                nrm[i]=new Color(-dx*inv*.5f+.5f,-dy*inv*.5f+.5f,inv*.5f+.5f,1);
            }
            image.SetPixels32(dst);image.Apply(true,true);
            normal=new Texture2D(w,h,TextureFormat.RGBA32,true){name=key+" normal",wrapMode=TextureWrapMode.Repeat,filterMode=FilterMode.Trilinear,anisoLevel=6};
            normal.SetPixels32(nrm);normal.Apply(true,true);
        }else{
            var colors=image.GetPixels32();
            for(int i=0;i<colors.Length;i++){
                Color sky=colors[i];
                float clear=InverseLerp(.018f,.22f,sky.b-sky.r);
                // Keep the sky a calm alpine blue instead of the over-bright cyan
                // that clipped under the old exposure; clouds stay soft and warm.
                colors[i]=new Color(sky.r*(.99f-.09f*clear),sky.g*(.99f+.01f*clear),sky.b*(.98f+.09f*clear));
            }
            image.SetPixels32(colors);image.Apply(true,true);
        }
        Material mat;
        if(key=="sky"){
            mat=new Material(Shader.Find("Sprites/Default")){name=key,mainTexture=image};
            mat.renderQueue=2502;
        }else{
            scanShader??=Resources.Load<Shader>("Scan");
            if(scanShader){
                mat=new Material(scanShader){name=key,mainTexture=image};
                mat.SetTexture("_NormalTex",normal);
                mat.SetFloat("_BumpScale",key=="rusty_metal_02"?.78f:1.05f);
                mat.SetFloat("_Smoothness",key=="rusty_metal_02"?.58f:key=="castle_wall_slates"?.17f:key=="weathered_brown_planks"?.11f:.08f);
                mat.SetFloat("_Metal",key=="rusty_metal_02"?.62f:0f);
                // What the close cameras may dissolve: armour with its soldier, walls, rocks
                // and wood as scenery, the ground never.
                mat.SetFloat("_Veil",key=="rusty_metal_02"?2:key=="forest_ground_04"||key=="rocky_terrain_02"?0:1);
                mat.renderQueue=2512;
            }else{
                mat=new Material(Shader.Find("Sprites/Default")){name=key,mainTexture=image};
                mat.renderQueue=2510;
            }
        }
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
        for(int i=0;i<v.Length;i++){
            var p=v[i];var n=normals[i];
            Color c=rgb[i];
            float ao=c.a;
            float alpha=opacity;
            var q=ground?new Vector2(p.x,p.z):Projection(p,n);
            uv[i]=q/tile;
            if(ground){
                float d=original[i].x+.76f*(PerlinNoise(p.x*1.72f,p.z*1.72f)-.5f);
                float wild=SmoothStep(0,1,InverseLerp(4.45f,5.35f,d));
                float variation=PerlinNoise(p.x*.44f,p.z*.44f);
                if(surface==1){
                    c=Color.Lerp(new Color(.92f,.77f,.61f),new Color(1,.94f,.80f),variation);
                    alpha*=1-wild;
                    if(original[i].y>0){ // the mud track, see Track.cs
                        alpha*=1-SmoothStep(0,1,InverseLerp(-.2f,.5f,original[i].x-original[i].y));
                        c.g*=.985f;c.b*=.95f;
                    }
                }else{
                    c=Color.Lerp(new Color(.29f,.39f,.25f),new Color(.46f,.55f,.34f),variation);
                    alpha*=wild;
                }
                if(original[i].x>50)alpha=0; // the stream, see Art/Road.py
                c*=.84f+ao*.25f;
            }else{
                float sat=Max(c.r,c.b,c.g)-Min(c.r,c.g,c.b);
                if(surface==3){
                    alpha*=1-InverseLerp(.13f,.32f,sat);
                    if(key=="castle_wall_slates")
                        alpha*=Lerp(1,.559f,SmoothStep(0,1,InverseLerp(4.15f,5.15f,p.y)));
                }
                if(surface==4)alpha*=InverseLerp(.18f,.34f,sat);
            }
            c.a=alpha;colors[i]=c;
            v[i]+=n*(ground?.009f:.004f);
        }
        var geo=new Mesh{name=key+" detail",indexFormat=IndexFormat.UInt32};
        geo.vertices=v;geo.normals=normals;geo.uv=uv;geo.colors32=colors;geo.triangles=mesh.triangles;
        RenderDetail(source.transform,geo,key);
    }
    // Project a scan from three sides, so that it follows rounded and carved shapes.
    void Wrap(string key,float tile)=>Finish(key).SetFloat("_Wrap",1/tile);
    void Scans(MeshFilter src){
        string name=src.name;
        if(name.Contains("Hillside")){
            Overlay(src,"forest_ground_04",4.1f,.38f,1);
            Overlay(src,"rocky_terrain_02",5.72f,.42f,2);
        }else if(name.Contains("Gate")||name.Contains("Ramparts")){
            Overlay(src,"rough_plaster_broken",3.1f,.2f,3);Wrap("rough_plaster_broken",3.1f);
        }else if(name.Contains("Town")||name.Contains("Keep")){
            Overlay(src,"rough_plaster_broken",2.96f,.54f,3);
            Overlay(src,"weathered_brown_planks",2.1f,.402f,4);
        }else if(name.Contains("Supply")||name.Contains("rail"))Overlay(src,"weathered_brown_planks",1.94f,.62f);
        else if(name.Contains("outcrops")){Overlay(src,"rock_face",2.6f,.6f);Wrap("rock_face",2.6f);}
    }
    // Reuse local UVs and pigment modulation for every instance of a given kit.
    void Worn(Transform t,Mesh mesh,string id){
        if(id.Contains("Door")){Overlay(t.GetComponent<MeshFilter>(),"weathered_brown_planks",2,.57f);return;}
        bool chased=id.StartsWith("Kastrioti");
        if(chased&&(id.EndsWith("Head")||id.EndsWith("Whiskers")||id.EndsWith("Mail")||id.EndsWith("Beard")||id.EndsWith("Cloak")||id.EndsWith("Mantle")||id.EndsWith("Sabre")))return;
        if(!chased&&!(id.Contains("Body")||id.Contains("Knight")||id.Contains("Right")||id.Contains("Left")||id.Contains("Barrel")||id.Contains("Toe")||id.Contains("Heel")||id=="Standard"))return;
        bool keyed=id.StartsWith("Hood")||id.StartsWith("Bow")||id.StartsWith("Veteran")||
            id.StartsWith("Guard")||id.StartsWith("Chief")||id.StartsWith("Lord")||id=="Standard";
        if(!costume.TryGetValue(mesh,out var copy)){
            var v=mesh.vertices;var n=mesh.normals;var rgb=mesh.colors32;var uv=new Vector2[v.Length];
            for(int i=0;i<v.Length;i++){
                var p=v[i];Color c=rgb[i];uv[i]=Projection(p,n[i])/.68f;
                float f=1.37f+.225f*n[i].y;
                float a=(c.b>=c.r*.87f)?.44f:.29f;
                if(chased)a=c.r>c.g*1.86f?.042f:.175f;
                else if(keyed)a=c.r>c.g*1.6f||c.b>c.r*1.6f?.084f:.214f;
                rgb[i]=new Color(c.r*f,c.g*f,c.b*f,a);
                v[i]+=n[i]*.0019f;
            }
            copy=new Mesh{name=id+" wear",indexFormat=IndexFormat.UInt32};
            copy.vertices=v;copy.normals=n;copy.uv=uv;copy.colors32=rgb;copy.triangles=mesh.triangles;
            costume[mesh]=copy;
        }
        RenderDetail(t,copy,"rusty_metal_02");
    }
    readonly List<(Material mat,Color day)> mists=new();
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
            mists.Add((mat,mat.color));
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
