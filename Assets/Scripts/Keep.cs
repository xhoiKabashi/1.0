using UnityEngine;
using System;
using System.Collections.Generic;
using System.Globalization;
using System.IO;
using System.Text;
using System.Threading;
using static UnityEngine.Mathf;

// What must outlive a crash: the match, written to a file every few seconds, and a log of the gifts and
// errors. Both lie in Application.persistentDataPath, see README.md. Captures and checks keep nothing.
public partial class Siege {
    const float keepEvery=3,keepGift=.5f; // seconds between two saves; sooner when a gift waits to be confirmed
    Keeper keeper;
    float keepWait;
    Saved kept;                           // the match that the menu offers to continue
    void OpenKeeper(){
        if(capture||smoke||benchmark)return;
        keeper=new Keeper(Application.persistentDataPath);
        ReadRemoved();
        try{kept=Saved.Read(keeper.Newest());}
        catch(Exception e){Debug.LogException(e);}
        Application.logMessageReceived+=LogError;
        Log("--- The game starts"+(kept!=null&&kept.wave>0?", wave "+kept.wave+" can be continued":""));
        if(kept!=null){heldRun=kept.run;heldLast=kept.last;liveLine?.Remember(kept.run,kept.last);}
    }
    void CloseKeeper(){
        if(keeper==null)return;
        if(Fighting)KeepNow();
        keeper.Finish(2000);
        ConfirmKept();
        Application.logMessageReceived-=LogError;
        keeper=null;
    }
    bool Fighting=>mode==Mode.March||mode==Mode.Stand||mode==Mode.Interval;
    // The helper forgets a gift only when it is in the file. So a gift that came in just before a crash
    // is sent again, and one that is in the file is not counted twice.
    void KeepMatch(float seconds){
        if(keeper==null)return;
        ConfirmKept();
        keepWait+=seconds;
        if(!Fighting||paused||keepWait<(liveLine!=null&&liveLine.Waits?keepGift:keepEvery))return;
        KeepNow();
    }
    void KeepNow(){keepWait=0;kept=null;keeper.Keep(Snapshot(),LiveRun,LiveLast);}
    void ConfirmKept(){if(liveLine!=null&&keeper.Kept(out var run,out int last))liveLine.Confirm(run,last);}
    // The match is over. What its gifts did has been seen, so they are done as well.
    void ForgetMatch(){
        if(keeper==null)return;
        kept=null;keeper.Keep(Head(),LiveRun,LiveLast);
    }

