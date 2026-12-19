# Probation — 30-Cue Cartoon SFX Pack

Bright, lighthearted cartoon 3D university comedy-stealth game. All cues synthesized 100% locally with `sfx.py` (numpy + Python stdlib) and encoded/verified with ffmpeg. No external samples or services.

## Format

- WAV: 44,100 Hz, 16-bit PCM (`pcm_s16le`)
- OGG: 44,100 Hz, Vorbis, `-q:a 6`
- Channels: mono for 29 cues; stereo only for `fountain-loop`
- One-shots: DC removed, 1.5 ms fade-in, raised-cosine fade to digital silence over the last ≥12 ms, first and last sample = 0
- Peak targets: −3.0 to −2.0 dBFS for most cues; softer for footsteps (−7/−8 dBFS), `book-page-flip` (−7), `answer-pass` (−6), `fountain-loop` (≤ −6)

## Cue list & measurements

`max_volume` = ffmpeg `volumedetect` sample peak; TP = EBU R128 true peak.

| # | Cue | Target | Measured (WAV) | Samples | Ch | WAV max dB | WAV TP dBTP | OGG max dB | OGG TP dBTP | WAV+OGG | Result |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | `footstep-indoor-1` | 0.150s | 0.150s | 6615 | 1 | -7.0 | -6.6 | -7.0 | -6.7 | yes | PASS |
| 2 | `footstep-indoor-2` | 0.150s | 0.150s | 6615 | 1 | -7.0 | -7.0 | -6.9 | -6.9 | yes | PASS |
| 3 | `footstep-outdoor-1` | 0.180s | 0.180s | 7938 | 1 | -8.0 | -7.7 | -7.7 | -7.3 | yes | PASS |
| 4 | `footstep-outdoor-2` | 0.180s | 0.180s | 7938 | 1 | -8.0 | -7.4 | -8.3 | -8.1 | yes | PASS |
| 5 | `sprint-pant-low-stamina` | 0.450s | 0.450s | 19845 | 1 | -3.0 | -3.0 | -2.9 | -2.9 | yes | PASS |
| 6 | `door-open` | 0.450s | 0.450s | 19845 | 1 | -2.5 | -1.6 | -2.2 | -1.9 | yes | PASS |
| 7 | `door-close` | 0.350s | 0.350s | 15435 | 1 | -2.0 | -2.0 | -1.9 | -1.9 | yes | PASS |
| 8 | `school-bell` | 2.200s | 2.200s | 97020 | 1 | -2.0 | -2.0 | -2.1 | -2.1 | yes | PASS |
| 9 | `fountain-loop` | 10.000s | 10.000s | 441000 | 2 | -12.0 | -11.6 | -12.3 | -12.0 | yes | PASS |
| 10 | `item-pickup` | 0.200s | 0.200s | 8820 | 1 | -2.0 | -2.0 | -2.1 | -2.1 | yes | PASS |
| 11 | `item-drop` | 0.200s | 0.200s | 8820 | 1 | -3.0 | -3.0 | -3.0 | -3.0 | yes | PASS |
| 12 | `item-throw` | 0.250s | 0.250s | 11025 | 1 | -3.0 | -2.5 | -2.7 | -2.5 | yes | PASS |
| 13 | `prop-impact-distraction` | 0.450s | 0.450s | 19845 | 1 | -2.0 | -1.8 | -1.9 | -1.7 | yes | PASS |
| 14 | `food-splat` | 0.350s | 0.350s | 15435 | 1 | -2.0 | -1.2 | -2.0 | -1.4 | yes | PASS |
| 15 | `snack-eat` | 0.600s | 0.600s | 26460 | 1 | -2.5 | -1.3 | -2.6 | -1.5 | yes | PASS |
| 16 | `teacher-suspicious` | 0.350s | 0.350s | 15435 | 1 | -2.5 | -2.4 | -2.6 | -2.5 | yes | PASS |
| 17 | `teacher-alert-whistle` | 0.600s | 0.600s | 26460 | 1 | -2.0 | -2.0 | -1.9 | -1.8 | yes | PASS |
| 18 | `detention-bell` | 0.700s | 0.700s | 30870 | 1 | -2.0 | -2.0 | -2.0 | -2.0 | yes | PASS |
| 19 | `dummy-place` | 0.350s | 0.350s | 15435 | 1 | -3.0 | -3.0 | -3.0 | -3.0 | yes | PASS |
| 20 | `dummy-poof` | 0.400s | 0.400s | 17640 | 1 | -3.0 | -3.0 | -3.2 | -3.2 | yes | PASS |
| 21 | `assignment-grab` | 0.450s | 0.450s | 19845 | 1 | -2.5 | -2.2 | -2.1 | -2.0 | yes | PASS |
| 22 | `assignment-submit` | 0.500s | 0.500s | 22050 | 1 | -2.0 | -2.0 | -2.0 | -2.0 | yes | PASS |
| 23 | `op100-typing` | 1.200s | 1.200s | 52920 | 1 | -2.0 | -2.0 | -2.0 | -2.0 | yes | PASS |
| 24 | `op100-success` | 0.700s | 0.700s | 30870 | 1 | -2.0 | -2.0 | -2.1 | -2.1 | yes | PASS |
| 25 | `book-page-flip` | 0.250s | 0.250s | 11025 | 1 | -7.0 | -6.5 | -8.1 | -7.3 | yes | PASS |
| 26 | `answer-pass` | 0.300s | 0.300s | 13230 | 1 | -6.0 | -5.7 | -5.2 | -5.1 | yes | PASS |
| 27 | `exam-tick-urgent` | 0.150s | 0.150s | 6615 | 1 | -2.5 | -2.5 | -2.7 | -2.6 | yes | PASS |
| 28 | `ui-click` | 0.080s | 0.080s | 3528 | 1 | -3.0 | -3.0 | -3.1 | -3.1 | yes | PASS |
| 29 | `ui-confirm` | 0.300s | 0.300s | 13230 | 1 | -2.5 | -2.4 | -2.6 | -2.5 | yes | PASS |
| 30 | `ui-error` | 0.250s | 0.250s | 11025 | 1 | -3.0 | -3.0 | -2.9 | -2.9 | yes | PASS |

