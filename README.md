# Mbro Krujën · Realism experiment

Run **Realms/MbroKrujen.exe** for the current hero update. The older **MbroKrujen-Realism.zip** predates the marksmen. Keep all adjacent files. The original color version remains in the 1.0 folder at the Git tag `color-edition`. Both previews share local Unity preferences, including your name and high score.

[Compare before and after](Review/SoftLight.html) · [Watch the battle](Review/MbroKrujen.mp4) · [1080×1920 pack](Review/1080x1920/MbroKrujen.mp4) · [Read the art bible](Documentation/ArtBible.md)

Crimson defenders and blue attackers use separate cloth and metal colors. The stone behind the archers has a softer texture. F10 retains the independent portrait lighting. Each sword sweep shows its total damage above the formation.

The production pass added screen-space ambient occlusion, lit scan overlays with derived normal maps (`Scan.shader`), close-up set dressing that removes the old floating keep/town patch in hero and cavalry shots, gate embers and drifting pollen, animated HUD feedback with a delayed damage ghost, an adaptive four-stem score and 13 procedural cue types, and a reduced-motion option. The **soft-daylight look pass** then replaced ACES with Neutral tonemapping, raised the sky fill, lowered contrast/saturation/vignette/grain, pulled grass toward sage and olive with dry patches, roofs toward clay, muted the cloth and steel dyes, softened the shader speculars and SSAO, and re-inked the HUD from near-black navy to warm slate with antique-gold rims. The **Qeni i Sharrit pass** replaced the puppy-like hound with a huge charcoal mountain dog and added two hound cues (15 procedural cue types). Characters still use stylized proportions and rigid procedural joints, and the portrait inspection camera is the only shallow depth-of-field pass. See [credits](Art/Credits.md) for asset sources, [the soft-light comparison](Review/SoftLight.html) for before/after rates and [production readiness](Documentation/Production-Readiness.md) for verification and remaining limits.

## Scenery and readability

The scenery is a quiet stage for the cast. Weathered limestone, leafy bushes, layered firs and curved grass are sculpted by `Art/Nature.py`, which `Art/District.py` runs; every point carries its own shading normal, so the foliage takes the light as one soft mass. The lawn is a calm olive in broad patches, the road is a warm sand tone, darker than the soldiers' light edge, and the walls share one stone tone with moss at the foot. Both armies wear strong cloth colours, and every figure has a light edge and a firm ground shadow. The ground, moss and edge colours sit together in `Palette()` in `ArtDirection.cs`; the cloth colours are in `Company()`. See [old and new scenery side by side](Review/Scenery-Before-After.mp4).

The landscape is built by `Art/Landscape.py` after a landscape sheet: oaks, birches, firs with cones, a dead tree, saplings, flowering shrubs, ferns, two rises with bedded cliffs, mounds, boulders, stepping stones, logs and stumps. The battle camera looks north from above, so something of height h hides what stands up to 1.7 h behind it; tall things stay west of x -7 and east of x 12.5. The oaks used to be placed by `ArtDirection.cs`; the `OakTree` meshes in `Legends.bytes` are no longer used. Three rows of hills with snow on the last one (`hill` in `District.py`, groups `Range / Ridge 0` to `2`) close the view behind the town. The camera looks down 25 degrees in the main view and less in the close ones, which show more of the town; keep the peaks low enough to leave open sky.

The road is built by `Art/Road.py`, which `Art/District.py` runs, after a medieval road sheet: a cobbled strip, earth with wheel ruts, a stone kerb, a ditch and a grass bank, with split-rail fences and milestones that count down to the gate. When the game starts, `Track.cs` turns the cobbled strip into a track of pale dry mud with grass over the kerb; `mudTrack` in the Direction asset switches that off. A stream passes under it through a small bridge; `WIDE` in `Road.py` sets its width. Six beacons stand along the road (`beacon` in `District.py`). Everyone walks at height 0 and contact shadows lie at .019, so nothing on the carriageway rises above `CROWN` (.012). The `Road` attribute on the hillside tells `Enamel.shader` where to paint earth and grass, and 100 means water; its thresholds also appear in `ArtDirection.cs` and `Weathering.cs`. Keep the group names, because the saved scene refers to them. The road needs a new editor build: `UpdatePlayer.ps1` cannot deliver it.

The battle view is laid out for TikTok LIVE. The wall ends just under the panel, the gate stands above the chat, and the road starts at the bottom right, away from the comments. `Frame.Lift` moves the whole picture without touching the map. The road keeps its length, and with it the pace of the battle; its points in `Frame.Guide` (Valley.cs) and `guide` (District.py) must match, as must the places in `Frame.Columns` and `PLACES` (Castle.py).

The castle follows a medieval model sheet: a gatehouse with two round towers and a bridge over a moat, corner towers, curtain walls round a paved courtyard, a terrace, a high back wall and a great keep. `Art/Castle.py`, which `Art/District.py` runs, builds it around the 67 standing places in `Frame.Columns`, so every place stays clear. Change the numbers in both files together. At 75%, 50% and 25% of the gate's life stone breaks out round the arch and smoke rises (`Damage.cs`); a repair clears it. Viewers watch on a phone, so it keeps one calm stone colour with large blocks; judge changes at 390 pixels wide. Nobody stands under a roof: behind the terrace come the gallery, a step above it and the top of the back wall, each with a row of people. The courtyard is worn slabs with straw, hay, weapon racks, two tents and two fire baskets, a tone darker than the walls so that the archers stand out.

