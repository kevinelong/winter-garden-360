# Verification results

The production files were checked in Blender 5.2.2 LTS. The final scene was reopened from the repository copy and the enclosure and camera checks were repeated.

| Milestone | Recorded checks |
| --- | --- |
| Original composition | 122 scene objects, 105 mesh objects, three packed images and a 960 × 960 rendered still |
| Holiday revision | 597 scene objects, three packed images and a 1920 × 1920 rendered still. All 12 fixture assemblies contain visible geometry and a light. Both firs have more than 1500 instanced shoots. |
| Complete room | 845 scene objects and five packed images. All 16,020 sampled directions from the pan camera intersected the architectural shell within 80 m. |
| Camera closure | The optical centre stayed fixed at sampled frames. The largest absolute difference between a sampled rotation matrix element and its calculated value was 0.000000414. Frame 1081 matched the pose at frame 1. |
| Panorama stitch | Eight overlapping sectors produced a 9216 × 2304 image. The largest mean absolute colour difference across a blurred overlap was 0.00346 on a 0–1 scale. |
| Encoded film | 1440 × 1440, 1080 frames, 30 fps, 36 seconds, H.264, silent. Eight headings matched the design survey within the production comparison tolerance. |

## What happens at the loop point

The measurement below averages the absolute difference across decoded 8-bit colour channels. The last-to-first transition falls between the neighbouring values. The room continues moving across the cut at the same apparent speed, and the first frame appears only once per cycle.

| Blender frame transition | Mean channel difference |
| --- | ---: |
| 1078 → 1079 | 21.120 |
| 1079 → 1080 | 21.168 |
| **1080 → 1** | **21.306** |
| 1 → 2 | 21.393 |
| 2 → 3 | 21.337 |

These tests measure the enclosure from the intended seat, the camera transform and the delivered video. The inferred south and side elevations have no corresponding photographic ground truth.

[Scene checks](../work/turn_check.py) · [Sector comparison](../work/turn_stitch.py) · [Video and loop checks](../work/turn_encode.py) · [Output checksums](SHA256SUMS.txt) · [Project index](../README.md)
