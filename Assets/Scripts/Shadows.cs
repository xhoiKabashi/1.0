using UnityEngine;
using UnityEngine.Rendering;
using UnityEngine.Rendering.Universal;
using static UnityEngine.Mathf;

// The shadow map has four parts of 2048 pixels, one behind the other along the view (170 m, PC_RPAsset). The
// views of the whole castle and of the gate stand so far off that three of them would lie in front of the first
// soldier. So the parts are laid where something stands: a shadow on the road gets up to twice the detail, at the
// same cost. The close views of the heroes keep the parts of the asset.
public partial class Siege {
    // How far off the gate has to be, and the ends of the first three parts, in metres.
    static readonly (float gate,Vector3 ends)[] shadowParts={
        (118,new(92,109,136)),  // the whole castle, the victory
        (86,new(56,85,122))};   // the fight at the gate, the great enemies
    int shadowSet=-1;Vector3 plainParts;
    UniversalRenderPipelineAsset pipeline;
    void LayShadows(){
        if(pipeline==null){
            pipeline=GraphicsSettings.currentRenderPipeline as UniversalRenderPipelineAsset;
            if(pipeline==null)return;
            plainParts=pipeline.cascade4Split;
        }
        var c=world.camera.transform;
        float gate=Vector3.Dot(GateFront-c.position,c.forward);
        int set=System.Array.FindIndex(shadowParts,s=>gate>s.gate);
        if(set<0)set=shadowParts.Length;
        if(set==shadowSet)return;
        shadowSet=set;
        pipeline.cascade4Split=set<shadowParts.Length?shadowParts[set].ends/Max(1,pipeline.shadowDistance):plainParts;
    }
    // In the editor the asset would keep the last ones.
    void RestoreShadows(){if(pipeline!=null)pipeline.cascade4Split=plainParts;}
}