The hour of the day changes with the wave: the 21 waves of a match have a list of their own (`hours` in `Daylight.cs`), from day over sunset, night, fog and rain to snow, and the last boss comes at night. One hour turns into the next in seven seconds. Each hour is one entry in the **Direction** asset (see below): the way to the sun, its colour, the light of the sky, the colours of the sky itself (`skyTop`, `skyLow`), the clouds, wetness, torches, wind, the soft sunbeams behind the castle (`beams`, morning and sunset), and its own brightness, contrast, colour strength and warmth. The day has a low golden sun from the left; the torches at the gate burn at every hour, and the windows of the keep and the town light up as it gets dark. `Daylight.hlsl` passes it to `Enamel`, `Scan` and `Hero`; when nothing is set, they show the plain afternoon light the scene was painted in. The night is a bright blue one and gives every figure a stronger light edge, because a soldier has to stand out on a phone at every hour. Start with `-hour night` (or `day`, `sunset`, `morning`, `rain`, `fog`, `snow`) to hold one hour for pictures and tests. If a chimney, beacon or fire basket moves, copy the places that `District.py` prints into `lamps` and `chimneys`. The hours, the hills and the new courtyard need a new editor build: `UpdatePlayer.ps1` cannot deliver them.

The battle leaves marks (`Marks.cs`): footprints (a sole and a heel) for 9 seconds, scorch marks for two and a half minutes, arrows stuck in the road, and shields, spears and helmets at the kerb. Each kind has a fixed number of places and the oldest goes first, so a long stream does not slow down. A new match clears them.

Each defender carries a name (`WallNames.cs`). `Enlist(name)` puts a viewer on the next free place; 58 simulated defenders stand there now, and there is room for 67. When the wall is full, `Join` gives a viewer the place of the simulated defender who has done least, so 66 viewers fit beside you. With all 67 places taken, every name is on screen at once and none overlap. Left of the keep, the names on the back wall step aside while a message or the life of a great enemy is shown, and those two rows while a gift is. If a row is ever changed to hold more than fits, its names take turns, every second name for 3.5 seconds. Long names get smaller and then shorter, decorated letters become plain ones, and emoji are left out. A name grows for a few seconds when its owner shoots, joins or sends a gift, and at most three are big at once. The four best supporters stand on the four front towers with a gold star; you keep the place above the gate. A helper program reads the TikTok LIVE and `Live.cs` takes what it sends; see [how to start it](Live/README.md). A viewer who writes again or gives 15 likes shoots a volley. A gift that comes in the menu, after a defeat or during the fireworks is kept and opened when the next match starts. A gift that repairs the gate also ends the last stand. During a wave **N** lets a test viewer join **G** sends a test gift and **H** shows the twelve gift shows one after the other. Run the player with `-crowd` to check and capture a full wall; add it to `-benchmark` to measure one.

## Battle camera

**Everything about the picture is in one asset:** select `Assets/Resources/Direction.asset` and change it in the Inspector, also in Play mode. It holds the camera shots, the times and limits, the shake, the light and the sky of every hour, an optional light edge round the soldiers (`castEdge`, off), the gate light, the haze, the darker foreground and how rough and weathered stone and road look (`relief`, `weathering`, `stoneVariety`, and `terraceVariety` for the calmer stone behind the names). `mudTrack` chooses between the mud track and the cobbled road. `fire` is how bright the heart of a flame is and `fireGlow` how strongly it glows; only what is brighter than 1 glows, so soldiers and heroes do not. `hitFlash` is how strongly an enemy blinks when he is hit. The fallen crumble to dust; both are drawn in `Hero.shader` from a value that each renderer carries (`SkinnedRig.Mark`), so the soldiers keep sharing materials. The skeletons of the fallen are used again: call `Dismiss(actor)` instead of destroying a soldier. The shadow map is laid where the soldiers are, for each camera view (`Shadows.cs`). Without the asset the game uses the defaults in `Direction.cs`.

The battle has three shots, each given by the spot it shows, the place of that spot in the picture, the tilt, the turn, the lens and the distance (`CameraWork.cs` moves between them). **Main** shows the whole castle with all fifty names. **Fight** shows the whole castle over the gate, turned a little and slightly wider than the main view, while three soldiers or a boss are within 12 m of the gate; about sixty names stay. **Giant** is the same moment for a great enemy. This view lasts 6 to 14 seconds, and it goes back to the wall when a viewer joins or sends a gift. A red arrow marks the three enemies nearest to the gate (`Leaders` in `Hud.cs`). The army runs up the lower road and the archers wait until it is within 17 m (`bowReach` in `Army.cs`), so that more of the fight happens where viewers can see it. A lower, higher-placed camera (pitch 18, screen y 860) kept more enemies above the chat (75% against 50% in one simulated match) but made the picture feel close and boxed in, so it was taken back. Turn it off with `Use Fight`; with reduced motion the camera stays on the whole castle. From the close view of a hero the picture glides back instead of cutting. **Moments** have views of their own (`useMoments` turns them off): the camera flies down behind the army in the first wave and then every third one, goes to the gate once when less than a quarter of it is left, rises over the castle for the fireworks, and moves up to the broken gate after a defeat. A viewer who joins, a gift or a fight at the gate comes before the flight to the army. Names, health bars, arrows and damage numbers follow the camera (`OnScreen`); a name that would lie under the panel or on another name fades out.

Every summon has an entrance. The gate opens and the hero walks out; then the angle changes, the weapon comes up and the name appears under the feet. The camera looks down from well back: the figure is always shown whole, about a seventh of the picture high in the entrances, and the push is a fifth at most. The battle is held for those three seconds, so the gate takes no unseen damage. The camera then follows the first blows for about four and a half seconds and returns to the wall. The cavalry is filmed from the opening doors until it rides past; its battle runs on, in slow motion. The same hero gets a new entrance after 18 seconds at the earliest (30 for the cavalry), and there is none during the last stand.

Press **F9** while a hero is active to follow the fight in slow motion, or during an entrance to skip it. Isa and Adem walk at normal speed there, and only their shooting is slowed. Scroll down to see more of the battlefield, scroll up to move closer, and click the mouse wheel to reset the distance. Soldiers and scenery that would cover the subject dissolve (`LensVeil.hlsl`). Reduced motion keeps the lens still. **F10** starts with a full figure and lets you zoom in manually.

