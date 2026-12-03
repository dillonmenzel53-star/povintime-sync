# PovInTime — standing production rules (every part, every disaster)

## Rendering
- Render on Dillon's RTX PC (RTX 2060, Blender 5.1.2 x64), EEVEE or Cycles on the GPU. Project folder: Videos\PovInTime.
- Claude has standing permission to take over the PC and click things itself.

## Zero glitches
- The POV camera never goes into or through walls, furniture, vehicles or people. Run the automated collision check before every render.
- No flickering or z-fighting lines or textures: no coplanar faces, keep decals at least 1 cm proud, use a sane near/far clip.
- Nothing clips through characters (hugs, handoffs, crowds passing the camera).
- Held objects (drawings, phones, mugs, tools) sit in front of the fingers and never jitter or pop.
- Nothing pops or teleports: pedestrians, traffic, smoke, debris all move continuously.

## Frames
- No pink or placeholder colour and no empty or unfilled background in any frame. The compositor scans every frame before delivery.
- The sky always has detail: a real sky, sun and clouds.
- Cities look dense and never just end: blocks to the horizon, rivers and skylines, parked cars, crosswalks, street furniture.

## People and story
- Crowds react realistically: real panic at the disaster site (running, looking back, hands on heads, shouting).
- Responders move with urgency.
- Characters look as realistic as the pipeline allows, with lip movement, blinking and natural walk/run cycles.
- Deaths are implied respectfully, never shown. No graphic injury. For 9/11: no jumpers, no bodies, no attackers or aircraft on screen.
- Every fact card is sourced (official reports or established reporting), and anything unsure gets flagged instead of invented.

## Sound and text
- Every part has a music score that builds tension and makes it intensely thrilling, ducked under the dialogue.
- Voices are natural and adult-pitched, never squeaky.
- Every spoken line gets a caption with a colour-coded speaker label.
- Keep the established on-screen text style: Poppins captions with a black stroke, tagged fact cards, black time/location cards and the vote card.

## Pacing and energy (added 2026-11-29)
- Never dry: open cold on a few seconds of the disaster, then jump back ("X hours earlier").
- Tight pacing: short calm section, minimal gaps between lines, quick cuts, a hard hit at the big moment.
- Voices are energetic and emotional (punchy lines, shouting when it's scary), never flat.
- The viewer must always know what is happening: label the threat on screen (e.g. the volcano), big time stamps, short situation labels.
- Every shot has a full, busy background: props, people, life everywhere.
- Fast pace (added 2026-11-29, later): calm sections play about 1.6x faster than real time, dialogue runs nearly back to back (about 0.1 s gaps), voices are generated fast and energetic, and talking characters gesture with their hands and heads. No section drags.
- Fact cards are compact: a small tag, a short headline and one or two body lines, no bigger than about a third of the safe zone.

## Safe zone for text (added 2026-11-29)
- Feeds and grids (YouTube, Instagram) crop vertical video to roughly its middle, and the like/comment buttons cover the right edge.
- ALL on-screen text (captions, speaker tags, fact cards, labels, time stamps, vote and memorial cards) stays inside x 60–930, y 500–1400 of the 1080x1920 frame.
- The compositor checks every frame automatically; nothing ships with text outside the safe zone.

## Structure
- 3 parts per disaster: Part 1 builds attachment and ends on a vote, Part 2 is the build-up and crisis, Part 3 is the longer finale (about 1:30–1:35).
- ALL THREE PARTS ARE MADE AT THE SAME TIME (added 2026-12-03): write, voice, build, check and render Parts 1-3 of a disaster together so there are no delays between episodes. The Part 1/2 end-screen votes are posed, and the next part follows the more dramatic, historically grounded option.

## 3D toon style (Chernobyl onward, added 2026-12)
- Real 3D in Blender (not 2D): low-poly cel/toon look = EEVEE + Shader-to-RGB 3-step light ramp x base colour, plus black inverted-hull outlines (Solidify, flipped normals, backface-culled black material). View transform 'Standard'.
- First-person camera with the viewer's own arms in blue knit sleeves at the bottom corners; arms rest on what you touch (sill, table, handlebars, door handle).
- Skin is shaded flat (even tone, no toon shadow band): the ramp breaks round low-poly faces into blotchy patches.
- SKY MUST BE DARKER (added 2026-12-03): night skies deep navy/near black with stars; day skies a deeper, more saturated blue; keep detail (stars, clouds) but never a pale, washed-out sky.
- MOVEMENT (added 2026-12-03): nothing stands still. Characters walk, pace, react and gesture (walk cycles driven by their paths); the camera has a strong handheld sway, eyes that never sit still, quick glances between people and events, standing up/leaning/whipping round; every fast head turn gets a short motion blur in compositing. Busy backgrounds with moving people and traffic.
- Every scene file is checked before rendering: camera collision check = 0 problems, then 4-7 EEVEE test stills on the RTX PC, then the full render.
- After copying a file to the PC, re-read it from the PC and compare (byte-for-byte) before starting a render: a too-fast copy once delivered a stale file.
