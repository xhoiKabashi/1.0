using UnityEngine;
using System.Collections.Generic;
using static UnityEngine.Mathf;

// The people on the wall: who stands where, and the name each of them carries.
public partial class Siege {
    public const int WallPlaces=Frame.Places;
    // The order in which the places fill, row*10+column. The first is yours, above the gate, and any
    // number of people is spread over the whole castle.
    static readonly int[] wallOrder={
        52,8,0,48,14,40,27,22,34,6,42,46,2,20,54,50,25,11,31,36,17,4,38,44,47,
        10,30,28,7,15,23,3,5,12,13,16,24,26,32,33,35,41,43,51,53,45,1,21,18,37};
    // A name takes at most this much of the design width: nine fit in a row, so that all fifty are
    // read at once. Yours is wider, for the crest.
    const float TagWidth=110,OwnWidth=130,TagHeight=25,TagTurn=3.5f;
    // The name crosses the shins of its owner, clear of the heads in the row below. Your own
    // name leaves room for your crest.
    const float TagRise=29,CrestRoom=36;
    sealed class Tag{
        public Archer owner;public string text;public int size,turn;public float want;public Rect box;
    }
    readonly List<Tag>[] tags=new List<Tag>[6];
    GUIStyle tagStyle;
    bool tagsReady,crowd;
    // Give a viewer the next free place.
    bool Enlist(string name){
        int i=posts.Count;if(i>=WallPlaces)return false;
        int row=wallOrder[i]/10,col=wallOrder[i]%10;
        var a=new Actor(world,i%5==1?"Veteran":i%3==2?"Hood":"Bow",.776f+.042f*(i%3));
        a.root.position=Frame.Slot(row,col);
        a.root.rotation=Quaternion.Euler(0,180+(Frame.Columns[row][col]-540)*.048f+12*Sin(i*2.87f),0);
        var p=new Archer{a=a,name=name,given=name,row=row};
        posts.Add(p);ranking.Add(p);tagsReady=false;return true;
    }
    // Fancy letters become plain ones; emoji and signs the font lacks are left out.
    string Plain(string name){
        var clean=new System.Text.StringBuilder();
        for(int i=0;i<name.Length;i++){
            char c=name[i];
            if(char.IsHighSurrogate(c)&&i+1<name.Length&&char.IsLowSurrogate(name[i+1])){
                // Mathematical alphabets: thirteen styles of A-Z a-z, then five of 0-9.
                int code=char.ConvertToUtf32(c,name[++i]);
                if(code>=0x1D400&&code<0x1D6A4){int k=(code-0x1D400)%52;c=(char)(k<26?'A'+k:'a'+k-26);}
                else if(code>=0x1D7CE&&code<=0x1D7FF)c=(char)('0'+(code-0x1D7CE)%10);
            }else if(c>='\uff01'&&c<='\uff5e')c=(char)(c-0xfee0); // wide letters
            if(!char.IsSurrogate(c)&&!char.IsControl(c)&&c!='\u200d'&&c!='\ufe0f'&&body.HasCharacter(c))clean.Append(c);
        }
        name=clean.ToString().Trim();
        return name.Length>0?name:"Mbrojtës";
    }
    void Fit(Tag tag){
        float extra=tag.owner==posts[0]?12+CrestRoom:12;
        float Wide(string s,int size){tagStyle.fontSize=size;return tagStyle.CalcSize(new GUIContent(s)).x+extra;}
        float most=tag.owner==posts[0]?OwnWidth:TagWidth;
        string s=Plain(tag.owner.name);tag.size=21;
        while(tag.size>18&&Wide(s,tag.size)>most)tag.size--;
        if(Wide(s,tag.size)>most){
            var parts=new System.Globalization.StringInfo(s); // never cut a letter or an emoji in half
            for(int n=parts.LengthInTextElements-1;n>0;n--){
                s=parts.SubstringByTextElements(0,n).TrimEnd()+"…";
                if(Wide(s,tag.size)<=most)break;
            }
        }
        tag.text=s;tag.box.width=Min(most,Wide(s,tag.size));tag.box.height=TagHeight;
    }
    // Slide neighbours apart. Returns the longest way a name had to move.
    static float Spread(List<Tag> line){
        const float gap=4;
        float left=BattleLayout.Clear.xMin+2,right=BattleLayout.Clear.xMax-2,edge=left,moved=0;
        foreach(var t in line){t.box.x=Max(Clamp(t.want-t.box.width/2,left,right-t.box.width),edge);edge=t.box.xMax+gap;}
        edge=right;
        for(int i=line.Count-1;i>=0;i--){
            var t=line[i];t.box.x=Min(t.box.x,edge-t.box.width);edge=t.box.x-gap;
            moved=Max(moved,Abs(t.box.x-Clamp(t.want-t.box.width/2,left,right-t.box.width)));
        }
        return moved;
    }
    void LayTags(){
        tagStyle??=new GUIStyle{font=body,alignment=TextAnchor.MiddleCenter,clipping=TextClipping.Overflow,richText=false,wordWrap=false};
        for(int row=0;row<6;row++){
            var line=tags[row]=new List<Tag>();
            foreach(var p in posts)if(p.row==row){
                var foot=Frame.Project(p.a.root.position);
                var tag=new Tag{owner=p,want=foot.x,turn=-1};Fit(tag);tag.box.y=foot.y-TagRise;line.Add(tag);
            }
            line.Sort((a,b)=>a.want.CompareTo(b.want));
            if(Spread(line)<=26)continue;
            // Too many for one line: every second name, in turns.
            for(int half=0;half<2;half++){
                var part=new List<Tag>();
                for(int i=half;i<line.Count;i+=2){line[i].turn=half;part.Add(line[i]);}
                Spread(part);
            }
        }
        tagsReady=true;
    }
    float TagAlpha(Tag t,int row,float now){
        if(t.turn<0)return 1;
        float u=now/TagTurn+row*.31f;
        if((FloorToInt(u)&1)!=t.turn)return 0;
        u-=Floor(u);return Clamp01(Min(u,1-u)*TagTurn/.22f);
    }
    void WallNames(){
        if(Event.current.type!=EventType.Repaint)return;
        if(!tagsReady)LayTags();
        for(int row=0;row<6;row++)foreach(var t in tags[row]){
            float alpha=TagAlpha(t,row,hudNow);if(alpha<=.01f)continue;
            bool own=t.owner==posts[0];
            float shot=Clamp01(1-(clock-t.owner.draw)/.7f);
            Fill(t.box.x,t.box.y,t.box.width,t.box.height,new Color(.07f,.06f,.09f,.66f*alpha));
            Fill(t.box.x,t.box.yMax-2,t.box.width,2,own?new Color(.96f,.77f,.42f,alpha):new Color(.80f,.22f,.18f,alpha*.85f));
            tagStyle.fontSize=t.size;
            Color ink=own?gold:Color.Lerp(paper,Hex("FFE07A"),shot);ink.a=alpha;
            tagStyle.normal.textColor=ink;
            float room=own?CrestRoom:0;
            GUI.Label(new Rect(t.box.x+room,t.box.y-1.5f,t.box.width-room,t.box.height),t.text,tagStyle);
            // It swells for a moment with every order you give.
            if(own&&alpha>.5f)Crest(portrait,t.box.x+17,t.box.center.y,20+Max(0,.3f-clock+lastOrder)*16,true);
        }
    }
    // A full wall with the kind of names people have on TikTok.
    void FillWall(){
        string[] tails={"","_official",".ks"," Gashi","2010","_al"," 🇦🇱","xx"," Krasniqi","07"};
        for(int i=posts.Count;i<WallPlaces;i++)Enlist(names[(i*5)%names.Length]+tails[i%tails.Length]);
    }
    void CheckTags(){
        int shown=0;var clear=BattleLayout.Clear;
        if(!tagsReady){Debug.LogError("Wall names regression: not drawn");return;}
        for(int row=0;row<6;row++){
            var line=tags[row];
            for(int i=0;i<line.Count;i++){
                var a=line[i];shown++;
                if(a.text.Length==0||a.box.width<=0)Debug.LogError("Wall names regression: empty name");
                if(a.box.xMin<clear.xMin||a.box.xMax>clear.xMax||a.box.yMin<BattleLayout.Notice.yMax||a.box.yMax>clear.yMax)
                    Debug.LogError("Wall names regression: outside the clear area "+a.text+" "+a.box);
                foreach(var mask in BattleLayout.Masks)if(mask.Overlaps(a.box))Debug.LogError("Wall names regression: covered "+a.text);
                bool seen=false;for(float s=0;s<TagTurn*2;s+=.1f)seen|=TagAlpha(a,row,s)>.99f;
                if(a.turn>=0)Debug.LogError("Wall names regression: not always shown "+a.text);
                if(!seen)Debug.LogError("Wall names regression: never shown "+a.text);
                for(int j=0;j<i;j++)if((line[j].turn<0||line[j].turn==a.turn)&&line[j].box.Overlaps(a.box))
                    Debug.LogError("Wall names regression: overlap "+a.text+" / "+line[j].text);
            }
        }
        if(shown!=posts.Count)Debug.LogError("Wall names regression: count");
        // Bold "Arb" as people copy it from font sites, a name of emoji only, and Albanian letters.
        if(Plain("\U0001D400\U0001D42B\U0001D41B \U0001F985")!="Arb"||Plain("\U0001F985")!="Mbrojtës"||Plain(" Çlirim Hëna ")!="Çlirim Hëna")
            Debug.LogError("Wall names regression: letters");
        Debug.Log("Wall names checked: "+shown+" people");
    }
    System.Collections.IEnumerator CrowdReview(){
        StartPlay();wave=14;Begin();tier=7;hp=maxHp=limits[tier];
        for(int step=0;step<2;step++){
            if(step==1){
                FillWall();
                if(posts.Count!=WallPlaces||Enlist("One too many"))Debug.LogError("Wall names regression: places");
            }
            for(int i=0;i<=300;i++){
                hp=maxHp;yield return new WaitForEndOfFrame();
                if(i==90)CheckTags(); // the lens has settled on the wall
                if(i>=90&&i%15==0)Shot("Wall"+posts.Count+"-"+i.ToString("D3"));
            }
        }
        Debug.Log("Crowd review complete");Application.Quit();
    }
}