**Skënderbeu's camera** follows a calm point on the road, not the man himself: small steps do not move it, before a dash it already leaves for the place where he lands, and soldiers who fall do not change the picture. Distance, ease and slack are `heroDistance`, `heroEase` and `heroSlack` in the Direction asset.

**Only fire glows.** `unglow` in **Daylight.hlsl** keeps every lit surface at or below white, so that the bloom (threshold 1.10) never catches polished armour. The steel of soldiers also has a wide, quiet shine (`_Soldier` in **Hero.shader**, `quiet` in **Daylight.hlsl**): with small sharp highlights a marching army blinks at every step.

**TikTok LIVE.** The host bar covers the top of a live picture; the chat, gifts and buttons cover the lower part. `BattleLayout.Clear` is what is left: x 20–1060, y 190–1150 of 1080 × 1920. `Compose` in **Director.cs** places every close camera so that its subjects lie inside `BattleLayout.Action`, a little smaller. TikTok publishes no figures for LIVE and its overlays differ between phones, so check a private test stream before a big broadcast. In the ordinary wall view most of the road is below y 1150, behind the chat. The fight has a view of its own for that reason.

`-live kastrioti|isa|adem|qeni|kaloresia` records one summon as the audience sees it, 330 frames, and fails if a hero ever leaves the clear area.

[The five entrances, with the TikTok areas marked](Review/Entrances-TikTok.mp4) · [Camera before and after](Review/Camera-Before-After.mp4)

### A show for every gift

There are twelve shows (`GiftShow.cs`), four for each size of gift. Each has a sound, a line of text, colours and an effect of its own. **The same show never comes back before three others have been seen.**

| Gift | Shows | Camera |
| --- | --- | --- |
| under 500 points (up to 9 coins) | rose petals, bells, drums, hearts | stays on the wall |
| 500 to 4,999 (10 to 99 coins) | fires on the towers, a dance, cannon, falling stars | a view of its own |
| 5,000 and more | fireworks, the eagle of the flag in the sky, gold rain on the giver, lightning on the road | a view of its own |

The name of the TikTok gift chooses the show where one suits it: a Rose brings petals, a heart brings hearts, unless that show was among the last three. The words are in `shows`. Otherwise it is the one not seen for longest.

The camera flies for a middle gift every 15 seconds at most and for a big one every 5. In between, in the last stand and with reduced motion, the letters stand in the strip under the panel and the rest of the show runs as usual. A hero, the riders or the squad that a gift calls wait until its show is over, five seconds at most. The shows do no damage. The views, the pause between two flights and a switch are under **Gifts** in the Direction asset.

## The enemy armies

Each wave is one army, named in the wave banner. Armies never mix: after the sixth the row starts again. In waves 3, 6, 8, 11, 13, 16 and 21 the army brings its commander, so each of the six gets a turn (`Commander` in `Army.cs`). Waves 5, 10, 15 and 20 are air raids: drones alone, in the place of an army (`Raid` in `Army.cs`). Each army has one cloth colour that a small phone can tell apart: Ottomans green, Serbs amber, Greeks blue, Italians teal, Nazis grey-blue, Romans purple (`liveries` in `HeroModel.cs`, `_Dress` in `Hero.shader`). Red belongs to the defenders alone.

| Wave | Army | How it fights |
| --- | --- | --- |
| 1, 7, 13, 19 | Ottomans | Sabres, spears and raiders, as before |
| 2, 8, 14 | Serbs, medieval | Crossbowmen in mail and red tunics: those stuck in the queue shoot bolts at the gate |
| 3, 9, 21 | Greeks, hoplites | Quick on the road and quick to strike, with spear or sword behind a round bronze shield |
| 4, 16 | Italians, bersaglieri | They run and attack with the bayonet, but fall sooner |
| 11, 17 | Nazis, 1943 | Slow riflemen; the commander carries a machine gun |
| 6, 12, 18 | Romans | Slow, with gladius or pilum; the tall shields stop part of every arrow until you have muskets |

### The great enemies, the castle and the win

Every seventh wave opens with a great enemy that comes alone, with an entrance of its own and a large health bar under the panel: **Komandanti Gjigant** (wave 7), **Dashi i Hekurt**, an iron ram (wave 14), and **Kulla e Rrethimit**, a siege tower (wave 21). The army waits behind it until it falls, and the men who push and man the machines belong to that army. `Bosses.cs` holds their health, blows and timing, `Engine.cs` the two machines. No single hit can take more than a slice of their health, so one large gift does not end the fight.

The castle grows after waves 3, 7 and 15: two banners, a gilded parapet and arch, and red spires on the keep (`Splendour.cs`). The menu shows the castle of the best match. Fires start when half the gate is gone and spread as it gets worse. The colour of a hero lights the ground when he arrives.

A match has 21 waves. Whoever beats the last one wins: fireworks, cheering defenders and the three best names for 15 seconds, then a new match (`Victory.cs`).

When a match ends, lost or won, the camera goes to the defender who beat the most enemies (`Crown.cs`). A gold crown comes down on his head, and his name and count stand alone on the screen for the last seconds before the next match. He wears the crown until somebody else earns it.

`python3 Art/Works.py` builds the machines and the castle parts and writes `Assets/Resources/Works.bytes`. It needs no Blender, only `Art/Flag.py` beside it. The castle has four long banners and no other flags: two at the gate (`Art/Castle.py`) and, after wave 3, one on each wall (`Works.py`). `banner()` in `Art/Flag.py` makes them, with the eagle of Skënderbeu's shield.

Soldiers with a skinned body fall in six ways: on their back, on their knees, on their face, on their side, thrown by a heavy blow, or flung aside. They drop their weapon and shield. Every hit makes a man flinch, and a hard one makes him step back. Defenders walk along the wall to a new post, and a man on the move does not shoot.

