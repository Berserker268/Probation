# Probation — Game Design

**Working design updated 17 December 2026.** This document captures the original cooperative concept and later approved changes. It replaces the obsolete lab-related parts of the earlier proposal. It is not a claim that these features are already implemented.

## 1. Game concept

Probation is a lighthearted, cartoonish, first-person 3D university simulation for up to four friends. The players are mischievous students who cooperate to attend or proxy classes, complete academic activities, distract AI teachers, sneak around campus, and pass fictional exams.

The central goal is graduation with a good final CGPA. It is a cooperative comedy-stealth game, not primarily a competitive minigame race. Different players may earn different grades; success depends on helping one another. Do not replace the attendance, knowledge and cooperative exam mechanics with a score-only system.

The game continues even when a player fails a task, class, or course. Failure affects academic results and opportunities, not an immediate game-over. A session ends at graduation/results. No individual gameplay reset; a new run begins in a new lobby.

## 2. Campus and visual direction

Build an original low-poly, bright cartoon campus using simple 3D geometry and a coherent colour palette. Buildings should have distinct facades, windows, roofs, doors, entrance paths and recognizable landmarks. Wide paths, open areas and reachable room entrances support running, sneaking and future multiplayer.

Agreed initial north-to-south map:

| West | Centre | East |
|---|---|---|
| Academic building | Faculty offices | Exam hall |
| Library | Courtyard with fountain | Campus park (green space) |
| Cafeteria | Entrance plaza | Sports ground |

The main gate connects to the entrance plaza. Walking paths connect the campus. Add perimeter walls, trees, benches, a fountain, grass and field markings/goalposts where appropriate. The computer lab has been removed entirely; its old footprint is green space, not a new mandatory gameplay building.

The current Codex screenshot reports that additional residence halls and spawn positions outside their entrances have been prepared (Maple Hall is visible), bringing the reported building count to seven. Preserve this existing work; confirm the other hall name, spawn-selection rules and final placement from code/user rather than guessing. The preview currently starts at the main gate.

Campus interior priorities, once approved: academic classrooms, faculty office, exam hall, cafeteria and library. Make room entrances and wall-level collision compatible with interiors instead of permanently blocking doorways with solid whole-building bounds.

## 3. Daily gameplay

1. Start the day in the campus world.
2. Attend 1–3 scheduled classroom sessions per day; no lab sessions.
3. Complete daily activities or find fictional shortcuts with help from friends.
4. Attendance and completed activities update the academic state. Failed activities can affect grades; missing one class alone is not a direct grade penalty.
5. Exams occur after configured intervals. Eligibility is finalized before each relevant exam, not immediately after each missed class.
6. Continue through the remaining days to graduation/results.

The number of days, courses, timings and passing grade are not finalized. Keep them configurable. The day-ending rule should allow failures to be recorded and the session to proceed; do not create an indefinite soft-lock. Exact day exit / transition requirements need user confirmation.

## 4. Planned features (19)

| # | Feature | Intent |
|---|---|---|
| 1 | Multiplayer | Up to four cooperating players in a lobby; networking approach pending faculty approval. |
| 2 | First-person movement | Navigate, look around, and sprint; first-person camera only during gameplay. |
| 3 | University campus | Connected classrooms, offices, exam hall, library, cafeteria, outdoor areas and residence halls as confirmed. |
| 4 | Day progression | Scheduled classes and activities, progressing toward graduation. |
| 5 | AI teachers | Move/patrol, inspect, notice suspicious behaviour, investigate distractions and catch students. |
| 6 | AI students | Ambient students doing simple scripted or random activities so campus feels populated. |
| 7 | Item interaction | Pick up, hold, aim, throw and drop fictional props. |
| 8 | Distraction system | Players and thrown props divert teachers' attention so teammates can act. |
| 9 | Stamina | Sprinting consumes stamina; cafeteria snacks replenish it. |
| 10 | Proxy Attendance | Place a dummy on an empty chair while another player distracts the teacher; inspected dummies disappear. |
| 11 | Assignment Heist | Sneak into a restricted office, retrieve a fictional assignment token and deliver it to the submission point. |
| 12 | Cafeteria Chaos | Throw food, create distractions and collect snacks. |
| 13 | Attendance system | Track per-course attendance and apply exam eligibility thresholds. |
| 14 | Operation 100% | Sneak into the faculty room and use an in-game interaction to change official attendance before eligibility is finalized. |
| 15 | Knowledge system | Track academic knowledge separately from official attendance; attendance/proxying can grant exam insight. |
| 16 | Exam Day | Timed fictional exams with invigilators, questions, answer tokens and stealth. |
| 17 | Answer sharing | Cooperate by passing answers between players, with risk of detection. |
| 18 | Hidden books | Find books to reveal selected answers that players may not already know. |
| 19 | CGPA and graduation | Calculate academic results and conclude the session. |

