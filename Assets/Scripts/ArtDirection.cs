using System.Collections.Generic;
using UnityEngine;
using UnityEngine.Rendering;
using UnityEngine.Rendering.Universal;
using static UnityEngine.Mathf;

public sealed partial class Valley {
    Volume daylight;
    VolumeProfile battleGrade,portraitGrade;
    // The part of the battle grade that changes with the hour (Shine in Daylight.cs).
    ColorAdjustments tint;WhiteBalance warmth;
    public void PortraitLighting(bool enabled){
        daylight.profile=enabled?portraitGrade:battleGrade;Relight(enabled);
    }

    // Everything in Armies.bytes is painted in its final colours.
    static readonly string[] levies={"Shahed","HeavyShahed","DroneBomb","Bolt"};
    // Map the kit's original cloth/plate swatches before the game lighting.
    // The same pigments stay attached to the mesh as the camera changes.
    static bool Company(string id,List<Color32> paint,List<Vector3> vertices,
                         Vector3 pivot,List<Vector3> normals){
        bool red=id.StartsWith("Bow")||id.StartsWith("Hood")||id.StartsWith("Veteran")||id.StartsWith("Lord");
        bool blue=id.StartsWith("Guard")||id.StartsWith("Chief")||id.StartsWith("Standard");
        if(System.Array.Exists(levies,id.StartsWith))blue=true;
        if(!red&&!blue)return false;
        bool body=id.EndsWith("Body");
        for(int i=0;i<paint.Count;i++){
            var p=vertices[i]+pivot;
            var c=paint[i];
            int swatch=(c.r<<16)|(c.g<<8)|c.b;
            // Softer cloth and plate: the red still reads crimson and the
            // attackers still read navy, without the neon edge of the old dye.
            int dye=swatch switch {
                0x621221 or 0x512335=>0xb02428,
                0x901e22 or 0x7b1721=>0xc93a32,
                0x77261e=>0x84252b,
                0x123842 or 0x154451=>0x2a5490,
                0x286674=>0x3d7cba,
                0x28383f=>0x85a3b6,
                0x484c54 when red&&body&&p.y>1.42f&&p.y<1.93f=>0xa12d30,
                0x484c54 when red&&body&&p.y<1.1f=>0x8e2228,
                0x484c54 when red&&body&&p.y>2.18f=>0x34485c,
                0x484c54=>0x3f4d5d,
                0x344856=>0x2c425a,
                0x485265 when red&&body&&p.y>1.48f=>0x662d38,
                0x485265=>0x768696,
                0x242b37 or 0x22232b=>0x222a36,
                0x986535 or 0x826044=>red?0xd5a45f:0xc09661,
                0xdeaf6d=>0xffe0a0,
                0x98a7ad=>0xd2dfe8,
                0x956447=>0xc28c66,
                _=>swatch
            };
            // The standard of the first army is as green as its cloth.
            if(id.StartsWith("Standard"))dye=dye switch{0x2a5490=>0x1f6e49,0x3d7cba=>0x2f9a68,_=>dye};
            var n=normals[i];
            float lift=1.04f+.08f*Max(0,n.y);
            if(dye!=swatch&&body&&p.y>1.53f)lift*=1.06f;
            paint[i]=new Color(((dye>>16)&255)*lift/255,((dye>>8)&255)*lift/255,(dye&255)*lift/255,1);
        }
        return true;
    }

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
                float snow=SmoothStep(0,1,InverseLerp(26,30,y+1.9f*h-1.09f*layer));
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
    // The scenery is a quiet stage: muted olive grass, a pale road and even stone, so the
    // crimson defenders, the blue attackers and the heroes carry the strongest colour.
    static void Palette(){
        Shader.SetGlobalVector("_GrassLow",new Vector4(.25f,.335f,.20f));
        Shader.SetGlobalVector("_GrassHigh",new Vector4(.46f,.54f,.315f));
        Shader.SetGlobalVector("_GrassDry",new Vector4(.53f,.53f,.35f));
        Shader.SetGlobalVector("_RoadLow",new Vector4(.70f,.575f,.45f));
        Shader.SetGlobalVector("_RoadHigh",new Vector4(.88f,.765f,.61f));
        Shader.SetGlobalVector("_MudLow",new Vector4(.74f,.605f,.455f));
        Shader.SetGlobalVector("_MudHigh",new Vector4(.93f,.80f,.63f));
        Shader.SetGlobalVector("_Moss",new Vector4(.36f,.43f,.25f,.55f));
    }
    void Dress(){
        Palette();Weather();
        // Treat each material family independently, leaving the pennant and
        // torch highlights as focal points against slate and damp limestone.
        var town=GameObject.Find("District")??GameObject.Find("Krujë Citadel");
        if(!town) Debug.LogWarning("District hierarchy unavailable");
        if(town) foreach(var m in town.GetComponentsInChildren<MeshFilter>()){
            string id=m.name;
            if(!id.Contains("Oak editor view"))Panes(m.sharedMesh);
            if(id.Contains("Ridge"))continue; // wooded hills in their final colours, see hill in Art/District.py
            if(id.Contains("Hillside")){
                if(!m.sharedMesh.isReadable)continue;
                var mesh=m.mesh;
                var colors=mesh.colors32;var verts=mesh.vertices;var uv=mesh.uv;
                for(int i=0;i<colors.Length;i++){
                    // The downhill lip used to end just outside the fixed
                    // battle view. Continue its last rows beyond the widest
                    // camera frustum before generating the ground overlays.
                    if(verts[i].z< -43f)verts[i].z+=7f*(verts[i].z+43f);
                    // The same for its sides, which the low follow cameras can overlook.
                    if(Abs(verts[i].x)>31f)verts[i].x+=30f*Sign(verts[i].x);
                    var p=verts[i];float x=p.x,z=p.z;
                    float wide=PerlinNoise(x*.13f+3,z*.13f),fine=PerlinNoise(x*3,z*3);
                    float traffic=Exp(-Pow((uv[i].x-1.74f)*3.8f,2));
                    float verge=SmoothStep(0,1,InverseLerp(4.7f,5.9f,uv[i].x));
                    // The lawn sinks into shade away from the road, which leaves the road as the stage.
                    float away=SmoothStep(0,1,InverseLerp(5.8f,13,uv[i].x));
                    float value=.80f+.36f*wide+.04f*fine-.05f*traffic+.03f*verge-.11f*away;
                    var c=colors[i];c.a=(byte)Clamp(c.a*value,40,255);colors[i]=c;
                }
                if(Style.mudTrack){Track(verts,uv,mesh.triangles,town.transform);mesh.uv=uv;}
                mesh.vertices=verts;mesh.RecalculateBounds();mesh.colors32=colors;Survey(mesh);
                m.GetComponent<Renderer>().material.SetFloat("_Surface",1);Scans(m);
                continue;
            }
            if(id.Contains("Northern Alps")){
                // No scan over the peaks: they melt into the sky in the shader, and a scan would stay as streaks.
                m.sharedMesh=Highlands();continue;
            }
            if(id.Contains("Range"))continue;
            if(!m.sharedMesh.isReadable)continue;
            if(id.Contains("Meadow")){
                continue;
            }
            // Sculpted and coloured in Art/Nature.py and Art/Landscape.py.
            if(id.Contains("Pines")||id.Contains("Cypress"))continue;
            if(id.Contains("outcrops")){Scans(m);continue;}
            var geo=m.mesh;var pigment=geo.colors32;var v=geo.vertices;var facing=geo.normals;
            bool walls=id.Contains("Gate")||id.Contains("Rampart");
            for(int j=0;j<pigment.Length;j++){
                var p=v[j];Color c=Quarried(pigment[j],p.z);
                float noise=PerlinNoise(p.x*1.78f+p.y*.16f,p.y*.765f+p.z*1.92f);
                float wash=PerlinNoise(p.x*.44f,p.y*.462f+p.z*.28f);
                // A gentler value range keeps the masonry and meadow modelled
                // without the blotchy light/dark jump of the previous pass.
                float f=walls?.945f+.015f*noise+.035f*wash:.81f+.18f*noise+.13f*wash;
                if(walls && c.r<c.g*1.5f && c.b>.29f*c.r){
                    float l=c.grayscale;
                    float terrace=SmoothStep(0,1,InverseLerp(4.15f,5.15f,p.y));
                    c=Color.Lerp(c,new Color(1.03f*l,1.005f*l,.96f*l,c.a),.34f);
                    f*=1.04f+.072f*terrace;
                    f*=.82f+.18f*SmoothStep(0,1,InverseLerp(0,2.38f,p.y));
                }else if(!walls && c.r>c.g*1.42f && c.g>.16f && c.b<.33f){
                    // Sun-baked clay rather than signal orange.
                    c=Color.Lerp(c,new Color(.68f,.35f,.26f,c.a),.45f);
                }
                if(c.g>c.r*1.04f){
                    // Lime and emerald grass pulled toward warm sage and olive.
                    c.r*=1.12f;c.g*=.93f;c.b*=.92f;
                    float sage=c.grayscale;
                    c=Color.Lerp(c,new Color(sage*1.03f,sage,sage*.94f,c.a),.11f);
                }
                if(c.r>c.g*2.6f && c.g<.16f && c.b<.24f){
                    c.r*=1.28f;c.g*=.97f;
                }
                if(!walls){
                    float l=c.grayscale;
                    c=Color.Lerp(c,new Color(l*1.015f,l,l*.97f,c.a),.08f);
                }
                c=new Color(c.r*f,c.g*f,c.b*f,c.a);
                pigment[j]=walls&&Underfoot(id,p,facing[j])?Paving(c,id.Contains("Terrace 01")?.70f:id.Contains("Terrace 04")?.78f:p.y>9.2f?.98f:.84f):c;
            }
            geo.colors32=pigment;Scans(m);
        }
        LightWindows();
        var rock=new Material(enamel);rock.SetFloat("_Surface",0);
        Transform Detail(string name){
            var t=Part(name,null);t.GetComponent<MeshRenderer>().sharedMaterial=rock;return t;
        }
        Detail("Masonry");
        var data=camera.GetUniversalAdditionalCameraData();
        data.renderPostProcessing=true;
        // The pipeline smooths edges with 4x MSAA. A second filter on top would only blur stone and faces.
        data.antialiasing=AntialiasingMode.None;
        var volume=daylight=new GameObject("Krujë · daylight").AddComponent<Volume>();
        volume.isGlobal=true;volume.priority=64;
        battleGrade=volume.profile;
        portraitGrade=ScriptableObject.CreateInstance<VolumeProfile>();
        Grade(battleGrade,false);Grade(portraitGrade,true);
    }
    // The stone and boards that the people of the castle stand on or in front of, by the heights in Art/Castle.py.
    static bool Underfoot(string id,Vector3 p,Vector3 n){
        if(id.Contains("Terrace 03"))return p.y<8;
        if(id.Contains("Terrace 01")||id.Contains("Terrace 04"))return p.y<6.85f&&p.z>1.8f;
        if(id.Contains("Terrace 02"))return Abs(p.x)<11.9f; // up to the parapet behind the last row, without its corner towers
        if(n.y<=.7f)return false;
        if(id.Contains("Forward bastion"))return Abs(p.y-6.84f)<.06f;
        if(id.Contains("Terrace 05"))return Abs(p.y-6.4f)<.09f;
        return (id.Contains("Terrace 06")||id.Contains("Coursed"))&&Abs(p.y-5.12f)<.09f;
    }
    // Art/Castle.py gives nearly every stone a colour of its own, but they lie close together. The same small
    // difference decides here how light, how warm or how cool a stone is, so that a wall is not one even sheet.
    // The yard and the terraces behind the names are calmer than the front wall and the keep.
    static Color Quarried(Color32 raw,float z){
        Color c=raw;
        float high=Max(c.r,c.g,c.b),low=Min(c.r,c.g,c.b);
        if(high<.36f||low<high*.55f||c.g>c.r*1.02f)return c; // wood, cloth, leaves and dark openings
        int seed=raw.r*71+raw.g*157+raw.b*113;
        float inside=SmoothStep(0,1,InverseLerp(1.6f,3.2f,z))*(1-SmoothStep(0,1,InverseLerp(17,18.5f,z)));
        float k=Lerp(Style.stoneVariety,Style.terraceVariety,inside),light=1+k*.62f*(Hash(seed)-.56f),warm=k*.26f*(Hash(seed+5)-.42f);
        return new Color(c.r*light*(1+warm),c.g*light,c.b*light*(1-warm),c.a);
    }
    // Quiet grey stone: no glare in the sun, less difference between the slabs and softer joints.
    // The yard is the largest open floor and lies deepest, so it is the darkest; each step up is a little lighter.
    static Color Paving(Color c,float value){
        float l=c.grayscale,even=(.80f-l)*.25f;
        if(c.r>=c.b*2||l<.42f)return c; // timber, and the water in the well
        c.r+=even;c.g+=even;c.b+=even;l+=even;
        var stone=Color.Lerp(c,new Color(l*1.03f,l,l*.93f),.6f)*value*Style.terraceTone;
        stone.a=Lerp(c.a,1,.9f); // the occlusion painted into the joints
        return stone;
    }
    void Grade(VolumeProfile profile,bool portrait){
        // Soft afternoon light: Neutral keeps midtone colour clean where ACES
        // pushed the reds, greens and terracotta into a hard, poster-like contrast.
        var tone=profile.Add<Tonemapping>();tone.mode.Override(TonemappingMode.Neutral);
        var grade=profile.Add<ColorAdjustments>();
        grade.postExposure.Override(portrait?.10f:.09f);
        grade.contrast.Override(portrait?10:8);
        grade.saturation.Override(portrait?-2:3);
        var balance=profile.Add<WhiteBalance>();
        balance.temperature.Override(portrait?4:10);balance.tint.Override(-2);
        if(!portrait){tint=grade;warmth=balance;}
        var film=profile.Add<FilmGrain>();film.intensity.Override(portrait?.09f:.03f);film.response.Override(.7f);
        var vignette=profile.Add<Vignette>();
        vignette.intensity.Override(portrait?.12f:.07f);vignette.smoothness.Override(.42f);
        vignette.color.Override(new Color(.035f,.045f,.06f));
        var smh=profile.Add<ShadowsMidtonesHighlights>();
        smh.shadows.Override(portrait?new Vector4(.91f,.96f,1.04f,.022f):new Vector4(.96f,.99f,1.03f,.02f));
        smh.highlights.Override(portrait?new Vector4(1,.94f,.84f,.02f):new Vector4(1,.97f,.9f,.012f));
        var bloom=profile.Add<Bloom>();bloom.threshold.Override(portrait?.84f:1.10f);bloom.intensity.Override(portrait?.24f:Style.fireGlow);
        if(!portrait)bloom.scatter.Override(.60f); // the battle: fire alone glows, and close to the flame
        // Shallow focus is reserved for the staged portrait inspection; the
        // battle and follow cameras must keep the road and gate readable.
        var focus=profile.Add<DepthOfField>();
        focus.mode.Override(portrait?DepthOfFieldMode.Bokeh:DepthOfFieldMode.Off);
        if(portrait){
            focus.focusDistance.Override(2.91f);focus.aperture.Override(2.8f);
            focus.focalLength.Override(64f);focus.bladeCount.Override(5);
        }
    }
    public void PortraitFocus(float distance){
        if(portraitGrade!=null&&portraitGrade.TryGet<DepthOfField>(out var focus))focus.focusDistance.Override(distance);
    }
}