Drones never fly with an army. They have waves 5, 10, 15 and 20 to themselves (20, 30, 40 and 50 of them; `RaidSize` and `Pause` in `Army.cs`). They come like rockets, in triangles of five behind a big dark one, each triangle on a wild curve of its own over the fields (`Course`), low and then up once more, before all five dive into the gate at twice the speed. They bank into their turns and leave flame and smoke. They fall to two arrows at most in every wave (`Hurt`), but one that gets through hits the gate as hard as one and a half blows of a soldier, a dark one as hard as three. Archers, heroes, the squad, the cavalry, the hound and the hot oil can all bring them down.

Everything that sets a kind apart is in the table at the top of **Assets/Scripts/Army.cs**. The soldiers are built by the scripts in Art/Hero (see below), the banners and drones by `blender -b -P Art/Armies.py`, which writes `Assets/Resources/Armies.bytes` and leaves `Legends.bytes` alone. No army carries a party symbol; the Italians wear the small tricolour badge of their model sheet. Press **F4** during a wave to jump to the next army. Run the player with `-armies` to check all six and an air raid and save two pictures of each in `Review/Armies`; the older checks still use the first army alone.

## Skuadra e Lirisë

Five UÇK soldiers come at 7,500 points and then every 10,000: squad leader, rifleman, veteran, scout and recon, made from a model sheet. They jump down from the wall onto two timber landings in the moat, three men left of the bridge and two right of it, fire AK-47 bursts from behind sandbags for 12 seconds and leave in smoke. They used to stand in the meadow, behind the TikTok chat. They land on bent knees, and every third burst each man ducks and changes his magazine. Their damage is unchanged. Press **U** during a wave to call them without points.

The figures are built one by one by `UckSculpt.py`, `UckPaint.py` and `SoldierRig.py` in `Art/Hero` (`blender -b -P Art/Hero/UckSculpt.py -- Leader`, the same for `UckPaint.py`, then `SoldierRig.py -- UckLeader`); `python3 Art/Landing.py` builds the landings. Places, timing and bursts are in **Assets/Scripts/Squad.cs**. The badges show the eagle of the flag and no letters.

## Snajperët

In every pause between two waves two or three enemy snipers run up to the road, kneel down and aim at the wall with a red laser (`Snipers.cs`). They shoot viewers who have been silent for 60 seconds: no message, no like, no follow, no gift. Whoever has sent a gift in this match has five minutes.

- **Warning:** a silent viewer gets a small red sight on his name already during the wave. It stays while they aim; there is no red text then, only the lasers. One message or like before the shot saves him.
- **At most three** are shot in one pause, those who were silent longest first. A simulated defender takes the place about three seconds later, so the wall never empties. When nobody is silent, two snipers search the wall with their lasers and leave in smoke.
- **Coming back:** a message, a like, a follow or a gift brings him back at once, with his kills.
- **Never shot:** you, the simulated defenders, and anybody while the line to TikTok is down and for a minute after it. TikTok does not tell who leaves the LIVE, so silence is the only sign.
- There is no blood: sparks, dust and splinters of stone. The pause lasts about 7 seconds, and 9 when three are shot; it was 5.
- **Kill cam** (`KillCam.cs`): at the first shot of a match, and once more six waves later at the earliest, the camera rides with the bullet: slowly out of the barrel, over the road and the walls, up to the viewer it is meant for. That takes under four seconds, and everything else waits. The viewer's name stands large across the picture from the shot to the fall, above the chat, with *në shënjestër*, then *u vra* or *shpëtoi!*; it is the name the helper has already checked for bad words. Whoever writes or likes while it flies is missed. It does not come with reduced motion or while a hero is on the field.

Whether they come, the seconds, the number of shots, how often the kill cam comes and the camera are under **Snipers** in the Direction asset. To try it without TikTok, press **N** a few times during a wave (test keys), wait a minute and press **F4**. The figure is made from a model sheet by `SniperSculpt.py`, `SniperPaint.py`, `SoldierRig.py -- Sniper` and `Crowd.py Sniper` in `Art/Hero`; it carries no patches, flags or letters.

## Isa Boletini and Adem Jashari

Press **I** during a wave for Isa Boletini or **J** for Adem Jashari (Komandanti Legjendar). **F8** selects Skënderbeu. Each shortcut replaces the active human hero and leaves the score unchanged. **F9** toggles slow-motion follow. In **F10** portrait mode, use **I**, **J** or **F8** to inspect any of the three without affecting the match. Drag to orbit and scroll to zoom.

Isa arrives at 65,000 points for 20 seconds. He walks out calmly, stands his ground and alternates revolvers for four quick shots. His crossfire fires up to ten times. Adem arrives at 100,000 points for 30 seconds. He walks up with his AK-47 held low, shoulders it for ten-round bursts and braces in a low stance for a barrage of up to 22 rounds. Both heroes switch targets during a volley and stop when the road is clear. Isa can defeat a commander in two direct hits and Adem in four. A special replaces every third volley or triggers when attackers reach the gate. The existing repeat reward at 110,000 points summons Isa for 20 seconds. The three human heroes share the same 2.06195 root scale. Headgear, pose and crouch affect visible height.

Run `-smoke` to compare the heroes against 30 wave-18 attackers, including a commander. The test disables supporting fire, oil and reinforcements. The log records game seconds to clear the road and shots fired in the first three seconds.

Run the player with `-isa` or `-adem` for 420 review frames and timed audio under `Review/Isa` or `Review/Adem`. Run `-portrait` for inspection stills. To rebuild the mesh library, run `blender -b -t 6 -P Art/Legends.py` from the project root, then run `./UpdatePlayer.ps1`. The new procedural source is `Art/Marksmen.py`.

[Isa in battle](Review/Isa-Boletini.mp4) · [Adem in battle](Review/Adem-Jashari.mp4)

## Skënderbeu

Press **F10** from the menu or during battle to inspect the hero. Drag to orbit and scroll to zoom. Press **F10** or **Esc** to return. The match and summon timer wait while the portrait is open. [See the profile](Review/Kastrioti-Profile.png), [front view](Review/Kastrioti-Front.png), [three-quarter view](Review/Kastrioti.png) or [full figure](Review/Figure.png).

