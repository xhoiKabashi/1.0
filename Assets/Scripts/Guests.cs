using UnityEngine;
using System;
using System.Collections.Generic;
using System.IO;
using static UnityEngine.Mathf;

// Who may stand on the wall, and for how long. A viewer who has been silent for a minute (Asleep, in Snipers.cs)
// gives his place to the next one when the wall is full, and the streamer can remove somebody with a right click on his name.
public partial class Siege {
    const float silence=300; // so long he still counts as here for the last stand
    const int MostGone=1000;
    // Those who gave up their place. Whoever comes back in the same match has his kills again.
    readonly List<Archer> gone=new();
    // How many viewers have been heard of lately. The last stand asks only as much as they can do.
    int Here{get{int n=0;for(int i=1;i<posts.Count;i++)if(!posts[i].simulated&&viewTime-posts[i].seen<=silence)n++;return n;}}
    Archer Longest(){
        Archer most=null;
        foreach(var p in posts)if(Asleep(p)&&(most==null||p.seen<most.seen))most=p;
        return most;
    }
    // The new one stands where the old one stood. The old one keeps what he has done, also what a hero of his still does.
    Archer Replace(Archer old,Archer now){
        now.a=old.a;now.row=old.row;now.place=old.place;now.phase=old.phase;
        now.draw=-3;now.cool=now.walkFor=0;
        if(old.walkFor>0&&old.walkAt>clock){now.walkFor=old.walkFor;now.walkAt=old.walkAt;now.from=old.from;} // for whom a sniper made room
        now.litAt=now.litEnd=-9;now.star=false;now.likes=0;now.seen=viewTime;
        posts[posts.IndexOf(old)]=now;ranking[ranking.IndexOf(old)]=now;
        asked.Remove(old);tagsReady=false;
        return now;
    }
    Archer Guest(string name,string id){
        int i=id==null?-1:gone.FindIndex(p=>p.id==id);
        if(i<0)return new Archer{name=name,given=name,id=id};
        var back=gone[i];gone.RemoveAt(i);back.name=back.given=name;return back;
    }
    void Leave(Archer p){if(p.id==null)return;if(gone.Count>=MostGone)gone.RemoveAt(0);gone.Add(p);}

    // ---- Removing somebody ----------------------------------------------------------------------------
    // Known by the id of TikTok, one line each in removed.txt. Who is taken out of that file may come again.
    readonly HashSet<string> removed=new();
    string RemovedFile=>Path.Combine(Application.persistentDataPath,"removed.txt");
    void ReadRemoved(){
        try{if(File.Exists(RemovedFile))foreach(var line in File.ReadAllLines(RemovedFile)){var id=line.Split('\t')[0].Trim();if(id.Length>0)removed.Add(id);}}
        catch(Exception e)when(e is IOException||e is UnauthorizedAccessException){Debug.LogException(e);}
    }
    bool Banned(string id)=>id!=null&&removed.Contains(id);
    string Spare(){
        if(studio)for(int i=1;;i++){string n=GuardName(i);if(!posts.Exists(p=>p.given==n))return n;}
        string free=Array.Find(names,n=>n!=names[0]&&!posts.Exists(p=>string.Equals(p.given,n,StringComparison.OrdinalIgnoreCase)));
        return free??"Mbrojtës";
    }
    void Remove(Archer p){
        int i=posts.IndexOf(p);if(i<=0||p.simulated)return;
        string shown=Plain(p.name);
        if(p.id!=null&&removed.Add(p.id)&&keeper!=null){
            try{File.AppendAllText(RemovedFile,p.id+"\t"+Clean(p.name)+Environment.NewLine);}
            catch(Exception e)when(e is IOException||e is UnauthorizedAccessException){Debug.LogException(e);}
        }
        string spare=Spare();
        Replace(p,new Archer{name=spare,given=spare,simulated=true});
        // His name goes from everywhere at once. What he paid for stays.
        foreach(var d in new[]{heroDeed,squadDeed,rideDeed})d?.by.Remove(p);
        foreach(var d in rides)d.by.Remove(p);
        foreach(var c in calls)c.deed.by.Remove(p);
        if(oilBy==p)oilBy=null;
        if(sniperWho==p.name)sniperWho="";
        if(best==p.name){best="";Save();}
        presents.RemoveAll(g=>g.name==p.name);
        if(hudNoticeText!=null&&hudNoticeText.Contains(shown)){hudNoticeText="";hudNoticeEnd=-1;}
        if(hudStripText.Contains(shown)){hudStripKey=hudStripText="";hudStripEvent=false;}
        Sort();Log("Removed "+Clean(p.name)+" ("+(p.id??"no id")+")");
    }

    // ---- The question that a right click asks ----------------------------------------------------------
    Archer suspect;Rect ask;float askUntil;
    bool Asking=>suspect!=null&&hudNow<askUntil&&posts.Contains(suspect);
    float ranksAt=-1; // where the three best were last drawn
    Archer NameAt(Vector2 at){
        if(Honoured)return champion;
        if(GiftUp&&BattleLayout.Gift.Contains(at))return posts.Find(p=>p.name==presents[0].name);
        bool menu=mode==Mode.Result||mode==Mode.Victory; // the panel of the battle is drawn smaller
        for(int i=0;i<3&&ranksAt>=0&&!paused;i++){
            var row=new Rect(34,ranksAt+i*42,374,42);
            if((menu?row:BattleLayout.Shown(row)).Contains(at))return ranking[i];
        }
        Archer near=null;float least=float.MaxValue;
        foreach(var line in tags)if(line!=null)foreach(var t in line){
            if(t.alpha<.2f)continue;
            var box=Swell(t.owner)>1.01f?Swollen(t):t.box;
            var wide=new Rect(box.x-6,box.y-12,box.width+12,box.height+24);
            float far=Abs(at.x-box.center.x)+3*Abs(at.y-box.center.y)-(Swell(t.owner)>1.01f?1000:0); // a big name lies on top
            if(wide.Contains(at)&&far<least){least=far;near=t.owner;}
        }
        return near;
    }
    void AskRemove(Vector2 at){
        suspect=null;
        if(mode==Mode.Ready||tagStyle==null)return;
        var p=NameAt(at);
        if(p==null||p==posts[0]||p.simulated)return;
        var clear=BattleLayout.Clear;
        suspect=p;askUntil=hudNow+8;
        ask=new Rect(Clamp(at.x-210,clear.xMin,clear.xMax-420),Clamp(at.y+24,BattleLayout.Menu.yMax+8,clear.yMax-156),420,156); // clear of the buttons in the panel
    }
    void RemoveCard(){
        if(!Asking){suspect=null;return;}
        Panel(ask.x,ask.y,ask.width,ask.height);
        Text(ask.x+16,ask.y+8,ask.width-32,54,"Hiqe  "+Brief(suspect.name,290,34)+"?",34,cream);
        Panel(ask.x+18,ask.y+70,184,70,red);Text(ask.x+18,ask.y+68,184,70,"Hiqe",32,cream);
        Panel(ask.x+218,ask.y+70,184,70);Text(ask.x+218,ask.y+68,184,70,"Jo",32,gold);
        if(Tap(ask.x+18,ask.y+70,184,70)){Remove(suspect);suspect=null;}
        else if(Tap(ask.x+218,ask.y+70,184,70))suspect=null;
    }
}
