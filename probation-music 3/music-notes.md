# Probation — Original Game Soundtrack Notes

Generated 100% locally and free with Python (`numpy`, `wave`, `math`) and `ffmpeg`.
Reproducible generator scripts: `score.py` and `synth.py`.

## Shared Musical Architecture
- **Shared 4-Note Cartoon Motif:** Scale degrees `5 – 6 – 1' – 3'` (`G – A – C – E` in C major) with a bouncy rhythmic pick-up. Introduced prominently by the whistled lead in `01-title-screen`, woven into `03-main-gate-plaza` (C), `04-courtyard-fountain` (G: `D–E–G–B`), `05-campus-park` (F: `C–D–F–A`), `06-sports-ground` (C), and quoted triumphantly in `14-stinger-graduation-pass` (C).
- **Outdoor Zone Key Compatibility:** All four outdoor zones sit in closely related keys for smooth crossfades:
  - Main Gate & Entrance Plaza: **C major**
  - Courtyard with Fountain: **G major** (1 sharp; also features a −3.5 dB mid-range EQ carve at 800 Hz–2.5 kHz for fountain SFX & chatter)
  - Campus Park: **F major** (1 flat)
  - Sports Ground: **C major** (Mixolydian/funky)
- **Seamless Looping & Mastering:** Every loop uses circular note wrap-around and circular FFT stereo reverb, followed by static linear gain + transparent peak limiting (`alimiter` at −1.5 dBTP) so gain at `t = 0` and `t = T_end` is identical with zero pumping or boundary clicks.
- **Export Formats:** 44,100 Hz stereo 16-bit PCM `.wav` and 44,100 Hz stereo Vorbis (`-q:a 6`) `.ogg` for all 16 tracks (32 audio files total).

## Track Summary & Verified Loudness

| # | Slug | Title | Type | BPM | Key | Bars | Duration | Target LUFS | WAV LUFS / Peak | OGG LUFS / Peak | Sample Rate |
|---|---|---|---|---:|---|---:|---:|---:|---|---|---|
| 1 | `01-title-screen` | Title Screen & Student Creation | Loop | 116 | C major | 28 | 57.931s | -16.0 | -16.00 LUFS / -1.81 dBTP | -15.96 LUFS / -1.88 dBTP | 44100 Hz stereo |
| 2 | `02-residence-halls` | Residence Halls (Malancho & Nikunjo) | Loop | 98 | F major | 18 | 44.082s | -20.0 | -20.00 LUFS / -6.16 dBTP | -19.97 LUFS / -6.20 dBTP | 44100 Hz stereo |
| 3 | `03-main-gate-plaza` | Main Gate & Entrance Plaza | Loop | 112 | C major | 28 | 60.000s | -16.0 | -16.00 LUFS / -1.53 dBTP | -15.98 LUFS / -1.38 dBTP | 44100 Hz stereo |
| 4 | `04-courtyard-fountain` | Courtyard with Fountain | Loop | 104 | G major | 26 | 60.000s | -16.0 | -16.01 LUFS / -1.67 dBTP | -15.99 LUFS / -1.68 dBTP | 44100 Hz stereo |
| 5 | `05-campus-park` | Campus Park (Green Space) | Loop | 90 | F major | 16 | 42.667s | -16.0 | -16.00 LUFS / -5.72 dBTP | -15.95 LUFS / -5.64 dBTP | 44100 Hz stereo |
| 6 | `06-sports-ground` | Sports Ground | Loop | 128 | C major | 24 | 45.000s | -16.0 | -15.99 LUFS / -3.50 dBTP | -15.99 LUFS / -3.53 dBTP | 44100 Hz stereo |
| 7 | `07-academic-building` | Academic Building (Onnesha Classrooms) | Loop | 108 | A minor | 28 | 62.222s | -16.0 | -16.00 LUFS / -1.49 dBTP | -15.98 LUFS / -1.40 dBTP | 44100 Hz stereo |
| 8 | `08-faculty-offices` | Faculty Offices (Surjodoy) | Loop | 102 | D minor | 20 | 47.059s | -16.0 | -16.00 LUFS / -2.06 dBTP | -15.96 LUFS / -2.05 dBTP | 44100 Hz stereo |
| 9 | `09-exam-hall` | Exam Hall | Loop | 122 | E minor | 32 | 62.951s | -16.0 | -16.00 LUFS / -1.48 dBTP | -15.97 LUFS / -1.33 dBTP | 44100 Hz stereo |
| 10 | `09b-exam-hall-urgent` | Exam Hall (Final 30s Urgent Variant) | Loop | 136 | E minor | 16 | 28.235s | -16.0 | -16.00 LUFS / -1.49 dBTP | -15.98 LUFS / -1.35 dBTP | 44100 Hz stereo |
| 11 | `10-aysha-abed-library` | Aysha Abed Library | Loop | 88 | A minor / Dorian | 22 | 60.000s | -20.0 | -20.00 LUFS / -5.59 dBTP | -19.97 LUFS / -5.59 dBTP | 44100 Hz stereo |
| 12 | `11-tripti-cafeteria` | Tripti Cafeteria | Loop | 124 | Bb major | 32 | 61.935s | -16.0 | -16.00 LUFS / -1.79 dBTP | -16.00 LUFS / -1.92 dBTP | 44100 Hz stereo |
| 13 | `12-stinger-caught` | Teacher Suspicion / Caught (1-bar Sting) | One-shot | 120 | D minor / dim | 1 | 2.600s | -16.0 | -16.00 LUFS / -4.32 dBTP | -16.05 LUFS / -4.29 dBTP | 44100 Hz stereo |
| 14 | `13-loop-detention-5s` | Detention Loop (5s) | Loop | 96 | Bb minor | 2 | 5.000s | -16.0 | -16.00 LUFS / -4.08 dBTP | -16.00 LUFS / -4.19 dBTP | 44100 Hz stereo |
| 15 | `14-stinger-graduation-pass` | Graduation / Results — Pass | One-shot | 120 | C major | 3.5 | 7.500s | -16.0 | -16.01 LUFS / -5.21 dBTP | -16.00 LUFS / -5.15 dBTP | 44100 Hz stereo |
| 16 | `15-stinger-course-fail` | Graduation / Results — Course Fail | One-shot | 104 | C minor | 2 | 4.600s | -16.0 | -15.99 LUFS / -5.19 dBTP | -15.98 LUFS / -5.30 dBTP | 44100 Hz stereo |