Press Enter and give enemies about five seconds to reach the road. **F8** summons Skënderbeu for 20 game seconds without adding points. **F9** follows him in slow motion. Press it again to return to the battle camera. The first automatic summon is at 45,000 points.

Skënderbeu, Isa and Adem stand another 15% taller than the previous version (about 45% above the original scale). They pass the arch a little smaller and reach full height a few steps outside. Skënderbeu follows his model sheet: steel armour with the double-headed eagle on the breastplate, golden eagles on the shoulders, the goat helmet, a red cloak edged with fur, a curved sword and a pointed shield, red with the black eagle, on his left forearm. The scabbard at his hip is empty because the sword is in his hand. He patrols the road between groups, reacts to spawns on the next simulation tick and intercepts the front rank from the gate side. He saves his dash for the last stretch, once the troops are coming into view. His cuts hit all lanes within 11.5 units, his double spin reaches 13 units and the winged landing clears a 16-unit radius. Each contact deals at least 63% of a soldier’s maximum health or 52% of a commander’s. The slam defeats every exposed enemy in range. He commits to each swing while you keep firing from the wall. Each cut leaves a red and gold trail behind the blade and sends a crescent out to the reach of the blow; the spin draws a full ring and the landing cracks the road. Men who are struck throw sparks and dust, never blood, and his body gets no glow (`EagleEffects.cs`). Between fights he lowers the sword, scans the road and backs away in guard before turning.

[Skënderbeu in battle](Review/Skenderbeu.mp4) · [Close-up](Review/Skenderbeu.png) · [1080×1920 battle](Review/1080x1920/Skenderbeu.mp4)

The game applies the final lighting, mountain mesh, tree placement and material colors at runtime. Use Play mode to see them.

## Kalorësia

Press Enter to start a match. Let enemies advance for about five seconds, then press **F6** to send five lancers through the gate without adding points. The normal reward triggers automatically at 2,500 points and again at each Kalorësia milestone. Multiple earned charges queue in order. Press **F7** during the charge to follow the captain in slow motion. Press F7 again to return to the defense view.

The captain leads on an ivory mount. Two pairs on bay and dark horses cover the flanks. Each rider can hit each opponent once and deals 720 times the current damage multiplier plus 12% of the opponent's maximum health, reduced to 2.5% for commanders. Survivors are pushed back. What the riders beat counts for the viewer whose gift called them.

[Charge clip](Review/Cavalry.mp4) · [Captain](Review/Ride209.png) · [Formation](Review/Ride284.png) · [1080×1920 charge](Review/1080x1920/Cavalry.mp4)

## Qeni i Sharrit

The Qeni i Sharrit reward (35,000 points and later non-upgrade milestones) sends a huge charcoal mountain dog into the lane. It is a dog, not a beast: broad shepherd head, shaggy fur, tan points, pale chest, hanging ears with one torn, a studded leather collar and a broken chain. Its beat is **Stalk → Crouch → Pounce → Crush → Devour → Howl**. The landing crushes the surrounding rank and pins the lead soldier or a nearby commander; an ordinary soldier is held under the jaws, shaken and swallowed, adding 1.1 seconds to the rampage. Commanders are never swallowed; they take a crush and a mauling instead. The crush and howl inflict **Terror**: terrified enemies stop advancing, cannot strike the gate, back away and cower. Each meal extends the hound's stay from 8.5 seconds up to a 14.5-second cap. Press **F9** while the hound is active to follow the kill.

[Hound clip](Review/Qeni/Qeni.mp4) · [Four-beat sheet](Review/Qeni-Beat.png) · [Stalk](Review/Qeni-Stalk.png) · [Pounce](Review/Qeni-Pounce.png) · [Feed](Review/Qeni-Feed.png) · [Howl](Review/Qeni-Howl.png) · [Design notes and tuning](Documentation/Qeni-i-Sharrit.md)

## Inspect the scene

Press **F5** on the opening screen or during a match. Drag to orbit or pitch the camera and scroll to change distance. Press F5 again to return. Combat is suspended during inspection.

[Front view](Review/Citadel.png) · [Gatehouse close-up](Review/Gatehouse.png) · [Opening menu](Review/Start.png) · [Road bend](Review/Bend.png) · [Battle](Review/Battle.png) · [Masks](Review/Masks.png) · [Pause](Review/Pause.png) · [Low health](Review/Danger.png) · [Gameplay clip](Review/MbroKrujen.mp4)

## Play

