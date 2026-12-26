// Keeps the subject of a close camera in view. Set by Siege.ClearLens, off when w is zero.
float4 _LensSubject; // his chest, and how wide the line of sight to him is
float4 _LensRange;   // how close to him scenery may stand; the line of his feet in the picture; and soldiers
// The close camera itself. The shadow pass needs these: its own view matrix is the sun's, and a
// shadow must go together with the thing that casts it.
float4 _LensEye,_LensUp,_LensForward;
// A soldier goes as a whole, piece by piece, when he is on the line or right at the lens.
float soldierVeilAt(float3 world){
    if(_LensSubject.w<=0)return 1;
    float3 eye=_LensEye.xyz,to=_LensSubject.xyz-eye;
    float3 at=world-eye;
    float far=length(to);to/=far;
    float along=dot(at,to),aside=length(at-to*along);
    float open=max(smoothstep(_LensSubject.w*.55,_LensSubject.w*.85,aside),smoothstep(far-_LensRange.z,far-_LensRange.z+.9,along));
    return open*smoothstep(6,8,length(at));
}
float soldierVeil(){return soldierVeilAt(TransformObjectToWorld(float3(0,0,0)));}
// Rocks, fences, trees and walls go where they would cover him.
float sceneryVeil(float3 p){
    if(_LensSubject.w<=0)return 1;
    float3 a=p-_LensEye.xyz;
    float deep=dot(a,_LensForward.xyz),high=dot(a,_LensUp.xyz);
    float limit=dot(_LensSubject.xyz-_LensEye.xyz,_LensForward.xyz)-_LensRange.x;
    float open=max(smoothstep(limit-.8,limit,deep),smoothstep(_LensRange.y+.005,_LensRange.y-.03,high/max(.05,deep)));
    return open*smoothstep(4.5,7,deep); // nothing right at the lens
}
void dissolve(float open,float2 pixel){
    if(open<.999)clip(open-.02-frac(52.9829189*frac(dot(floor(pixel),float2(.06711056,.00583715)))));
}