## Detailed Track Notes

### `01-title-screen` — Title Screen & Student Creation
- **Files:** `01-title-screen.wav` (9979.6 KB), `01-title-screen.ogg` (1130.9 KB)
- **Specs:** 116 BPM | C major | 28 bars | 57.931s | Loop
- **Loudness:** Target -16.0 LUFS | Measured WAV -16.00 LUFS (-1.81 dBTP) | OGG -15.96 LUFS (-1.88 dBTP)
- **Instrumentation:** Pizzicato strings, upright bass, whistled lead (vibrato + breath), light snare brushes, soft kick
- **Motif:** Primary statement — introduces the 4-note cartoon motif (G–A–C–E / scale degrees 5–6–1'–3') in swung whistle & pizzicato
- **Mix Notes:** Bouncy swing (14% off-beat swing); A/B/A'/Tag 28-bar form; seamless circular reverb

### `02-residence-halls` — Residence Halls (Malancho & Nikunjo)
- **Files:** `02-residence-halls.wav` (7593.8 KB), `02-residence-halls.ogg` (942.6 KB)
- **Specs:** 98 BPM | F major | 18 bars | 44.082s | Loop
- **Loudness:** Target -20.0 LUFS | Measured WAV -20.00 LUFS (-6.16 dBTP) | OGG -19.97 LUFS (-6.20 dBTP)
- **Instrumentation:** Acoustic guitar (fingerpicked), Rhodes electric piano (bell tine + tremolo), soft shaker
- **Motif:** None (cozy morning wake-up contrast)
- **Mix Notes:** Mastered to -20 LUFS for calm interior ambience; 18-bar A/B/Turnaround form

### `03-main-gate-plaza` — Main Gate & Entrance Plaza
- **Files:** `03-main-gate-plaza.wav` (10336 KB), `03-main-gate-plaza.ogg` (1244.1 KB)
- **Specs:** 112 BPM | C major | 28 bars | 60.000s | Loop
- **Loudness:** Target -16.0 LUFS | Measured WAV -16.00 LUFS (-1.53 dBTP) | OGG -15.98 LUFS (-1.38 dBTP)
- **Instrumentation:** Marimba, strummed acoustic guitar, light brass stabs, upright bass, crisp outdoor percussion
- **Motif:** Woven into marimba lead (G–A–C–E) across A, A', and C sections
- **Mix Notes:** Outdoor base layer in C major; exact 60.000s (28 bars) seamless loop

### `04-courtyard-fountain` — Courtyard with Fountain
- **Files:** `04-courtyard-fountain.wav` (10336 KB), `04-courtyard-fountain.ogg` (1204.5 KB)
- **Specs:** 104 BPM | G major | 26 bars | 60.000s | Loop
- **Loudness:** Target -16.0 LUFS | Measured WAV -16.01 LUFS (-1.67 dBTP) | OGG -15.99 LUFS (-1.68 dBTP)
- **Instrumentation:** Nylon guitar, vibraphone (4.8 Hz tremolo), soft flute, muted bass, light rimshot & shaker
- **Motif:** Subtle flute echo transposed to G major (D–E–G–B)
- **Mix Notes:** Outdoor-compatible G major; -3.5 dB mid-range EQ carve (800 Hz–2.5 kHz, centered 1.5 kHz) leaving room for fountain SFX & chatter; exact 60.000s