    // ---- The file: one line for each thing, the values with tabs between them ---------------------------
    static string N(float f)=>f.ToString("R",CultureInfo.InvariantCulture);
    static string Clean(string s)=>(s??"").Replace('\t',' ').Replace('\n',' ').Replace('\r',' ');
    string Head()=>"live\t"+(LiveRun)+"\t"+(LiveLast)+"\n";
    string Snapshot(){
        var s=new StringBuilder(Head());
        // Whoever still marches comes again from the end of the road. The leader of the wave comes only if he lives.
        bool between=mode==Mode.Interval,lead=army.Exists(e=>e.boss);
        int begun=lead?great!=null||!GreatWave?0:1:number;
        s.Append("match\t").Append(string.Join("\t",new[]{
            between?wave+1:wave,between?-1:reserve+army.Count,begun,mode==Mode.Stand?1:0,points,tier,hp,used?1:0,risen,
            orders,ownOrders,serial,dronesSeen?1:0})).Append('\t').Append(great!=null?N(great.hp/(float)Max(1,great.total)):"1").Append('\n');
        if(studio)s.Append("studio\t").Append(choices).Append('\n');
        var all=new List<Archer>(posts);all.AddRange(gone);
        for(int i=0;i<all.Count;i++){
            var p=all[i];
            s.Append(i<posts.Count?"who\t":"gone\t").Append(Clean(p.id)).Append('\t').Append(Clean(p.name)).Append('\t').Append(Clean(p.given)).Append('\t')
             .Append(p.place).Append('\t').Append(p.kills).Append('\t').Append(p.credit).Append('\t').Append(p.first).Append('\t').Append(p.gave).Append('\t')
             .Append(p.star?1:0).Append('\t').Append(p.simulated?1:0).Append('\n');
        }
        void By(string kind,Deed d){
            s.Append(kind);
            if(d!=null)foreach(var p in d.by){int i=all.IndexOf(p);if(i>=0)s.Append('\t').Append(i);}
            s.Append('\n');
        }
        // A hero whose time was cut short comes once more.
        if(eagle!=null||shooter!=null||qeni!=null)By("call\t"+(int)(eagle!=null?Cast.Skenderbeu:shooter==null?Cast.Qeni:shooter.heavy?Cast.Adem:Cast.Isa)+"\t0",heroDeed);
        foreach(var c in calls)By("call\t"+(int)c.who+"\t"+N(c.extra),c.deed);
        if(charging)By("ride",rideDeed);
        foreach(var d in rides)By("ride",d);
        if(squad.Count>0||squadDue)By("squad",squadDeed);
        if(oilBy!=null)By("oil",Share(null,oilBy));
        return s.ToString();
    }
    sealed class Saved{
        public string run="";public int last;
        public int wave,reserve,begun,points,tier,hp,risen,orders,own,serial;public int choices;public bool stand,used,drones,studio;public float great=1;
        public readonly List<Archer> who=new List<Archer>(),gone=new List<Archer>();
        public readonly List<(string kind,Cast cast,float extra,List<int> by)> due=new List<(string,Cast,float,List<int>)>();
        static int I(string s)=>int.Parse(s,CultureInfo.InvariantCulture);
        static float F(string s)=>float.Parse(s,CultureInfo.InvariantCulture);
        public static Saved Read(string text){
            if(text==null)return null;
            var s=new Saved();
            foreach(var line in text.Split('\n')){
                var v=line.Split('\t');
                switch(v[0]){
                    case "live":s.run=v[1];s.last=I(v[2]);break;
                    case "match":
                        s.wave=I(v[1]);s.reserve=I(v[2]);s.begun=I(v[3]);s.stand=v[4]=="1";s.points=I(v[5]);s.tier=Clamp(I(v[6]),0,limits.Length-1);
                        s.hp=I(v[7]);s.used=v[8]=="1";s.risen=I(v[9]);s.orders=I(v[10]);s.own=I(v[11]);s.serial=I(v[12]);s.drones=v[13]=="1";s.great=F(v[14]);break;
                    case "studio":s.studio=true;s.choices=I(v[1]);break;
                    case "who":case "gone":
                        (v[0]=="who"?s.who:s.gone).Add(new Archer{id=v[1].Length>0?v[1]:null,name=v[2],given=v[3],place=I(v[4]),kills=I(v[5]),
                            credit=I(v[6]),first=I(v[7]),gave=I(v[8]),star=v[9]=="1",simulated=v[10]=="1"});break;
                    case "call":s.due.Add(("call",(Cast)I(v[1]),F(v[2]),Numbers(v,3)));break;
                    case "ride":case "squad":case "oil":s.due.Add((v[0],Cast.None,0,Numbers(v,1)));break;
                }
            }
            return s;
        }
        static List<int> Numbers(string[] v,int from){var all=new List<int>();for(int i=from;i<v.Length;i++)all.Add(I(v[i]));return all;}
    }
    bool CanContinue=>kept!=null&&kept.studio==studio&&kept.wave>0&&kept.who.Count>0;
    // The wave begins again with the soldiers who were left. Everybody has his place, his kills and his heroes.
    void Continue(){
        var s=kept;
        // Gifts that came in while the menu was up count after the old ones.
        var wait=early.ToArray();early.Clear();
        var here=posts.FindAll(p=>p.id!=null).ConvertAll(p=>(p.name,p.id));
        CutToMain();ResetMatch();if(studio)choices=s.choices;GUIUtility.keyboardControl=0;
        var all=new List<Archer>();
        for(int i=0;i<s.who.Count&&i<WallPlaces;i++){
            var old=s.who[i];bool banned=Banned(old.id);
            if(i==posts.Count&&!Enlist(old.name))break;
            var p=posts[i];
            if(i>0){
                if(banned){old.name=old.given=Spare();old.id=null;old.kills=old.credit=old.gave=0;old.first=int.MaxValue;old.star=false;old.simulated=true;}
                p.name=old.name;p.given=old.given;p.id=old.id;p.simulated=old.simulated;p.star=old.star;
            }
            p.kills=old.kills;p.credit=old.credit;p.first=old.first;p.gave=old.gave;p.likes=0;p.seen=viewTime;
            Post(p,old.place);all.Add(p);
        }
        // The menu may hold more people than the match did.
        for(int i=all.Count;i<posts.Count;i++){
            Replace(posts[i],new Archer{name=Spare(),simulated=true});posts[i].given=posts[i].name;
            posts[i].place=-1;
        }
        for(int i=all.Count;i<posts.Count;i++)Post(posts[i],FreePlace);
        foreach(var p in s.gone){all.Add(p);if(!Banned(p.id))gone.Add(p);}
        wave=Max(0,s.wave-1);risen=s.risen;tier=s.tier;Begin();world.Daytime(HourOf(wave),0);
        if(s.reserve>=0){reserve=s.reserve;number=s.begun;greatLeft=s.great;}
        points=s.points;maxHp=limits[tier];hp=Clamp(s.hp,0,maxHp);used=s.used;serial=s.serial;dronesSeen=s.drones;
        hudSeenHp=hudSeenMax=-1; // the bar starts where it was, without a blow
        if(s.stand){mode=Mode.Stand;timer=45;orders=s.orders;ownOrders=s.own;}
        foreach(var p in posts)p.a.Rifle(tier>=11);
        Deed Of(List<int> by){var d=new Deed();foreach(int i in by)if(i>=0&&i<all.Count&&!Banned(all[i].id))d.by.Add(all[i]);return d;}
        foreach(var (kind,cast_,extra,by) in s.due){
            var d=Of(by);
            if(kind=="call")calls.Add(new Call{who=cast_,extra=extra,since=clock,deed=d});
            else if(kind=="ride"){waiting++;rides.Enqueue(d);}
            else if(kind=="squad"){squadDue=true;squadDeed=d;}
            else if(d.by.Count>0)oilBy=d.by[0];
        }
        restUntil=clock+rest; // until the first soldiers are on the road
        // Whoever came in while the menu was up.
        foreach(var (name,id) in here)if(Viewer(name,id)==null)Join(name,id);
        Sort();tagsReady=false;kept=null;
        early.AddRange(wait);OpenGifts();
        HudNotice("Ndeshja vazhdon",false,4);
        Log("The match goes on: wave "+wave+", "+points+" points");
    }
    void ContinueButton(){
        if(!CanContinue)return;
        Panel(90,1384,900,105,red);
        Text(130,1381,820,105,"Vazhdo ndeshjen  ·  Sulmi "+kept.wave,50,cream,0,true);
        if(Tap(90,1384,900,105)){StartName();Continue();}
    }

