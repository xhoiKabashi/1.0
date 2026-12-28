using UnityEngine;
using UnityEngine.SceneManagement;
using UnityEditor;
using UnityEditor.SceneManagement;
using UnityEditor.Build.Reporting;
using System;
using System.IO;

public static class Forge {
    const string path="Assets/Kruje.unity";
    public static void AssembleAndBuild(){
        Assemble();
        Windows();
    }
    static void Assemble(){
        var scene=EditorSceneManager.NewScene(NewSceneSetup.EmptyScene,NewSceneMode.Single);
        new GameObject("Mbro Krujën").AddComponent<Siege>();
        const string source="Assets/District.fort";
        var asset=AssetDatabase.LoadAssetAtPath<GameObject>(source);
        if(!asset||asset.transform.childCount<20)throw new Exception("District import failed");
        var town=(GameObject)PrefabUtility.InstantiatePrefab(asset);
        PrefabUtility.UnpackPrefabInstance(town,PrefabUnpackMode.Completely,InteractionMode.AutomatedAction);
        foreach(Transform part in town.transform)if(part.name.Contains("Oak editor view"))part.tag="EditorOnly";
        var camera=new GameObject("Portrait").AddComponent<Camera>();
        camera.tag="MainCamera";camera.aspect=9f/16;
        Direction.Current.main.Place(camera);
        var sun=new GameObject("Afternoon").AddComponent<Light>();sun.type=LightType.Directional;
        sun.transform.rotation=Quaternion.LookRotation(new Vector3(-.77f,-1,.47f));
        sun.shadows=LightShadows.Soft;sun.shadowStrength=.93f;sun.intensity=1;sun.shadowBias=.5f;sun.shadowNormalBias=.41f;
        RenderSettings.sun=sun;
        var sky=AssetDatabase.LoadAssetAtPath<Material>("Assets/Horizon.mat");
        if(!sky){
            sky=new Material(Shader.Find("Kruje/Horizon"));
            AssetDatabase.CreateAsset(sky,"Assets/Horizon.mat");
        }
        RenderSettings.skybox=sky;
        EditorSceneManager.SaveScene(scene,path);
    }

    [MenuItem("Kruje/Build Windows")]
    public static void Windows()=>Player("Windows","Play.txt");
    // The version for TikTok LIVE alone, see Assets/Scripts/Studio.cs: its menu has no way to the full game.
    [MenuItem("Kruje/Build Windows for TikTok LIVE")]
    public static void WindowsLive()=>Player("Windows-LIVE","Play-LIVE.txt","LIVE_ONLY");
    static void Player(string folder,string guide,params string[] defines){
        if(!Application.isBatchMode&&!EditorSceneManager.SaveCurrentModifiedScenesIfUserWantsTo())return;
        EditorBuildSettings.scenes=new[]{new EditorBuildSettingsScene(path,true)};
        PlayerSettings.productName="Mbro Krujën 3D";
        PlayerSettings.companyName="Kruje";
        PlayerSettings.defaultScreenWidth=594;PlayerSettings.defaultScreenHeight=1056;
        if(Siege.Damage(9,20000,false)!=1600||Siege.Damage(9,20000,true)!=1060||Siege.Reward(110000)!="Isa Boletini"||Siege.Reward(125000)!="Skënderbeu"||Siege.Reward(140000)!="Komandanti Legjendar")throw new Exception("Balance regression");
        PlayerSettings.fullScreenMode=FullScreenMode.Windowed;PlayerSettings.resizableWindow=true;
        PlayerSettings.defaultInterfaceOrientation=UIOrientation.Portrait;
        PlayerSettings.SplashScreen.show=false;
        var route=new Route();
        foreach(var marker in Frame.Guide){
            float min=999;
            for(float t=0;t<route.length;t+=.04f)min=Mathf.Min(min,Vector2.Distance(Frame.Project(route.Point(t)),marker));
            if(min>12)throw new Exception("Invalid road "+marker);
        }
        foreach(var screen in new[]{new Rect(0,0,360,640),new Rect(0,0,1080,1920),new Rect(0,0,1080,2340),new Rect(0,0,1080,2400),new Rect(20,94,1040,2120)}){
            BattleLayout.Check(screen);
            var fit=Frame.Fit(screen);
            if(!screen.Contains(fit.center)||fit.yMin<screen.yMin-.01f||fit.yMax>screen.yMax+.01f)throw new Exception("Fit");
            int places=0;
            for(int row=0;row<Frame.Rows.Length;row++)for(int i=0;i<Frame.Columns[row].Length;i++,places++){
                Vector2 p=Frame.Project(Frame.Slot(row,i));
                if(Mathf.Abs(p.y-20-Frame.Rows[row])>1||p.x<20||p.x>1060)throw new Exception("Place "+row+"/"+i);
            }
            if(places!=Frame.Places)throw new Exception("Places "+places);
        }
        Debug.Log("Verified HUD and controls on 5 screens, road, frame fit and sockets");
        AssetDatabase.SaveAssets();
        Directory.CreateDirectory(folder);
        File.Copy("Assets/Almendra-OFL.txt",folder+"/Almendra-OFL.txt",true);
        File.Copy("Assets/Noto-LICENSE.txt",folder+"/Noto-LICENSE.txt",true);
        if(File.Exists(guide))File.Copy(guide,folder+"/Play.txt",true);
        var report=BuildPipeline.BuildPlayer(new BuildPlayerOptions{
            scenes=new[]{path},locationPathName=folder+"/MbroKrujen.exe",target=BuildTarget.StandaloneWindows64,
            targetGroup=BuildTargetGroup.Standalone,options=BuildOptions.None,extraScriptingDefines=defines});
        if(report.summary.result!=BuildResult.Succeeded)throw new Exception(report.summary.result.ToString());
    }
}