Lab Disaster is removed; do not reintroduce it or computer-lab tasks. Tests of faculty feature-count requirements still need the official Lab 3 feature rubric. Avoid inflating the count with decorative assets alone.

## 5. Attendance and exam eligibility

Per course, track the number of scheduled classes and legitimate or successfully proxied attendance. Use precise thresholds:

| Official attendance | Consequence |
|---|---|
| 70% or more | Eligible for all exams |
| At least 50%, below 70% | Barred from one exam |
| At least 30%, below 50% | Barred from two exams |
| Below 30% | Fail the course |

- Skipping a single class does not immediately lower the grade; cumulative attendance affects future exam eligibility.
- A successfully proxied class counts toward attendance and knowledge. An inspected dummy is removed, so it does not count as a successful proxy.
- Operation 100% changes the **official attendance recorded in the fictional game** to 100% before an eligibility update. It does not grant actual learning, knowledge or insight.
- Store academic learning attendance separately from official attendance.
- The precise policy for selecting which exams are barred, repeated updates and how edited records interact with later classes is open. Confirm before implementing. Do not double-penalize a player for the same eligibility restriction.

## 6. Knowledge, insights and cooperative exams

Players are deliberately not able to answer everything on their own. Studying/attending and successful proxying grant knowledge.

At **100% knowledge-earning attendance**, a player has insight into **50% of the exam questions** (e.g., 10 of 20). Players at lower attendance should have less knowledge; the exact curve is not approved yet. A player who manually changes official attendance to 100% does not gain this benefit.

Design each exam's question pool to include:
- Class-only questions: cannot be learned from hidden books. Sharing an answer from an informed teammate is possible.
- Dual-source questions: class insight or books can reveal answers.
- Book-only questions: even the four fully attending players do not know these initially.

For an illustrative 20-question exam, reserve 3–4 questions that no player knows initially. Even if all four players have 100% knowledge-earning attendance, the team must find the books to answer these questions. Individual insight sets should differ enough to reward cooperation, while allowing some overlap.

Example distribution for planning, not a fixed exam schema: 11 class-only, 5 dual-source, 4 book-only. Four full-attendance players each know 10 answers from the first 16; collectively they can cover the first 16 if the exam generator is balanced. The last four require books.

Players can:
1. Answer independently using their own insight.
2. Pass answer tokens to other players.
3. Distract the invigilator to temporarily create an opportunity.
4. Sneak to hidden books and reveal answers.
5. Finish before the exam timer ends.

The actual quiz UI, answer representation, timer, passing threshold and detection penalties require design approval. Do not use real exam questions or connect to real academic services.

## 7. Academic grading

The user liked the following working weights, originally provided as an example; keep them configurable rather than treating them as immutable faculty policy.

| Assessment | Weight |
|---|---:|
| Quiz 1 | 10% |
| Quiz 2 | 10% |
| Assignment | 15% |
| Midterm | 25% |
| Final | 40% |
| **Total** | **100%** |

Track per-player, per-course results. Barred or failed assessments reduce the weighted result. Decide the final grade-point mapping, graduation logic for failed courses, and pass threshold before implementation. Keep the final results visible even when a player performs poorly.

## 8. Intended controls

| Input | Final action |
|---|---|
| WASD | Move |
| Mouse | Rotate first-person view |
| Left Shift | Sprint |
| E | Interact/pick up |
| F | Drop held item |
| Left mouse button | Aim |
| Right mouse button | Throw |

No gameplay camera mode switching or independent camera movement; the camera follows the player at eye level and rotates. No gameplay restart key. The current R preview shortcut reported by Codex is a development-only return-to-gate tool, not a final gameplay restart.

All controls must respect faculty-approved APIs. Document current template-compatible substitutes until missing callback permissions are clarified.

## 9. AI and multiplayer direction

- Teachers: simple scripted patrols, field-of-view/distance checks, distraction and inspection states first. Use manageable state machines, not complex AI or pathfinding unless requested.
- Students: ambient waypoint movement or idle activities. Prioritize believable population over complexity.
- Multiplayer: maximum four players. Cooperation is central to the exam and mischief systems. Plan shared world state and stable entity IDs from the beginning. A host-authoritative LAN design is a suggested simple approach, not an approved protocol; obtain permission for networking and agree on connection/disconnection rules.
- Separate gameplay logic from rendering, so future synchronization can reuse the same rules.

## 10. Design guardrails

- Do not copy another game's assets, characters, room designs or exact levels. Use our original campus and cartoon style.
- Do not add competitive game modes, shops, ID-card mechanics or other teammate-revision mechanics unless the user requests them later.
- No computer lab, single-player restart or unapproved OpenGL functions.
- Complete the current milestone in TASKS.md before expanding scope.
