"""Bake the licensed HDR environment to a runtime LDR panorama with AgX."""
import bpy
from pathlib import Path
root=Path(__file__).resolve().parents[1]
scene=bpy.context.scene
scene.view_settings.view_transform='AgX'
scene.view_settings.look='AgX - Medium High Contrast'
scene.view_settings.exposure=-1
scene.render.image_settings.file_format='JPEG'
scene.render.image_settings.quality=96
image=bpy.data.images.load(str(root/'Art/clouds.hdr'))
image.save_render(str(root/'Assets/StreamingAssets/Materials/sky.jpg'), scene=scene)
