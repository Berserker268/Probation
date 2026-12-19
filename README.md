# Probation â€¢ First-person campus game

![Probation campus plan](campus_layout.svg)

Install PyOpenGL with `python -m pip install PyOpenGL`. Run `python main.py` with PyOpenGL and GLUT on Windows or macOS. On the title screen choose Play Solo (Enter), Host LAN (H) or Join LAN (J), then create your student. After creation, a short intro names the hall, the next objective and the CGPA goal. Press Enter, E or click to start. Click the swatches and hairstyle buttons, hold the left mouse button over the preview and drag horizontally to rotate through 360 degrees (or use the arrows), and switch between portrait and full body. Confirm with the gold button or Enter. Esc returns to the title screen. The game starts in borderless fullscreen. Press F11 to switch to a resizable window or back to fullscreen.

On the title screen, S opens Settings. Use the arrows to adjust mouse sensitivity and vertical field of view. Toggle Invert Y to reverse vertical mouse look. R restores the defaults of 1x speed, 70 degrees and normal look. Preferences save automatically to `%LOCALAPPDATA%\Probation\settings.json` on Windows and `~/Library/Application Support/Probation/settings.json` on macOS. Esc returns to the title. From the title choose Exit or press Esc, then Y to confirm or Esc to cancel.

WASD, the arrow keys, E and the other action keys work as soon as the campus is focused. Click to capture the mouse if you also want pointer look. Press Esc to open the dashboard and release the pointer. Switching apps releases the pointer too. Click again to recapture. Approach the centre of a front door until the ENTER prompt appears, then press E.

| Input | Camera |
| --- | --- |
| Hold W / S | Forward / back |
| Hold A / D | Strafe left / right |
| Hold arrow keys | Turn and look up or down |
| Mouse | Turn and look up or down |
| E | Use the nearby door, seat, item or desk |
| Left Shift | Sprint while moving |
| T | Open or close the schedule, objectives and record |
| P | Place a proxy at a classroom chair before checking in |
| V | Whistle to distract the nearest teacher |
| F / hold left click / right click | Drop / aim / throw |
| 1 / 2 / 3 | Mark the current exam question |
| Q / R | Browse previous / next question |
| G / X | Pass a known answer to seated teammates / submit paper |
| Esc | Open or close the CGPA dashboard; Resume also closes it |
| L | Open Leave confirm from play or the dashboard |

## Play solo or on a trusted LAN

Choose Host LAN on one PC and Join LAN on the others. Confirm your student on each PC. Guests then type the host's LAN IPv4 address and press Enter. Wait for the lobby count, then press Enter on the host. Keyboard movement and arrow look work without capturing the mouse. Click the game window if you also want pointer look. Solo time pauses when the window is unfocused or the dashboard is open. LAN time continues. Use the same build on every PC. A solo run adds three bot teammates. They follow you between tasks, then attend class and attempt the current objective.

The host listens on TCP 42370 with up to three guests. Only use a trusted private network. The protocol has no authentication or encryption. There is no late joining, reconnection or host migration. Guests leave by closing the window. Closing the host ends the session. Start a fresh lobby for another term.

## First day

Follow the HUD arrows to Onnesha. The bottom-left map labels GO ONNESHA, draws a gold path to the red destination marker, and marks the entrance. You start at your residence hall, so walk to the academic entrance until the ENTER Onnesha prompt appears, then press E. On the ground floor, go left for Art or right for Math. Press E by a chair during that class. Press P before checking in to proxy an absent teammate or yourself. A teacher can discover the dummy before the class ends. Teachers wear dark jackets with a red marker. A second suspicious attempt before risk falls can cost your item and five seconds of detention.

During breaks, visit Surjodoy. Take a file from the left office and submit at a teacher desk in Onnesha for shared assignment credit. Repeat for the other course. The right office edits recorded attendance only. Whistle or throw a prop to divert staff. Get food and stamina at Tripti or a paper ball at the library returns desk.

