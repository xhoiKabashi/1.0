using System.Collections.Generic;
using UnityEngine;

// Camera-aware set dressing. The establishing and battle cameras keep the
// full town silhouette; the tight hero and cavalry follow cameras hide the
// upper town/keep walls that would otherwise peek over the ridge as floating
// rectangles. Toggling is direct because those cameras cut, never pan.
public sealed partial class Valley {
    readonly List<GameObject> closeupHidden=new();
    bool closeupCulled;
    public void CloseupSetDressing(bool closeup){
        if(closeupCulled==closeup)return;
        closeupCulled=closeup;
        foreach(var go in closeupHidden)if(go)go.SetActive(!closeup);
    }
}
