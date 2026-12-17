# Probation • First-person campus preview

![Probation campus plan](campus_layout.svg)

Install PyOpenGL with `python -m pip install PyOpenGL`. Run `python main.py` with PyOpenGL and GLUT. Start by choosing a student. Click the swatches and hairstyle buttons, hold the left mouse button over the preview and drag horizontally to rotate through 360 degrees (or use the arrows), and switch between portrait and full body. Click Enter campus or press Enter. Keep the viewport at 1000 × 800.

On Windows, click inside the preview to start. Press Esc to release the pointer before moving the window. Switching apps releases it too. Click again to resume.

| Input | Camera |
| --- | --- |
| Hold W / S | Forward / back |
| Hold A / D | Strafe left / right |
| Mouse | Turn and look up or down |
| R | Reset on the porch |
| Esc | Release mouse and pause navigation |

The camera can cross the gate in either direction. The porch curb and campus perimeter stop movement. The camera slides along building exteriors and around tree trunks. Doorways remain closed. The fountain rim, furniture, lamps, planters, rocks, rails, fence, posts and bleachers also block movement. Steps and the wooden deck remain walkable. The camera stops at the deck tip and slides along the shore instead of crossing the lake.

### Student creation

The creator offers two gender choices, five skin tones, three hairstyles per character, four hair colours (black, brunette, blonde and muted auburn) and five jacket colours. Female students can choose a wolf cut, bangs or a high ponytail and start outside Cedar Hall. Male students can choose a middle part, mullet or brushback and start outside Maple Hall. The first-person preview keeps the choices in memory for this session. After entry, look down to see the selected uniform, hands, shorts and boots. The local first-person mesh omits the head and hair. Full body shows the compact uniform, rounded hands, shorts and boots. The eye follows the player at height 25 above the ground or deck with a small step motion. R still returns the camera to the gate porch for inspection.

Students blink and breathe in portrait and full-body views. Changing gender or hairstyle keeps the selected hair colour. The preview smooths drag input across the full circle. Hair uses separate far and near surfaces around the head. Draw order is approximate at silhouettes. The menu uses thickened [Patrick Hand](https://github.com/google/fonts/tree/main/ofl/patrickhand) by Patrick Wagesreiter. The uppercase subset in fonts/lettering.json contains precomputed glyph triangles and advances in 1000 units per em. See [SIL Open Font License](fonts/OFL.txt). No font installation is required.

## Layout

[View the campus plan](campus_layout.svg). The diagram places the gate at the top like the supplied sketch. Follow it downward from the spawn point. Left and right match the initial first-person view.

| From the gate | Left | Centre | Right |
| --- | --- | --- | --- |
| Arrival | Cafeteria terrace and Cedar Hall | Entrance plaza | Maple Hall |
| Main court | Faculty offices | Fountain and academic clock tower | Library and lake |
| Rear loop | Exam hall | Study pergolas | Sports ground |

In world coordinates, north is +Y, east is +X and elevation is +Z. The grounds measure 2600 by 2100 units. The 74-unit paths have contrasting borders. ROUTES contains their control points. The diagram is a snapshot of the layout and is not loaded by the game.

The player owns the collision footprint, position and velocity. Actual travel drives arm swing and steps. The local body draws after the world in the same perspective. Close objects can overlap the extremities because the collision system uses a single footprint and the template has no depth test. Deck height changes in one step. There is no general stair or terrain physics.

## Source guide

Run `python main.py` on Windows. The map is assembled by `world/campus.py`.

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
| Windows input, camera movement and collision | `systems/controls.py`, `graphics/camera.py`, `systems/collision.py` |
| Drawing, visibility and animated water | `graphics/renderer.py`, `graphics/visibility.py`, `graphics/water.py` |

Map builders receive the same Campus instance. The renderer builds detailed and simplified geometry in two passes. Register collision shapes only in the detailed pass. Building.entrance returns the south door centre. Leave room for steps extending 36 units south.

Run `python -B -m unittest discover` and `python -B check_template.py` from the project root. The checker scans root scripts and Python packages, including tests. It recognizes direct calls, qualified names and simple import aliases. It cannot verify dynamically resolved calls.

## Lake, trees and camera boundaries

The lake boundary uses the same 36 edges as the rendered water. Two crossing waves move the surface and change its colour over time. Wave height fades to zero at the shore. Drifting highlights use the fountain animation clock. The deck permits entry from the west, with side rails and a clearance margin at the open end.

The fountain keeps eight tapered jets at both distances. Pressure changes travel along each arc. Nearby impacts produce foam, small ballistic droplets and expanding rings. The renderer animates water vertices and highlights from elapsed time without rebuilding campus geometry. Water is sorted using the resting shape, so overlaps may be approximate.

Nearby trees use tapered limbs and shaded clusters of leaves or overlapping pine tiers. Each location determines its shape and colour, so the trees stay consistent across runs. Distant trees use simplified geometry.

Building rectangles come from BUILDINGS and the entrance projections in building_bounds(). Tree collisions use trunk circles from the detailed scene. bounded_step() subdivides movement to prevent skipping obstacles. CLEARANCE controls the camera margin. solid_box() and solid_circle() register prop footprints during the detailed scene build. Run `python -B -m unittest discover -v` for headless collision checks.

## Performance

The renderer chooses partition planes that limit polygon splits. It groups ground patches in paint order and skips groups outside the view or hidden behind solid walls. Static coordinates and colours are converted once to the same single-precision values used by PyOpenGL. This uses more memory to reduce repeated CPU work. The cache stores geometry only, with no external models or textures.

The fixed eye height allows the map builder to remove horizontal faces that always point away from the camera. Revisit can_face_camera() before adding variable eye heights. Call visible_faces.cache_clear() when replacing the static map. See TASKS.md for camera-pan timings. Run `python -B -m unittest discover -v` for the collision, scenery and renderer checks.

## Rendering limits

The template cannot enable depth testing, so the CPU orders all surfaces. The renderer skips back-facing polygons and groups outside the camera view or fully obscured by an opaque building. If interiors are added, exclude open walls from the occlusion calculation. The projection and visibility tests share a 70� vertical field of view. Beyond 605 units from a cell centre, scenery and small architectural details simplify. Both levels retain building silhouettes, entrances, windows and the clock. Detail may visibly change at this threshold or differ between adjacent cells. Frame rate depends on the view and hardware. The preview approximates daylight with vertex colours. visibility.baked_face samples the surface colour after clipping, and render_faces passes the colours to OpenGL for interpolation. The tree and building shadows are static ground shapes. Window gradients and animated water highlights approximate light without reflecting moving objects. The creator scales uniformly and the campus adapts to the window aspect ratio. Creator text scales with the menu.
