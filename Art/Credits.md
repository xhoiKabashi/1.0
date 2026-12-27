# District art and production

The terrain, fortress, props and characters are real-time 3D geometry built for this project. The realism experiment adds photographed materials from [Poly Haven](https://polyhaven.com/license), licensed under CC0. No AI image backgrounds are used.

## Realism sources

- [castle wall slates](https://polyhaven.com/a/castle_wall_slates)
- [forest ground 04](https://polyhaven.com/a/forest_ground_04)
- [rock face](https://polyhaven.com/a/rock_face)
- [rocky terrain 02](https://polyhaven.com/a/rocky_terrain_02)
- [rocky trail](https://polyhaven.com/a/rocky_trail)
- [rough plaster broken](https://polyhaven.com/a/rough_plaster_broken)
- [rusty metal 02](https://polyhaven.com/a/rusty_metal_02)
- [weathered brown planks](https://polyhaven.com/a/weathered_brown_planks)
- [kloofendal 48d partly cloudy puresky](https://polyhaven.com/a/kloofendal_48d_partly_cloudy_puresky)

The JPG maps in Assets/StreamingAssets/Materials are 1K diffuse scans. Art/clouds.hdr is the 2K panorama. Run `blender -b -P Art/Sky.py` to tone-map it for the sky layer. Weathering.cs derives fine shading and normal maps from luminance differences, places the textures on the geometry and adds mist and torch glow. The overlays are shaded by Scan.shader against the same sun and shadows as the base geometry; a script-only preview falls back to an unlit transparent pass.

## Models

- Legends.blend holds the current army, Skënderbeu, standard, gate embellishments and plants. Eagle.py builds Skënderbeu's articulated armor, sword, round eagle shield, face and cape. The shield's eagle is the one on the Albanian flag (see Third-party resources). Legends.py exports this original geometry to Legends.bytes. ArtDirection.cs builds the alpine skyline and grades the world at runtime.
- District.blend holds the pass, planted hills, rock groups, rail fences, barrels, supply crates, stonework, terraces, arched gate, banners, town, keep, trees and mountain ranges.
- District.py is the procedural construction source. Nature.py sculpts its rocks, bushes, firs, grass and flowers; all of it is original geometry. ExportDistrict.py reads visible render meshes, triangulates them, samples corner occlusion against Blender's scene geometry and writes mesh, pigment and path data.
- Cavalry.blend contains the ivory, bay and dark horses, separately articulated legs, plumed riders, eagle shields, capes, lances and working gate leaves. Cavalry.py creates those meshes and exports their joint positions to Lancers.bytes. The game uses original geometry for the models and impact fragments. Hoofbeats and the horn are synthesized in the game.
- Foundry.blend holds the articulated soldiers, gate, field allies and equipment. Foundry.py builds the component meshes and writes their bind positions to Foundry.bytes.
- The editor view of the closed gate is an instance of the oak model copied into the district master. The dynamic gate replaces it at runtime. The four selectable crests are drawn by Hud.cs.
- Enamel.shader shades the geometry with per-vertex pigments, occlusion, sunlight, shadows, terrain variation, wind and height-dependent atmospheric haze. Scan.shader lights the photographed detail overlays with derived normals and roughness. Horizon.shader and Atmosphere.hlsl draw the sky with procedural noise. AudioLayer.cs synthesizes the cue bank and four-stem adaptive score at startup; no third-party audio is used.

## Gjergj Kastrioti · portrait references

The hero is an original 3D interpretation. The profile and grey beard draw on the [Uffizi portrait reproduction](https://commons.wikimedia.org/wiki/File:Gjergj_Kastrioti.jpg). The steel skull, six rosettes, riveted band and gilded goat draw on the [Kunsthistorisches Museum helmet](https://www.khm.at/en/artworks/skanderbeg-helm-371645). The crimson mantle and dark mail follow the supplied K3NART illustration. These images served as visual references only. The head, helmet, sabre and shield are original meshes. The costume and combat effects include artistic choices.

- **Body and cape:** reduced, separated and repainted by Art/Hero/Body.py and Paint.py from an AI-generated sculpt made with Hunyuan3D 2.0. Its community licence excludes the EU, the UK and South Korea. Check the terms before any commercial or public release. The raw sculpt stays in the ignored Art/Source folder.
- **Movement:** retargeted by Art/Hero/Rig.py from [Mixamo](https://www.mixamo.com) clips: Idle, Walk, Run, Sword And Shield Slash, Slash, Standing Melee Attack 360 Low, Attack and Impact. The game holds the converted motion only. Do not redistribute the original FBX files, which stay in Art/Source.

## Third-party resources

- [Noto Sans Bold](https://github.com/notofonts/noto-fonts/tree/main/hinted/ttf/NotoSans) by The Noto Project Authors. [SIL Open Font License](../Assets/Noto-LICENSE.txt).
- [Almendra Bold](https://github.com/google/fonts/tree/main/ofl/almendra) by Ana Sanfelippo. [SIL Open Font License](../Assets/Almendra-OFL.txt).
- The eagle on Skënderbeu's shield and breastplate, and on the eagle crest in the game's interface (Assets/Scripts/Emblem.cs), and on the banners of the castle, is taken from the Albanian flag in [flag-icons](https://github.com/lipis/flag-icons) 7.3.2 by Panayiotis Lipiridis. [MIT License](Flag/LICENSE). Art/Flag.py converts the drawing to polygons.
- Unity Universal 3D template profiles and engine components are covered by their respective Unity licenses. Keep both font licenses with the Windows package.
- Blender builds the source geometry. FFmpeg is used offline to encode the review clips and to upscale the 810×1440 native portrait captures to the 1080×1920 delivery pack.

## Isa Boletini and Adem Jashari

Isa's body and clothes are sculpted by Art/Hero/IsaSculpt.py and coloured by IsaPaint.py from a model sheet supplied by the project owner. The sheet stays in Art/Source. His idle reuses the converted Mixamo clip listed above. MarksmanRig.cs computes the walk he shares with Adem; Gunslinger.cs creates the drawing, aiming, recoil and spins. His revolvers are described below.

Adem's body, uniform and gear are made the same way by AdemSculpt.py and AdemPaint.py, from a second model sheet supplied by the project owner. His AK-47 is an original mesh modelled in Kalashnikov.py; no third-party model or texture is used. Rifleman.cs creates the carrying, aiming and recoil.

The Serbian crossbowman and his commander are made the same way by SerbSculpt.py and SerbPaint.py, from three pictures supplied by the project owner. The sheet made from them stays in Art/Source. The German soldier and the Ottoman, with their commanders, come from two more model sheets supplied by the project owner, through NaziSculpt.py, NaziPaint.py, OttomanSculpt.py and OttomanPaint.py; the emblems on the German sheet are painted over and all weapons are original meshes. The Greek hoplite, the Italian bersagliere and the Roman legionary, with their commanders, come from three further sheets of his, through the Sculpt and Paint scripts with their names. The Serb's crossbow, the commander's sword and the cape are original. They run, walk and stand with the converted Mixamo clips listed above; ArmsMan.cs creates the aiming and the sword strokes. The five UÇK soldiers follow a model sheet supplied by the project owner; their bodies, clothes, faces, gear and AK-47 are original, made by UckSculpt.py and UckPaint.py, and the eagle on their badges is the flag eagle listed above. The three defenders are made by Defenders.py from the same Serbian body; their clothes, headgear, bows and muskets are original, and the eagle on their chests is the flag eagle listed above.

Original procedural meshes, animation, effects and synthesized sound for this game. Art/Marksmen.py adapts the project’s existing face topology and uses three user-supplied photographs as visual references. The photographs are not bundled. Secondary visual checks included the [1914 Dutch Military Mission photograph](https://commons.wikimedia.org/wiki/File:Isa_Boletini,_Dutch_Military_Mission_(1914).jpg), [Jashari’s field portrait](https://en.wikipedia.org/wiki/Adem_Jashari) and [the Krujë museum photograph reported by ObserverKult](https://observerkult.com/publikohet-fotografia-e-vecante-e-komandantit-adem-jashari-ne-muzeun-e-kruje/). The paired revolvers and the special moves are gameplay choices. The earlier bodies and the belt-fed machine gun from Art/Marksmen.py are no longer shown in the game.
