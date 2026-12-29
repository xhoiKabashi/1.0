using UnityEngine;
using System.Collections.Generic;
using static UnityEngine.Mathf;

// What the viewers do to the match: their volleys, the last stand, the strength of the enemy and the
// queue of the heroes. The drill, against which the older checks were timed, keeps the old rules.
public partial class Siege {
    // ---- Volleys. Whoever writes in the chat or gives likes shoots within a few seconds ---------------
    const int ShotWorth=10,MostAsked=8; // points for a shot that somebody asked for; people in the queue
    const float askedGap=.3f,askedRest=2; // between two volleys, and between two of the same person
    readonly List<Archer> asked=new();
    float nextAsked;
    void Ask(Archer p){if(p!=posts[0]&&asked.Count<MostAsked&&!asked.Contains(p))asked.Add(p);}
    void AskedVolley(){
        if(clock<nextAsked||asked.Count==0||mode!=Mode.Stand&&Target()==null)return;
        int i=asked.FindIndex(p=>p.walkFor<=0&&clock>=p.draw+askedRest);
        if(i<0)return;
        var who=asked[i];asked.RemoveAt(i);nextAsked=clock+askedGap;
        Fire(who,true);
    }

    // ---- The last stand: every message, fifteen likes or gift counts ----------------------------------
    // The streamer alone can do half of it, unless nobody else is there.
    int ownOrders;
    int viewers; // real people on the wall besides you; Sort counts them
    bool Crowd=>viewers>0;
    int Needed=>drill?10:studio?20:Min(40,20+Here/2);
    string StandText=>(liveLine!=null&&liveLine.Met?"Shkruaj në chat!   ":studio?"Mbaj shtypur!   ":"Qëndresa   ")+orders+"/"+Needed+"   ·   "+CeilToInt(timer)+" s";
    void Hold(int help,Archer by){
        if(by==posts[0]&&!drill&&!studio&&Here>0){
            if(ownOrders*2>=Needed)return;
            ownOrders+=help;
        }
        orders+=help;
        if(orders<Needed)return;
        int oldHp=hp;hp=RoundToInt(maxHp*(drill?.15f:.4f));HudGateHit(oldHp,hp);
        Recover();HudNotice("Porta u riparua",false,2.6f);
    }

    // ---- The enemy answers ----------------------------------------------------------------------------
    // Gifts beyond what a wave expects bring soldiers who come quicker, closer together and in better armour.
    const float plainWave=5000;
    float Wealth=>drill?1:Clamp(Pow(points/(plainWave*wave),.8f),1,8);
    // While nothing reaches the gate for half a minute they get bolder, and calm down once it is hit. So the
    // gate is in danger every now and then in every match.
    const float quietGate=30,boldest=6;
    float bold,touched;
    void Embolden(){bold=clock-touched>quietGate?Min(boldest,bold+dt/15):Max(0,bold-dt/8);}
    int Armour(Fighter e,int amount)=>drill||e.air||e.kind.great?amount:Max(1,RoundToInt(amount/(Pow(Wealth,1.5f)*(1+bold))));

    // ---- Heroes: nobody waits long for the one he paid for ---------------------------------------------
    const float shortRest=1.5f,leastStay=8.5f,patience=18;
    float heroAt;
    // The one in the field leaves earlier when the queue behind him has waited long enough.
    void MakeWay(){
        if(drill||clock<heroAt+leastStay)return;
        for(int i=0;i<calls.Count;i++)if(clock-calls[i].since+i*(leastStay+shortRest)>=patience){
            eagleEnd=Min(eagleEnd,clock);heroEnd=Min(heroEnd,clock);qeniUntil=Min(qeniUntil,clock);return;
        }
    }
    static string Named(Cast who)=>who==Cast.Skenderbeu?"Skënderbeu":who==Cast.Qeni?"Qeni i Sharrit":who==Cast.Adem?titles[12]:titles[10];
    // Seconds until this one comes, if nothing stops the battle.
    float Ahead(Call call){
        float free=restUntil;
        if(eagle!=null||shooter!=null||qeni!=null){
            free=eagle!=null?eagleEnd:shooter!=null?heroEnd:qeniUntil;
            for(int i=0;i<calls.Count;i++)free=Min(free,Max(heroAt+leastStay,calls[i].since+patience-i*(leastStay+shortRest)));
            free+=shortRest;
        }
        return Max(0,free-clock)+calls.IndexOf(call)*(leastStay+shortRest);
    }
    void TellQueue(Call call){
        float ahead=Ahead(call);
        if(drill||ahead<2||call.deed.by.Count==0)return;
        HudNotice(Named(call.who)+" vjen pas "+CeilToInt(ahead)+" s · "+Plain(call.deed.by[0].name),false,3);
    }

    // Once real viewers have done something, the places of honour are theirs.
    int Real(Archer p)=>Crowd&&!p.simulated&&(p.kills>0||p.credit>0)?1:0;
    int Standing(Archer p)=>p.simulated&&Crowd?-1:p.kills;
}
