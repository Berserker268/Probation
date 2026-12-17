# Probation — Agent Instructions

## Project context

Probation is a three-member CSE423 Computer Graphics university project. It is an original cartoon-style, first-person 3D cooperative university mischief game for up to four players, implemented in Python with PyOpenGL.

The faculty requires a 3D project, at least three times the feature count of Lab Assignment 3, and use of only the graphics functions present in the supplied Lab 3 template. The game currently has 19 planned feature areas; the official feature-count requirement must be checked against the faculty's actual Lab 3 rubric.

## Read before working

1. Read this file.
2. Read `GAME_DESIGN.md` for game rules and accepted design decisions.
3. Read `TASKS.md` for current progress and the next authorized scope.
4. Inspect the existing project files, tests, original `3D_OpenGL_Intro.py` template and campus reference image, if present. Do not overwrite already-working features.
5. If an older proposal or reference contradicts these documents, use the newer user-approved decision. The computer lab and Lab Disaster activity have been removed.

The user controls the design and priorities. Treat any proposed numerical balance or unconfirmed scope in GAME_DESIGN.md as provisional. Ask before changing agreed mechanics or scope.

## Game-development skills (project-scoped)

Use the installed `router` skill from `gamedev-skills/awesome-gamedev-agent-skills` at the start of a game-development task, then consult the relevant specialist skills when compatible with this project.

- Probation uses a custom Python/PyOpenGL stack with the faculty's restricted Lab 3 template. It is not a Godot, Unity, Unreal, pygame or other engine project. Never switch engines, introduce an engine dependency or generate templates for another engine.
- Favor engine-independent guidance on level design, game feel, AI behaviour, UI, testing, documentation and performance. Translate techniques into our permitted local APIs.
- User instructions, the current milestone in TASKS.md, and the strict OpenGL allowlist always take precedence over recommendations from a third-party skill. Do not broaden the task or add dependencies/assets/scripts just because a skill suggests them.
- If the router or specialist is not installed, or its advice is incompatible, say so and continue with the existing project conventions. Do not automatically install tools, execute third-party scripts or change permissions without approval.

## Mandatory OpenGL restrictions

- Python and PyOpenGL only for graphics. No external game engines, rendering frameworks, model files, imported textures or shaders.
- Every OpenGL, GLU and GLUT function call must exist in the faculty-supplied `3D_OpenGL_Intro.py`. Importing a function from a wildcard import does not authorize its use.
- Keep the original template unchanged. Verify the allowlist against the actual template in this project, not against memory or another student's assignment.
- This allowlist was extracted from the previously supplied template. If the local official template differs, reconcile the two before using a new call:

```text
glBegin                 glClear                 glColor3f
glEnd                   glLoadIdentity          glMatrixMode
glPointSize             glPopMatrix             glPushMatrix
glRasterPos2f           glRotatef               glScalef
glTranslatef            glVertex3f              glViewport
gluCylinder             gluLookAt               gluNewQuadric
gluOrtho2D              gluPerspective          gluSphere
glutBitmapCharacter     glutCreateWindow        glutDisplayFunc
glutIdleFunc            glutInit                glutInitDisplayMode
glutInitWindowPosition  glutInitWindowSize      glutKeyboardFunc
glutMainLoop            glutMouseFunc           glutPostRedisplay
glutSolidCube           glutSpecialFunc         glutSwapBuffers
```

- The supplied template requests a depth buffer, but does not call `glEnable`. Do not add `glEnable`, `glDepthFunc`, `glClearColor`, `glutPassiveMotionFunc`, `glutMotionFunc`, `glutKeyboardUpFunc`, `glutSpecialUpFunc`, `glutGetModifiers` or other absent functions without faculty approval. If the existing renderer uses a compliant draw-order solution, preserve it and document its limitations.
- The desired final mouse look, held-key movement and Left Shift sprint may require callbacks absent from the template. Use and document permitted temporary controls until faculty permission is obtained. Do not imply a fallback is the finished control scheme.
- Ordinary Python math, data structures, time handling and tests are useful for game logic. Do not add dependencies or networking APIs that may conflict with course rules; get explicit approval for the networking approach before multiplayer implementation.
- Audit graphics API calls after every change, ideally with a static AST-based checker that scans all project Python files, including aliased or qualified calls. Report any limitations of that checker.
- No real university systems, real attendance records, or actual exam material are involved; all mischief is fictional in-game simulation.

## Architecture

Use small, class-based components and packages. Preserve the existing working structure where sensible; the following is the target organization, not a demand to create every file immediately.

```text
Probation/
├── AGENTS.md
├── GAME_DESIGN.md
├── TASKS.md
├── main.py
├── config.py
├── world/
│   ├── __init__.py
│   ├── campus.py
│   ├── classroom.py
│   ├── cafeteria.py
│   ├── faculty_room.py
│   ├── exam_hall.py
│   └── library.py
├── entities/
│   ├── __init__.py
│   ├── player.py
│   ├── teacher.py
│   └── student.py
├── systems/
│   ├── __init__.py
│   ├── collision.py
│   ├── interaction.py
│   ├── attendance.py
│   ├── exam.py
│   └── progression.py
├── graphics/
│   ├── __init__.py
│   ├── camera.py
│   └── renderer.py
├── multiplayer/          # Only after approval
│   ├── __init__.py
│   ├── server.py
│   └── client.py
├── tests/
└── README.md
```

- `main.py`: GLUT initialization, callbacks and coordination; not a dumping ground for gameplay.
- `config.py`: shared dimensions, speeds, colours and tuning constants.
- `world/`: map data, reusable geometry, entrance positions, rooms and solid object bounds.
- `entities/`: entity state and behaviour; keep state separate from rendering.
- `systems/`: gameplay rules, collision, interactions and progression. Stateless utilities can be ordinary functions.
- `graphics/`: camera and rendering helpers. Keep academic logic out of the renderer.
- `multiplayer/`: future state synchronization and authoritative game logic.
- Prefer existing class interfaces. Avoid circular imports, duplicated geometry, hidden global state and unnecessary abstraction.
- Use the project's existing coordinate convention. The original faculty template uses a Z-up world. Keep position, scale, collision bounds and camera units consistent.
- Use simple, explainable algorithms and descriptive names suitable for a viva.

## Workflow

- Work on the requested milestone only. Do not implement future systems just because they appear in the design document.
- Preserve teammates' changes; read git status/diff before editing when the project is a Git repository. Never discard unrelated changes or rewrite history.
- Keep game state independent of graphics calls where possible, so headless tests and future multiplayer can reuse it.
- Use a small number of focused changes. Check imports, startup, and relevant tests; open the preview where the environment supports it.
- Report honestly what was tested, what was only inspected, and what remains unverified. Do not claim graphical or multiplayer validation without running it.
- Update `TASKS.md` when a task is finished, noting changes, test results, and limitations. Mark tasks complete only with evidence. Keep user decisions in `GAME_DESIGN.md`; don't silently rewrite rules.
- A debug camera reset may be useful for development, but must not become a gameplay restart. Final sessions end at graduation; a restart requires a new lobby.

## Default response after work

Summarize the changes, files touched, test results, template-compliance findings, and any unresolved decisions. Stop at the requested scope.
