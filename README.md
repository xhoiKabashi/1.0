# Mbro Krujën · Realism experiment

Run **Realms/MbroKrujen.exe** or extract **MbroKrujen-Realism.zip** and launch the executable inside. Keep all adjacent files. The original color version remains in the 1.0 folder at the Git tag `color-edition`. Both previews share local Unity preferences, including your name and high score.

[Compare five scenes offline](Review/Color-vs-Realism.html) · [Watch the experimental build](Review/MbroKrujen.mp4)

This branch tests weathered materials, more detailed faces, beards and armor, leafy trees, a photographed sky, torchlight and atmospheric depth. Its characters still have stylized proportions and rigid joints. The experimental player uses the original Unity lighting shader and an extra texture layer. It has no full PBR or cinematic depth-of-field pass. See [credits](Art/Credits.md) for asset sources. 

## Skënderbeu

Press Enter to play. **F8** summons Skënderbeu for 20 seconds without adding points. Use **F9** to follow him and F9 again to return. The automatic unlock at 45,000 points uses this same model. The hero stands at the gate until he finds an enemy, then runs to intercept the leading attacker. His sweeping sword attack can hit several opponents.

[Skënderbeu in battle](Review/Skenderbeu.mp4) · [Close-up](Review/Skenderbeu.png)

The game applies the final lighting, mountain mesh, tree placement and material colors at runtime. Use Play mode to see them.

## Kalorësia

Press Enter to start a match. Let enemies advance for about five seconds, then press **F6** to send five lancers through the gate without adding points. The normal reward triggers automatically at 2,500 points and again at each Kalorësia milestone. Multiple earned charges queue in order. Press **F7** during the charge to follow the captain in slow motion. Press F7 again to return to the defense view.

The captain leads on an ivory mount. Two pairs on bay and dark horses cover the flanks. Each rider can hit each opponent once and deals 720 times the current damage multiplier plus 12% of the opponent's maximum health, reduced to 2.5% for commanders. Survivors are pushed back. The score panel credits individual archers for their own shots. Cavalry damage belongs to the team.

[Charge clip](Review/Cavalry.mp4) · [Captain](Review/Ride209.png) · [Formation](Review/Ride284.png)

## Inspect the scene

Press **F5** on the opening screen or during a match. Drag to orbit or pitch the camera and scroll to change distance. Press F5 again to return. Combat is suspended during inspection.

[Front view](Review/Citadel.png) · [Gatehouse close-up](Review/Gatehouse.png) · [Opening menu](Review/Start.png) · [Road bend](Review/Bend.png) · [Battle](Review/Battle.png) · [Masks](Review/Masks.png) · [Pause](Review/Pause.png) · [Low health](Review/Danger.png) · [Gameplay clip](Review/MbroKrujen.mp4)

## Play

Choose one of four crests, edit your name, then select **Fillo mbrojtjen** or press Enter. Hold Space or hold the wall to fire a volley every 0.8 seconds. Escape pauses. M toggles audio. At zero gate health, order ten volleys within 45 seconds to recover once. A second collapse ends the match. Results last five seconds.

The HUD is in Albanian. Jeta e portës shows gate health, Sulmi the wave, Armiq the remaining enemies including queued units, Rekordi the best wave, Mbrojtësit the leaders by effective damage, and Pikë progress toward the next team reward.

The combat panel occupies x 20–704 and y 190–480 in the 1080 × 1920 design. The temporary notice ends at y 540. The top strip, right panel, side gutters and lower action areas remain clear of essential HUD controls. F1 shows these boundaries.

The solo preview occupies 42 of the 96 sockets with one local player and 41 simulated allies. Manual orders contribute 10 points times the scene's Credit Scale, currently 10 for testing. Set it to 1 for the reference rate. Every third wave includes a boss.

## Work in Unity

Open this directory in **Unity 6000.7.1f1** with Universal RP **17.7.0** and Windows build support. Load **Assets/Kruje.unity**. Expand District for the individual terrain, wall, vegetation, ridge, banner and town meshes. They are present in edit mode. The preview gate is an EditorOnly object. Play mode replaces it with a responsive oak gate and populates the units. Use a 9:16 Game view.

