using System.IO;
using UnityEngine;
using UnityEngine.Rendering;
using UnityEditor.AssetImporters;

[ScriptedImporter(1, "fort")]
public sealed class DistrictImporter:ScriptedImporter {
    public override void OnImportAsset(AssetImportContext ctx){
        using var input=new BinaryReader(File.OpenRead(ctx.assetPath));
        var root=new GameObject("Krujë Citadel");
        ctx.AddObjectToAsset("District",root);
        ctx.DependsOnSourceAsset("Assets/Resources/Enamel.shader");
        Shader shader=UnityEditor.AssetDatabase.LoadAssetAtPath<Shader>("Assets/Resources/Enamel.shader");
        var styles=new Material[6];
        var names=new[]{"Limestone","Meadow and road","Alpine haze","Cloth","Wild grass","Metal and wool"};
        for(int i=0;i<styles.Length;i++){
            styles[i]=new Material(shader){name=names[i]};
            styles[i].SetFloat("_Surface",i);
            ctx.AddObjectToAsset("Finish"+i,styles[i]);
        }
        Vector3 Vec()=>new(input.ReadSingle(),input.ReadSingle(),input.ReadSingle());
        int count=input.ReadInt32();
        for(int k=0;k<count;k++){
            string id=input.ReadString();
            int n=input.ReadInt32(),t=input.ReadInt32();
            var v=new Vector3[n];var normals=new Vector3[n];var tint=new Color32[n];var uv=new Vector2[n];var tris=new int[t];
            for(int i=0;i<n;i++){
                v[i]=Vec();normals[i]=Vec();
                tint[i]=new Color32(input.ReadByte(),input.ReadByte(),input.ReadByte(),input.ReadByte());
                uv[i]=new Vector2(input.ReadSingle(),0);
            }
            for(int i=0;i<t;i++)tris[i]=input.ReadInt32();
            var mesh=new Mesh{name=id,indexFormat=IndexFormat.UInt32,vertices=v,normals=normals,colors32=tint,uv=uv,triangles=tris};
            mesh.RecalculateBounds();
            ctx.AddObjectToAsset(id,mesh);
            var obj=new GameObject(id.Replace(" / "," · "));
            obj.transform.SetParent(root.transform,false);
            obj.AddComponent<MeshFilter>().sharedMesh=mesh;
            var renderer=obj.AddComponent<MeshRenderer>();
            int type=id.Contains("Hillside")?1:id.StartsWith("Range")?2:id.StartsWith("Pennant")?3:id.Contains("Meadow")?4:0;
            renderer.sharedMaterial=styles[type];
            if(type==2||type==4)renderer.shadowCastingMode=ShadowCastingMode.Off;
        }
        ctx.SetMainObject(root);
    }
}
