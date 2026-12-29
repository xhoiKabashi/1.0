using System;
using UnityEngine;

// The settings of the picture, in one asset: Assets/Resources/Direction.asset. Select it in the Project
// window and change the numbers in the Inspector, also while the game runs. Without the asset the game
// uses the values written here.
[CreateAssetMenu(menuName="Krujë/Direction")]
public sealed class Direction:ScriptableObject {
    // One camera position, described by what it shows instead of where it stands.
    [Serializable] public struct View {
        [Tooltip("The spot in the world that the picture is built around. The gate is at 0.8, 0, 0.")] public Vector3 at;
        [Tooltip("Where that spot lies in the 1080 x 1920 picture. TikTok leaves y 190 to 1150 clear.")] public Vector2 screen;
        [Tooltip("How far the camera looks down, in degrees.")] public float pitch;
        [Tooltip("How far it is turned, in degrees. Minus looks from the right side.")] public float yaw;
        [Tooltip("The lens, in degrees from the top to the bottom of the picture. Small is flat and calm.")] public float lens;
        [Tooltip("Metres between the camera and the spot.")] public float distance;
        // Put the camera where the spot falls on its place in the picture.
        public void Place(Camera camera){
            var rotation=Quaternion.Euler(pitch,yaw,0);
            float high=Mathf.Tan(lens*.5f*Mathf.Deg2Rad)*distance,wide=high*9/16;
            var spot=new Vector3((screen.x/540-1)*wide,(1-screen.y/960)*high,distance);
            camera.transform.SetPositionAndRotation(at-rotation*spot,rotation);
            camera.orthographic=false;camera.fieldOfView=lens;
            camera.nearClipPlane=Mathf.Max(.17f,distance-75);camera.farClipPlane=distance+162;
            camera.ResetProjectionMatrix();
        }
        // Moves of the camera go through here. The distance changes in even proportions, so a push never jumps.
        public static View Between(View a,View b,float u)=>new(){
            at=Vector3.Lerp(a.at,b.at,u),screen=Vector2.Lerp(a.screen,b.screen,u),pitch=Mathf.Lerp(a.pitch,b.pitch,u),
            yaw=Mathf.LerpAngle(a.yaw,b.yaw,u),lens=Mathf.Lerp(a.lens,b.lens,u),
            distance=Mathf.Exp(Mathf.Lerp(Mathf.Log(a.distance),Mathf.Log(b.distance),u))};
    }
    [Header("Battle camera")]
    [Tooltip("The whole castle with all the names, and the road.")]
    public View main=new(){at=new Vector3(.8f,0,0),screen=new Vector2(560,1128),pitch=25,yaw=0,lens=22,distance=127};
    [Tooltip("The gate, the whole castle over it and the road before it, while the enemy fights there. No closer than the main view.")]
    public View fight=new(){at=new Vector3(.8f,0,0),screen=new Vector2(550,985),pitch=21,yaw=-8,lens=30,distance=96};
    [Tooltip("The same moment with a great enemy, who has to fit under the panel.")]
    public View giant=new(){at=new Vector3(.8f,0,0),screen=new Vector2(560,1010),pitch=20,yaw=-7,lens=27,distance=110};
    [Tooltip("Off: the camera stays on the whole castle all the time.")] public bool useFight=true;
    [Tooltip("So many enemies must be near the gate before the camera goes there. A boss is enough alone.")] [Min(1)] public int fightEnemies=3;
    [Tooltip("Near the gate means nearer than this, in metres of road.")] public float fightReach=12;
    [Tooltip("Shortest and longest time on the fight at the gate, in seconds.")] public Vector2 fightTime=new(6,14);
    [Tooltip("Shortest time on the whole castle between two views of the fight, in seconds.")] public float mainTime=8;
    [Tooltip("Seconds that a move between the two views takes.")] [Min(.1f)] public float moveTime=1.3f;
    [Tooltip("Seconds of the way back from a hero to the battle.")] [Min(.1f)] public float returnTime=1.1f;
    [Tooltip("Skenderbeu's camera: its distance. More shows more of the road.")] [Range(45,90)] public float heroDistance=64;
    [Tooltip("Skenderbeu's camera: seconds it takes to follow him. More is calmer.")] [Range(.1f,1.5f)] public float heroEase=.5f;
    [Tooltip("Skenderbeu's camera: metres he can step up or down the road before it moves.")] [Range(0,6)] public float heroSlack=1.6f;
    [Tooltip("How much nearer the close view creeps while it lasts. 0.06 is six percent.")] [Range(0,.2f)] public float push=.06f;

