# Adding a class to the field walk-sheet packs

One entry per class in `assets-src/gen/class_field_packs.yaml` (and one for its partner):

```yaml
myclass:
  name: Myclass                 # display name in the prompt
  tier: base                    # base | enhanced
  partner: myclass_plus         # the other class of the pair; it must name this one back, with the other tier
  battle_sheet: ~/personal/terminal-fantasy-wip/renders/heroes/myclass_sprite_sheet.png   # ~ expanded; relative = from assets-src/gen
  row: 0                        # 0 = base, 1 = enhanced
  cell: [80, 80]                # battle cell size (an oversize sheet: e.g. [160, 144])
  body_box: null                # [x0, y0, x1, y1] inside the cell (exclusive end) for an oversize sheet, else null
  poses: [ready, victory]       # ready attack cast hurt down victory kneel
  weapon_view: null             # a pose whose whole cell is also shown (a long weapon), else null
  stand_in: warrior             # a hero with an approved 3 x 3 field sheet: the pose / grid reference
  look: >-
    who the character is, as it reads at field size (build, hair, face, outfit, colours, gear)
  carry: >-
    how the weapon / shield is carried while walking; inside the 48 x 96 cell and touching the body
```

Then `python3 -I assets-src/gen/class_field_pack.py myclass myclass_plus`. `prompt_template.txt` here is the template
the prompts are filled from (placeholders in braces).
