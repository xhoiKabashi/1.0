using UnityEngine;
using UnityEngine.Rendering;
using System.Collections.Generic;
using static UnityEngine.Mathf;
// The road as a track of pale dry mud with grass over its edges. Art/Road.py models a cobbled road; here its setts
// sink into the earth, the earth rises to where they lay, and tufts grow over the kerb. Plain ground makes the
// soldiers easier to see. Direction.mudTrack brings the cobbles back.
public sealed partial class Valley {
    const float Stretch=-43; // from here on Dress pulls the hillside out eightfold
    // Metres from the middle of the road to the grass: ragged, with a tongue here and there up to the outer rut.
    static float Verge(float x,float z)=>3.02f+1.1f*(PerlinNoise(x*.55f+44,z*.55f+90)-.5f)+.6f*(PerlinNoise(x*1.9f+70,z*1.9f+130)-.5f);
    // ground: the vertices as they stand in the game. uv.x is the distance to the middle of the road; uv.y becomes
    // the distance at which the grass begins and tells Enamel.shader that this is a track.
    void Track(Vector3[] ground,Vector2[] uv,int[] triangles,Transform town){
        MeshFilter stones=null,meadow=null;
        foreach(var m in town.GetComponentsInChildren<MeshFilter>()){
            if(m.name.Contains("Rut stones"))stones=m;
            if(m.name.Contains("Meadow"))meadow=m;
        }
        if(!stones||!meadow||!stones.sharedMesh.isReadable){Debug.LogWarning("Track: the cobbled road stays");return;}
        Sink(stones,ground,uv);
        for(int i=0;i<ground.Length;i++){
            var p=ground[i];uv[i].y=Verge(p.x,p.z);
            if(uv[i].x<1.5f&&p.y>-.15f&&p.z<-1.4f)ground[i].y=-.014f+.02f*(PerlinNoise(p.x*2.1f+60,p.z*2.1f+140)-.5f);
        }
        var grass=Model(Tufts(ground,uv,triangles),meadow.GetComponent<Renderer>().sharedMaterial,meadow.transform.parent);
        grass.GetComponent<Renderer>().shadowCastingMode=ShadowCastingMode.Off;
    }
    // The setts between the kerbs go; those on the two bridges stay, with the kerb, the rubble and the milestones.
    static void Sink(MeshFilter stones,Vector3[] ground,Vector2[] uv){
        var near=new Dictionary<Vector2Int,List<int>>();
        for(int i=0;i<ground.Length;i++){
            if(uv[i].x>50)continue; // the stream
            var cell=Plot(ground[i]);
            if(!near.TryGetValue(cell,out var list))near[cell]=list=new List<int>();
            list.Add(i);
        }
        var mesh=stones.mesh;var v=mesh.vertices;var all=mesh.triangles;var left=new List<int>(all.Length);
        for(int i=0;i<all.Length;i+=3){
            bool flat=true;
            for(int k=0;k<3;k++){float y=v[all[i+k]].y;flat&=y>-.14f&&y<.035f;}
            if(flat){
                var p=v[all[i]];int best=-1;float least=float.MaxValue;var cell=Plot(p);
                for(int a=-1;a<=1;a++)for(int b=-1;b<=1;b++)if(near.TryGetValue(cell+new Vector2Int(a,b),out var list))foreach(int j in list){
                    float x=ground[j].x-p.x,z=Unstretched(ground[j].z)-Unstretched(p.z),d=x*x+z*z;
                    if(d<least){least=d;best=j;}
                }
                flat=best>=0&&uv[best].x<3.42f&&ground[best].y>-.25f;
            }
            if(!flat)for(int k=0;k<3;k++)left.Add(all[i+k]);
        }
        mesh.triangles=left.ToArray();
    }
    static float Unstretched(float z)=>z<Stretch?Stretch+(z-Stretch)/8:z;
    static Vector2Int Plot(Vector3 p)=>new Vector2Int(FloorToInt(p.x*2),FloorToInt(Unstretched(p.z)*2));
    static Mesh Tufts(Vector3[] ground,Vector2[] uv,int[] triangles){
        var dice=new System.Random(7);float Roll()=>(float)dice.NextDouble();
        var v=new List<Vector3>();var n=new List<Vector3>();var c=new List<Color32>();var t=new List<int>();
        for(int i=0;i<triangles.Length;i+=3){
            int a=triangles[i],b=triangles[i+1],e=triangles[i+2];
            float mean=(uv[a].x+uv[b].x+uv[e].x)/3;
            if(mean<2.2f||mean>5.4f)continue;
            Vector3 along=ground[b]-ground[a],across=ground[e]-ground[a];
            float wanted=Abs(along.x*across.z-along.z*across.x)*15; // thirty places to the square metre
            int count=(int)wanted+(Roll()<wanted-(int)wanted?1:0);
            while(count-->0){
                float s=Roll(),w=Roll();if(s+w>1){s=1-s;w=1-w;}
                var p=ground[a]+along*s+across*w;
                float lane=uv[a].x+(uv[b].x-uv[a].x)*s+(uv[e].x-uv[a].x)*w;
                if(p.z>-4.6f||p.y<-.5f)continue;
                float thick=SmoothStep(0,1,InverseLerp(-.1f,.7f,lane-Verge(p.x,p.z)));
                if(Roll()>thick*(.35f+.65f*PerlinNoise(p.x*1.3f+50,p.z*1.3f+110)))continue;
                if(lane>3.4f&&lane<3.85f)p.y=.1f; // out of the joints of the kerb
                Tuft(p,(.13f+.17f*Roll())*(.6f+.4f*thick));
            }
        }
        var mesh=new Mesh{name="Track grass",indexFormat=IndexFormat.UInt32};
        mesh.SetVertices(v);mesh.SetNormals(n);mesh.SetColors(c);mesh.SetTriangles(t,0);
        return mesh;
        void Tuft(Vector3 foot,float size){
            float tone=.85f+.3f*Roll(),dry=Roll()<.18f?1:0;
            var root=new Color((84+26*dry)*tone/255,103*tone/255,50*tone/255);
            var tip=new Color((138+34*dry)*tone/255,(155+6*dry)*tone/255,78*tone/255);
            for(int k=0;k<8;k++){
                float turn=Roll()*2*PI,lean=.25f+.5f*Roll(),tall=size*(.6f+.6f*Roll());
                var side=new Vector3(Cos(turn),0,Sin(turn))*.017f;
                var at=foot+new Vector3((Roll()-.5f)*.16f,-.02f,(Roll()-.5f)*.16f);
                int first=v.Count;
                v.Add(at-side);v.Add(at+side);v.Add(at+new Vector3(-Sin(turn)*lean*tall,tall,Cos(turn)*lean*tall));
                c.Add(root);c.Add(root);c.Add(tip);
                for(int j=0;j<3;j++)n.Add(Vector3.up);
                t.Add(first);t.Add(first+2);t.Add(first+1);
            }
        }
    }
}
