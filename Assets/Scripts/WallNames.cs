using UnityEngine;
using System.Collections.Generic;
using static UnityEngine.Mathf;

// The people on the wall: who stands where, and the name each of them carries.
public partial class Siege {
    public const int WallPlaces=Frame.Places;
    // The order in which the places fill, row*10+column. The first is yours, above the gate, and any
    // number of people is spread over the whole castle.
    static readonly int[] wallOrder={
        72,28,20,68,8,34,60,12,47,42,15,54,26,0,62,66,7,22,40,10,74,70,17,
        45,31,2,51,56,6,37,24,14,58,64,11,67,30,4,50,48,16,27,35,13,43,23,
        25,32,33,36,44,46,52,53,55,61,63,71,73,3,65,21,1,41,38,5,57};
    // A name takes at most this much of the design width: nine fit in a row, so that all are
    // read at once. Yours is wider, for the crest.
    const float TagWidth=110,OwnWidth=130,TagHeight=25,MostSlide=40;
    // The name crosses the shins of its owner, clear of the heads in the row below. Your own
    // name leaves room for your crest.
    const float TagRise=.47f,CrestRoom=36,StarRoom=18;
    sealed class Tag{
        public Archer owner;public string text;public int size;public Vector3 foot;public float want,alpha;public Rect box;public bool shown;
    }
    readonly List<Tag>[] tags=new List<Tag>[Frame.Rows.Length];
    GUIStyle tagStyle;
    bool tagsReady,crowd;
    // Whoever moved to a tower left a place behind, so take the first that is really free.
    int FreePlace=>System.Array.Find(wallOrder,o=>!posts.Exists(p=>p.place==o));
    // Give a viewer the next free place.
    bool Enlist(string name){
        int i=posts.Count;if(i>=WallPlaces)return false;
        int place=FreePlace;
        var a=new Actor(world,i%5==1?"Veteran":i%3==2?"Hood":"Bow",.776f+.042f*(i%3));
        var p=new Archer{a=a,name=name,given=name,seen=viewTime};
        Post(p,place);
        posts.Add(p);ranking.Add(p);tagsReady=false;return true;
    }
    void Post(Archer p,int place){
        int row=place/10,col=place%10;p.place=place;p.row=row;
        p.walkFor=0;p.a.root.gameObject.SetActive(true);
        p.a.root.position=Frame.Slot(row,col);
        p.a.root.rotation=Quaternion.Euler(0,180+(Frame.Columns[row][col]-540)*.048f+12*Sin(place*2.87f),0);
        tagsReady=false;
    }

    // ---- The four front towers belong to the top supporters. Yours is the place above the gate. -----
    static readonly int[] towers={63,66,60,68}; // both sides of the gate, then the corners
    float nextClimb;
    // Now and then one of the four best goes up, and whoever stood there takes the free place. One move
    // at a time, and a narrow lead moves nobody, so that the castle does not swarm.
    void Climb(){
        if(clock<nextClimb)return;
        nextClimb=clock+1;
        int rank=0;
        foreach(var p in ranking){
            if(p==posts[0])continue;
            if(rank==towers.Length)return;
            if(p.kills==0)continue;
            if(System.Array.IndexOf(towers,p.place)<0){
                Archer weakest=null;
                foreach(int place in towers){
                    var there=posts.Find(o=>o.place==place);
                    if(there==null){p.star=true;Go(p,place);Light(p,Lit.Tower);return;}
                    if(weakest==null||Standing(there)<Standing(weakest))weakest=there;
                }
                if(Standing(p)<=Standing(weakest)*1.15f+(Standing(weakest)<0?0:1))return;
                int up=weakest.place;weakest.star=false;Go(weakest,p.place);Go(p,up);
                p.star=true;Light(p,Lit.Tower);return;
            }
            if(!p.star){p.star=true;tagsReady=false;}
            rank++;
        }
    }
    void Go(Archer p,int place){
        var from=p.a.root.position;var facing=p.a.root.rotation;
        Post(p,place);
        p.from=from;p.walkAt=clock;p.walkFor=Max(.5f,Vector3.Distance(from,Frame.Slot(p.row,place%10))/wallPace);
        p.a.root.SetPositionAndRotation(from,facing);
        nextClimb=clock+Max(3,p.walkFor);
    }
    const float wallPace=3.3f;
    // The floor of the castle between its rows: the terraces and the steps that join them.
    static float Floor(float z){
        for(int row=0;row<Frame.Rows.Length-1;row++){
            Vector3 a=Frame.Slot(row,2),b=Frame.Slot(row+1,2);
            if(z>=b.z)return Lerp(a.y,b.y,Clamp01((z-a.z)/(b.z-a.z)));
        }
        return Frame.Slot(Frame.Rows.Length-1,2).y;
    }
    // Whoever changes his place walks there, and climbs the last step up to the tower.
    void WalkPosts(){
        foreach(var p in posts){
            if(p.walkFor<=0)continue;
            var to=Frame.Slot(p.row,p.place%10);float u=(clock-p.walkAt)/p.walkFor;
            if(u<0)continue;
            if(u>=1){if(!p.a.root.gameObject.activeSelf)Puff(to,Vector3.up*.6f,1.4f);Post(p,p.place);p.a.Cheer(.8f);continue;}
            var root=p.a.root;var was=root.position;
            var at=Vector3.Lerp(p.from,to,u);float all=Vector3.Distance(p.from,to);
            float floor=Floor(at.z);
            at.y=Lerp(p.from.y,floor,SmoothStep(0,1,u*all/1.1f));
            at.y=Lerp(at.y,to.y,SmoothStep(0,1,1-(1-u)*all/1.1f));
            // Two who change places keep to the right.
            var line=to-p.from;line.y=0;
            at+=Vector3.Cross(Vector3.up,line.normalized)*(.55f*Sin(PI*u));
            var way=at-was;way.y=0;p.phase+=way.magnitude*2.73f;
            root.position=at;
            if(way.sqrMagnitude>.000001f)root.rotation=Quaternion.Slerp(root.rotation,Quaternion.LookRotation(way),1-Exp(-dt*9));
        }
    }