Exams use the first row inside the ground-floor exam hall. Count seats from the left when facing the board. E sits or stands. Use the rear books for extra insights. Passing answers or searching books in view of the invigilator risks detection. Timers advance automatically. See GAME_DESIGN.md for grade and eligibility rules.

## Implementation

`systems/term.py` holds course, grading and paper rules. `session.py`, `actions.py` and `patrol.py` resolve the host simulation. `systems/play.py` handles lobby and input. `lan.py` transports JSON commands and private `view.py` snapshots. `graphics/play.py` draws the HUD and actors. Solo uses the same simulation without listening on a port.

Indoor actors use short grid routes. Exterior students follow short collision-checked paths. Students and teachers block the player and each other. The later arriver sidesteps or waits, then turns back. Students yield to teachers. NPCs wait in doorways and never shove the player. Each ambient body has its own idle clock, walk speed, pause and host-assigned look. Waiting students talk, wave, look around or sit. Nearby detailed tree crowns sway; trunks and distant trees stay still. Simplified sight tests and painter ordering can show actors over furniture. Throws use an approximate arc. Guests use snapshot positions, so latency can cause visible steps. Multi-PC performance and physical input still need playtesting.

The bottom-left plate is a campus map with the local heading, a GO label for the next building, a gold path, and a red marker for the next objective checkpoint. Inside a building the plate draws that floor’s rooms, your position and the objective marker. The HUD title keeps the building and floor name visible. Rank uses CGPA only.

During play, Esc opens a dashboard with CGPA, both course grades, attendance, the current objective, day and timer, and a short controls list. Esc or Resume closes it. L or Leave asks you to confirm, then returns you to the title screen.

The camera can cross the gate in either direction. The porch curb and campus perimeter stop movement. The camera slides along building exteriors and around tree trunks. Approach the centre of the front doors until the E prompt appears. Looking ahead shows the local student's swinging hands while walking; looking down still shows the full body. The fountain rim, furniture, lamps, planters, rocks, rails, fence, posts and bleachers also block movement. Steps and the wooden deck remain walkable. The camera stops at the deck tip and slides along the shore instead of crossing the lake.

Soundtrack loops follow the notes in `probation-music 3/music-notes.md`. Title and student creation use `01-title-screen`. Residence halls, the gate plaza, fountain court, park, sports ground, Onnesha, Surjodoy, the exam hall, library and Tripti each have their own loop. The exam hall switches to the urgent variant in the last 30 seconds. A caught sting plays into the detention loop. Graduation plays the pass or course-fail sting. Playback uses the WAV files in `probation-music` and `probation-music 2` through `afplay` on macOS and Windows MCI so cues can overlap the loop. Quitting, closing the window, or using macOS Quit stops the soundtrack.

Sound effects follow `probation-sfx/sfx-notes.md`. Footsteps, doors, items, teachers, detention, the dummy, assignment files, Operation 100, books, the urgent exam tick and UI clicks play on the matching events. The fountain loop overlays near the fountain. You hear your own actions plus nearby doors, teachers, the fountain and teammates. Quitting also stops these cues.

### Student creation

The creator offers two gender choices, five skin tones, three hairstyles per character, four hair colours (black, brunette, blonde and muted auburn) and five jacket colours. Female students can choose a wolf cut, bangs or a high ponytail and start outside Malancho Hall. Male students can choose a middle part, mullet or brushback and start outside Nikunjo Hall. The first-person preview keeps the choices in memory for this session. After entry, look down to see the selected uniform, hands, shorts and boots. The local first-person mesh omits the head and hair. Full body shows the compact uniform, rounded hands, shorts and boots. The eye follows the player at height 25 above the ground or deck with a small step motion. R browses exam questions.

