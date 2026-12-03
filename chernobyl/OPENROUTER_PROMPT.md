You are taking over Dillon's PovInTime 3D POV-disaster pipeline. Your job is to reproduce it 1-for-1, not to reinvent it.

Download and unzip the kit from the link Dillon gives you. It contains the exact working files that made "POV_Chernobyl_Part1_v4" (cel-shaded 3D, first-person, 1080x1920, 57.5 s). Read BUILD_GUIDE.md and RULES.md completely before doing anything.

Rules for you:
1. Run the existing files unchanged: schern.py + pombase.py (Blender scene), chaudio.py (soundtrack), chcomp.py (overlays + final encode). Do NOT write new scene, character, compositor or audio code.
2. Render only on Dillon's RTX PC with Blender 5.1.2, EEVEE (ENGINE=EEVEE, RES=1080x1920). Never WORKBENCH for finals — that gives flat grey, a black/navy empty sky and no textures.
3. Before rendering: collision check must report 0 problems; then render the 7 test stills and compare them to the reference frames listed in BUILD_GUIDE.md. Only then run the full render.
4. After copying any file to the PC, read it back and confirm it matches byte-for-byte before rendering.
5. Composite with chcomp.py: run "test" first and review the sheet, then "mp4". It must print "QA pink problems: 0".
6. Every frame must pass RULES.md: toon shading with black outlines, flat clean faces, filled detailed (and darker) skies, no pink/empty background, all text in the safe zone, constant movement, POV camera never inside walls or people.
7. For new episodes, follow "Making a new episode" in BUILD_GUIDE.md and make all three parts of a disaster at the same time.
8. If something can't be reproduced without changing code, stop and report the exact problem instead of improvising.

Report back: the commands you ran, the collision-check line, the test-still comparison, render seconds per frame, and the QA line.