    // ---- A name that grows for a few seconds ---------------------------------------------------------
    enum Lit{Shot,Tower,Join,Gift,Aimed}
    static readonly (float size,float time)[] shine={(1.35f,1.3f),(1.6f,2.6f),(1.75f,3.2f),(1.95f,4),(1,9)};
    const int MostLit=3;
    // At most three names are big at the same time. A shot waits its turn; the rest push the oldest
    // or least important one out.
    void Light(Archer p,Lit why){
        bool on=hudNow<p.litEnd-.25f;
        // Whoever keeps shooting makes room for the others; only your own name stays up.
        if(on&&(p.lit>why||why==Lit.Shot&&p.lit==why&&p!=posts[0]))return;
        if(on&&why>p.lit)p.litAt=hudNow;
        if(!on){
            int big=0;Archer least=null;
            foreach(var o in posts)if(hudNow<o.litEnd-.25f){
                big++;if(least==null||o.lit<least.lit||(o.lit==least.lit&&o.litAt<least.litAt))least=o;
            }
            if(big>=MostLit){
                if(why==Lit.Shot&&p!=posts[0]||least.lit>why)return;
                least.litEnd=hudNow+.25f;
            }
            p.litAt=hudNow;
        }
        p.lit=why;p.litSize=shine[(int)why].size;p.litEnd=hudNow+shine[(int)why].time;
    }
    float Swell(Archer p){
        if(hudNow>=p.litEnd||p.lit==Lit.Aimed)return 1;
        float grow=SmoothStep(0,1,(hudNow-p.litAt)/.16f),fade=SmoothStep(0,1,(p.litEnd-hudNow)/.25f);
        float pop=ReducedMotion?0:.12f*Sin(PI*Clamp01((hudNow-p.litAt)/.34f));
        return 1+(p.litSize-1+pop)*Min(grow,fade);
    }
    // For whatever reads the live chat: a viewer comes in, or sends a gift worth this many points.
    // Join returns false when every place is taken. Two people on TikTok may carry the same name,
    // so whoever comes from there is known by his id.
    Archer Viewer(string name,string id=null)=>posts.Find(p=>id!=null?p.id==id:string.Equals(p.name,name,System.StringComparison.OrdinalIgnoreCase));
    public bool Join(string name,string id=null){
        if(Banned(id))return false;
        var p=Viewer(name,id);
        if(p==null){
            if(Enlist(name)){p=posts[^1];if(id!=null&&gone.Exists(o=>o.id==id))p=Replace(p,Guest(name,id));} // with his kills, if he was here before
            else if((p=MakeRoom(name,id))==null){if(id==null)HudNotice("Kështjella është plot",true,2);return false;}
            p.id=id;p.likes=0;
            p.a.Rifle(tier>=11);p.a.Cheer(1);
        }
        p.simulated=false;p.seen=viewTime;Sort();
        Light(p,Lit.Join);return true;
    }
    // The wall is full: the simulated defender who did least gives his place to the viewer, then the
    // viewer who has been silent for longest.
    Archer MakeRoom(string name,string id){
        Archer least=null;
        foreach(var p in posts)if(p.simulated&&!p.star&&(p.walkFor<=0||p.walkAt>clock)&&(least==null||p.kills<least.kills))least=p;
        if(least==null){
            if((least=Longest())==null)return null;
            Leave(least);
        }
        return Replace(least,Guest(name,id));
    }
    // Gifts that arrive in the menu, after a defeat or during the fireworks count for the match that follows.
    readonly List<(string name,int worth,string id,string kind)> early=new();
    void OpenGifts(){
        if(early.Count==0)return;
        var all=early.ToArray();early.Clear();
        foreach(var (name,worth,id,kind) in all)Gift(name,worth,id,kind);
    }
    public void Gift(string name,int worth,string id=null,string kind=null){
        if(Banned(id)&&Fighting){if(mode==Mode.Stand)Hold(1+worth/100,null);Award(worth);return;} // it counts, but nobody reads his name
        if(mode==Mode.Ready||mode==Mode.Result||mode==Mode.Victory){
            int i=early.FindIndex(g=>g.id==id&&(id!=null||string.Equals(g.name,name,System.StringComparison.OrdinalIgnoreCase)));
            if(i<0)early.Add((name,worth,id,kind));else early[i]=(early[i].name,early[i].worth+worth,id,kind??early[i].kind);
            if(Join(name,id)){var who=Viewer(name,id);who.a.Cheer(1);Light(who,Lit.Gift);}
            return;
        }
        if(Viewer(name,id)==null&&!Join(name,id)){if(mode==Mode.Stand)Hold(1+worth/100,null);Thank(name,worth,kind);Award(worth);return;}
        var p=Viewer(name,id);p.simulated=false;p.seen=viewTime;p.gave+=worth;
        if(mode==Mode.Stand)Hold(1+worth/100,p);
        p.credit+=worth;if(p.first==int.MaxValue)p.first=serial++;Sort();
        p.a.Cheer(1);Light(p,Lit.Gift);Thank(p.name,worth,kind);Award(worth,p);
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
            if(!char.IsSurrogate(c)&&!char.IsControl(c)&&c!='\u200d'&&c!='\ufe0f'&&body.HasCharacter(c)&&!(c==' '&&clean.Length>0&&clean[clean.Length-1]==' '))clean.Append(c); // no gap where an emoji was
        }
        name=clean.ToString().Trim();
        return name.Length>0?name:"Mbrojtës";
    }
    // For the ranking: a long name is cut, not shrunk until nobody can read it.
    readonly Dictionary<(string,float,float),string> briefs=new();
    string Brief(string name,float width,float size){
        if(briefs.TryGetValue((name,width,size),out var s))return s;
        if(briefs.Count>400)briefs.Clear();
        s=Plain(name);label.font=body;label.fontSize=RoundToInt(size*.8f); // down to four fifths it may still shrink
        if(label.CalcSize(new GUIContent(s)).x>width){
            var parts=new System.Globalization.StringInfo(s);
            for(int n=parts.LengthInTextElements-1;n>0;n--){
                s=parts.SubstringByTextElements(0,n).TrimEnd()+"…";
                if(label.CalcSize(new GUIContent(s)).x<=width)break;
            }
        }
        return briefs[(name,width,size)]=s;
    }
    void Fit(Tag tag){
        float extra=12+(tag.owner==posts[0]?CrestRoom:tag.owner.star?StarRoom:0);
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
        for(int row=0;row<Frame.Rows.Length;row++){
            var line=tags[row]??=new List<Tag>();
            var before=line.ToArray();line.Clear();
            foreach(var p in posts)if(p.row==row){
                // Of somebody who walks: where he is going.
                var tag=new Tag{owner=p,foot=Frame.Slot(p.row,p.place%10)};
                foreach(var old in before)if(old.owner==p)tag.alpha=old.alpha;
                Fit(tag);line.Add(tag);
            }
            line.Sort((a,b)=>a.foot.x.CompareTo(b.foot.x));
        }
        tagsReady=true;tagsStood=false;
    }
    // Nothing of a name may lie under the panel, nor under the two strips below it while they are up:
    // the names on the back wall step aside for a message, those on the step below it for a gift.
    bool NoticeUp=>hudStripKey.Length>0||great!=null&&great.t>greatSpotShown;
    Rect PanelNow=>paused||mode==Mode.Result||mode==Mode.Victory?BattleLayout.Menu:BattleLayout.Panel;
    bool Covered(Rect box)=>PanelNow.Overlaps(box)||NoticeUp&&BattleLayout.Notice.Overlaps(box)||GiftUp&&GiftBox.Overlaps(box);
    bool noticeWas,giftWas;float panelWas;
    readonly List<Tag> inside=new(),order=new();
    Vector3 tagsEye;Quaternion tagsView;float tagsLens,tagsAt;bool tagsStood;
    // The names go with the camera. In the whole view all have room; close to the gate those that
    // would leave the clear area, or lie on another name, fade away.
    void PlaceTags(){
        var c=world.camera;var eye=c.transform.position;var view=c.transform.rotation;
        if(!tagsStood||eye!=tagsEye||Abs(Quaternion.Dot(view,tagsView))<.9999999f||c.fieldOfView!=tagsLens||noticeWas!=NoticeUp||giftWas!=GiftUp||panelWas!=PanelNow.yMax){
            bool still=!tagsStood;
            tagsStood=true;tagsEye=eye;tagsView=view;tagsLens=c.fieldOfView;noticeWas=NoticeUp;giftWas=GiftUp;panelWas=PanelNow.yMax;
            var clear=BattleLayout.Clear;order.Clear();
            foreach(var line in tags){
                inside.Clear();
                foreach(var t in line){
                    var at=OnScreen(t.foot+Vector3.up*TagRise);
                    t.want=at.x;t.box.x=at.x-t.box.width/2;t.box.y=at.y-t.box.height/2;
                    t.shown=at.x>clear.xMin&&at.x<clear.xMax;
                    if(t.shown)inside.Add(t);
                }
                Spread(inside);order.AddRange(inside);
            }
            // Yours first, then the towers, then the front rows.
            int Rank(Tag t)=>Aimed(t.owner)?-1:t.owner==posts[0]?0:t.owner.star?1:Frame.Rows.Length+1-t.owner.row;
            for(int i=1;i<order.Count;i++){
                var t=order[i];int j=i;
                for(;j>0&&Rank(order[j-1])>Rank(t);j--)order[j]=order[j-1];
                order[j]=t;
            }
            for(int i=0;i<order.Count;i++){
                var t=order[i];
                t.shown=t.box.yMin>=clear.yMin&&t.box.yMax<=clear.yMax&&Abs(t.box.center.x-t.want)<=MostSlide&&!Covered(t.box)||Aimed(t.owner)&&t.box.xMin>=clear.xMin&&t.box.xMax<=clear.xMax;
                for(int j=0;j<i&&t.shown;j++)t.shown=!order[j].shown||!order[j].box.Overlaps(t.box);
            }
            if(still&&hudNow-tagsAt>1)foreach(var t in order)t.alpha=t.shown?1:0;
        }
        float step=Clamp(hudNow-tagsAt,0,.1f)*5;tagsAt=hudNow;
        foreach(var line in tags)foreach(var t in line)t.alpha=MoveTowards(t.alpha,t.shown&&!NamesRest?1:0,step);
    }
    void WallNames(){
        if(Event.current.type!=EventType.Repaint)return;
        if(!tagsReady)LayTags();
        PlaceTags();
        big.Clear();
        foreach(var row in tags)foreach(var t in row)if(t.alpha>.01f&&Swell(t.owner)>1.01f)big.Add((t,Swollen(t)));
        for(int row=0;row<Frame.Rows.Length;row++)foreach(var t in tags[row]){
            if(t.owner.simulated&&t.owner.walkAt>clock&&t.owner.walkFor>0)continue; // he is not there yet
            float alpha=t.alpha;
            // The small ones step back where a big one lies over them.
            foreach(var (other,box) in big)if(other==t)alpha=0;else if(box.Overlaps(t.box))alpha*=.30f;
            if(alpha>.01f)DrawTag(t,t.box,t.text,1,alpha);
        }
        // The most important one lies on top.
        big.Sort((a,b)=>a.tag.owner.lit.CompareTo(b.tag.owner.lit));
        foreach(var (t,box) in big)DrawTag(t,box,Plain(t.owner.name),Swell(t.owner),t.alpha);
    }
    readonly List<(Tag tag,Rect box)> big=new();
    // A big name is written out in full, and stays inside the area that TikTok leaves clear.
    Rect Swollen(Tag t){
        float k=Swell(t.owner);
        tagStyle.fontSize=RoundToInt(t.size*k);
        float room=(t.owner==posts[0]?CrestRoom:t.owner.star?StarRoom:0)*k;
        float w=Min(420,tagStyle.CalcSize(new GUIContent(Plain(t.owner.name))).x+14*k+room),h=TagHeight*k;
        var clear=BattleLayout.Clear;
        var box=new Rect(Clamp(t.box.center.x-w/2,clear.xMin+2,clear.xMax-2-w),t.box.center.y-h/2,w,h);
        if(box.Overlaps(PanelNow))box.y=PanelNow.yMax+2;
        return box;
    }
    static readonly Color plateInk=new(.07f,.06f,.09f,.66f),plateGold=new(.96f,.77f,.42f,1),plateRed=new(.80f,.22f,.18f,.85f);
    Texture2D goldPlate,redPlate;
    // A dark plate with a line of two design pixels at its foot, four rows for each of them.
    static Texture2D Plate(Color line){
        const int high=(int)TagHeight*4;
        var t=new Texture2D(1,high,TextureFormat.RGBA32,false){wrapMode=TextureWrapMode.Clamp};
        float a=line.a+plateInk.a*(1-line.a);
        var foot=(line*line.a+plateInk*(plateInk.a*(1-line.a)))/a;foot.a=a;
        for(int y=0;y<high;y++)t.SetPixel(0,y,y<8?foot:plateInk);
        t.Apply();return t;
    }
    void DrawTag(Tag t,Rect box,string text,float k,float alpha){
        bool own=t.owner==posts[0],star=!own&&t.owner.star,loud=k>1.01f&&t.owner.lit>Lit.Shot;
        float shot=Clamp01(1-(clock-t.owner.draw)/.7f);
        if(loud){
            var trim=t.owner.lit==Lit.Join?cream:gold;
            Fill(box.x-3,box.y-3,box.width+6,box.height+6,new Color(trim.r,trim.g,trim.b,alpha));
        }
        // A gift is gold, a new viewer crimson.
        var plate=!loud?new Color(plateInk.r,plateInk.g,plateInk.b,.86f*alpha):t.owner.lit==Lit.Gift?new Color(.95f,.74f,.36f,alpha):new Color(.52f,.10f,.11f,alpha);
        // The small names, which are nearly all of them, take one draw each: the line is part of the plate.
        if(k<=1.01f&&!loud)Fill(box.x,box.y,box.width,box.height,new Color(1,1,1,alpha),own||star?goldPlate??=Plate(plateGold):redPlate??=Plate(plateRed));
        else{
            Fill(box.x,box.y,box.width,box.height,plate);
            var line=own||star?plateGold:plateRed;line.a*=alpha;
            Fill(box.x,box.yMax-2*k,box.width,2*k,line);
        }
        tagStyle.fontSize=RoundToInt(t.size*k);
        Color ink=loud?t.owner.lit==Lit.Gift?deep:white:own||star?gold:Color.Lerp(paper,Hex("FFE07A"),shot);ink.a=alpha;
        tagStyle.normal.textColor=ink;
        float room=(own?CrestRoom:star?StarRoom:0)*k;
        GUI.Label(new Rect(box.x+room,box.y-1.5f*k,box.width-room,box.height),text,tagStyle);
        if(star)Fill(box.x+4*k,box.center.y-8.5f*k,17*k,17*k,new Color(1,1,1,alpha),starBadge);
        // Silent for too long, or a sniper aims at him already: only a small sight, no red plate.
        if(!loud&&(Marked(t.owner)||Aimed(t.owner)))Fill(box.xMax-11,box.y-11,22,22,new Color(1,1,1,alpha),aimBadge);
        // It swells for a moment with every order you give.
        if(own&&alpha>.5f)Crest(portrait,box.x+17*k,box.center.y,(20+Max(0,.3f-clock+lastOrder)*16)*k,true);
    }
    // A full wall with the kind of names people have on TikTok.
    void FillWall(){
        string[] tails={"","_official",".ks"," Gashi","2010","_al"," 🇦🇱","xx"," Krasniqi","07"};
        for(int i=posts.Count;i<WallPlaces;i++)Enlist(names[(i*5)%names.Length]+tails[i%tails.Length]);
    }
    void CheckTags(){
        int shown=0;var clear=BattleLayout.Clear;
        if(!tagsReady){Debug.LogError("Wall names regression: not drawn");return;}
        for(int row=0;row<Frame.Rows.Length;row++){
            var line=tags[row];
            for(int i=0;i<line.Count;i++){
                var a=line[i];shown++;
                if(a.text.Length==0||a.box.width<=0)Debug.LogError("Wall names regression: empty name");
                if(a.shown==Covered(a.box)||a.box.xMin<clear.xMin||a.box.xMax>clear.xMax||PanelNow.Overlaps(a.box)||a.box.yMax>clear.yMax)
                    Debug.LogError("Wall names regression: outside the clear area "+a.text+" "+a.box);
                foreach(var other in tags)foreach(var b in other)if(b!=a&&b.box.Overlaps(a.box))
                    Debug.LogError("Wall names regression: overlap "+a.text+" / "+b.text);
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