    [Header("Moments")]
    [Tooltip("Off: no camera of its own for a new army, a gate in danger, a victory and a defeat.")] public bool useMoments=true;
    [Tooltip("Behind the army that comes up the road, with the castle over it.")]
    public View arrival=new(){at=new Vector3(4,1.2f,-22),screen=new Vector2(560,1100),pitch=18,yaw=-6,lens=30,distance=64};
    [Tooltip("The first army has it, and then every so many waves.")] [Min(1)] public int arrivalEvery=3;
    [Tooltip("Seconds after the horn before the camera goes there, and how long it stays.")] public Vector2 arrivalTime=new(1.4f,5.6f);
    [Tooltip("Seconds of the way to one of these views and back.")] [Min(.1f)] public float momentMove=2.2f;
    [Tooltip("Where the camera goes while the fireworks burn: up and back, for more sky.")]
    public View victory=new(){at=new Vector3(.8f,0,0),screen=new Vector2(540,1310),pitch=17,yaw=5,lens=26,distance=122};
    [Tooltip("Seconds of the way there.")] [Min(.1f)] public float victoryTime=9;
    [Tooltip("The broken gate, when the castle has fallen.")]
    public View defeat=new(){at=new Vector3(.8f,2,0),screen=new Vector2(540,1010),pitch=14,yaw=-5,lens=30,distance=52};
    [Tooltip("When the gate has less than this share left, the camera goes to it once, whatever else it shows.")] [Range(0,1)] public float alarm=.25f;

    [Header("Snipers")]
    [Tooltip("Off: nobody shoots at the silent viewers.")] public bool useSnipers=true;
    [Tooltip("Seconds without a message, a like, a follow or a gift after which the snipers may shoot a viewer.")] [Min(5)] public float patience=60;
    [Tooltip("The same for a viewer who has sent a gift in this match.")] [Min(5)] public float giverPatience=300;
    [Tooltip("So many are shot in one pause at most.")] [Range(0,3)] public int mostShot=3;
    [Tooltip("Behind the snipers, with the castle over them.")]
    public View snipers=new(){at=new Vector3(2,1.2f,-22.5f),screen=new Vector2(560,1060),pitch=11,yaw=-3,lens=30,distance=62};
    [Tooltip("How often in a match the camera follows the bullet of a sniper to its target. 0 is never.")] [Range(0,10)] public int killCams=2;
    [Tooltip("At least so many waves between two of them.")] [Min(1)] public int killCamGap=6;

    [Header("Gifts")]
    [Tooltip("Off: the camera stays where it is when a gift comes; its sound, its letters and its effect stay.")] public bool useGiftCamera=true;
    [Tooltip("At least so many seconds between two of these flights. A big gift waits a third of that.")] [Min(0)] public float giftRest=15;
    [Tooltip("The views of the eight bigger shows: fires, dance, cannon, stars, rockets, eagle, gold (seen from the giver), storm.")]
    public View[] giftViews={
        new(){at=new Vector3(.4f,5,0),screen=new Vector2(540,700),pitch=13,yaw=15,lens=30,distance=66},
        new(){at=new Vector3(.6f,8,8),screen=new Vector2(540,600),pitch=32,yaw=-13,lens=28,distance=78},
        new(){at=new Vector3(1,5,-1),screen=new Vector2(540,740),pitch=11,yaw=-10,lens=32,distance=60},
        new(){at=new Vector3(.8f,14,12),screen=new Vector2(540,780),pitch=12,yaw=7,lens=30,distance=96},
        new(){at=new Vector3(.8f,0,0),screen=new Vector2(540,1230),pitch=17,yaw=-5,lens=28,distance=112},
        new(){at=new Vector3(.8f,25,21),screen=new Vector2(560,675),pitch=9,yaw=-2,lens=32,distance=100},
        new(){at=new Vector3(0,1.3f,0),screen=new Vector2(540,660),pitch=16,yaw=9,lens=26,distance=25},
        new(){at=new Vector3(2,1.2f,-6),screen=new Vector2(540,930),pitch=13,yaw=7,lens=32,distance=74}
    };
    public View GiftView(int i)=>giftViews==null||giftViews.Length==0?main:giftViews[Mathf.Clamp(i,0,giftViews.Length-1)];