## fountain-loop

- Exact 10.000 s (441,000 samples), stereo, integrated loudness WAV -21.9 LUFS / OGG -22.2 LUFS (target ≈ −22 LUFS).
- Built on a periodic time axis: circular FFT filtering, integer-cycle LFOs, and droplets wrapped modulo the loop length, so the end joins the start with no crossfade dip.
- Seam check (WAV): sample jump across end→start L 0.0145 / R 0.0104, vs max adjacent-sample jump inside the loop L 0.177 / R 0.174 — seam is far smaller than normal waveform motion.
- Energy at seam: RMS last 50 ms -26.37 dB, first 50 ms -25.97 dB, overall -27.04 dB — no dip.
- L/R correlation 0.29 (decorrelated stereo).

## Sound design summary

- `footstep-indoor-1` — crisp high-passed shoe-tap transient + 240 Hz heel/tile body resonance
- `footstep-indoor-2` — variation: brighter click (2.3 kHz HP), 285 Hz body, shorter decay
- `footstep-outdoor-1` — swept band-pass rustle/crunch + soft 95 Hz muted thump
- `footstep-outdoor-2` — variation: darker rustle band, 82 Hz thump
- `sprint-pant-low-stamina` — formant-filtered (3 formants drifting down) airy exhale + low 190→120 Hz huff
- `door-open` — metallic latch click, then stick-slip wooden creak with harmonic glide 330→520 Hz
- `door-close` — 130→62 Hz wooden thud + latch click at 0.11 s
- `school-bell` — inharmonic metallic partials on 1.65 kHz, 20 Hz hammer-strike modulation to 1.35 s, resonant ring-out
- `fountain-loop` — filtered trickle bed + low-mid babble + high sparkle + ~70 resonant droplets per channel
- `item-pickup` — sine pop bending 380→1500 Hz + mouth-pop noise transient
- `item-drop` — 210→75 Hz body + muted noise transient
- `item-throw` — band-pass noise swept 0.5→3.1→0.5 kHz, sine-shaped envelope
- `prop-impact-distraction` — bright inharmonic clink + 3 decaying micro-bounces with rising pitch
- `food-splat` — wet noise burst, resonant sweep 3.8 kHz→300 Hz, low body, 7 bubbly micro-pops
- `snack-eat` — 3 crackle bites (grain-modulated HP noise) then E6–G6–B6–E7 sparkle
- `teacher-suspicious` — marimba bop + woodwind glide E5→A5 (rising fourth, inquisitive)
- `teacher-alert-whistle` — ~3.0 kHz whistle with 28 Hz pea-trill FM/AM + breath air
- `detention-bell` — heavy low thud + buzzy A2/B♭2/A3 saw cluster (minor 2nd) with comic droop
- `dummy-place` — soft 160→70 Hz cardboard thump + rubbery up/down squeak
- `dummy-poof` — airy puff burst + C6–E6–G6–E6–C6 sparkle
- `assignment-grab` — grainy paper rustle + sneaky E5→G5 pizzicato accent
- `assignment-submit` — rubber-stamp thud + C6/G6 bell ding
- `op100-typing` — 11 varied keystrokes incl. 2 spacebars, ending with a heavier Enter
- `op100-success` — main cartoon motif G5–A5–C6–E6 on marimba+bell, plus B6 sparkle tail
- `book-page-flip` — swept high paper friction with crackle grains + soft settle flap
- `answer-pass` — paper-slide noise rising 1.8→5.3 kHz + faint zip tone
- `exam-tick-urgent` — sharp noise impulse + high-Q 3.15/4.72/6.3 kHz escapement resonances
- `ui-click` — tight C6 marimba pop + tiny click
- `ui-confirm` — C6 → G6 bell chime (perfect fifth)
- `ui-error` — hollow descending G3 → E3 double-bonk with slight pitch droop

## Verification

All 60 files (30 WAV + 30 OGG) checked with `ffprobe` (codec, 44,100 Hz, channel count, exact sample count) and `ffmpeg -af volumedetect` (plus EBU R128 true peak). Pass criteria: 44.1 kHz, correct channels, exact target duration, max_volume ≤ −1.0 dB, true peak ≤ −1.0 dBTP.

**Result: ALL 60 FILES PASS — zero clipping.**

Re-run: `python3 sfx.py` (render + verify) or `python3 sfx.py --verify-only`.