Students blink and breathe in portrait and full-body views. Changing gender or hairstyle keeps the selected hair colour. The preview smooths drag input across the full circle. Hair uses separate far and near surfaces around the head. Draw order is approximate at silhouettes. The menu uses thickened [Patrick Hand](https://github.com/google/fonts/tree/main/ofl/patrickhand) by Patrick Wagesreiter. The uppercase subset in fonts/lettering.json contains precomputed glyph triangles and advances in 1000 units per em. See [SIL Open Font License](fonts/OFL.txt). No font installation is required.

## Layout

[View the campus plan](campus_layout.svg). The diagram places the gate at the top like the supplied sketch. Follow it downward from the spawn point. Left and right match the initial first-person view.

| From the gate | Left | Centre | Right |
| --- | --- | --- | --- |
| Arrival | Tripti terrace and Malancho Hall | Entrance plaza | Nikunjo Hall |
| Main court | Surjodoy offices | Fountain and Onnesha clock tower | Aysha Abed Library and lake |
| Rear loop | Exam hall | Study pergolas | Sports ground |

In world coordinates, north is +Y, east is +X and elevation is +Z. The grounds measure 2600 by 2100 units. The 74-unit paths have contrasting borders. ROUTES contains their control points. The diagram is a snapshot of the layout and is not loaded by the game.

The player owns the collision footprint, position and velocity. Actual travel drives arm swing and steps. The local body draws after the world in the same perspective. Close objects can overlap the extremities because the collision system uses a single footprint and the template has no depth test. Deck height changes in one step. There is no general stair or terrain physics.

## Source guide

Run `python main.py` on Windows or macOS. The map is assembled by `world/campus.py`.

| To change | Start here |
| --- | --- |
| Launch, input callbacks and entering the campus | `main.py` |
| Colours, camera tuning and hall assignment | `config.py` |
| Building positions, paths and shore coordinates | `world/layout.py` |
| Object placement and per-campus geometry and collision lists | `world/campus.py`, `world/state.py` |
| Shared shapes, facades and roofs | `world/geometry.py`, `world/buildings.py` |
| Outdoor details | `world/grounds.py`, `world/plants.py`, `world/furniture.py`, `world/lake.py`, `world/fountain.py` |
| Local player, walking and visible body | `entities/player.py`, `graphics/first_person.py` |
| Student choices, menu and character mesh | `entities/student.py`, `graphics/creator.py`, `graphics/character.py`, `graphics/palette.py` |
| Window input, camera movement and collision | `systems/controls.py`, `graphics/camera.py`, `systems/collision.py` |
| Drawing, visibility, water, tree sway and the campus map | `graphics/renderer.py`, `graphics/visibility.py`, `graphics/water.py`, `graphics/trees.py`, `graphics/minimap.py` |
| Crowd collision | `systems/crowd.py` |

Map builders receive the same Campus instance. The renderer builds detailed and simplified geometry in two passes. Register collision shapes only in the detailed pass. Building.entrance returns the south door centre. Leave room for steps extending 36 units south.

Run `python -B -m unittest discover` and `python -B check_template.py` from the project root. The checker scans root scripts and Python packages, including tests. It recognizes direct calls, qualified names and simple import aliases. It cannot verify dynamically resolved calls.

## Lake, trees and camera boundaries

The lake boundary uses the same 36 edges as the rendered water. Two crossing waves move the surface and change its colour over time. Wave height fades to zero at the shore. Drifting highlights use the fountain animation clock. The deck permits entry from the west, with side rails and a clearance margin at the open end.

The fountain keeps eight tapered jets at both distances. Pressure changes travel along each arc. Nearby impacts produce foam, small ballistic droplets and expanding rings. The renderer animates water vertices and highlights from elapsed time without rebuilding campus geometry. Water is sorted using the resting shape, so overlaps may be approximate.

Nearby trees use tapered limbs and shaded clusters of leaves or overlapping pine tiers. Each location determines its shape and colour, so the trees stay consistent across runs. Distant trees use simplified geometry. During gameplay, detailed crowns within 605 units sway from a per-tree phase. Trunks stay aligned with collision. Crown motion is applied at draw time, so moving overlaps stay approximate without depth testing.

Building rectangles come from BUILDINGS and the entrance projections in building_bounds(). Tree collisions use trunk circles from the detailed scene. bounded_step() subdivides movement to prevent skipping obstacles. CLEARANCE controls the camera margin. solid_box() and solid_circle() register prop footprints during the detailed scene build. Run `python -B -m unittest discover -v` for headless collision checks.

## Performance

The renderer chooses partition planes that limit polygon splits. It groups ground patches in paint order and skips groups outside the view or hidden behind solid walls. Static coordinates and colours are converted once to the same single-precision values used by PyOpenGL. This uses more memory to reduce repeated CPU work. The cache stores geometry only, with no external models or textures.

The fixed eye height allows the map builder to remove horizontal faces that always point away from the camera. Revisit can_face_camera() before adding variable eye heights. Call visible_faces.cache_clear() when replacing the static map. See TASKS.md for camera-pan timings. Run `python -B -m unittest discover -v` for the collision, scenery and renderer checks.

## Rendering limits

The template cannot enable depth testing, so the CPU orders all surfaces. The renderer skips back-facing polygons and groups outside the camera view or fully obscured by an opaque building. Indoor rendering skips outdoor occlusion. The projection and visibility tests share a 70° vertical field of view. Beyond 605 units from a cell centre, scenery and small architectural details simplify. Both levels retain building silhouettes, entrances, windows and the clock. Detail may visibly change at this threshold or differ between adjacent cells. Frame rate depends on the view and hardware. The preview approximates daylight with vertex colours. visibility.baked_face samples the surface colour after clipping, and render_faces passes the colours to OpenGL for interpolation. The tree and building shadows are static ground shapes. Window gradients and animated water highlights approximate light without reflecting moving objects. The creator scales uniformly and the campus adapts to the window aspect ratio. Creator text scales with the menu.

## Building interiors

Press E at the front entrance. Walk through open room doorways using WASD. Turn around after arriving to find the wooden exit and, in multi-storey buildings, the silver lift. Use E at the lift to cycle through floors. The wooden door returns you to the lobby from upstairs or takes you outside from ground level.

- Onnesha and Surjodoy each have three floors with two classrooms or offices per floor.
- The library has reading tables, stacks and upstairs quiet study. The cafeteria has seating and a serving counter.
- The exam hall has two seating floors. Nikunjo and Malancho each have three floors with a lounge and two bedrooms per floor.

`systems/doors.py` switches between the campus and local floor coordinates. `world/rooms.py` builds walls, signs and doorways. `world/teaching.py` and `world/commons.py` use `world/room_furniture.py` to furnish rooms. Walls and furniture use the existing collision system. `graphics/indoor.py` caches visibility trees and draws prompts. Only the active floor renders. A first visit can pause briefly while geometry is prepared. Doors switch scenes instantly, windows are decorative and selected desks, chairs and counters support E interactions.

## Viva notes

Probation is a first-person campus game in Python and PyOpenGL. The host owns the simulation. Guests send motion and keys, then draw private snapshots. Solo uses the same session without a listening port.

The daily loop is attend or proxy class, keep knowledge, finish break tasks, sit exams and graduate with CGPA. Rank is a visible ordering of that CGPA. It does not add sabotage points.

Graphics stay inside the Lab 3 template. There is no depth test, so the renderer sorts polygons on the CPU. Water and nearby tree crowns move at draw time from resting geometry. The campus map is drawn from BUILDINGS, ROUTES, the fountain and the lake, without imported textures.

Current limits: Windows `user32` and macOS AppKit/CoreGraphics polling stand in for missing template callbacks; faculty still need to confirm those controls. Separate-PC LAN play, a full timed term on hardware, and the official feature-count rubric still need a live check. Painter overlap, guest snapshot stepping and approximate indoor sight remain.

Suggested demo order: title and creator, intro, hall walk and unsynced students, solid NPC, nearby trees, Onnesha class, journal rank, exam seat, results.
