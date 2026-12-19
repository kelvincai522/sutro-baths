---
name: blender-location-film
description: Reconstruct a historical or contemporary place, interior, exterior or imagined environment in Blender and produce a photorealistic camera tour. Use for reference matching, realistic scene building, fly-through planning, animation, render review and final movie verification.
---

# Blender location film

Work from the requested place, era and output. Reuse an existing scene when appropriate. For a review or a still image, use only the relevant stages.

## Define the shot

- Record subject, date or design intent, reference views, time of day, camera route, duration, frame rate, dimensions, audio and deliverables. Resolve conflicting references by date and viewpoint. Keep aesthetic references separate from evidence about real geometry.
- Convert duration to a frame budget at the exact rational rate. For a non-integral result report the chosen frame count and resulting duration. Use half-open edit ranges. For example, a 12-second exterior followed by a 60-second interior at 24 fps uses [0,288) and [288,1728). For Blender starting at 1, render 1–288 and 289–1728. Change these numbers for each brief.
- Work in the user-designated project storage. Keep reference media, third-party assets, caches and outputs out of public Git. Record reusable build code and portable configuration separately.

## Build and review

Read [Location production](references/production.md) for reference calibration, realism fixes, render recovery and handoff.

1. Assemble a dated evidence sheet. Set real units and block out the site, skyline, approaches and adjacent rooms. Match at least one useful camera and test against independent landmarks where available.
2. Make a timed low-resolution animatic. Inspect camera clearance, parallax, eye height, speed, focus and shot joins. Check what becomes visible through glazing, openings, reflections and exits.
3. Build detail in order of screen coverage. Light a neutral-material pass before tuning surfaces. Anchor scale with people, fixtures and wear. Direct activity with physically plausible contacts. For close character work use the companion blender-metahuman skill when applicable.
4. Render representative frames at delivery resolution and short moving sections at the planned cadence. Include the hardest transition, busiest action and darkest view. Review at normal speed and at pixel scale. When independent review is requested, give reviewers unlabeled matched clips and collect frame-specific evidence before revising. Report unresolved defects honestly.
5. Render verified chunks, assemble in edit order and check the encoded result. Deliver the requested stills or movie, editable source when requested, and a concise record of assumptions, verification and missing dependencies. Publish only to authorized destinations.

## Check a movie

Run from the skill directory with Python 3.10+, ffprobe and ffmpeg. Substitute the actual output spec. For footage labeled 23.976 verify the exact rate and use --fps 24000/1001 when that is the intended fraction. Omit --require-audio for silent work.

```sh
python3 scripts/check_delivery.py film.mp4 --width 3840 --height 2160 --fps 24 --frames 1728 --require-audio
```

The checker tests frame timestamps, count, dimensions, stream rate, optional audio presence and decoding. It cannot identify a repeated picture with a valid timestamp, a wrong edit, bad sync, or a poor grade. Compare decoded frames with source frames at cuts and review audio separately.
