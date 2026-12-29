// Textured, skinned characters. Shares the sun, sky fill, fog and torchlight of
// Enamel.shader so a hero sits in the same light as the vertex-coloured cast.
Shader "Kruje/Hero"{
 Properties{
  _Albedo("Albedo",2D)="white"{} _Normal("Normal",2D)="bump"{} _Mask("Metal, smoothness, occlusion",2D)="white"{}
  _Relief("Relief",Float)=1
  _Leaf("Dye of green cloth",Vector)=(1,1,1,0)
  _Dress("Colour of the army for red cloth, strength",Vector)=(0,0,0,0)
  _Cloth("Cloth: depth, richness of colour",Vector)=(0,0,0,0)
  _Edge("Light edge: strength, falloff",Vector)=(1,3,0,0)
  _Wear("Lightness, warmth, shine, dust",Vector)=(0,0,0,0)
  _Soldier("Dissolves at the lens",Float)=0
 }
 SubShader{
 Tags{"RenderType"="Opaque" "RenderPipeline"="UniversalPipeline" "Queue"="Geometry"}
 HLSLINCLUDE
 #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Core.hlsl"
 CBUFFER_START(UnityPerMaterial)
 float _Relief;float4 _Leaf,_Edge,_Cloth,_Dress,_Wear;float _Soldier;
 CBUFFER_END
 #include "LensVeil.hlsl"
 #include "Daylight.hlsl"
 float veil(){return _Soldier>.5?soldierVeil():1;}
 // What happens to this one man (SkinnedRig.Mark): the first byte is a blow, the second how much of him has gone.
 // The renderer carries it, so all soldiers of a kind still share one material and one batch.
 float struck(){return (unity_RendererUserValue&255)/255.;}
 float crumb(float3 p){p=frac(p*.1031);p+=dot(p,p.zyx+31.32);return frac((p.x+p.y)*p.z);}
 float clump(float3 p){
    float3 i=floor(p),f=frac(p);f=f*f*(3-2*f);
    return lerp(lerp(lerp(crumb(i),crumb(i+float3(1,0,0)),f.x),lerp(crumb(i+float3(0,1,0)),crumb(i+float3(1,1,0)),f.x),f.y),
        lerp(lerp(crumb(i+float3(0,0,1)),crumb(i+float3(1,0,1)),f.x),lerp(crumb(i+float3(0,1,1)),crumb(i+float3(1,1,1)),f.x),f.y),f.z);
 }
 // The dead crumble to dust. Returns how dusty the rest is here: all of him
 // turns pale first, most at the edge of a hole.
 float crumble(float3 p){
    float gone=((unity_RendererUserValue>>8)&255)/255.;
    if(gone<=0)return 0;
    float left=saturate((clump(p*7)*.75+clump(p*19)*.25-.2)/.6)-saturate(gone*1.25-.25)*1.05;
    if(gone>.2)clip(left-.001);
    return saturate(gone*3.5)*lerp(1,.75,smoothstep(0,.3,left));
 }
 float4 _CastRim;
 TEXTURE2D(_Albedo);SAMPLER(sampler_Albedo);
 TEXTURE2D(_Normal);SAMPLER(sampler_Normal);
 TEXTURE2D(_Mask);SAMPLER(sampler_Mask);
 struct V{float4 p:POSITION;float3 n:NORMAL;float4 t:TANGENT;float2 uv:TEXCOORD0;};
 ENDHLSL
 Pass{
 Name "Sunlit"
 Tags{"LightMode"="UniversalForwardOnly"}
 Cull Off
 HLSLPROGRAM
 #pragma target 3.5
 #pragma vertex vert
 #pragma fragment frag
 #pragma multi_compile _ _MAIN_LIGHT_SHADOWS _MAIN_LIGHT_SHADOWS_CASCADE _MAIN_LIGHT_SHADOWS_SCREEN
 #pragma multi_compile_fragment _ _SHADOWS_SOFT _SHADOWS_SOFT_LOW _SHADOWS_SOFT_MEDIUM _SHADOWS_SOFT_HIGH
 #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Lighting.hlsl"
 struct F{float4 p:SV_POSITION;float3 n:TEXCOORD0;float4 t:TEXCOORD1;float3 ws:TEXCOORD2;float2 uv:TEXCOORD3;nointerpolation float open:TEXCOORD4;};
 F vert(V i){
    F o;o.ws=TransformObjectToWorld(i.p.xyz);o.p=TransformWorldToHClip(o.ws);
    o.n=TransformObjectToWorldNormal(i.n);
    o.t=float4(TransformObjectToWorldDir(i.t.xyz),i.t.w*GetOddNegativeScale());
    o.uv=i.uv;o.open=veil();return o;
 }
 // Warm ground, bright horizon and blue zenith: the valley as the armour sees it.
 float3 valley(float3 r){
    float3 low=lerp(float3(.40,.35,.28),float3(.13,.12,.10),saturate(-r.y*2.2));
    float3 high=lerp(float3(.74,.71,.64),float3(.17,.27,.42),saturate(r.y*1.35));
    return lerp(low,high,smoothstep(-.09,.13,r.y))*skyTint();
 }
 half4 frag(F i,FRONT_FACE_TYPE face:FRONT_FACE_SEMANTIC):SV_Target{
    dissolve(i.open,i.p.xy);
    float3 p=i.ws;
    float dusty=crumble(p);
    float3 albedo=SAMPLE_TEXTURE2D(_Albedo,sampler_Albedo,i.uv).rgb;
    // Green cloth can be dyed away from the grass; skin, leather, wood and steel keep their colour.
    albedo*=lerp(1,_Leaf.rgb,smoothstep(.80,1,albedo.g/max(albedo.r,.004)));
    float3 mask=SAMPLE_TEXTURE2D(_Mask,sampler_Mask,i.uv).rgb;
    // Only the castle wears red. The red cloth of an attacker takes the colour of his army; skin and leather
    // are oranger than cloth, so their hue keeps them out of it.
    float high=max(albedo.r,max(albedo.g,albedo.b)),low=min(albedo.r,min(albedo.g,albedo.b)),hue=(albedo.g-albedo.b)/(albedo.r-low+.004);
    float red=smoothstep(.30,.46,(high-low)/(high+.004))*(1-smoothstep(.20,.32,hue))*step(albedo.g,albedo.r)*step(albedo.b,albedo.r)*(1-mask.r);
    albedo=lerp(albedo,min(1,_Dress.rgb*high*1.75),red*_Dress.a);
    float3 bump=SAMPLE_TEXTURE2D(_Normal,sampler_Normal,i.uv).xyz*2-1;
    bump.xy*=_Relief;
    float3 n0=unit(i.n),t0=unit(i.t.xyz);
    float3 n=unit(bump.x*t0+bump.y*cross(n0,t0)*i.t.w+bump.z*n0);
    n*=IS_FRONT_VFACE(face,1,-1);
    float metal=mask.r,gloss=mask.g,ao=mask.b;
    // Richer and slightly deeper cloth parts the soldiers from the pale road and floor; steel stays as it is.
    float grey=dot(albedo,float3(.299,.587,.114));
    float3 dyed=saturate(grey+(albedo-grey)*(1+_Cloth.y));
    dyed*=1-_Cloth.x*(1-max(dyed.r,max(dyed.g,dyed.b)));
    albedo=lerp(albedo,dyed,1-metal);
    // His own set of clothes: a little lighter or darker, warmer or cooler, and with more or less dust.
    albedo*=(1+_Wear.x*(1-.5*metal))*(1+_Wear.y*float3(1,0,-1));
    albedo=lerp(albedo,float3(.56,.47,.36),_Wear.w*(1-.6*metal)*(.35+.65*saturate(1-ao))*.7);
    gloss=saturate(gloss*(1+_Wear.z));
    albedo=lerp(albedo,float3(.57,.54,.50),dusty);metal*=1-dusty;gloss*=1-dusty;ao=lerp(ao,1,dusty);
    float3 v=GetWorldSpaceNormalizeViewDir(p);
    // Skirts stretched between running legs turn further than their bones: trust the surface there.
    if(_Soldier>.5){
        float3 plane=cross(ddx(p),ddy(p));plane*=rsqrt(max(dot(plane,plane),1e-20));plane*=dot(plane,v)<0?-1:1;
        n=unit(n+plane*2*saturate(.6-dot(n,plane)));
    }
    float3 sun=sunWay();
    float ndl=saturate(dot(n,sun)),ndv=saturate(dot(n,v));
    float shadow=SampleMainLightRealtimeShadow(TransformWorldToShadowCoord(p),false);
    float3 ambient=lerp(float3(.43,.38,.42),float3(.62,.70,.83),n.y*.5+.5)*skyTint();
    float3 light=ambient*ao+ndl*float3(.95,.79,.56)*sunTint()*shadow+lampLight(p,n)*(.4+.6*ao);
    float3 rgb=albedo*light*(1-.86*metal);
    // Reflections: a broad sun highlight and the coloured surroundings.
    float3 h=normalize(v+sun);
    float a=(1-gloss)*(1-gloss)+.006,d=saturate(dot(n,h));
    float q=d*d*(a*a-1)+1;
    // An army that marches through the shade of trees blinks with every step if each breastplate is a small
    // mirror. A soldier's steel has a wide, quiet shine; the heroes keep theirs.
    if(_Soldier>.5){a=max(a,.16);q=d*d*(a*a-1)+1;}
    float ggx=min(a*a/(q*q)*.32,_Soldier>.5?.75:2.6);
    float edge=pow(1-ndv,5);
    float3 f0=lerp(.04,albedo,metal);
    // Only steel mirrors the pale horizon at its edge. On cloth and skin that looked like a white glow.
    float3 fres=f0+(max(gloss,f0)-f0)*edge*lerp(.2,1,metal);
    rgb+=fres*ggx*ndl*shadow*float3(1.35,1.16,.9)*sunTint();
    float3 r=reflect(-v,n);
    float3 around=lerp(ambient,valley(r),saturate(gloss*1.35));
    rgb+=fres*around*ao*lerp(.5,.95,metal);
    // Light passing through the nap of the wool
    rgb+=albedo*(1-metal)*.08*pow(1-ndv,3)*ambient;
    // The same light edge as the rest of the cast; none while castEdge in the Direction asset is 0.
    // Soldiers who crowd at the foot of the gate stand in its shade: there the edge is brighter.
    float3 foot=p-float3(.83,1.4,-3);
    float crowd=1+1.6*(_Soldier>.5)*exp(-dot(foot*foot,float3(.03,.12,.05)));
    rgb+=crowd*_CastRim.rgb*_Edge.x*pow(1-ndv,_Edge.y)*saturate(.55+.6*n.y);
    rgb=unglow(rgb);
    if(_Soldier>.5)rgb=quiet(rgb);
    // A warm blink that keeps his light and shade: amber on cloth and on bright steel, never white or a glow.
    // Its strength is hitFlash.
    rgb=lerp(rgb,float3(1,.62,.24)*(.26+.62*dot(rgb,float3(.299,.587,.114))),struck());
    rgb=misted(hazed(rgb,p),p,.45);
    float lantern=length(float3(abs(p.x-.833)-3.014,p.y-2.946,p.z+.89));
    rgb+=float3(1,.482,.096)*exp(-lantern*2.526)*(.85+.13*sin(_Time.y*11));
    return half4(unglow(rgb),1);
 }
 ENDHLSL
 }
 Pass{
 Name "ShadowCaster"
 Tags{"LightMode"="ShadowCaster"}
 ZWrite On ZTest LEqual Cull Off ColorMask 0
 HLSLPROGRAM
 #pragma vertex shadowVertex
 #pragma fragment shadowFragment
 #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Shadows.hlsl"
 float3 _LightDirection;
 struct S{float4 p:SV_POSITION;nointerpolation float open:TEXCOORD0;float3 ws:TEXCOORD1;};
 S shadowVertex(V i){
    S o;o.open=veil();o.ws=TransformObjectToWorld(i.p.xyz);
    o.p=TransformWorldToHClip(ApplyShadowBias(o.ws,TransformObjectToWorldNormal(i.n),_LightDirection));
    return o;
 }
 half4 shadowFragment(S i):SV_Target{dissolve(i.open,i.p.xy);crumble(i.ws);return 0;}
 ENDHLSL
 }
 }
}
