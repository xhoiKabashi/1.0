using System.Collections.Generic;

// Who beat how many enemies. The ranking counts them. An archer counts his own; what a hero, the hound, the
// riders, the squad or the oil beat counts for whoever's gift called them, and a repair of the gate counts as three.
public partial class Siege {
    sealed class Deed{public readonly List<Archer> by=new();public int felled;}
    const int repairWorth=3;
    Deed heroDeed,squadDeed,rideDeed,acting;
    readonly Queue<Deed> rides=new(); // one for every charge that waits
    Archer oilBy;
    static Deed Share(Deed d,Archer by){
        d??=new Deed();
        if(by!=null&&!d.by.Contains(by))d.by.Add(by);
        return d;
    }
    void Count(Archer p,int n){
        p.kills+=n;if(p.first==int.MaxValue)p.first=serial++;Sort();
    }
    void HitFor(Deed d,Fighter e,int amount,Lancer lancer=null,bool sword=false,bool hush=false){
        acting=d;Hit(e,amount,null,lancer,sword,hush);acting=null;
    }
    // One enemy less. Several people who called the same hero all get it.
    void Fell(Archer source,Deed d){
        if(d!=null){d.felled++;foreach(var p in d.by)Count(p,1);}
        else if(source!=null)Count(source,1);
    }
    void Repaired(Archer by){
        if(by==null)return;
        Count(by,repairWorth);
        HudNotice(Plain(by.name)+" riparoi portën  +"+repairWorth,false,5.5f);hudNoticeFell=true; // the name of the reward goes first
    }
    // When they have left, everybody reads what the gift has done.
    void CloseDeeds(){
        if(heroDeed!=null&&eagle==null&&shooter==null&&qeni==null){Report(heroDeed);heroDeed=null;}
        if(squadDeed!=null&&squad.Count==0&&!squadDue){Report(squadDeed);squadDeed=null;}
        if(rideDeed!=null&&!charging){Report(rideDeed);rideDeed=null;}
    }
    void Report(Deed d){
        if(d.felled==0||d.by.Count==0)return;
        string who=Plain(d.by[0].name);
        if(d.by.Count==2)who+=" + "+Plain(d.by[1].name);else if(d.by.Count>2)who+=" + "+(d.by.Count-1);
        HudNotice(who+(d.by.Count>1?" mundën ":" mundi ")+d.felled+(d.felled==1?" armik":" armiq"),false,3.4f);hudNoticeFell=true;
        foreach(var p in d.by)Light(p,Lit.Tower);
    }
    void ClearDeeds(){heroDeed=squadDeed=rideDeed=acting=null;oilBy=null;rides.Clear();}
}
