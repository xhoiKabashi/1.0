using UnityEngine;
using static UnityEngine.Mathf;

// Low-cost atmosphere around the gate and the approach: embers drifting up
// from the wall torches and pale pollen/seed fluff crossing the foreground.
// Kept small and pooled by the particle system so the 60 fps target survives.
public sealed partial class Valley {
    ParticleSystem embers,pollen;
    Material plume;
    Material PlumeMaterial(){
        if(plume)return plume;
        var shader=Resources.Load<Shader>("Plume");
        if(!shader)shader=Shader.Find("Sprites/Default")??Shader.Find("UI/Default");
        if(!shader)return null;
        plume=new Material(shader){name="Atmosphere motes"};
        plume.renderQueue=2690;
        return plume;
    }
    public Material Soft=>PlumeMaterial();
    ParticleSystem Motes(string name,int max,float rate,float sizeMin,float sizeMax,
                         float lifeMin,float lifeMax,Color tint,Vector3 box,float rise,float noiseStrength){
        var go=new GameObject(name);
        var ps=go.AddComponent<ParticleSystem>();
        ps.Stop(true,ParticleSystemStopBehavior.StopEmittingAndClear);
        var main=ps.main;
        main.loop=true;main.playOnAwake=true;main.simulationSpace=ParticleSystemSimulationSpace.World;
        main.maxParticles=max;main.startLifetime=new ParticleSystem.MinMaxCurve(lifeMin,lifeMax);
        main.startSpeed=new ParticleSystem.MinMaxCurve(.12f,.46f);
        main.startSize=new ParticleSystem.MinMaxCurve(sizeMin,sizeMax);
        main.startColor=tint;main.gravityModifier=rise;main.startRotation=new ParticleSystem.MinMaxCurve(0,PI*2);
        var emission=ps.emission;emission.enabled=true;emission.rateOverTime=rate;
        var shape=ps.shape;shape.enabled=true;shape.shapeType=ParticleSystemShapeType.Box;
        shape.position=box;shape.scale=box;shape.randomDirectionAmount=.6f;
        var noise=ps.noise;noise.enabled=true;noise.strength=noiseStrength;noise.frequency=.42f;
        noise.scrollSpeed=.16f;noise.damping=true;noise.quality=ParticleSystemNoiseQuality.Low;
        var color=ps.colorOverLifetime;color.enabled=true;
        var fade=new Gradient();
        fade.SetKeys(new[]{new GradientColorKey(tint,0),new GradientColorKey(tint,1)},
                     new[]{new GradientAlphaKey(0,0),new GradientAlphaKey(tint.a,.16f),
                           new GradientAlphaKey(tint.a*.72f,.62f),new GradientAlphaKey(0,1)});
        color.color=fade;
        var size=ps.sizeOverLifetime;size.enabled=true;
        size.size=new ParticleSystem.MinMaxCurve(1,AnimationCurve.EaseInOut(0,.78f,1,.18f));
        var r=go.GetComponent<ParticleSystemRenderer>();
        r.shadowCastingMode=UnityEngine.Rendering.ShadowCastingMode.Off;r.receiveShadows=false;
        var mat=PlumeMaterial();
        if(mat)r.sharedMaterial=mat;else r.enabled=false;
        ps.Play();
        return ps;
    }
    void Ambience(){
        if(embers)return;
        // Two gate torches and the warm braziers at the foot of the wall.
        embers=Motes("Gate embers",72,11f,.045f,.115f,1.7f,3.8f,new Color(1,.58f,.2f,.9f),
            new Vector3(.83f,3.05f,-.9f),-.075f,.52f);
        var sh=embers.shape;sh.scale=new Vector3(6.4f,.42f,.5f);
        pollen=Motes("Drifting pollen",44,5.5f,.035f,.085f,5.5f,9f,new Color(.93f,.86f,.58f,.56f),
            new Vector3(0,5.1f,3f),.035f,.95f);
        var psh=pollen.shape;psh.scale=new Vector3(26f,4.2f,20f);
    }
}
