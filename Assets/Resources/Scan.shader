Shader "Kruje/Scan"{
 Properties{
  _MainTex("Detail",2D)="white"{}
  _NormalTex("Normal",2D)="bump"{}
  _Tint("Tint",Color)=(1,1,1,1)
  _BumpScale("Bump",Float)=0.9
  _Smoothness("Smoothness",Range(0,1))=0.18
  _Metal("Metal",Range(0,1))=0
  _Veil("Veil: 0 none, 1 scenery, 2 soldier",Float)=0
  _Alpha("Alpha",Range(0,1))=1
  _Wrap("Triplanar repeats per metre, 0 for the mesh UV",Float)=0
 }
 SubShader{
  Tags{"RenderType"="Transparent" "RenderPipeline"="UniversalPipeline" "Queue"="Transparent+10" "IgnoreProjector"="True"}
  Pass{
   Name "ScanLit"
   Tags{"LightMode"="UniversalForwardOnly"}
   Blend SrcAlpha OneMinusSrcAlpha
   ZWrite Off Cull Off
   HLSLPROGRAM
   #pragma target 3.5
   #pragma vertex vert
   #pragma fragment frag
   #pragma multi_compile _ _MAIN_LIGHT_SHADOWS _MAIN_LIGHT_SHADOWS_CASCADE _MAIN_LIGHT_SHADOWS_SCREEN
   #pragma multi_compile_fragment _ _SHADOWS_SOFT _SHADOWS_SOFT_LOW _SHADOWS_SOFT_MEDIUM _SHADOWS_SOFT_HIGH
   #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Core.hlsl"
   #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Lighting.hlsl"
   TEXTURE2D(_MainTex);SAMPLER(sampler_MainTex);
   TEXTURE2D(_NormalTex);SAMPLER(sampler_NormalTex);
   CBUFFER_START(UnityPerMaterial)
   float4 _MainTex_ST;float4 _Tint;float _BumpScale;float _Smoothness;float _Metal;float _Alpha;float _Veil;float _Wrap;
   CBUFFER_END
   #include "LensVeil.hlsl"
   #include "Daylight.hlsl"
   struct V{float4 p:POSITION;float3 n:NORMAL;float4 c:COLOR;float2 uv:TEXCOORD0;};
   struct F{float4 p:SV_POSITION;float3 n:TEXCOORD0;float4 c:TEXCOORD1;float3 ws:TEXCOORD2;float2 uv:TEXCOORD3;nointerpolation float veil:TEXCOORD4;};
   F vert(V i){
    F o;o.ws=TransformObjectToWorld(i.p.xyz);o.p=TransformWorldToHClip(o.ws);
    o.n=TransformObjectToWorldNormal(i.n);o.c=i.c;o.uv=TRANSFORM_TEX(i.uv,_MainTex);o.veil=_Veil>1.5?soldierVeil():1;return o;
   }
   half4 frag(F i):SV_Target{
    dissolve(_Veil==1?sceneryVeil(i.ws):i.veil,i.p.xy);
    float3 n=normalize(i.n);
    // Build a tangent frame from screen derivatives so the lit scans need no
    // precomputed tangents on the imported Blender meshes.
    float2 uv=i.uv;
    float3 dpdx=ddx(i.ws),dpdy=ddy(i.ws);
    float2 duvdx=ddx(uv),duvdy=ddy(uv);
    float3 T=normalize(dpdx*duvdy.y-dpdy*duvdx.y);
    float3 B=normalize(dpdy*duvdx.x-dpdx*duvdy.x);
    float3 N,detail;
    if(_Wrap>0){
        float3 q=i.ws*_Wrap,w=pow(abs(n),5);w/=w.x+w.y+w.z;
        detail=SAMPLE_TEXTURE2D(_MainTex,sampler_MainTex,q.zy).rgb*w.x+SAMPLE_TEXTURE2D(_MainTex,sampler_MainTex,q.xz).rgb*w.y+SAMPLE_TEXTURE2D(_MainTex,sampler_MainTex,q.xy).rgb*w.z;
        float2 a=UnpackNormal(SAMPLE_TEXTURE2D(_NormalTex,sampler_NormalTex,q.zy)).xy*w.x;
        float2 b=UnpackNormal(SAMPLE_TEXTURE2D(_NormalTex,sampler_NormalTex,q.xz)).xy*w.y;
        float2 c=UnpackNormal(SAMPLE_TEXTURE2D(_NormalTex,sampler_NormalTex,q.xy)).xy*w.z;
        N=normalize(n+(float3(0,a.y,a.x)+float3(b.x,0,b.y)+float3(c.x,c.y,0))*_BumpScale);
    }else{
        float3 nm=UnpackNormal(SAMPLE_TEXTURE2D(_NormalTex,sampler_NormalTex,uv));
        N=normalize(n+(T*nm.x+B*nm.y)*_BumpScale);
        detail=SAMPLE_TEXTURE2D(_MainTex,sampler_MainTex,uv).rgb;
    }
    float3 albedo=i.c.rgb*_Tint.rgb*detail;
    float3 sun=sunWay();
    float ndl=saturate(dot(N,sun));
    float shadow=SampleMainLightRealtimeShadow(TransformWorldToShadowCoord(i.ws),false);
    float3 ambient=lerp(float3(.43f,.38f,.42f),float3(.62f,.70f,.83f),N.y*.5+.5)*skyTint();
    albedo*=1-.30*_Weather.x*saturate(n.y*2-1)*(_Metal<.3);
    if(_Veil<1.5)albedo=snowOn(albedo,n,.80);
    float3 light=ambient*(.78+.22*ndl)+ndl*float3(.71f,.58f,.40f)*sunTint()*shadow+lampLight(i.ws,N);
    float3 rgb=albedo*light*1.03f;
    float3 v=GetWorldSpaceNormalizeViewDir(i.ws);
    float spec=pow(saturate(dot(N,normalize(v+sun))),26);
    rgb+=spec*shadow*_Smoothness*float3(1,.862f,.66f)*sunTint()*2.2f;
    rgb+=albedo*_Smoothness*.22f*pow(1-saturate(dot(N,v)),3);
    float fog=smoothstep(11,39,i.ws.z)*.49;
    rgb=lerp(rgb,float3(.62f,.758f,.83f)*skyTint(),fog);
    rgb=misted(rgb,i.ws,_Veil>1.5?.45:1);
    float alpha=saturate(i.c.a*_Alpha);
    return half4(rgb,alpha);
   }
   ENDHLSL
  }
 }
}
