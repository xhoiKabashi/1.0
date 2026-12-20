# District art and production

The 3D edition uses the supplied design brief as its reference. There are no generated image backgrounds, portraits, sprite sheets, sky textures or projected photographs in the game. The separate Archive directory holds the retired preview.

## Models

- Legends.blend holds the current army, Skënderbeu, standard, gate embellishments and plants. Legends.py exports this original geometry to Legends.bytes. ArtDirection.cs builds the alpine skyline and grades the world at runtime.
- District.blend holds the pass, planted hills, rock groups, rail fences, barrels, supply crates, stonework, terraces, arched gate, banners, town, keep, trees and mountain ranges.
- District.py is the procedural construction source. ExportDistrict.py reads visible render meshes, triangulates them, samples corner occlusion against Blender's scene geometry and writes mesh, pigment and path data.
- Cavalry.blend contains the ivory, bay and dark horses, separately articulated legs, plumed riders, eagle shields, capes, lances and working gate leaves. Cavalry.py creates those meshes and exports their joint positions to Lancers.bytes. The game uses original geometry for the models and impact fragments. Hoofbeats and the horn are synthesized in the game.
- Foundry.blend holds the articulated soldiers, gate, field allies and equipment. Foundry.py builds the component meshes and writes their bind positions to Foundry.bytes.
- The editor view of the closed gate is an instance of the oak model copied into the district master. The dynamic gate replaces it at runtime. The four selectable crests are drawn by Hud.cs.
- Enamel.shader shades the geometry with per-vertex pigments, occlusion, sunlight, shadows, terrain variation, wind and height-dependent atmospheric haze. Horizon.shader and Atmosphere.hlsl draw the sky with procedural noise. Siege.cs synthesizes sound cues at startup.

## Third-party resources

- [Noto Sans Bold](https://github.com/notofonts/noto-fonts/tree/main/hinted/ttf/NotoSans) by The Noto Project Authors. [SIL Open Font License](../Assets/Noto-LICENSE.txt).
- [Almendra Bold](https://github.com/google/fonts/tree/main/ofl/almendra) by Ana Sanfelippo. [SIL Open Font License](../Assets/Almendra-OFL.txt).
- Unity Universal 3D template profiles and engine components are covered by their respective Unity licenses. Keep both font licenses with the Windows package.
- Blender builds the source geometry. FFmpeg is used offline to encode the review clip.