    // ---- The log --------------------------------------------------------------------------------------
    int errorsLogged;string lastError;
    void Log(string text)=>keeper?.Log(text);
    void LogError(string text,string trace,LogType kind){
        if(kind!=LogType.Exception&&kind!=LogType.Error||text==lastError||errorsLogged>=200)return;
        lastError=text;errorsLogged++;Log("ERROR "+text+"\n"+trace);
    }

    // Writes on a thread of its own, so that a slow disk never holds up a frame.
    sealed class Keeper{
        const int KeepDays=30;
        readonly string folder;
        readonly object gate=new object();
        readonly List<string> notes=new List<string>();
        string next,nextRun;int nextLast;     // the newest match that has not been written yet
        string doneRun;int doneLast;bool news; // the newest one that has
        bool busy,failed;long turn;
        public Keeper(string folder){
            this.folder=folder;
            try{
                Directory.CreateDirectory(Path.Combine(folder,"log"));
                foreach(var file in Directory.GetFiles(Path.Combine(folder,"log"),"*.txt"))
                    if(File.GetLastWriteTime(file)<DateTime.Now.AddDays(-KeepDays))File.Delete(file);
            }catch(Exception e)when(e is IOException||e is UnauthorizedAccessException){}
        }
        // Two files in turn, each with a number at its head and a last line that says it is whole. A crash in
        // the middle of writing leaves the other one.
        string Slot(long number)=>Path.Combine(folder,"match"+number%2+".txt");
        public string Newest(){
            string best=null;
            for(int i=0;i<2;i++){
                try{
                    if(!File.Exists(Slot(i)))continue;
                    string text=File.ReadAllText(Slot(i));
                    int end=text.IndexOf('\n');
                    if(end<0||!text.EndsWith("\nend\n"))continue;
                    var head=text.Substring(0,end).Split('\t');
                    if(head.Length!=3||head[0]!="kruja"||head[1]!="1"||!long.TryParse(head[2],out long number)||number<=turn)continue;
                    turn=number;best=text.Substring(end+1);
                }catch(Exception e)when(e is IOException||e is UnauthorizedAccessException){}
            }
            return best;
        }
        public void Keep(string match,string run,int last){lock(gate){next=match;nextRun=run;nextLast=last;Start();}}
        public void Log(string text){lock(gate){if(notes.Count<5000)notes.Add(DateTime.Now.ToString("HH:mm:ss",CultureInfo.InvariantCulture)+"  "+text);Start();}}
        public bool Kept(out string run,out int last){lock(gate){run=doneRun;last=doneLast;bool was=news;news=false;return was;}}
        public void Finish(int milliseconds){
            lock(gate){var until=DateTime.UtcNow.AddMilliseconds(milliseconds);while(busy&&DateTime.UtcNow<until)Monitor.Wait(gate,50);}
        }
        void Start(){if(busy)return;busy=true;ThreadPool.QueueUserWorkItem(_=>Work());}
        void Work(){
            while(true){
                string match,run;int last;string[] lines;
                lock(gate){
                    if(next==null&&notes.Count==0){busy=false;Monitor.PulseAll(gate);return;}
                    match=next;run=nextRun;last=nextLast;next=null;lines=notes.ToArray();notes.Clear();
                }
                try{if(lines.Length>0)File.AppendAllText(Path.Combine(folder,"log",DateTime.Now.ToString("yyyy-MM-dd",CultureInfo.InvariantCulture)+".txt"),string.Join(Environment.NewLine,lines)+Environment.NewLine);}
                catch(Exception){}
                if(match==null)continue;
                try{
                    var bytes=Encoding.UTF8.GetBytes("kruja\t1\t"+(turn+1)+"\n"+match+"end\n");
                    using(var file=new FileStream(Slot(turn+1),FileMode.Create,FileAccess.Write)){file.Write(bytes,0,bytes.Length);file.Flush(true);}
                    turn++;failed=false;
                    lock(gate){doneRun=run;doneLast=last;news=true;}
                }catch(Exception e){if(!failed)Log("ERROR The match could not be saved: "+e.Message);failed=true;}
            }
        }
    }
}