### `05-campus-park` — Campus Park (Green Space)
- **Files:** `05-campus-park.wav` (7350.1 KB), `05-campus-park.ogg` (821.6 KB)
- **Specs:** 90 BPM | F major | 16 bars | 42.667s | Loop
- **Loudness:** Target -16.0 LUFS | Measured WAV -16.00 LUFS (-5.72 dBTP) | OGG -15.95 LUFS (-5.64 dBTP)
- **Instrumentation:** Kalimba, warm chorus pad, light woodwinds (flute), sparse shaker & woodblock
- **Motif:** Subtle flute echo transposed to F major (C–D–F–A)
- **Mix Notes:** Outdoor-compatible F major; airy 16-bar A/B breather

### `06-sports-ground` — Sports Ground
- **Files:** `06-sports-ground.wav` (7752 KB), `06-sports-ground.ogg` (993 KB)
- **Specs:** 128 BPM | C major | 24 bars | 45.000s | Loop
- **Loudness:** Target -16.0 LUFS | Measured WAV -15.99 LUFS (-3.50 dBTP) | OGG -15.99 LUFS (-3.53 dBTP)
- **Instrumentation:** Funky electric bass, claps, punchy drums, bright synth brass
- **Motif:** Playful synth-brass riff quoting G–A–C–E in C Mixolydian/major
- **Mix Notes:** Outdoor-compatible C major; exact 45.000s (24 bars) driving upbeat loop

### `07-academic-building` — Academic Building (Onnesha Classrooms)
- **Files:** `07-academic-building.wav` (10718.8 KB), `07-academic-building.ogg` (1195.2 KB)
- **Specs:** 108 BPM | A minor | 28 bars | 62.222s | Loop
- **Loudness:** Target -16.0 LUFS | Measured WAV -16.00 LUFS (-1.49 dBTP) | OGG -15.98 LUFS (-1.40 dBTP)
- **Instrumentation:** Ticking woodblock, crisp staccato upright piano, plucked cello (low pizzicato), subtle bassoon
- **Motif:** None (focused sneaky classroom motif)
- **Mix Notes:** 28-bar A/B/A'/Tag form with bassoon countermelody in B & Tag

### `08-faculty-offices` — Faculty Offices (Surjodoy)
- **Files:** `08-faculty-offices.wav` (8106.7 KB), `08-faculty-offices.ogg` (928.1 KB)
- **Specs:** 102 BPM | D minor | 20 bars | 47.059s | Loop
- **Loudness:** Target -16.0 LUFS | Measured WAV -16.00 LUFS (-2.06 dBTP) | OGG -15.96 LUFS (-2.05 dBTP)
- **Instrumentation:** Walking double bass, bass clarinet, muted trumpet, rimshots, brushed hi-hat
- **Motif:** None (classic cartoon heist tiptoe)
- **Mix Notes:** Swung D-minor stealth groove; 20-bar A/B/Heist-Tag form

### `09-exam-hall` — Exam Hall
- **Files:** `09-exam-hall.wav` (10844.3 KB), `09-exam-hall.ogg` (1266.6 KB)
- **Specs:** 122 BPM | E minor | 32 bars | 62.951s | Loop
- **Loudness:** Target -16.0 LUFS | Measured WAV -16.00 LUFS (-1.48 dBTP) | OGG -15.97 LUFS (-1.33 dBTP)
- **Instrumentation:** Fast pizzicato strings, clock-tick woodblock percussion, tight synth pulse, xylophone
- **Motif:** None (high-stakes comic clock tension)
- **Mix Notes:** 32-bar A/B/A'/B' loop with octave lift in final 8 bars

### `09b-exam-hall-urgent` — Exam Hall (Final 30s Urgent Variant)
- **Files:** `09b-exam-hall-urgent.wav` (4864 KB), `09b-exam-hall-urgent.ogg` (585 KB)
- **Specs:** 136 BPM | E minor | 16 bars | 28.235s | Loop
- **Loudness:** Target -16.0 LUFS | Measured WAV -16.00 LUFS (-1.49 dBTP) | OGG -15.98 LUFS (-1.35 dBTP)
- **Instrumentation:** Double-time 16th-note clock-tick percussion, faster pizzicato strings, urgent tight synth pulse, frantic xylophone, driving kick/snare
- **Motif:** Escalated 136 BPM variant of Exam Hall for final 30s of the 150s timer
- **Mix Notes:** 16-bar A/B loop with full octave lift on bars 9–16

