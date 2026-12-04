# Dragon City Quest

A 3D dragon-life adventure built by the Bethea family. Pick a dragon, go to school, make friends,
help people, drive cars, find rare animals, adopt pets, take rides, and play together online.

**Current version: 49** (big cartoon eyes and bigger heads on the animals; legs grow out of the body since v48; smooth animals since v47; smooth people since v46; softer lighting since v45; smooth dragons since v44)

![Before and after the smooth dragons](blender-source/smooth-dragon/before-after.png)

## What's in here

| Path | What it is |
| --- | --- |
| `dragon-city-quest.html` | The whole game in one file. |
| `blender-source/fox.py`, `fox_game.glb` | Blender script and 3D model for the fox (already built into the game). |
| `blender-source/smooth-dragon/` | How the v44 smooth dragons are made (see below). |
| `blender-source/smooth-people/` | How the v46 smooth people are made (see below). |
| `blender-source/smooth-animals/` | The v47 animal converter (see below). |
| `tools/patch_lighting.py` | The v45 lighting change. |

## Play it

- **Right away:** double-click `dragon-city-quest.html`. It opens in Chrome, Safari or Edge.
  It needs internet to load the 3D engine (three.js r128) and fonts.
- **Play together:** "Play together" only works when the game is published on claude.ai as an
  artifact with the `room` capability turned on. Opened as a plain file, it plays single-player.
- Saved progress is stored per browser, so a new computer starts fresh.

## Changing the game with Claude

- Give Claude the artifact link (or this repo) so it updates the same game instead of making a new one.
- The file is large (~1.7 MB). Ask for changes to be added as new code near the end
  (before the line `let last=performance.now();`) rather than rewriting the whole file.
- Commit each new version here so the history keeps every version.

## The smooth dragons (v44)

The game still builds each dragon from invisible "joints" (body, neck, head, jaw, four legs with knees,
wings and ten tail pieces) so all the old animations keep working. Version 44 covers those joints with one
smooth skin made in Blender that bends with them. Eyes, horns, spikes, hats and outfits are unchanged.

To remake or change the dragon shape:

1. `build_smooth_dragon.py`: run in Blender (Scripting tab, or `python3` with the `bpy` package).
   Builds the body, legs, neck, head and tail as one fused, smoothed mesh plus the wings, and writes
   `smooth_dragon_mesh.json`. Set `OUT_DIR` first to choose where it goes.
2. `rig.py`: `python3 rig.py smooth_dragon_mesh.json dragon_data.json` works out how much each joint
   moves each part of the skin, the scale texture layout and the belly bib.
3. `patch_dragon.py`: `python3 patch_dragon.py <v43 game html> dragon_data.json <new game html>`
   puts the new skin into a v43 game file. For an already-patched game, replace the
   `SMOOTH_DATA` value in the HTML with the new `dragon_data.json` instead.

`smooth-dragon.glb` is the same dragon model for viewing in Blender, Unreal or any 3D app.
To switch back to the old blocky dragons, set `const SMOOTH_ON=false;` in the game file.

## The smooth people (v46)

![Before and after the smooth people](blender-source/smooth-people/before-after.png)

People work the same way as the dragons: the game's hip, knee, shoulder and elbow joints still move them,
and one smooth body (head, neck, torso, arms, legs, shoes) bends with those joints. All people share one body
shape; each person's shirt, pants, dress, shorts, sleeves, shoes and skin are painted on as colors, with crisp
edges at the collar, belt, hems, sleeves and shoes. Faces, hair, beards, glasses, hats, belts and jacket details
are unchanged. Heads are a little bigger for a cuter look.

Steps: `build_smooth_person.py` (Blender) → `rig_person.py smooth_person_mesh.json person_data.json` →
`patch_person.py <v45 game html> person_data.json <new game html>`.
To switch back to the old people, set `const SMOOTH_PEOPLE=false;` in the game file.

## The smooth animals (v47, reworked in v48)

![Before and after the pets](blender-source/smooth-animals/before-after.png)

All 18 animals (deer, golden deer, bunny, fox/puppy, sheep, panda, tiger/kitty, unicorn, turtle, bird, owl,
phoenix, whale, dolphin, cow, pig, chicken, horse/pony) go through one converter instead of being sculpted
by hand:

0. `prep_source.py <v46 game html> <edited html> <export test html>` makes small edits to the game's own animal
   code first: big cartoon eyes (white eyeball, big pupil, shine) on every animal, bigger heads (horse and
   unicorn 1.5x, deer 1.35x, others a little), and manes and tails kept as separate hair.
1. `export_animals.js` builds each animal in the game (in a headless browser) and saves its round body
   pieces, their colors and which joint (legs, head, wings) each piece belongs to. Since v48 each leg is
   rebuilt like the dragons' legs: a thigh or shoulder bulge that melts into the body, a leg that tapers
   from thick to slim, and a soft paw or hoof (not the turtle or chicken). Manes and tails stay separate hair.
2. `fuse_animals.py` (Blender) fuses each animal's pieces into one smooth skin.
3. `rig_animals.py` paints each skin point with the color of the top-most old piece (so spots and patches
   carry over), paints the tiger's stripes as crisp bands, and works out the joint weights.
4. `patch_animals.py <edited html from step 0> animal_data.json classify.js <new game html>` puts it in the game.
   `classify.js` is the rule (shared by the export and the game) for which pieces get fused; eyes, noses,
   ears, horns, antlers and beaks stay as they were.

To switch back to the old animals, set `const SMOOTH_ANIMALS=false;` in the game file.

![Big eyes and bigger heads](blender-source/smooth-animals/eyes-and-heads.png)
