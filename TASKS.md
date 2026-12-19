# Probation — Development Tasks

**Reviewed 17 December 2026.** Read [AGENTS.md](AGENTS.md) and [GAME_DESIGN.md](GAME_DESIGN.md) before work. Update this checklist and its log after each completed task. The backlog requires explicit user approval.

## Current milestone: Phases 2 through 5

Implemented for solo and trusted LAN testing. Physical controls, multi-PC latency, visual acceptance and final balance remain open.

### Verified implementation

- [x] **Student creation at launch.** Select gender, skin tone, hair and jacket. Turn the 3D preview and toggle portrait/full body. Enter by button or Enter key. Choices last for this run. First-person navigation starts at the selected residence. The local body appears when looking down. No persistence or multiplayer added.

- [x] Renamed the game to Probation in the preview, campus plan and current project documents.

- [x] **Fountain animation.** Eight tapered streams carry moving pressure variations and highlights. Each nearby landing produces foam, expanding rings and falling spray. The original basin and collision radius remain unchanged.

- [x] **Campus visibility and roof closure.** Both levels retain all seven buildings' doors, window bays and rooflines. The 605-unit cell switch previously substituted incomplete buildings. Closed pitched eaves and the vault underside, added the cafe awning underside and mounted a circular clock clear of the cornice. Projection and culling share 70� vertical FOV. The far plane remains 6000. Earlier benchmark figures predate this change.

