Shader "Kruje/Enamel"{
 Properties{ _Surface("Surface",Float)=5 _Tint("Tint",Color)=(1,1,1,1) }
 SubShader{
 Tags{"RenderType"="Opaque" "RenderPipeline"="UniversalPipeline" "Queue"="Geometry"}
 HLSLINCLUDE
 #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Core.hlsl"
 CBUFFER_START(UnityPerMaterial)
 float _Surface;float4 _Tint;
 CBUFFER_END
 struct V{float4 p:POSITION;float3 n:NORMAL;float4 c:COLOR;float2 uv:TEXCOORD0;};
 float3 worldPos(float3 p){
    float3 q=TransformObjectToWorld(p);
    if(_Surface==3){
        float k=saturate(abs(q.x-(q.x>0?8.58:-10.965))*.3);
        q.z+=k*.48*sin(q.x*2.8+_Time.y*4);
        q.y+=k*.2*cos(q.x*2.3-_Time.y*4);
    }else if(_Surface==4){
        q.x+=.041*sin(_Time.y*2.3+q.z*1.2+q.x*.54)*saturate(q.y+.23);
    }
    return q;
 }
 float hash2(float2 p){
    float3 p3=frac(float3(p.xyx)*.1031);
    p3+=dot(p3,p3.yzx+33.33);
    return frac((p3.x+p3.y)*p3.z);
 }
 float noise(float2 p){
    float2 i=floor(p),f=frac(p);f=f*f*(3.-2.*f);
    return lerp(lerp(hash2(i),hash2(i+float2(1,0)),f.x),lerp(hash2(i+float2(0,1)),hash2(i+1),f.x),f.y);
 }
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
 #include "Atmosphere.hlsl"
 struct F {float4 p:SV_POSITION;float3 n:TEXCOORD0;float4 c:COLOR;float3 ws:TEXCOORD1;float lane:TEXCOORD2;};
 F vert(V i){F o;o.ws=worldPos(i.p.xyz);o.p=TransformWorldToHClip(o.ws);o.n=TransformObjectToWorldNormal(i.n);o.c=i.c;o.lane=i.uv.x;return o;}
 float3 field(float2 p,float d){
    float wide=noise(p*.36);
    float speck=noise(p*6);
    float patch=.56*wide+.3*noise(p*1.23)+.14*speck;
    float3 grass=lerp(float3(.255,.335,.225),float3(.545,.585,.365),smoothstep(.23,.79,patch));
    // Scattered dry patches break up the lawn and blend the meadow into the road.
    grass=lerp(grass,float3(.565,.545,.375),smoothstep(.54,.8,noise(p*.19+float2(13.7,4.1)))*.35);
    float3 dirt=lerp(float3(.60,.45,.345),float3(.86,.72,.545),.4*noise(p*.827)+.24*speck+.36*wide);
    float edge=d+.63*(noise(p*2.56)-.5)+.266*(speck-.5)+.71*(wide-.5);
    float rut=abs(d-1.75+.19*(wide-.5));
    dirt*=1-.132*(1-smoothstep(.062,.27,rut))+.036*noise(p*16);
    dirt=lerp(dirt,dirt*float3(.775,.693,.577),smoothstep(2.64,4.08,edge));
    grass+=.012*step(.607,speck);
    return lerp(dirt,grass,smoothstep(3.43,4.08,edge));
 }
 half4 frag(F i):SV_Target{
    float3 n=normalize(i.n),p=i.ws;
    float3 albedo=i.c.rgb*_Tint.rgb;
    float3 v=GetWorldSpaceNormalizeViewDir(p);
    float2 uv=p.xz+p.y*float2(.36,1.29);
    if(_Surface==1)albedo=field(p.xz,i.lane);
    if(_Surface==0){
        float wear=noise(uv*3.44)*.095+noise(uv*14.05)*.059+noise(uv*.72)*.114;
        albedo*=.884+wear;
    }
    float3 sun=normalize(float3(.77,1,-.47));
    float ndl=saturate(dot(n,sun));
    float shadow=SampleMainLightRealtimeShadow(TransformWorldToShadowCoord(p),false);
    // A fuller sky fill softens the shadow side while the sun keeps its warmth.
    float3 ambient=lerp(float3(.43,.38,.42),float3(.62,.70,.83),n.y*.5+.5);
    float ao=i.c.a;
    float3 light=ambient*(.78+.22*ao)+ndl*float3(.71,.58,.40)*shadow;
    float3 rgb=albedo*light*(.58+.42*ao);
    float spec=pow(saturate(dot(n,normalize(v+sun))),22);
    rgb+=spec*shadow*(_Surface==5?.34:.038)*float3(1,.862,.66);
    if(_Surface==5)rgb+=albedo*(.13+.16*pow(1-saturate(dot(n,v)),3));
    if(_Surface==4)rgb=albedo*(.645+.54*shadow)*float3(1,.97,.867);
    if(_Surface==2){
        float t=saturate((p.z-30)*.03);
        float3 base=albedo*(.711+.44*ndl);
        rgb=lerp(base,lerp(float3(.272,.49,.62),float3(.65,.781,.839),t),.48+t*.22);
        if(p.z>70){
            float farDepth=saturate((p.z-91)/23);
            rgb=lerp(albedo*float3(.812,.936,1)*(.68+.49*ndl),float3(.796,.854,.913),.35+.39*farDepth);
            rgb=lerp(horizon(i.p.xy).rgb,rgb,smoothstep(4,22,p.y)*(1-smoothstep(.19,.46,abs(UNITY_MATRIX_V[2][1]))));
        }
    }else{
        float fog=smoothstep(11,39,p.z)*.49;
        rgb=lerp(rgb,float3(.62,.758,.83),fog);
    }
    // Torchlight at the arched entrance
    float distToLantern=length(float3(abs(p.x-.833)-3.014,p.y-2.946,p.z+.89));
    rgb+=float3(1,.482,.096)*exp(-distToLantern*2.526)*(.85+.13*sin(_Time.y*11));
    return half4(rgb,1);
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
 float4 shadowVertex(V i):SV_POSITION{
     float3 n=TransformObjectToWorldNormal(i.n);
     return TransformWorldToHClip(ApplyShadowBias(worldPos(i.p.xyz),n,_LightDirection));
 }
 half4 shadowFragment():SV_Target{return 0;}
 ENDHLSL
 }
 }
}
