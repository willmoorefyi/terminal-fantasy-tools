# ChatGPT airship views (all five frames: side, back, back turn, front turn, front)

1. Attach `airship_current.png` and `ship_style_reference.png`, paste `prompt.txt`.
2. Save the result in this folder (any name). It should be 768 x 128 with five airships, nose always to the right.

On import: the five views are cut by cell, snapped to one shared palette, outlined, and anchored by the centroid rule
(each view's visual centre sits where the side view's does, so the ship doesn't jump when it turns); the existing
gates check the centre (within 1 px), sizes (within 3 px of the targets), the shadow and a closed outline.
The Bedrock frames are archived first.
