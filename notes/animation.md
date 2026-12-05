# Finishing the room and making the loop

## Beyond the photograph

The photograph establishes one end of the conservatory. The rest of the pan is an interpretation of the same room. The south vault meets the side coves at the hips, the glass ribs continue through the new bays, and a glazed entrance closes the long axis. The side views reveal garden windows looking onto an illustrated winter courtyard, and a green marble fireplace with a reflective oval overmantel. Herringbone parquet, dressed tables, velvet chairs and potted palms carry the dining room through the turn. The breakfast table also needed a finished skirt, legs and a reverse side once the camera could see past its original crop.

[Room extension](../work/turn_room.py) · [Joinery, parquet and fireplace](../work/turn_fittings.py) · [Salon furnishings](../work/turn_saloon.py) · [Finishing passes](../work/turn_polish.py)

## A turn from one seat

The optical centre stays fixed at the breakfast table. The camera pans 10° each second and varies its pitch smoothly to bring the room and furnishings into view. The scene has four timeline markers.

| Elapsed time | Blender frame | Heading | View |
| --- | ---: | ---: | --- |
| 0 s | 1 | 0° | Breakfast table |
| 9 s | 271 | 90° | Garden windows |
| 18 s | 541 | 180° | South entrance |
| 27 s | 811 | 270° | Fireside gallery |

Frame 1081 returns to the opening orientation and pitch. Rendering ends at frame 1080, leaving one normal frame step into the next playback. Yaw is linear. The pitch curve uses matched endpoint slopes so the camera also tilts smoothly across the loop.

[Pitch function](../work/turn_motion.py) · [Four frames from the encoded film](../review/verified-pan.jpg)

## Rendering the film

With a stationary optical centre and a still room, one panorama contains the rays needed for every heading. The production render used Cycles to capture eight overlapping sectors after a single high-resolution pass failed. Each sector covers 45° plus 64 pixels of padding on each side. Adjacent sectors are compared in the shared area and feathered into a 9216 × 2304 master, wrapping the last sector back onto the first.

The master covers all longitudes and latitudes from −25° to +65°, enough for the animated lens and pitch. The encoder extracts a square perspective view for each of the 1080 frames and writes a silent H.264 MP4. Edits that animate people, change the lighting over time or translate the camera require rendering the animation directly in Blender.

[Panoramic master](../work/turn-master.png?raw=true) · [Reference survey](../work/turn-design.png) · [Reproduction instructions](rendering.md) · [Project index](../README.md)
