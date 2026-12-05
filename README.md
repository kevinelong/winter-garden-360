# Winter Garden 360

A holiday breakfast beneath a gilded glass vault, reconstructed in Blender from a single square photograph. The first camera holds the original composition. A second camera turns from the breakfast table past the courtyard windows, south entrance and fireside gallery, returning to the opening view in 36 seconds.

![Four frames from the finished pan, showing the breakfast table, garden windows, south entrance and fireside gallery](review/verified-pan.jpg)

**[Download the finished film (MP4, 36 seconds)](outputs/Winter-Garden-360.mp4?raw=true)** · **[Download the editable Blender scene](outputs/Winter-Garden-360.blend?raw=true)**

## Results

| Milestone | Editable scene | Render |
| --- | --- | --- |
| Breakfast portrait and glass conservatory | [Original scene](outputs/Winter-Garden.blend?raw=true) | [960 × 960 still](outputs/Winter-Garden.png) |
| Chandeliers, gallery lamps and Christmas decorations | [Holiday scene](outputs/Winter-Garden-Holiday.blend?raw=true) | [1920 × 1920 still](outputs/Winter-Garden-Holiday.png) |
| Completed salon and animated camera | [Full room](outputs/Winter-Garden-360.blend?raw=true) | [1440 × 1440 film at 30 fps](outputs/Winter-Garden-360.mp4?raw=true) |

[View the eight camera headings](review/turn-views-design.jpg) · [Download the 9216 × 2304 panoramic render used to make the film](work/turn-master.png?raw=true)

## Project notes

- [Reconstructing the photograph](notes/reconstruction.md) covers camera matching, the portrait, stemware and architectural finishes.
- [Lighting and Christmas decorations](notes/holiday.md) follows the three fixture designs, the two fir trees and the basket on the breakfast table.
- [Finishing the room and making the loop](notes/animation.md) describes the inferred architecture, camera path, panorama and edit points.
- [Rebuilding and rendering](notes/rendering.md) gives the Blender and Python commands for the scenes, stills and MP4.
- [Verification results](notes/verification.md) records the enclosure test, camera checks, render seams and measured transition at the film loop. [Output checksums](notes/SHA256SUMS.txt) identify the archived results.

## Open the scene

Open the full-room file in Blender 5.2.2 LTS. Its five image textures are packed. Play frames 1–1080 to follow the pan, or select the original still camera to inspect the matched composition. The Blender files contain editable lights, furnishings and architectural meshes. The people use textured relief surfaces built for the table-height viewpoint.

The [production scripts and source assets](work/) are included for anyone who wants to change the reconstruction or render it again.
