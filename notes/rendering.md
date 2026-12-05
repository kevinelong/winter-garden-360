# Rebuilding and rendering

## Render from the saved scene

Open [Winter-Garden-360.blend](../outputs/Winter-Garden-360.blend?raw=true) in Blender 5.2.2 LTS. Frame 1 opens at the breakfast table. To render individual views, select a frame and press F12. To export the camera move, select an output path under Output Properties and use **Render → Render Animation**. The saved settings specify Cycles, 1440 × 1440, H.264 and 30 fps.

Direct animation rendering recalculates lighting for each frame. The archived MP4 was made by sampling one panoramic Cycles render from the same stationary camera centre. Its production path is below.

## Rebuild each milestone

The examples use PowerShell from the repository root, with Blender on the command path. If needed, replace `blender` with the full path to its executable. Run builds in a working copy because they write to the filenames in `outputs/`. Blender provides its own Python and NumPy for the scene scripts.

```powershell
$env:ATRIUM_WORK = (Resolve-Path ./work).Path
blender -b --python-exit-code 1 -P work/render.py
blender -b outputs/Winter-Garden.blend --python-exit-code 1 -P work/verify.py
blender -b outputs/Winter-Garden.blend --python-exit-code 1 -P work/holiday_revision.py
blender -b outputs/Winter-Garden-Holiday.blend --python-exit-code 1 -P work/holiday_check.py
blender -b outputs/Winter-Garden-Holiday.blend --python-exit-code 1 -P work/turn_room.py
blender -b outputs/Winter-Garden-360.blend --python-exit-code 1 -P work/turn_check.py
```

The first script builds the base scene and a draft preview. The two still verification scripts render the finished PNGs. The last check reopens the complete scene, tests the packed textures and camera motion, then casts rays through the architectural shell. The generators use the texture images and triangulation arrays included in [work](../work/). The glass study and portrait triangulation scripts are also archived there.

## Encode from the included panorama

The [panoramic master](../work/turn-master.png?raw=true) and [reference survey](../work/turn-design.png) let you encode the film without rendering the geometry again. The encoder runs in ordinary Python with OpenCV, NumPy, Pillow and imageio-ffmpeg. It checks the eight principal headings against the survey, writes a temporary H.264 file and checks the decoded loop before replacing the output MP4.

```powershell
python -m pip install numpy opencv-python pillow imageio-ffmpeg
python work/turn_encode.py
```

## Regenerate the panorama after editing the room

Use this sequence for a static room and a camera turning at the same optical centre. Regenerate both the survey and the master after changing the scene. The eight sectors each contain 128 pixels of overlap with the next one.

```powershell
$env:ATRIUM_WORK = (Resolve-Path ./work).Path
$env:ATRIUM_PASS = 'design'
blender -b outputs/Winter-Garden-360.blend --python-exit-code 1 -P work/turn_pano.py
if ($LASTEXITCODE -ne 0) { throw 'The design survey failed.' }
$env:ATRIUM_PASS = 'master'
foreach ($sector in 0..7) {
    $env:ATRIUM_SECTOR = [string]$sector
    blender -b outputs/Winter-Garden-360.blend --python-exit-code 1 -P work/turn_pano.py
    if ($LASTEXITCODE -ne 0) { throw "Render failed for sector $sector." }
}
python work/turn_stitch.py
if ($LASTEXITCODE -ne 0) { throw 'The panorama failed its overlap check.' }
python work/turn_encode.py
```

[Camera and render design](animation.md) · [Verification results](verification.md) · [Project index](../README.md)
