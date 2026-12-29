using UnityEngine;
using System;
using System.Collections.Concurrent;
using System.Collections.Generic;
using System.IO;
using System.Net;
using System.Net.Sockets;
using System.Text;
using System.Threading;

// The TikTok LIVE. A helper program (the Live folder) reads it and passes on, line by line, who
// writes, likes, follows and sends gifts. The game calls the helper, never the other way round.
public partial class Siege {
    const int LivePort=21213,LikesPerShot=15;
    LiveLine liveLine;
    void OpenLive(){if(capture||smoke||benchmark||studio)return;liveLine=new LiveLine(LivePort);liveLine.Remember(heldRun,heldLast);}
    void CloseLive(){if(liveLine==null)return;heldRun=liveLine.Run;heldLast=liveLine.Last;liveLine.Close();liveLine=null;}
    // Which gift was the last to be counted, also while the version for TikTok LIVE keeps the line shut.
    string heldRun="";int heldLast;
    string LiveRun=>liveLine?.Run??heldRun;
    int LiveLast=>liveLine?.Last??heldLast;

    // A few lines each frame. While the game is paused they wait; a gift is confirmed once it is in the file, see Keep.cs.
    void ReadLive(){
        if(paused)return;
        MindTheLine();
        if(liveLine==null)return;
        for(int i=0;i<20&&liveLine.Next(out var line);i++){
            try{Take(line);}
            catch(Exception e){Debug.LogException(e);}
        }
    }
    void Take(string[] line){
        if(line[0]=="gift"){
            if(line.Length<5||!int.TryParse(line[1],out int number)||!int.TryParse(line[4],out int worth))return;
            if(!liveLine.Counts(number))return;
            if(worth>0)Gift(line[3],Mathf.Min(worth,1000000),line[2]);
            Log("Gift "+number+": "+line[3]+" +"+worth+(Fighting?", now "+points+" points":", waits for the match"));
            return;
        }
        if(line.Length<3)return;
        if(Banned(line[1]))return;
        var p=Viewer(line[2],line[1]);
        if(p!=null)p.seen=viewTime;
        if(line[0]=="chat"){if(p==null)Join(line[2],line[1]);else Ask(p);}
        else if(line[0]=="follow"){if(Join(line[2],line[1]))Viewer(line[2],line[1]).a.Cheer(1);}
        else if(line[0]=="like"&&p==null){if(gone.Exists(o=>o.id==line[1]))Join(line[2],line[1]);} // he gave up his place, or was shot
        else if(line[0]=="like"&&line.Length>3&&int.TryParse(line[3],out int count)){
            p.likes=Mathf.Min(p.likes+count,2*LikesPerShot);
            if(p.likes>=LikesPerShot){p.likes-=LikesPerShot;Ask(p);}
        }
    }

    // For the streamer, at the very bottom, where TikTok covers the picture of the viewers.
    void LiveNote(){
        if(liveLine==null||!liveLine.Met)return;
        string state=liveLine.State,text=
            state==LiveLine.Gone?"Programi i TikTok-ut u ndal":
            state=="lost"?"TikTok u shkëput, po rilidhet…":
            mode!=Mode.Ready?null:
            state=="live"?"TikTok u lidh":"TikTok: duke pritur LIVE-in";
        if(text==null)return;
        bool bad=state==LiveLine.Gone||state=="lost";
        Fill(300,1868,480,42,new Color(.07f,.05f,.04f,.72f));
        Text(310,1870,460,38,text,25,bad?new Color(1,.62f,.42f):cream,0);
    }

    // Reads on a thread of its own, so that the network never holds up a frame.
    sealed class LiveLine{
        public const string Gone="gone";
        const int MostWaiting=2000;
        readonly ConcurrentQueue<string[]> lines=new ConcurrentQueue<string[]>();
        readonly int port;
        volatile bool closed,met;volatile string state=Gone;
        volatile TcpClient line;
        string run="";int last; // only the game's own thread uses these three
        readonly Queue<int> counted=new Queue<int>(); // but not in the file yet
        public string Run=>run;
        public int Last=>last;
        public bool Waits=>counted.Count>0;
        public void Remember(string run,int last){this.run=run;this.last=last;}
        public LiveLine(int port){this.port=port;new Thread(Listen){IsBackground=true,Name="TikTok LIVE"}.Start();}
        public bool Met=>met;
        public string State=>state;
        public void Close(){closed=true;line?.Close();}
        public bool Next(out string[] next){
            while(lines.TryDequeue(out next)){
                if(next[0]!="hello")return true;
                // A helper that was started again counts its gifts from one.
                if(next.Length>1&&next[1]!=run){run=next[1];last=0;counted.Clear();}
            }
            return false;
        }
        // The helper sends a gift again when it does not know whether it arrived.
        public bool Counts(int number){
            if(number<=last){if(!counted.Contains(number))Confirm(number);return false;}
            last=number;counted.Enqueue(number);return true;
        }
        public void Confirm(string run,int upTo){
            if(run==this.run)while(counted.Count>0&&counted.Peek()<=upTo)Confirm(counted.Dequeue());
        }
        void Confirm(int number){
            try{var to=line;if(to!=null)Say(to.GetStream(),"ok\t"+number);}
            catch(Exception e)when(e is IOException||e is InvalidOperationException){} // it asks again
        }
        static void Say(Stream to,string text){var bytes=Encoding.UTF8.GetBytes(text+"\n");to.Write(bytes,0,bytes.Length);}
        void Listen(){
            while(!closed){
                try{
                    using(var client=new TcpClient(AddressFamily.InterNetwork)){
                        client.NoDelay=true;client.ReceiveTimeout=7000;client.SendTimeout=2000; // it calls every two seconds
                        line=client;client.Connect(IPAddress.Loopback,port);
                        var stream=client.GetStream();
                        Say(stream,"kruja\t1");
                        using(var reader=new StreamReader(stream,Encoding.UTF8)){
                            string text;
                            while(!closed&&(text=reader.ReadLine())!=null){
                                var part=text.Split('\t');
                                if(part[0]=="state"&&part.Length>1){state=part[1];met=true;}
                                else if(part[0]=="hello"||part[0]=="gift"||part[0]!="ping"&&lines.Count<MostWaiting)lines.Enqueue(part);
                            }
                        }
                    }
                }catch(Exception e)when(e is IOException||e is SocketException||e is InvalidOperationException){}
                line=null;state=Gone;
                for(int i=0;i<20&&!closed;i++)Thread.Sleep(100);
            }
        }
    }
}
