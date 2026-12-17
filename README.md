# Probation • First-person campus preview

![Probation campus plan](campus_layout.svg)

Install PyOpenGL with `python -m pip install PyOpenGL`. Run `python campus.py` with PyOpenGL and GLUT. The camera starts on the main gate porch, facing north at an eye height of 25 units. Keep the viewport at 1000 × 800.

On Windows, click inside the preview to start. Press Esc to release the pointer before moving the window. Switching apps releases it too. Click again to resume.

| Input | Camera |
| --- | --- |
| Hold W / S | Forward / back |
| Hold A / D | Strafe left / right |
| Mouse | Turn and look up or down |
| R | Reset on the porch |
| Esc | Release mouse and pause navigation |

The camera can cross the gate in either direction. The porch curb and campus perimeter stop movement. The camera slides along building exteriors and around tree trunks. Doorways remain closed. The fountain rim, furniture, lamps, planters, rocks, rails, fence, posts and bleachers also block movement. Steps and the wooden deck remain walkable. The camera stops at the deck tip and slides along the shore instead of crossing the lake.

### Future character spawns

The preview still starts at the gate. When adding characters, use hall_spawn(gender) for the starting ground position outside the residence steps. The current HALL_BY_GENDER mapping assigns female characters to Cedar Hall and male characters to Maple Hall, following the sketch. No characters or character selection are implemented yet.

## Layout

[View the campus plan](campus_layout.svg). The diagram places the gate at the top like the supplied sketch. Follow it downward from the spawn point. Left and right match the initial first-person view.

| From the gate | Left | Centre | Right |
| --- | --- | --- | --- |
| Arrival | Cafeteria terrace and Cedar Hall | Entrance plaza | Maple Hall |
| Main court | Faculty offices | Fountain and academic clock tower | Library and lake |
| Rear loop | Exam hall | Study pergolas | Sports ground |

In world coordinates, north is +Y, east is +X and elevation is +Z. The grounds measure 2600 by 2100 units. The 74-unit paths have contrasting borders. ROUTES contains their control points. The diagram is a snapshot of the layout and is not loaded by the game.

## Source guide

- In campus.py, BUILDINGS holds centres, widths, depths and floor counts. Wall footprints extend half the width and depth from each centre. Building.entrance returns the south door centre. Reserve space for steps extending 36 units south, trim and overhangs.
- PALETTES, building(), front_window() and roofline() control the seven facades and roof profiles. bed() mixes flower palettes, shrubs and grass tufts inside each planter. The face, tile, box, ring and taper helpers generate geometry. grounds() lays out paths. draw_campus() places scenery. Review path alignment when moving buildings.
- prepare_map() separates ground markings and builds detailed and simplified scenery. visibility.py clips polygons into 320-unit cells and builds a binary space partition tree in each cell. It splits crossing polygons and visits the far side of each plane first for the current eye position. Coplanar markings retain insertion order. Triangles are emitted as quads with a repeated corner.
- display() sets the camera. visible_faces() caches draw order for the last viewpoint. render_faces() reuses prepared vertex arguments and updates water every frame. idle() samples input and advance() integrates velocity using elapsed seconds. Adjust SPEED (units per second) and SENSITIVITY (degrees per mouse pixel) in campus.py.
- controls.py uses Python ctypes with Windows user32 for held keys and relative pointer movement because the template lacks GLUT key-up and mouse-motion callbacks. It only polls WASD while the focused window has captured the mouse. The cursor is recentered during capture. Other operating systems would need a different input module.
- Run `python check_template.py` to compare direct graphics calls against the original template. This syntax check assumes unaliased function names.

## Lake, trees and camera boundaries

The lake boundary uses the same 36 edges as the rendered water. Two crossing waves move the surface and change its colour over time. Wave height fades to zero at the shore. Drifting highlights use the fountain animation clock. The deck permits entry from the west, with side rails and a clearance margin at the open end.

The fountain keeps eight tapered jets at both distances. Pressure changes travel along each arc. Nearby impacts produce foam, small ballistic droplets and expanding rings. The renderer animates water vertices and highlights from elapsed time without rebuilding campus geometry. Water is sorted using the resting shape, so overlaps may be approximate.

Nearby trees use tapered limbs and shaded clusters of leaves or overlapping pine tiers. Each location determines its shape and colour, so the trees stay consistent across runs. Distant trees use simplified geometry.

Building rectangles come from BUILDINGS and the entrance projections in building_bounds(). Tree collisions use trunk circles from the detailed scene. bounded_step() subdivides movement to prevent skipping obstacles. CLEARANCE controls the camera margin. solid_box() and solid_circle() register prop footprints during the detailed scene build. Run `python -B -m unittest discover -v` for headless collision checks.

## Performance

The renderer chooses partition planes that limit polygon splits. It groups ground patches in paint order and skips groups outside the view or hidden behind solid walls. Static coordinates and colours are converted once to the same single-precision values used by PyOpenGL. This uses more memory to reduce repeated CPU work. The cache stores geometry only, with no external models or textures.

The fixed eye height allows the map builder to remove horizontal faces that always point away from the camera. Revisit can_face_camera() before adding variable eye heights. Call visible_faces.cache_clear() when replacing the static map. See TASKS.md for camera-pan timings. Run `python -B -m unittest discover -v` for the collision, scenery and renderer checks.

## Rendering limits

The template cannot enable depth testing, so the CPU orders all surfaces. The renderer skips back-facing polygons and groups outside the camera view or fully obscured by an opaque building. If interiors are added, exclude open walls from the occlusion calculation. The projection and visibility tests share a 70� vertical field of view. Beyond 605 units from a cell centre, scenery and small architectural details simplify. Both levels retain building silhouettes, entrances, windows and the clock. Detail may visibly change at this threshold or differ between adjacent cells. Frame rate depends on the view and hardware. The preview approximates daylight with vertex colours. visibility.baked_face samples the surface colour after clipping, and render_faces passes the colours to OpenGL for interpolation. The tree and building shadows are static ground shapes. Window gradients and animated water highlights approximate light without reflecting moving objects. The fixed viewport may crop if resized.