- [x] **Modular architecture.** [main.py](main.py) is the sole game launcher. [world/campus.py](world/campus.py) assembles the map. Shared constants live in config.py. See the [source guide](README.md#source-guide) for world, entities, systems and graphics responsibilities.
- [x] Compare the [campus plan](campus_layout.svg) and preview image with BUILDINGS, ROUTES and draw_campus(). The later layout supersedes the initial grid in the design document. The gate and plaza lead between Cedar and Maple halls to the fountain and central academic building. Faculty offices and the cafeteria are west, the library and lake park east, the exam hall northwest and the sports ground northeast. The rear court links the two sides. No computer lab or Lab Disaster appears in the implementation.
- [x] Verify the coordinate system and preview controls. East is +X, north is +Y and elevation is +Z. The R key resets the camera on the gate porch at (0, -1200), facing north at eye height 25. Click captures the mouse, Esc releases it and R resets only the preview. Held WASD and mouse-look use Windows user32 via ctypes. These controls are temporary. There is no sprint or gameplay restart.
- [x] Verify hall_spawn() against both entrances. Current defaults are female at Cedar (-304, -849, 0) and male at Maple (304, -833, 0). Both positions are clear. These are now the starting positions after character selection.
- [x] Inspect the fountain. Eight near jets reduce to four at distance. The central column pulses, highlights move and nearby ripples expand. The idle callback requests redraws while water is visible. The basin now blocks movement at its outer rim.

### Verification evidence, 17 December 2026

- [x] **Startup and rendering.** An in-memory GLUT smoke test called the existing display function for eight frames at seven viewpoints, including three sides of the fountain. Two stationary frames had different timestamps. A separate headless comparison of water geometry 0.3 seconds apart found 1,183 changed vertices. These checks establish rendering and animation activity only.
- [x] **Routes.** A 10-unit grid search sampled paving, courts and the porch using bounded_step(). It reached within six units of a point 40 units in front of each of the seven doors while avoiding the fountain basin. This checks single-camera access to exterior approaches.
- [x] **Collision.** Headless checks blocked four approaches per building and three approaches per trunk across 81 trunks, including diagonals. Checked corner sliding, gate crossing, porch and perimeter stops. The original pass-through finding was resolved by the prop collision update. Whole-building bounds currently close all doors.
- [x] **Controls and tests.** Synthetic input exercised movement, rotation and R reset. Imports and map preparation passed. The initial review found no tests. The new collision suite is listed below.
- [x] **Graphics audit.** The package-aware checker scanned 42 Python files including tests. All 27 graphics calls matched the unchanged [template](3D_OpenGL_Intro.py). It handles direct calls, qualified names and simple import aliases. Dynamic resolution and faculty approval of Windows input remain outside the audit.

- [x] **Outdoor solid objects.** Added bounds for the fountain, 33 benches, 39 lamps, planter beds, tables, notice boards, deck rails, rocks, goal supports, fence, bleachers and pergola posts. Walkable surfaces and overhead structures remain clear.
- [x] **Regression checks.** All six tests in [tests/test_collision.py](tests/test_collision.py) passed via `python -B -m unittest discover -v`. Covered fast and diagonal approaches, slides, corners, solid objects and open passages. A fresh paved-route search reached all seven entrances with the new bounds. GLUT rendered four approach views. Physical input and visual appearance were not assessed.

- [x] **Curved seating.** All 33 benches use curved slats, backs and matching collision arcs. Seventeen use path tangents and curvature, four follow the fountain court, eight wrap around tables and four face into the study pergolas. Adjusted planters and a noticeboard for clearance. Sampled seating cleared nearby props and paths. All seven entrance approaches remained reachable.

- [x] **Lake and deck.** Camera collision follows the rendered shoreline. The deck remains accessible from land, with a stop at the tip and both side rails. Regression tests cover the shoreline, diagonal sliding, deck access and the return to land.
- [x] **Lamp and planting details.** Closed the lantern cap underside on all 39 detailed lamps and added tapered poles, frames and warm glass shading. Modelled flowers with stems, leaves, petals and centres. Replaced uniform shoreline cones with varied rounded stones. Six GLUT views rendered and a geometry check counted 39 downward-facing lamp caps. Visual acceptance remains open.

- [x] **Lake animation and trees.** Crossing waves, colour changes and moving highlights animate while stationary. Wave height fades to zero at the shoreline. All 81 tree positions retain trunk collision. Nearby trees have tapered trunks, branching crowns or tiered pine foliage. Distant geometry stays simpler. See [scenery tests](tests/test_scenery.py).

- [x] **Building and garden variation.** Academic corner towers, faculty roof terrace, vaulted exam hall, library pediment and arched windows, cafe chimney and gable, Cedar twin gables and Maple stepped balconies. Planters now combine four bloom palettes with small shrubs and grass tufts. Existing building footprints, planter bounds and paths are unchanged.
- [x] **Renderer optimization.** Reduced polygon splits, grouped ground decals, skipped hidden geometry, cached the last viewpoint and prepared static vertex arguments once. Kept 1000 x 800, 67-degree FOV, the 605-unit detail threshold and normal PyOpenGL diagnostics. All seven building views rendered. The [renderer tests](tests/test_rendering.py) cover gate visibility, ground order, animated water with cached geometry, roof profiles and planter bounds.

### Pan benchmark, 17 December 2026

Local Windows desktop, Python 3.14.0 and PyOpenGL 3.1.10. For each fixed camera position, three runs of six frames rotated by 1.7 degrees per frame. FPS is the reciprocal of the median run's mean frame time. These short GLUT rendering tests exclude startup and live player input.

| View | Before FPS | After FPS | After ms/frame |
|---|---:|---:|---:|
| Gate | 10.6 | 24.0 | 41.6 |
| Residence walk | 10.8 | 29.4 | 34.0 |
| Lake deck | 25.1 | 45.7 | 21.9 |
| Lake shore | 22.9 | 46.5 | 21.5 |
| Fountain | 13.4 | 35.8 | 27.9 |
| Cafe | 21.6 | 50.5 | 19.8 |
| Academic entrance | 41.0 | 144.9 | 6.9 |

### Remaining before milestone sign-off

- [ ] Visually inspect near and distant geometry, fountain overlap, stationary animation and frame pacing. CPU draw ordering substitutes for depth testing. Water uses its resting shape for sorting. The smoke test did not validate rendered pixels.
- [ ] Playtest held movement, mouse capture/release, wall sliding and route widths on the target PC. Check movement around closely spaced benches and tables. Multiplayer spacing has not been tested.
- [ ] Confirm permitted input handling with faculty. Check the 19 planned areas against the actual Lab 3 feature rubric when supplied.
- [x] User approved Phase 1 interiors including both residences.

### A. Building interiors and room layout

- [x] Connect all seven front doors, lifts and exits with E prompts.
- [x] Build six classrooms with desks, seats, boards and teaching areas.
- [x] Furnish six faculty offices. Attendance and assignment interactions remain future work.
- [x] Furnish two exam floors with desks, books and aisles.
- [x] Build library stacks, reading and quiet study areas, cafeteria seating and serving counter.
- [x] Furnish Nikunjo and Malancho with two bedrooms and a lounge per floor.
- [x] Use wall and furniture collision indoors and exterior bounds outdoors.
- [x] Check routes from both spawns to entrances and indoor routes to room targets and back.

## Approved gameplay phases

### B. First-person player and entity foundation

- [x] Separate player position/state from development camera; implement stable first-person view.
- [ ] Confirm permitted input callbacks with faculty; preserve temporary controls where needed.
- [x] Movement, sprinting, stamina, collisions, basic HUD.
- [x] Design stable entity IDs and data interfaces suitable for eventual multiplayer.
- [x] Add player/teacher/student visuals and simple ambient AI states.

### C. Interaction and mischief

- [x] Pick up, drop, aim and throw fictional props.
- [x] Teacher patrol, sight/suspicion, distraction, inspection and consequences.
- [x] Proxy Attendance and fake student dummies.
- [x] Assignment Heist and submission token.
- [x] Cafeteria Chaos and snack-based stamina recovery.
- [x] Operation 100% in the fictional faculty office.

### D. Academic gameplay and progression

- [x] Configure courses, days, classroom sessions and activity schedule.
- [x] Separate recorded attendance from knowledge-earning attendance.
- [x] Implement attendance thresholds, exam eligibility update and grade effects.
- [x] Implement player-specific exam insights, answer tokens, hidden books, timed exams and invigilators.
- [x] Test a 20-question exam with four fully attending players: each initially knows 10, 3–4 are unknown to everyone, and class-only answers aren't found in books.
- [x] Implement assessment weights and configurable course grading/CGPA.
- [x] Graduation/results screen; no immediate game-over and no individual gameplay restart.

### E. Multiplayer (approved TCP LAN)

- [x] Confirm allowed networking libraries/functions before use.
- [x] Agree on lobby flow, selected characters/spawn locations, maximum four participants, host ownership of shared state and disconnect handling.
- [x] Implement and test synchronization of movement, items, NPCs, attendance, assignments, exams and day progression.
- [x] Test two-, three- and four-player loopback sessions; only a new lobby starts a new run.

### F. Final polish and submission

- [x] Improve visual consistency, readable HUD, character animations and comedy interactions. HUD bars moved off the map corner, status type is larger, NPCs use mixed looks and idle acts, nearby crowns sway.
- [ ] Test performance, map visibility, all intended controls and complete game sessions. Headless term, LAN loopback and a macOS launch check are recorded below. A full timed hardware term and separate-PC LAN remain open.
- [ ] Map features to the faculty's official Lab 3 feature-count rubric. The official rubric is not in this repo. Working count uses the original 19 areas in GAME_DESIGN.md, plus start intro, campus map/checkpoints, CGPA ranking, solid ambient crowds and nearby tree sway. Decorative assets are not counted. Faculty still need to confirm the official total.
- [x] Confirm all graphics calls remain in the accepted template/approved exceptions. `python -B check_template.py` matched 28 calls.
- [x] Document preview setup, controls and rendering limitations in [README.md](README.md) (inspected 2026-12-17).
- [x] Complete the final game README, controls, implementation explanation and team responsibilities for the viva. README now includes viva notes. Named team responsibilities were not supplied in this workspace.

## Outstanding checks

- Confirm faculty acceptance of existing Windows input polling and the official feature count.
- Playtest a full timed term on separate LAN PCs, including lag, actor overlap and controls.
- Review provisional course balance and mission timings with the team.

## Update log

| Date | Scope | Evidence / next step |
|---|---|---|
| 2026-12-17 | Handoff created | User's Codex screenshot reports map, hall spawn coordinates, animated fountain and exterior/tree collision. Next: inspect current code and verify the campus foundation. |
| 2026-12-17 | Campus foundation review | TASKS.md only. Verified startup, route sampling, collision, spawns, camera logic and water motion. Graphics audit passed (21 of 36). No discovered tests. Visual review, live input checks and approvals remain open. |
| 2026-12-17 | Outdoor collision | Updated campus.py, README.md and TASKS.md. Added tests/__init__.py and tests/test_collision.py. Six tests, route sampling and GLUT smoke check passed. AST audit including tests found 21 permitted graphics calls. Manual playtest remains open. |
| 2026-12-17 | Curved benches | Updated campus.py, tests/test_collision.py and TASKS.md. Seven tests passed, including bench endpoints and approach stops. Five GLUT views rendered. Graphics audit found 21 permitted calls. Visual appearance still needs in-game review. |
| 2026-12-17 | Lake collision and scenery | Updated campus.py, tests/test_collision.py, README.md and TASKS.md. All 10 tests passed. Rendered six views without pixel inspection. Template audit passed with 21 permitted calls. Check appearance and feel manually. |
| 2026-12-17 | Animated lake and tree detail | Updated campus.py, README.md and TASKS.md. Added tests/test_scenery.py. All 13 tests passed. AST audit found 21 permitted calls. GLUT sampled 10 frames per view at 19.6 to 20 FPS near the lake, 11.1 FPS at the gate and 17 FPS by the trees. Gate performance and visual inspection remain open. |
| 2026-12-17 | Rendering, buildings and beds | Updated campus.py, visibility.py, README.md and TASKS.md. Added tests/test_rendering.py. All 18 tests passed. Seven camera pans improved. Gate and residence walk remain below 30 FPS. Visual comparison remains open. AST audit found 21 permitted graphics calls. |
| 2026-12-17 | Distant buildings and clock | Updated campus.py, visibility.py, tests/test_rendering.py, README.md and TASKS.md. All 21 tests passed. Eight GLUT views from porch through gate to academic approach passed a sampled clock draw-order check. All 21 graphics calls match the template. No pixel inspection or new FPS benchmark. |
| 2026-12-17 | Fountain animation | Updated campus.py, tests/test_scenery.py, README.md and TASKS.md. All 23 tests passed. Three stationary GLUT views rendered all fountain effects at 29.8 to 33.5 FPS over 24 frames each. All 21 graphics calls match the template. Resting geometry determines draw order, so moving overlaps are approximate. No visual pixel inspection. |
| 2026-12-17 | Student creation | Added creator.py and tests/test_creator.py. Updated campus.py, check_template.py, README.md, GAME_DESIGN.md and TASKS.md. 25 tests passed and 24 graphics calls matched the template. Inspected portrait and turned full-body renders. Tested both hall transitions via callbacks. Manual input and all appearance combinations remain unverified. Surface overlap is approximate without depth testing. |
| 2026-12-17 | Package refactor | Split campus and creator into main.py, config.py, world, graphics, systems and entities. Updated tests, template checker and README. All 27 tests passed. Both geometry passes matched the original 35,891 and 10,155 faces including sampled colours. A 200-step camera replay matched and GLUT rendered both hall transitions. No new gameplay or manual input test. |
| 2026-12-17 | Single launcher | Removed the root campus.py shortcut and updated README.md. main.py rendered character creation in a startup smoke test. All 27 tests and the template audit passed. |
| 2026-12-17 | Resizable window | Updated main.py, systems/controls.py, graphics viewport, creator, renderer and visibility modules, README and tests. Verified 1000 x 800 to 1920 x 1057 and back with menu clicks and campus entry. 29 tests passed, 24 permitted calls. Bitmap text retains fixed pixel sizes. |
| 2026-12-18 | Student creator refresh | Updated graphics/creator.py, graphics/character.py, systems/controls.py, main.py, tests/test_creator.py and README.md. Campus sunset, continuous hair meshes, simplified faces and full left-drag rotation. Inspected selected angles, rendered 72 style and angle combinations plus campus entry. 30 tests passed, 24 template calls. Simulated mouse and focus checks only. Painter ordering can still produce small overlaps. |
| 2026-12-18 | Rotation and profile polish | Updated graphics/character.py, creator.py, main.py, tests/test_creator.py and README. Added graphics/head.py, lettering.py and licensed Patrick Hand glyphs in fonts/. Cached geometry, smoothed rotation and separated front and rear hair. All 32 tests passed. 27 graphics calls matched the template. Rendered 216 views at 5 degree intervals, median 16.3 ms after warmup. Selected angles visually reviewed. Physical mouse feel and every possible overlap remain unverified. |
| 2026-12-18 | Character variation | Added graphics/body.py and updated character, head, palette, creator, README and creator tests. Six hairstyles, distinct faces and relaxed standing proportions. 33 tests passed and 27 template calls matched. Rendered 144 portrait and full-body views plus both hall transitions. Visually checked selected profiles. Small overlaps remain possible with draw ordering. |
| 2026-12-18 | Hair colour and idle motion | Updated entities/student.py, graphics palette, creator, character and head, creator tests and README. Eight swatches, timed blinking and breathing in both preview modes. 36 tests passed. All 27 graphics calls matched the template. Inspected four rendered examples including closed eyes. Session only. Physical interaction not tested. |

When closing a task, add date, scope, changed files, tests actually run, template-audit result and remaining issues. Leave unrelated tasks untouched.
| 2026-12-18 | Natural hair palette | Reduced to four wider swatches in graphics/palette.py and graphics/creator.py. Updated README and creator tests. All four selections rendered, 36 tests passed and 27 graphics calls matched the template. No pixel inspection. |
| 2026-12-18 | Men's hairstyles | Updated graphics/head.py, palette.py, creator.py, tests/test_creator.py and README.md. Middle Part, Mullet and Brushback replace the previous male cuts. 36 tests passed and 27 graphics calls match the template. Rendered 144 views and rechecked the middle part after fading the rear seam. Selected views inspected visually. |
| 2026-12-18 | Hairstyle refinement | Added graphics/hair.py and updated graphics/head.py, palette.py, tests/test_creator.py and README.md. Wolf Cut, Bangs and Curly Long plus more natural men's cuts. All 36 tests passed. All 27 graphics calls matched the template. Rendered 144 views and inspected selected angles. Long curls add geometry and may overlap during rotation. |
| 2026-12-18 | High ponytail | Replaced Curly Long in graphics/hair.py, head.py, character.py and palette.py. Updated creator tests and README. All 36 tests passed, 27 calls matched the template. Rendered 96 views across four colours and both preview modes. Inspected selected angles. |
| 2026-12-18 | Hairstyle labels | Shared A, B and C labels in graphics/palette.py and graphics/creator.py. Updated tests/test_creator.py. All 36 tests passed. Rendered all six selections without pixel inspection. All 27 graphics calls matched the template. |
| 2026-12-18 | Compact character bodies | Updated graphics/body.py and character.py, tests/test_creator.py and README. Short uniform, rounded hands, shorter legs and boots. Face and hair meshes unchanged. 37 tests passed, 27 calls matched template. Rendered 144 views and inspected selected angles. Portrait crops outer hands. |
| 2026-12-18 | First-person student | Added entities/player.py, graphics/first_person.py and tests/test_first_person.py. Updated main, camera, renderer, deck data and README. Shared physical movement and eye position, selected colours, walking gait and deck elevation. All 41 tests passed. All 27 calls match template. Inspected forward, downward, deck and movement views using simulated input. Single footprint, approximate limb occlusion and no physical mouse playtest. |
| Phase 1 | Building interiors | Added floor layouts, furniture, doors, collision, rendering, prompts and tests. Updated README and GAME_DESIGN. 45 tests passed. All 27 calls across 49 files matched the template. Checked routes from both hall spawns. Rendered four directions on all 17 floors and exercised E via simulated input. Inspected sample views from seven buildings. Physical playtest pending. |
| Campus names | Building labels | Updated signs, creator, prompts, floor banners and campus plan for Nikunjo Hall, Malancho Hall, Tripti, Onnesha, Aysha Abed Library and Surjodoy. Preserved spawn and door IDs. 45 tests passed, 27 graphics calls matched the template. Built campus geometry, parsed SVG and checked library text widths. Visual review pending. |
| Phase 2 | Core gameplay | Added timed courses, sprint, stamina, journal, action prompts, attendance, objectives, grades and graduation. Preserved solo spawn and removed gameplay reset. |
| Phase 3 | NPCs | Added teacher patrols, indoor breadth-first routes, ambient students, visibility, suspicion and detention. Actors use approximate occlusion and do not block movement. |
| Phase 4 | Mischief and exams | Added proxy inspection, file delivery, record edits, food, thrown distractions, assigned seating, private insights, books, sharing and timed results. Inspected rendered classroom, journal, exam and result views. |
| Phase 5 | LAN | Added host/join, authoritative movement and actions, snapshots and animated characters. 56 tests passed including 2/3/4-player TCP loopback, disconnect, shared submission, guest exam and day change. All 27 graphics calls across 58 files matched the template. Separate PCs and real-time full-term play untested. |
| Title screen | Launch menu | Added live Onnesha view, solo and LAN choices, hover, shortcuts and return from student creation. Inspected title and host creator renders. Checked buttons at three viewport sizes. All 60 tests passed and all 27 graphics calls matched the template. |
| Title menu | Settings and Exit | Local sensitivity, vertical FOV, invert Y, defaults and confirmed Windows close. Inspected all three screens and verified actual window exit. 64 tests passed including simulated solo and guest input. All 27 graphics calls across 61 files matched the template. |
| Widescreen menus | Default borderless fullscreen | Added F11 window switching, responsive title and creator panes, matching click and drag coordinates, and wider campus framing. Inspected both screens at 1920 x 1080 and 1000 x 800. Tested window restoration via simulated F11 callback. All 66 tests passed. All 28 graphics calls match the template including glutSpecialFunc. |
| macOS launch | Native window and input | Added a Darwin `Controls` backend in `systems/controls.py` using AppKit and CoreGraphics, and saved macOS preferences under Application Support. Windows `user32` input is unchanged. All 66 tests passed and all 28 graphics calls matched the template. Launched on macOS, opened the title screen, entered student creation, and reached the campus HUD. Held-key movement was not playtested. |
| 2026-12-19 | Finish remaining slices | Added unsynced NPC clocks and host looks, extra outdoor/indoor students, solid crowd collision, nearby tree sway, start intro, bottom-left minimap with checkpoint markers, CGPA ranking, stricter teacher sight, idle acts and HUD bar move. Files: `systems/patrol.py`, `systems/crowd.py`, `systems/session.py`, `systems/view.py`, `systems/play.py`, `entities/player.py`, `world/geometry.py`, `world/plants.py`, `graphics/trees.py`, `graphics/minimap.py`, `graphics/visibility.py`, `graphics/renderer.py`, `graphics/play.py`, `main.py`, tests, `GAME_DESIGN.md`, `README.md`, `TASKS.md`. `python -B -m unittest discover -v` ran 77 tests and passed. `python -B check_template.py` matched 28 calls across 66 files. |
| 2026-12-19 | Playtest and docs | macOS launch reached title, creator, intro, and campus HUD. Intro dismissed by click. Click capture started the class timer. A mixed-look student walked the plaza while the camera stayed at the hall. Headless checks walked into a solid NPC and entered Onnesha with two indoor students. Held WASD could not be sent to the GLUT window from the playtest tool. LAN host/guest look matching, nearby crown sway pixels, indoor map plates, a full timed term on hardware, and separate-PC LAN remain untested. Official Lab 3 rubric is still absent. |
| 2026-12-19 | Touchpad look, hands, Onnesha E, soundtrack | Arrow keys look, WASD works without mouse capture, intro accepts E, walking hands stay in the forward view, and zone/event WAV music plays from the three soundtrack folders. Files: `systems/controls.py`, `systems/play.py`, `systems/music.py`, `graphics/first_person.py`, `graphics/play.py`, `main.py`, tests, `GAME_DESIGN.md`, `README.md`, `TASKS.md`. `python -B -m unittest discover -v` ran 87 tests and passed. `python -B check_template.py` matched 28 calls across 69 files. macOS launch showed title music, hall music, intro, campus HUD and visible hands. Held arrows and E were not injected into the unfocused GLUT window. The 19 designed features were already implemented; remaining sign-off is still hardware playtest, LAN PCs and the official rubric. |
| 2026-12-19 | Doors, quit audio, map destination | Polled E and the other action keys the same way as WASD, widened the front-door prompt, stopped soundtrack children on quit or window close, and marked the next building on the map with GO, a gold path and a larger checkpoint. Files: `main.py`, `systems/controls.py`, `systems/doors.py`, `systems/music.py`, `graphics/minimap.py`, tests, `GAME_DESIGN.md`, `README.md`, `TASKS.md`. `python -B -m unittest discover -v` ran 92 tests and passed. `python -B check_template.py` matched 28 calls across 69 files. macOS launch showed the campus map labelled GO ONNESHA with the academic building highlighted. Title Exit stopped `afplay` and ended the process. Held E could not be injected into the unfocused GLUT window, so live door entry still needs a hardware press. |
| 2026-12-19 | Soundtrack after Cocoa quit | macOS Quit can end Python without running cleanup, so `afplay` kept playing. Playback now runs under a parent-watching helper that stops the WAV when the game process disappears. Files: `systems/music.py`, `main.py`, `tests/test_music.py`, `TASKS.md`. `python -B -m unittest discover -v` ran 93 tests and passed. `python -B check_template.py` matched 28 calls across 69 files. After `tell application "Python" to quit`, no `afplay` process remained. |
| 2026-12-19 | Dashboard, solo bots, floor maps, SFX | Esc opens a CGPA dashboard that pauses solo play. Leave returns to the title after confirm. Solo adds three bots that follow, attend and attempt objectives. Indoor maps draw rooms, the player and the objective, and the HUD keeps the building and floor name. All 30 `probation-sfx` cues play on matching events, with the fountain loop near the fountain. Files: `main.py`, `systems/play.py`, `systems/session.py`, `systems/view.py`, `systems/bots.py`, `systems/sfx.py`, `systems/music.py`, `systems/controls.py`, `world/rooms.py`, `graphics/play.py`, `graphics/minimap.py`, `graphics/renderer.py`, tests, `GAME_DESIGN.md`, `README.md`, `TASKS.md`. `python -B -m unittest discover -v` ran 111 tests and passed. `python -B check_template.py` matched 28 calls across 75 files. macOS launch reached the title, creator, intro and campus HUD with TEAM 4. The GLUT window was unfocused, so Esc, L, indoor floor maps and live SFX were not hardware-tested. Quit left no `afplay` process. |
