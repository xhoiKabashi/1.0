using System.Collections.Generic;
using UnityEngine;

// Camera-aware set dressing. The establishing and battle cameras keep the
// full town silhouette; the tight hero and cavalry follow cameras hide the
// upper town/keep walls that would otherwise peek over the ridge as floating
// rectangles. Toggling is direct because those cameras cut, never pan.
public sealed partial class Valley {
    readonly List<GameObject> closeupHidden=new();
    bool closeupCulled;
    // Highest ground in each square metre, from the hillside mesh, for the low cameras.
    float[,] land;
    const int landWest=-30,landSouth=-64,landWide=60,landDeep=72;
    void Survey(Mesh mesh){
        land=new float[landWide,landDeep];
        var v=mesh.vertices;var tri=mesh.triangles;
        for(int i=0;i<tri.Length;i+=3){
            Vector3 a=v[tri[i]],b=v[tri[i+1]],c=v[tri[i+2]];
            float top=Mathf.Max(a.y,Mathf.Max(b.y,c.y));
            int x0=Cell(Mathf.Min(a.x,Mathf.Min(b.x,c.x)),landWest,landWide),x1=Cell(Mathf.Max(a.x,Mathf.Max(b.x,c.x)),landWest,landWide);
            int z0=Cell(Mathf.Min(a.z,Mathf.Min(b.z,c.z)),landSouth,landDeep),z1=Cell(Mathf.Max(a.z,Mathf.Max(b.z,c.z)),landSouth,landDeep);
            for(int x=x0;x<=x1;x++)for(int z=z0;z<=z1;z++)land[x,z]=Mathf.Max(land[x,z],top);
        }
    }
    static int Cell(float at,int from,int count)=>Mathf.Clamp(Mathf.FloorToInt(at)-from,0,count-1);
    public float Ground(float x,float z)=>land==null?0:land[Cell(x,landWest,landWide),Cell(z,landSouth,landDeep)];
    // Does the ground leave the view from here to someone's feet open?
    public bool Sight(Vector3 eye,Vector3 feet){
        if(eye.y<Ground(eye.x,eye.z)+.8f)return false;
        for(int i=1;i<16;i++){
            var p=Vector3.Lerp(eye,feet+Vector3.up*.5f,i/20f);
            if(p.y<Ground(p.x,p.z)+.1f)return false;
        }
        return true;
    }
    public void CloseupSetDressing(bool closeup){
        if(closeupCulled==closeup)return;
        closeupCulled=closeup;
        foreach(var go in closeupHidden)if(go)go.SetActive(!closeup);
    }
}