### `10-aysha-abed-library` — Aysha Abed Library
- **Files:** `10-aysha-abed-library.wav` (10336 KB), `10-aysha-abed-library.ogg` (1250.3 KB)
- **Specs:** 88 BPM | A minor / Dorian | 22 bars | 60.000s | Loop
- **Loudness:** Target -20.0 LUFS | Measured WAV -20.00 LUFS (-5.59 dBTP) | OGG -19.97 LUFS (-5.59 dBTP)
- **Instrumentation:** Felt piano (low-passed soft hammer), soft harp & celesta, muted pizzicato, brushed hi-hat
- **Motif:** None (hushed tip-toe mystery)
- **Mix Notes:** Mastered to -20 LUFS; exact 60.000s (22 bars) seamless loop

### `11-tripti-cafeteria` — Tripti Cafeteria
- **Files:** `11-tripti-cafeteria.wav` (10669.4 KB), `11-tripti-cafeteria.ogg` (1328 KB)
- **Specs:** 124 BPM | Bb major | 32 bars | 61.935s | Loop
- **Loudness:** Target -16.0 LUFS | Measured WAV -16.00 LUFS (-1.79 dBTP) | OGG -16.00 LUFS (-1.92 dBTP)
- **Instrumentation:** Honky-tonk piano (detuned dual-string unison), off-beat ska horn stabs, bouncy bass, playful ska drums
- **Motif:** None (slapstick funk-ska chaos)
- **Mix Notes:** 32-bar A/B/A'/B' loop trading honky-tonk & brass leads

### `12-stinger-caught` — Teacher Suspicion / Caught (1-bar Sting)
- **Files:** `12-stinger-caught.wav` (448 KB), `12-stinger-caught.ogg` (56.7 KB)
- **Specs:** 120 BPM | D minor / dim | 1 bars | 2.600s | One-shot
- **Loudness:** Target -16.0 LUFS | Measured WAV -16.00 LUFS (-4.32 dBTP) | OGG -16.05 LUFS (-4.29 dBTP)
- **Instrumentation:** Sharp brass stabs, muted trumpet pitch-drop, bass clarinet, bassoon, xylophone chromatic run, rimshot & crash
- **Motif:** None (comic diminished caught sting)
- **Mix Notes:** 1-bar (2.0s) comic sting + 0.6s clean reverb tail (2.600s one-shot)

### `13-loop-detention-5s` — Detention Loop (5s)
- **Files:** `13-loop-detention-5s.wav` (861.4 KB), `13-loop-detention-5s.ogg` (79.7 KB)
- **Specs:** 96 BPM | Bb minor | 2 bars | 5.000s | Loop
- **Loudness:** Target -16.0 LUFS | Measured WAV -16.00 LUFS (-4.08 dBTP) | OGG -16.00 LUFS (-4.19 dBTP)
- **Instrumentation:** Goofy wah-wah muted trombone (with comic pitch droops), tuba oompah, woodblock/rimshot, soft honky-tonk plinks
- **Motif:** None (goofy detention loop)
- **Mix Notes:** Exact 5.000s (2 bars at 96 BPM) seamless loop

### `14-stinger-graduation-pass` — Graduation / Results — Pass
- **Files:** `14-stinger-graduation-pass.wav` (1292.1 KB), `14-stinger-graduation-pass.ogg` (158.5 KB)
- **Specs:** 120 BPM | C major | 3.5 bars | 7.500s | One-shot
- **Loudness:** Target -16.0 LUFS | Measured WAV -16.01 LUFS (-5.21 dBTP) | OGG -16.00 LUFS (-5.15 dBTP)
- **Instrumentation:** Triumphant fanfare brass, tuba, marching snare roll & cadence, crash cymbal
- **Motif:** Triumphant brass fanfare quoting the 4-note cartoon motif (G–A–C–E -> C6)
- **Mix Notes:** 7.500s one-shot with clean reverb decay

### `15-stinger-course-fail` — Graduation / Results — Course Fail
- **Files:** `15-stinger-course-fail.wav` (792.5 KB), `15-stinger-course-fail.ogg` (53.9 KB)
- **Specs:** 104 BPM | C minor | 2 bars | 4.600s | One-shot
- **Loudness:** Target -16.0 LUFS | Measured WAV -15.99 LUFS (-5.19 dBTP) | OGG -15.98 LUFS (-5.30 dBTP)
- **Instrumentation:** Quirky descending chromatic bassoon, tuba, muted trombone droop, tiny rimshot
- **Motif:** None (comic descending fail cadence)
- **Mix Notes:** 4.600s one-shot with clean decay

