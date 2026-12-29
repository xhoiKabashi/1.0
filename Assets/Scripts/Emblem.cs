using UnityEngine;
using static UnityEngine.Mathf;

// The double-headed eagle of the Albanian flag, for the crests. The outline is the one on
// Skënderbeu's shield: Art/Flag.py, from flag-icons (MIT, see Art/Flag/LICENSE), thinned out.
// Half a bird in thousandths of its radius, y upwards; the other half is its mirror image.
static class Emblem {
    static readonly int[] half={
        -278, 706, -325, 699, -349, 676, -382, 679, -419, 668, -429, 630, -406, 648, -390, 647, -347, 616,
        -394, 614, -432, 623, -488, 666, -499, 661, -500, 643, -460, 609, -334, 598, -367, 582, -427, 596,
        -420, 583, -403, 572, -259, 533, -190, 485, -159, 442, -148, 381, -162, 340, -194, 320, -235, 325,
        -259, 348, -270, 382, -259, 447, -264, 462, -452, 549, -471, 543, -483, 527, -603, 573, -704, 679,
        -728, 680, -747, 657, -751, 623, -744, 601, -701, 546, -622, 498, -555, 476, -507, 471, -486, 453,
        -496, 427, -513, 420, -580, 422, -638, 436, -711, 484, -726, 485, -738, 479, -747, 454, -719, 397,
        -644, 362, -577, 358, -505, 367, -487, 366, -482, 357, -492, 333, -517, 317, -557, 299, -602, 290,
        -652, 298, -719, 339, -734, 339, -748, 316, -730, 268, -711, 248, -659, 229, -597, 233, -489, 270,
        -478, 247, -523, 208, -603, 172, -644, 167, -717, 189, -732, 186, -746, 162, -736, 132, -690, 110,
        -591, 124, -497, 168, -486, 155, -499, 133, -593, 63, -635, 49, -729, 47, -740, 37, -743, 6, -719,
        -23, -681, -32, -608, -11, -504, 57, -486, 61, -477, 53, -476, 36, -483, 14, -540, -47, -610, -90,
        -663, -102, -733, -92, -743, -99, -745, -130, -736, -149, -708, -165, -629, -156, -554, -114, -489,
        -49, -473, -39, -464, -53, -500, -121, -572, -199, -649, -234, -725, -237, -742, -257, -728, -289,
        -693, -310, -656, -316, -618, -309, -581, -288, -398, -102, -381, -114, -382, -160, -406, -201, -481,
        -252, -484, -266, -463, -287, -432, -287, -376, -245, -352, -212, -324, -130, -310, -117, -283, -126,
        -278, -144, -296, -192, -342, -245, -337, -255, -311, -260, -278, -240, -249, -205, -213, -139, -194,
        -143, -190, -157, -207, -211, -237, -261, -277, -298, -399, -347, -401, -360, -360, -401, -535, -447,
        -621, -390, -641, -358, -723, -358, -740, -368, -705, -377, -666, -416, -624, -414, -575, -459, -672,
        -456, -692, -438, -727, -429, -786, -460, -798, -476, -773, -468, -710, -488, -678, -474, -576, -480,
        -620, -508, -664, -505, -693, -522, -717, -583, -717, -611, -688, -569, -645, -570, -632, -562, -621,
        -534, -541, -493, -475, -515, -452, -545, -387, -551, -372, -580, -369, -542, -396, -508, -425, -496,
        -444, -502, -501, -477, -328, -432, -271, -475, -151, -307, -114, -281, -84, -289, -73, -315, -78,
        -364, -126, -449, -200, -510, -244, -525, -304, -527, -315, -537, -313, -552, -298, -569, -262, -582,
        -223, -581, -157, -536, -144, -540, -138, -553, -144, -569, -179, -605, -215, -628, -276, -641, -285,
        -660, -262, -679, -218, -684, -179, -669, -114, -619, -108, -644, -129, -690, -157, -716, -213, -729,
        -220, -739, -217, -752, -182, -776, -147, -773, -117, -748, -76, -681, -65, -680, -51, -710, -57,
        -748, -78, -784, -116, -823, 0, -1000, 112, 244, 0, 440, -65, 509, -35, 518, -64, 540, -124, 562, -70,
        566, -105, 601, -149, 626, -95, 664, -166, 674
    };
    static readonly int[] eye={
        -275, 657, -249, 652, -239, 640, -248, 629, -275, 623, -301, 629, -311, 641, -301, 653
    };
    const int size=256,fine=4;
    static Texture2D eagle;
    public static Texture2D Eagle=>eagle?eagle:eagle=Draw();
    // How much of each pixel in this row lies inside the outline, added to or taken from it.
    static void Cover(int[] xy,float y,float[] row,float[] cuts,float gain){
        int n=0;
        for(int i=0;i<xy.Length;i+=2){
            int j=(i+2)%xy.Length;
            float a=xy[i+1]*.001f,b=xy[j+1]*.001f;
            if((a>y)==(b>y))continue;
            float x=Lerp(xy[i],xy[j],(y-a)/(b-a))*.001f;
            cuts[n++]=(x+1)*.5f*size;
        }
        System.Array.Sort(cuts,0,n);
        for(int i=0;i+1<n;i+=2)
            for(int x=Max(0,FloorToInt(cuts[i]));x<Min(size,CeilToInt(cuts[i+1]));x++)
                row[x]+=gain*(Min(x+1,cuts[i+1])-Max(x,cuts[i]));
    }
    // The same bird as dots, from -1 to 1, for the sky (GiftShow.cs): one for every cell of a grid that it fills.
    public static Vector2[] Dots(int cells){
        var dots=new System.Collections.Generic.List<Vector2>();var row=new float[size];var cuts=new float[half.Length/2];
        for(int j=0;j<cells;j++){
            System.Array.Clear(row,0,size);
            for(int k=0;k<fine;k++)Cover(half,(j+(k+.5f)/fine)/cells*2-1,row,cuts,1f/fine);
            for(int i=0;i<cells;i++){
                float full=0;int from=i*size/cells,to=(i+1)*size/cells;
                for(int x=from;x<to;x++)full+=Clamp01(Max(row[x],row[size-1-x]));
                if(full>.5f*(to-from))dots.Add(new Vector2((i+.5f)/cells*2-1,(j+.5f)/cells*2-1));
            }
        }
        return dots.ToArray();
    }
    static Texture2D Draw(){
        var pixels=new Color32[size*size];var row=new float[size];var cuts=new float[half.Length/2];
        for(int j=0;j<size;j++){
            System.Array.Clear(row,0,size);
            for(int k=0;k<fine;k++){
                float y=(j+(k+.5f)/fine)/size*2-1;
                Cover(half,y,row,cuts,1f/fine);Cover(eye,y,row,cuts,-1f/fine);
            }
            for(int i=0;i<size;i++)
                pixels[j*size+i]=new Color(1,1,1,Clamp01(Max(row[i],row[size-1-i])));
        }
        var t=new Texture2D(size,size,TextureFormat.RGBA32,true){name="Eagle",wrapMode=TextureWrapMode.Clamp,filterMode=FilterMode.Trilinear};
        t.SetPixels32(pixels);t.Apply(true,true);return t;
    }
}