Choose one of four crests, edit your name, then select **Fillo mbrojtjen** or press Enter. Hold Space or hold the wall to shoot every 0.8 seconds. Escape pauses, and so does the pause button, which replaces the gate percentage while the pointer is on the combat panel; clicking another window does not, so a live stream goes on. M toggles sound and the adaptive score. The pause panel has three controls inside the same battle panel: **Vazhdo**, **Fik zërin / Aktivizo zërin**, and **LËVIZJA** (`Normale` / `E reduktuar`). Reduced motion softens screen shake, hit-stop, flashes and HUD animation and is remembered between sessions. At zero gate health there is one last stand of 45 seconds: see [Viewers decide the match](#viewers-decide-the-match). A second collapse ends the match. Results last five seconds, and five more for the crown when somebody has beaten an enemy.

The HUD is in Albanian. The bar and percentage at the top show gate health, Sulmi the wave, Armiq the remaining enemies including queued units, Rekordi the best wave, the three rows the leaders by enemies beaten, and the name and bar on the right the next team reward and the points toward it. Rewards, wave starts and boss warnings now enter through one clipped notice strip; a red ghost segment shows recent gate damage.

The combat panel is drawn at 684 × 258 and shown at 85% (`BattleLayout.Compact`), so it occupies x 20–601 and y 190–409 in the 1080 × 1920 design; the pause and result panel reaches y 480. The temporary notice ends at y 460; it shares its place with the health bar of a great enemy. A gift shows the giver's name, the points and its line of text at y 464–549, or at y 944–1150 while the camera flies to its show; gifts of one viewer that wait together add up. The top strip, right panel, side gutters and lower action areas remain clear of essential HUD controls. F1 shows these boundaries. The production pass keeps these safe areas unchanged; the three pause controls sit at x 48–672 and y 354–442 inside the pause panel, and the notice slides are clipped by `GUI.BeginGroup`. The build checks the layout on 360 × 640, 1080 × 1920, 1080 × 2340 (9:19.5), 1080 × 2400 (9:20) and an inset 1040 × 2120 safe area at (20, 94).

The ranking counts enemies beaten (**Assets/Scripts/Kills.cs**). An archer counts his own. What a hero, the hound, the riders, the squad or the hot oil beats counts for the viewer whose gift reached that reward, and for everybody who called the same hero while he waited; when they leave, a notice says how many it was. A gift that repairs the gate counts as three. Damage and gift points only decide between equals. Rewards reached by shooting count for nobody. The four best stand on the front towers.

The solo preview occupies 42 of the 50 places with one local player and 41 simulated allies. Your own shot is one arrow and 10 points. Waves 3, 6, 8, 11, 13, 16 and 21 include a commander.

Heroes and the hound come one after another, six seconds apart, so a big gift shows every one of them. A second call for somebody who is already waiting gives him four more seconds, eight at most. From 110,000 points on, Isa, Skënderbeu and Adem take turns every 15,000 points. An arrow whose target has already fallen drops to the ground there and stays in the road.

Every arrow upgrade looks different (`Arrows.cs`): wood, silver with glints, gold that sheds dust and strikes with a ring, red arrows that throw sparks, fire with smoke and embers, black arrows wound in violet, and musket balls with a flash and powder smoke. Each has its own glow at the bow, trail and hit, and spent arrows keep their colours. When the castle earns a new kind, one of them rises above every archer in a wave from the middle of the wall. Damage and flight times do not depend on any of this. Reduced motion shows fewer sparks and no flicker.

The difficulty curve is `Toughness`, `Fury` and `Pause` in **Assets/Scripts/Army.cs**. Together with `Wealth` and `Embolden` in **Assets/Scripts/Viewers.cs** it was set by running the scripts outside Unity:

| Viewers | Streamer idle | Streamer keeps firing |
| --- | --- | --- |
| Nobody | lost after 3.6 min | 3.7 min |
| 30, a message every 2 s | 4.1 min | 4.9 min |
| 60, 3 messages a second | 7.8 min | not run |
| 30, a message every 2 s, 500 points every 5 s | 10.4 min | 11.7 min |
| 60, 3 messages a second, 500 points every 5 s | 13.9 min | not run |
| 60, 3 messages a second, 1,000 points every 2 s | won after 15.7 min | not run |

### Viewers decide the match

`Viewers.cs` holds the rules. The review modes (`drill`) keep the old ones.

- **Volleys:** a viewer who writes again or gives 15 likes shoots three arrows, with 10 points, within a few seconds. One person can do it every two seconds, all together about three times a second.
- **Last stand:** every message, 15 likes or gift counts one, and a gift one more for each 100 points. It takes 20, plus one for every two viewers, at most 40. The streamer can do half of it, or all when nobody else is there. The gate then has 40% again.
- **Enemy:** more points than a wave expects bring quicker soldiers in better armour. When nothing has reached the gate for 30 seconds the soldiers get bolder until something does.
- **Heroes:** while others wait, a hero leaves after 8.5 seconds at the earliest. Whoever has to wait is announced with his name and the seconds.
- **Top three and towers:** viewers who have done something stand before the simulated defenders.

### Safe for a long LIVE

- **Saved match** (`Keep.cs`): the match is written to a file every three seconds, and half a second after a gift. After a crash the menu offers **Vazhdo ndeshjen**. The wave begins again with the soldiers who were left; points, gate, names, kills and waiting heroes are as they were. The helper forgets a gift only when it is in the file, so a crash neither loses one nor counts it twice. A finished match leaves nothing to continue.
- **Places** (`Guests.cs`): when the wall is full, a new viewer gets the place of whoever has been silent longest, after one minute at the earliest, or five for those who gave a gift. The snipers go by the same rule. Whoever comes back in the same match has his kills again. The last stand counts only viewers heard in the last 5 minutes.
- **Names:** the helper replaces bad names and links with "Mbrojtës" and a number (`Live/names.js`). To remove somebody yourself, click his name with the right mouse button, on the wall, in the top three or on a gift, and then **Hiqe**. He stays out in later matches too; a gift from him still counts, without his name. To let him back, delete his line in `removed.txt`.
- **Logs:** `Live/log` has a file for each day with every gift, the coins, the points and whether the game has counted it. The game writes gifts, waves and errors to its own `log` folder. Both delete files after 30 days.

The game's files are in `%USERPROFILE%\AppData\LocalLow\Kruje\Mbro Krujën 3D`. Captures, `-smoke` and `-benchmark` write none of them.

### Test keys

F1, F2, F3, F4, F6, F8, I, J, U, N and G work in the editor and in development builds. In the finished player they are off, so that no key press can spoil a stream. Start it with `-test` to turn them on.

## Work in Unity

Open this directory in **Unity 6000.7.1f1** with Universal RP **17.7.0** and Windows build support. Load **Assets/Kruje.unity**. Expand District for the individual terrain, wall, vegetation, ridge, banner and town meshes. They are present in edit mode. The preview gate is an EditorOnly object. Play mode replaces it with a responsive oak gate and populates the units. Use a 9:16 Game view.

**Kruje → Build Windows** builds the saved scene into Windows. The batch entry point is Forge.Windows. The separate Forge.AssembleAndBuild command regenerates the scene hierarchy from the import and overwrites scene edits. Reserve it for a full reconstruction. The build copies `Play.txt` and both font licences beside the player; sync `Windows/` to `Realms/` after a successful build to refresh the playable preview.

- **Assets/Scripts/ArtDirection.cs** controls the soft-daylight grade (Neutral tonemapping, warm white balance, lifted shadows, reduced vignette/grain, portrait Bokeh DoF), SSAO, bloom, mountain ridges, vegetation, stone weathering, company dyes and cavalry pigments.
- **Assets/Scripts/Weathering.cs** and **Assets/Resources/Scan.shader** turn the Poly Haven scans into lit detail overlays with derived normal maps and calibrate the sky tint and ground-overlay colours; the script-only preview falls back to `Sprites/Default`.
- **Assets/Scripts/Director.cs** frames every close shot and directs the entrances; **BattleCamera.cs** follows the heroes.
- **Assets/Scripts/Falls.cs** holds the falls of the skinned soldiers as key poses, with leg and arm solving, a ground guard and the dropped weapons. **ArmsMan.cs** does their walk, blows, flinches and reloads; **Cavalry.cs** picks the fall that fits the blow.
- **Assets/Scripts/Cavalry.cs** animates the lancers, steers the formation, resolves collisions and controls the follow camera.
- **Assets/Scripts/Direction.cs** is the list of camera and light settings; **CameraWork.cs** directs the battle camera.
- **Assets/Scripts/Valley.cs** contains road sampling, mesh loading and varied mass-unit poses; **Stage.cs** samples the ground height and tests whether the camera can see a spot on it; **Ambience.cs** adds gate embers and drifting pollen.
- **Assets/Scripts/Siege.cs** contains the simulation, camera controls, scoring, progression, impact feedback and tests. **Kastrioti.cs**, **EagleRig.cs**, **EagleEffects.cs** and **Portrait.cs** own the hero, blade wake, wings and portrait inspection. **Qeni.cs** and **QeniRig.cs** own the Mountain Hound reward, its six-beat state machine, Terror status, follow camera and thirteen-part rig.
- **Assets/Scripts/AudioLayer.cs** synthesises the cue bank and four adaptive music stems at startup, mixes them through a soft limiter on the listener and exposes offline mix hooks for the review WAV. **Assets/Scripts/Motifs.cs** holds the short tunes: one for each hero, the wolf, the riders and the squad, three sizes of gift, and the crown.
- **Assets/Scripts/BattleHud.cs** defines the battle layout, safe-zone checks, heraldic badges, health/reward bars and notice strip; **Hud.cs** draws the crests, lobby, pause controls, damage labels and feedback hooks.
- **Assets/Editor/DistrictImporter.cs** converts the Blender export into imported Unity meshes. The scene uses stable mesh names as asset identifiers.

## Work in Blender

Open **Art/District.blend** in Blender 5.2.3. The landscape and architecture use a corner color layer called Pigment. The road follows a distance attribute called Road on the hillside mesh. Edit the meshes, keep those attributes, save and re-export from this project root with `blender -b Art/District.blend -P Art/ExportDistrict.py`. Apply new modifiers before exporting. Unity reimports Assets/District.fort on refresh. Drag any newly added mesh objects into the scene from the imported asset.

**Art/Eagle.py** builds an earlier Skënderbeu, who is no longer shown, and loads **Art/Portrait.py** for his face, beard, mail, helmet, cuirass and mantle. Both run as part of the Legends export. **Art/Hero/Defenders.py** makes the three defenders (Archer, Highlander and Veteran in `StreamingAssets/Hero`) from the body of the Serbian soldier, with new clothes, headgear, bow and musket; `ArmsMan.cs` draws the bow. **Art/Soldiers.py** sculpts the older archers, which are no longer shown, the three enemy ranks and their commander, and **Art/Hound.py** the Qeni i Sharrit; Legends.py runs both. **Art/Legends.blend** contains the soldiers, Skënderbeu, the enemy standard, fir trees, undergrowth and carved gate details. Run `blender -b -P Art/Legends.py` to regenerate this file and Assets/Resources/Legends.bytes from the script. This overwrites manual changes to that Blender file.

Skënderbeu, with his helmet, cloak, sword and shield, comes from **Art/Hero** and the model sheet `Art/Source/Skenderbeu-sheet.png`. Run these from the project root, in order: `blender -b -P Art/Hero/SkenderbeuSculpt.py`, then `SkenderbeuPaint.py` and `SkenderbeuRig.py`. They write the textures and the skinned mesh to **Assets/StreamingAssets/Hero**. `SkenderbeuRig.py` keeps the motion clips that are already in `Kastrioti.bytes`, and all soldiers take theirs from that file. The older `Body.py` and `Paint.py` made his previous body and would overwrite the new one; `Rig.py` made the clips. Isa Boletini and Adem Jashari are built from the model sheets in Art/Source by `IsaSculpt.py`, `IsaPaint.py` and `IsaRig.py`, and by `AdemSculpt.py`, `AdemPaint.py` and `AdemRig.py`. Both share the tools in `Sheet.py`. The rifle is `Kalashnikov.py`, shared by Adem and the UÇK soldiers. The Serbian crossbowman and his commander are made the same way by `SerbSculpt.py`, `SerbPaint.py` and `SerbRig.py`; add `-- chief` to the last two for the commander. The German, Ottoman, Greek, Italian and Roman soldiers each have a script to sculpt and one to paint, such as `RomanSculpt.py` and `RomanPaint.py`, and share `Soldier.py` and `SoldierRig.py` (`-- Nazi`, `-- Ottoman`, `-- Greek`, `-- Italian`, `-- Roman`, each with `chief` for the commander). `NaziPaint.py` covers the emblems of the sheet before it uses it. **ArmsMan.cs** moves them all. **MarksmanRig.cs** builds Isa's and Adem's walk step by step (heel strike, roll, push-off, with the hips and shoulders turning against each other) and solves the arms for both, **Gunslinger.cs** adds Isa's revolvers and **Rifleman.cs** adds Adem's rifle. **HeroModel.cs** loads them and swings the cape, **EagleRig.cs** matches the clips to the timing in Siege, and **Hero.shader** lights them. The source sculpt and motion files are local, in the ignored Art/Source folder.

Every soldier, archer and UÇK fighter also has a light body for the battle picture, where he is about eighty pixels high: some 2,600 to 5,000 triangles instead of 8,500 to 51,000, with one small texture. `python Art/Hero/Crowd.py` (or `Crowd.py Roman` for one) makes it from the finished full body; run it again whenever a soldier's `.bytes` or textures change. `SkinnedRig.Detail` picks the body by its size on the screen, so close cameras still show the full one.

**Art/Cavalry.blend** holds the articulated horses, riders, shields, lances, and hinged gate. Modify the procedural source **Art/Cavalry.py** and run `blender -b -P Art/Cavalry.py` here to regenerate the master and Assets/Resources/Lancers.bytes. This replaces manual edits to Cavalry.blend.

**Art/Foundry.blend** contains the characters and equipment. The construction scripts are editable sources. Running `blender -b -P Art/Foundry.py` followed by `blender -b -P Art/District.py` recreates **both** Blender masters and exports, overwriting hand edits. See [art and dependency notes](Art/Credits.md).

## Windows player update

A full editor build (`Forge.Windows`) delivers scripts, shaders, `Scan.shader`, SSAO renderer settings, the saved scene and the mesh libraries together. Unity 6000.7.1f1 needs an active licence; on this machine Unity Hub must be running and signed in for batch mode to resolve the Personal entitlement. The build writes `Windows/MbroKrujen.exe`; copy the complete folder (without `MbroKrujen_BackUpThisFolder_ButDontShipItWithYourGame`) to `Realms/` when refreshing the preview.

`UpdatePlayer.ps1` remains a fast script-only fallback: it compiles `Assembly-CSharp.dll` against the existing player libraries and copies `Materials`, `Lancers.bytes` and `Legends.bytes` into `Realms/` (or `-Player Windows`). The player's mesh loader prefers that `StreamingAssets` copy, so the two mesh libraries refresh without a full build. It cannot deliver shader, renderer, scene or `Play.txt` changes. A preview refreshed only with that script falls back to the bundled `Sprites/Default` pass for scans and dust; it picks up the runtime grade and palette changes but not SSAO or the lit `Scan.shader`; use a full build for the production look.

## Review, performance and current limits

With the test keys on, F1 displays frame masks and sockets, F2 awards 2,500 points, F3 forces a collapse and F4 clears the wave during combat. The build checks 14 road samples, 50 standing places, frame fitting on five sample rectangles, HUD safe areas, damage and two later rewards. The Windows player supports scripted recovery, restart, charge, boss, queue, portrait, pursuit and hero checks with `-smoke`; the latest run passes all of them cleanly.

For captures, run the local Windows executable visibly with `-showcase -screen-fullscreen 0 -screen-width 720 -screen-height 1280 -force-d3d11` and let it return to the menu. The review directory receives 450 frames, stills and the mask reference. Install imageio-ffmpeg under `Library/CaptureTools` and run `Review/Encode.ps1`; pass `-Dir <folder>` to encode another folder. Use `-ride` and `-kastrioti` in separate runs for close-up frames, `-qeni` for the 720-frame hound review in `Review/Qeni/` (Encode.ps1 writes `Review/Qeni/Qeni.mp4`), and `-portrait` for the five portrait angles plus the full figure. `-showcase` captures stay silent; normal play uses the live adaptive score. `-qenitest` runs a fixed-tick hound probe with live archery and writes its result to the player log.

The evidence pack keeps 720×1280 stills and clips at the root of `Review/`, a native 810×1440 9:16 pack in `Review/810x1440/`, and a 1080×1920 delivery pack in `Review/1080x1920/`. This desktop is 2560×1440, so a portrait window cannot exceed 1440 px in height: the 1080×1920 files are Lanczos-upscaled from the native 810×1440 captures, not native 1080p renders. The 9:19.5 and 9:20 safe-area cases are verified by `BattleLayout.Check` in the build; they were not visually captured because of the same display height limit.

`-benchmark` runs a real-time wave-15 stress scene (42+ enemies, hero, cavalry, arrows, gate strikes, live HUD and audio, vsync and frame cap off) for 15 seconds and writes the frame times, draw calls and SetPass calls to `Review/benchmark.txt`. On this machine, plugged in, an earlier build (before the visual polish) gave these numbers: the isolated 720×1280 production-pass run averages 6.98 ms/frame (143.2 fps) with p95 7.81 ms and p99 8.86 ms; the 1080×1440 run averages 7.68 ms (130.2 fps) with p95 8.31 ms and p99 8.97 ms. Steady state is well inside the 60 fps budget. The final soft-daylight build was only exercised on battery, where the Windows/Nvidia power state held the 720×1280 run at ≈60 fps (898 frames, 16.72 ms average; `Review/benchmark-battery-softlight.txt`), so the AC table above is retained as the reference; the look pass only lowers post/SSAO cost and adds no new passes. One-off hitches remain on the first combat frame (≈75–80 ms, plus a ≈25 ms follow-up) and the first gate strike (≈50 ms, plus ≈33 ms) as HUD, particle and audio paths warm up; steady-state p99 is unaffected. Audio synthesis takes ≈0.75 s in `Awake` after parallelising the four stems and 40 cue variants. Full details and the offline audio measurements are in [production readiness](Documentation/Production-Readiness.md) and [Audio-Mix.md](Documentation/Audio-Mix.md).

This preview targets Windows. Characters use stylized materials and rigid procedural joints; Skënderbeu, Isa Boletini, Adem Jashari, and all the soldiers on the road have skinned, textured bodies. The soft-daylight pass changes grade, shader light constants, runtime pigments and HUD ink, not meshes, animation or texture resolution; the lit scans and normal maps are a first pass rather than a full PBR pipeline. Audio was measured offline and mixed blind, not auditioned on speakers; the marksman interval, record monument, additional enemy families, multiplayer controls, mobile builds and a broader GPU/CPU profile remain open.
