using UnityEngine;
using static UnityEngine.Mathf;

public partial class Siege {
    // Inspect the same meshes used in the battle, without changing the match,
    // consuming the summon, or moving the enemies and the live hero.
    const int portraitLayer=30;
    EagleRig sitter;
    MarksmanRig modelIsa,modelAdem;
    Transform currentSitter;
    void SelectSitter(int id){
        if(currentSitter)currentSitter.gameObject.SetActive(false);
        if(id==0)currentSitter=sitter.root;
        else{
            var model=id==1?modelIsa:modelAdem;
            if(model==null){
                var pivot=new GameObject(id==1?"Isa · portrait":"Adem · portrait").transform;
                pivot.SetPositionAndRotation(sitter.root.position,sitter.root.rotation);
                model=MarksmanRig.Create(world,pivot,id==2);
                foreach(var t in pivot.GetComponentsInChildren<Transform>(true))t.gameObject.layer=portraitLayer;
                if(id==1)modelIsa=model;else modelAdem=model;
            }
            currentSitter=model.root;
            model.Pose(0,dt,0,0,0,0,0,5,5,currentSitter.TransformPoint(0,1,5));
        }
        currentSitter.gameObject.SetActive(true);
    }
    // Let the figure walk on the spot for some ticks at the pace of the battle.
    void WalkSitter(int id,int ticks){
        var model=id==1?modelIsa:modelAdem;
        float pace=strollPace/heroSize*currentSitter.localScale.x;
        for(int i=0;i<ticks;i++)
            model.Pose(i*dt,dt,pace*dt,pace,0,0,0,5,5,currentSitter.TransformPoint(0,1,5));
    }
    bool study,studyCapture;
    float azimuth,distance,pitch;
    int oldMask;
    CameraClearFlags oldClear;
    Color oldColor;
    void BeginStudy(){
        var c=world.camera;
        oldMask=c.cullingMask;oldClear=c.clearFlags;oldColor=c.backgroundColor;
        study=true;world.PortraitLighting(true);held=false;audio.Pause(true);
        if(sitter==null){
            var root=new GameObject("Gjergj Kastrioti · portrait").transform;
            root.SetPositionAndRotation(new Vector3(110,0,0),Quaternion.Euler(0,98,0));
            sitter=new EagleRig(world,root);
            var stageObject=new GameObject("Backdrop").transform;
            stageObject.gameObject.layer=portraitLayer;
            var mesh=new Mesh();
            mesh.vertices=new[]{new Vector3(-12,-12,0),new Vector3(-12,12,0),new Vector3(12,12,0),new Vector3(12,-12,0)};
            mesh.uv=new[]{Vector2.zero,Vector2.up,Vector2.one,Vector2.right};mesh.triangles=new[]{0,1,2,2,3,0};
            var paper=new Texture2D(512,512,TextureFormat.RGB24,false);
            var pixels=new Color32[512*512];
            for(int i=0;i<pixels.Length;i++){
                float x=(i%512)/512f,y=(i/512)/512f;
                float r=Pow(x-.533f,2)+.61f*Pow(y-.544f,2);
                float grain=.065f*PerlinNoise(x*87,y*87)+.089f*PerlinNoise(x*26,y*26)+.043f*PerlinNoise(x*215,y*215);
                pixels[i]=Color.Lerp(new Color(.053f,.055f,.064f),new Color(.85f,.673f,.411f),Exp(-43*r)*(.76f+grain));
            }
            paper.SetPixels32(pixels);paper.Apply(false,true);
            stageObject.gameObject.AddComponent<MeshFilter>().sharedMesh=mesh;
            stageObject.gameObject.AddComponent<MeshRenderer>().sharedMaterial=
                new Material(Shader.Find("Sprites/Default")){mainTexture=paper};
            backdrop=stageObject;
            foreach(var t in root.GetComponentsInChildren<Transform>(true))t.gameObject.layer=portraitLayer;
        }
        backdrop.gameObject.SetActive(true);
        SelectSitter(shooter==null?0:shooter.heavy?2:1);
        sitter.StandForPortrait();
        c.cullingMask=1<<portraitLayer;c.clearFlags=CameraClearFlags.SolidColor;c.backgroundColor=Color.black;
        azimuth=studyCapture?74:22;distance=studyCapture?2.91f:6.3f;pitch=1;
        StudyCamera();
    }
    Transform backdrop;
    void EndStudy(){
        study=false;world.PortraitLighting(false);currentSitter.gameObject.SetActive(false);backdrop.gameObject.SetActive(false);
        var c=world.camera;
        c.cullingMask=oldMask;c.clearFlags=oldClear;c.backgroundColor=oldColor;
        if(!paused&&!inspecting)audio.Pause(false);
    }
    void StudyCamera(){
        if(!studyCapture&&!smoke){
            if(Input.GetKeyDown(KeyCode.I))SelectSitter(1);
            if(Input.GetKeyDown(KeyCode.J))SelectSitter(2);
            if(Input.GetKeyDown(KeyCode.F8))SelectSitter(0);
            if(Input.GetMouseButton(0)){
                azimuth-=Input.GetAxis("Mouse X")*4;
                pitch=Clamp(pitch-Input.GetAxis("Mouse Y")*2,-20,38);
            }
            distance=Clamp(distance-Input.mouseScrollDelta.y*.28f,1.33f,7.5f);
        }
        var center=currentSitter.TransformPoint(0,Lerp(2.025f,1.23f,InverseLerp(3.1f,5.3f,distance)),-.014f);
        var c=world.camera;
        c.orthographic=false;c.fieldOfView=33;c.nearClipPlane=.05f;c.farClipPlane=30;
        c.transform.position=center+currentSitter.rotation*Quaternion.Euler(-pitch,azimuth,0)*Vector3.forward*distance;
        c.transform.LookAt(center);
        world.PortraitFocus(distance);
        backdrop.position=center+c.transform.forward*8;backdrop.rotation=c.transform.rotation;
        c.ResetProjectionMatrix();
    }
}
