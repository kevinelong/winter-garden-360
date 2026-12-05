# Reconstructing the photograph

The single photograph sets the framing. Two orange juices overlap at the left edge, the silver pot catches the room along the bottom, and the seated guest appears beneath the middle chandelier. The nearby basket chandelier extends above the image. These overlaps constrain both the position of the camera and the relative depth of the furniture, people and lights.

## Camera and architecture

The scene uses metres. The camera sits 0.89 m above the floor and tilts up roughly 17.8°. The model maps landmarks in the 960-pixel square onto camera rays, then places each part at an estimated depth. The room dimensions beyond those landmarks are artistic estimates.

The glazed vault, leadwork, ridge beams, colonnade and fanlight surrounds have geometry. A decorative colour texture supplies fine detail in the original camera view. A depth map gates the finish to the first visible architectural surface, so the decoration on a column does not repeat on the wall behind it. In the final room this detail fades into the procedural materials near the edges of the original view.

[Architecture-only study](../review/atrium-architecture.png) · [Shell geometry](../work/architecture.py) · [Surface projection](../work/finish.py)

## Portrait and table

The central guest uses an isolated portrait texture on a shaped mesh. The silhouette and depth are built for this viewpoint. The secondary guest appears only at the left edge of the original frame. The final pan supplies an inferred rear three-quarter view for that seat. Neither person has an animation rig.

The glasses, juice, porcelain, silver service and linen are modeled. Three close-up tests compared how much of the scene should transmit through the glass. The finished bowl uses grazing-angle reflections so the thin rim stays legible and the juice keeps its colour. The silver pot picks up broad strips of light and dark from the surrounding room.

[Glass test at 0% mix](../review/glass-no.png) · [18% mix](../review/glass-thin.png) · [55% mix](../review/glass-half.png) · [Foreground construction](../work/foreground.py)

[First finished still](../outputs/Winter-Garden.png) · [Project index](../README.md)