**Kruje → Build Windows** builds the saved scene into Windows. The batch entry point is Forge.Windows. The separate Forge.AssembleAndBuild command regenerates the scene hierarchy from the import and overwrites scene edits. Reserve it for a full reconstruction.

- **Assets/Scripts/ArtDirection.cs** controls the atmospheric color grade, mountain ridges, vegetation, stone weathering and cavalry pigments.
- **Assets/Scripts/Cavalry.cs** animates the lancers, steers the formation, resolves collisions and controls the follow camera.
- **Assets/Scripts/Valley.cs** contains the camera, road sampling, mesh loading and character poses.
- **Assets/Scripts/Siege.cs** contains the simulation, camera controls, scoring, progression, sound cues and tests.
- **Assets/Scripts/BattleHud.cs** defines the battle layout, safe-zone checks, heraldic badges and health and reward bars.
- **Assets/Scripts/Hud.cs** draws the heraldic crests, controls and impact feedback.
- **Assets/Editor/DistrictImporter.cs** converts the Blender export into imported Unity meshes. The scene uses stable mesh names as asset identifiers.

## Work in Blender

Open **Art/District.blend** in Blender 5.2.3. The landscape and architecture use a corner color layer called Pigment. The road follows a distance attribute called Road on the hillside mesh. Edit the meshes, keep those attributes, save and re-export from this project root with `blender -b Art/District.blend -P Art/ExportDistrict.py`. Apply new modifiers before exporting. Unity reimports Assets/District.fort on refresh. Drag any newly added mesh objects into the scene from the imported asset.

**Art/Legends.blend** contains the new soldiers, Skënderbeu, the enemy standard, fir trees, undergrowth and carved gate details. Run `blender -b -P Art/Legends.py` to regenerate this file and Assets/Resources/Legends.bytes from the script. This overwrites manual changes to that Blender file.

**Art/Cavalry.blend** holds the articulated horses, riders, shields, lances, and hinged gate. Modify the procedural source **Art/Cavalry.py** and run `blender -b -P Art/Cavalry.py` here to regenerate the master and Assets/Resources/Lancers.bytes. This replaces manual edits to Cavalry.blend.

**Art/Foundry.blend** contains the characters and equipment. The construction scripts are editable sources. Running `blender -b -P Art/Foundry.py` followed by `blender -b -P Art/District.py` recreates **both** Blender masters and exports, overwriting hand edits. See [art and dependency notes](Art/Credits.md).

## Windows player update

The Realms preview uses the existing Unity Mono player and scene. The Unity Editor reported no active license for a fresh build on this machine. UpdatePlayer.ps1 builds Assembly-CSharp.dll from the project's C# files against the existing player libraries and copies the Materials folder, Lancers.bytes and Legends.bytes into Realms/MbroKrujen_Data/StreamingAssets. Close the game before using it. This script updates scripts, materials and the two mesh libraries. Use a full editor build to change scenes or shaders. The player uses the bundled Sprites/Default shader with a procedural dust texture. A full editor build loads the same meshes through Resources and uses Plume.shader.

## Review and current limits

F1 displays frame masks and sockets. F2 awards 2,500 points, F3 forces a collapse and F4 clears the wave during combat. The build checks 14 road samples, 96 socket projections, frame fitting on five sample rectangles, damage and two later rewards. The Windows player supports scripted recovery, restart, charge, boss, queue and reset checks with `-smoke`.

For a new capture run the local Windows executable visibly with `-showcase -screen-fullscreen 0 -screen-width 720 -screen-height 1280 -force-d3d11` and let it return to the menu. The review directory receives 450 frames, several stills and the mask reference. Install imageio-ffmpeg under Library/CaptureTools and run Review/Encode.ps1. Use `-ride` and `-kastrioti` instead of `-showcase` in separate runs for close-up frames before encoding. The review clips are silent. All playback assets are local.

This preview targets Windows. Characters use rigid joints, stylized materials and a dedicated Skënderbeu sword animation. The marksman interval, record monument, additional enemy families, multiplayer controls, mobile builds and hardware performance tests remain open.