    [Header("Shake when the gate is hit")]
    [Tooltip("Sideways, upwards (metres) and roll (degrees), for the hardest blow.")] public Vector3 shake=new(.16f,.12f,.22f);
    [Tooltip("The share that is left with 'reduced motion'.")] [Range(0,1)] public float calmShake=.28f;

    // The light, the weather and the colour of one hour. The colours are factors on the light of the shaders:
    // white is a neutral afternoon.
    [Serializable] public struct Look {
        public Hour hour;
        [Tooltip("The way to the sun. x: minus is left. y: height. z: minus is towards the camera.")] public Vector3 sun;
        [ColorUsage(false,true)] public Color light;
        [Tooltip("The light of the sky fills the shadows.")] [ColorUsage(false,true)] public Color sky;
        [ColorUsage(false)] public Color clouds;
        [Tooltip("The sky at the top of the picture, and low over the mountains.")] [ColorUsage(false)] public Color skyTop,skyLow;
        [Range(0,1)] public float wet;
        [Tooltip("Torches, fires and windows.")] [Range(0,1)] public float lamps;
        [Range(0,2)] public float wind;
        [Range(0,1)] public float mist,snow;
        [Tooltip("Soft beams of the low sun behind the castle.")] [Range(0,1)] public float beams;
        [Tooltip("Brightness, in steps of the lens.")] [Range(-1,1)] public float exposure;
        [Range(-50,50)] public float contrast,saturation;
        [Tooltip("Plus is warm, minus is cold.")] [Range(-50,50)] public float warmth;
        public static Look Between(Look a,Look b,float u)=>new(){
            hour=b.hour,sun=Vector3.Lerp(a.sun.normalized,b.sun.normalized,u).normalized,light=Color.Lerp(a.light,b.light,u),sky=Color.Lerp(a.sky,b.sky,u),
            clouds=Color.Lerp(a.clouds,b.clouds,u),skyTop=Color.Lerp(a.skyTop,b.skyTop,u),skyLow=Color.Lerp(a.skyLow,b.skyLow,u),wet=Mathf.Lerp(a.wet,b.wet,u),lamps=Mathf.Lerp(a.lamps,b.lamps,u),
            wind=Mathf.Lerp(a.wind,b.wind,u),mist=Mathf.Lerp(a.mist,b.mist,u),snow=Mathf.Lerp(a.snow,b.snow,u),beams=Mathf.Lerp(a.beams,b.beams,u),
            exposure=Mathf.Lerp(a.exposure,b.exposure,u),contrast=Mathf.Lerp(a.contrast,b.contrast,u),
            saturation=Mathf.Lerp(a.saturation,b.saturation,u),warmth=Mathf.Lerp(a.warmth,b.warmth,u)};
    }
    // A soldier has to stand out on a phone at every hour, so even the night is a bright, blue one.
    [Header("Light of every hour")]
    public Look[] hours={
        new(){hour=Hour.Day,sun=new(-1,.66f,-.42f),light=new(2.05f,1.55f,.95f),sky=new(.72f,.80f,1.0f),clouds=new(1,.93f,.82f),skyTop=new(.1f,.38f,.7f),skyLow=new(.86f,.93f,.95f),wind=.6f,exposure=.46f,contrast=9,saturation=9,warmth=7},
        new(){hour=Hour.Sunset,sun=new(-1,.40f,-.46f),light=new(2.25f,1.16f,.5f),sky=new(.74f,.74f,.98f),clouds=new(1,.72f,.54f),skyTop=new(.3f,.27f,.52f),skyLow=new(1,.56f,.3f),lamps=.45f,wind=.4f,beams=1,exposure=.42f,contrast=10,saturation=10,warmth=10},
        new(){hour=Hour.Night,sun=new(-.45f,1,-.62f),light=new(.52f,.68f,1.1f),sky=new(.36f,.47f,.78f),clouds=new(.17f,.22f,.38f),skyTop=new(.03f,.06f,.19f),skyLow=new(.2f,.3f,.55f),lamps=1,wind=.35f,exposure=.6f,contrast=12,saturation=6,warmth=-4},
        new(){hour=Hour.Morning,sun=new(1,.56f,-.36f),light=new(1.5f,1.12f,.86f),sky=new(.9f,.9f,1.02f),clouds=new(1,.88f,.82f),skyTop=new(.36f,.52f,.78f),skyLow=new(1,.8f,.7f),lamps=.12f,wind=.3f,beams=1,exposure=.42f,contrast=10,saturation=4,warmth=3},
        new(){hour=Hour.Rain,sun=new(.77f,1,-.47f),light=new(.42f,.44f,.48f),sky=new(.9f,.96f,1.04f),clouds=new(.52f,.57f,.63f),skyTop=new(.3f,.36f,.43f),skyLow=new(.62f,.68f,.73f),wet=1,lamps=.45f,wind=1.5f,exposure=.55f,contrast=14,saturation=8,warmth=-4},
        // Both are drawn so that the soldiers, the names and the gate stay as clear as by day.
        new(){hour=Hour.Fog,sun=new(.9f,.8f,-.40f),light=new(.66f,.60f,.50f),sky=new(.82f,.86f,.92f),clouds=new(.80f,.81f,.82f),skyTop=new(.62f,.67f,.71f),skyLow=new(.86f,.87f,.86f),lamps=.70f,wind=.15f,mist=.42f,exposure=.18f,contrast=16,saturation=4,warmth=0},
        new(){hour=Hour.Snow,sun=new(-.80f,.80f,-.47f),light=new(.74f,.70f,.68f),sky=new(.80f,.88f,1.04f),clouds=new(.78f,.82f,.88f),skyTop=new(.56f,.64f,.75f),skyLow=new(.88f,.91f,.95f),lamps=.55f,wind=.5f,mist=.16f,snow=1,exposure=.12f,contrast=10,saturation=6,warmth=-2}
    };
    public Look Of(Hour hour){
        foreach(var look in hours)if(look.hour==hour)return look;
        return Plain;
    }
    // The even light of the portrait room, and the light the scene was painted in.
    public static Look Plain=>new(){sun=new(.77f,1,-.47f),light=Color.white,sky=Color.white,clouds=Color.white,skyTop=new(.045f,.293f,.565f),skyLow=new(1,.919f,.777f),wind=.6f,exposure=.09f,contrast=8,saturation=3,warmth=10};

