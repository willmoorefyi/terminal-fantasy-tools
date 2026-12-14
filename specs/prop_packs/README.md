# ChatGPT town-prop sheets: Onrac and Gaia (31 props, 6 sheets)

Use one chat per town (or your existing chat, one town after the other).

1. Opener: attach both images in `_shared_onrac/` and paste `_shared_onrac/opener_prompt.txt`.
2. For each Onrac pack (`onrac_small`, `onrac_large`, `onrac_mixed`): attach `current_props_<pack>.png`, paste `prompt.txt`.
   Save the render as `<pack>/render.png`.
3. Repeat with `_shared_gaia/` and `gaia_small`, `gaia_tall`, `gaia_wide`.

`prompt_new_chat.txt` is the stand-alone version (attach the two shared images + the pack image) if a chat drifts.
`layout.json` is the importer's contract: the props in reading order. A sheet with a merged, missing or extra prop
is caught at import; re-roll only that sheet.

| Pack | Props |
|---|---|
| onrac_small (4x2) | crab pots, rope coil, anchor, buoys, tar kettle, bollard, fish basket, kelp barrel |
| onrac_large (2x2) | net drying frame, whalebone arch, fish stall, sea shrine |
| onrac_mixed (1x4) | cod rack, mermaid figurehead, oar rack, upturned rowboat |
| gaia_small (4x2) | cairn, heather planter, skeps, fleece basket, spinning wheel, rope coil, millstone, herb bed |
| gaia_tall (1x4) | wind chimes, rooster vane, windsock, barometer |
| gaia_wide (3x1) | dry-stone wall, sheep trough, prayer-flag line |