    [Header("Air and depth")]
    [Tooltip("A pale light edge round soldiers and heroes. 0 is none; anything more looks like a glow.")] [Range(0,3)] public float castEdge=0;
    [Tooltip("The warm light of the two torches at the gate, at every hour. It leads the eye to the gate.")] [Range(0,1.5f)] public float gateLight=.55f;
    [Tooltip("How strongly an enemy blinks in a warm colour when he is hit. 0 is none.")] [Range(0,1)] public float hitFlash=.5f;
    [Tooltip("How bright the heart of a flame is. Only what is brighter than 1 glows, so soldiers and heroes never do.")] [Range(1,4)] public float fire=2.5f;
    [Tooltip("How strong the glow around fire is.")] [Range(0,2)] public float fireGlow=.9f;
    [Tooltip("Haze behind the castle: where it starts and where it is full, in metres behind the gate.")] public Vector2 haze=new(9,42);
    [Range(0,1)] public float hazeStrength=.56f;
    [ColorUsage(false)] public Color hazeColour=new(.66f,.76f,.86f);
    [Tooltip("How much darker the ground nearest to the camera is, and where that begins and ends, in metres before the gate.")] [Range(0,.6f)] public float foreground=.18f;
    public Vector2 foregroundReach=new(16,40);

    [Header("Surfaces")]
    [Tooltip("How rough hewn stone, the road and the lawn look in the light. 0 is smooth.")] [Range(0,2)] public float relief=1;
    [Tooltip("Rain marks on the walls, dirt in the joints and at the foot, gravel on the road.")] [Range(0,2)] public float weathering=1;
    [Tooltip("How much the stones of the castle differ from each other. Read when the game starts.")] [Range(0,1)] public float stoneVariety=.8f;
    [Tooltip("The same for the yard and the terraces, where the names stand. Read when the game starts.")] [Range(0,1)] public float terraceVariety=.2f;
    [Tooltip("On: a track of pale dry mud with grass over its edges. Off: the cobbled road. Read when the game starts.")] public bool mudTrack=true;

    static Direction loaded;
    public static Direction Current{get{
        if(!loaded)loaded=Resources.Load<Direction>("Direction");
        if(!loaded)loaded=CreateInstance<Direction>();
        return loaded;
    }}
}
