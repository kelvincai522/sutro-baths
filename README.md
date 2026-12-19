# Sutro Baths

A reconstruction of San Francisco’s saltwater baths around 1900. The camera moves from the high promenade toward the pool, follows a dive beneath the water, then rises past the slides and clock gallery. A second camera follows the Pacific shore from the Cliff House toward Point Lobos.

This repository contains the Blender scene builders, animation and simulation code, color processing, sound tools, film assembly and checks. The packed Blender projects, movies and finishing archive are separate inputs. The source tree contains no copy of them. Generated caches, reference photographs, third-party assets, executables and audio samples stay outside Git.

| Film | Length | Frames at 24 fps | Camera |
| --- | ---: | ---: | --- |
| `Sutro-Baths-4K.mp4` | 60 s | 1,440 | Continuous tour inside the hall |
| `Sutro-Baths-Western-Shore-4K.mp4` | 12 s | 288 | Breakwater and western elevation |
| `Sutro-Baths-Coast-and-Hall-4K.mp4` | 72 s | 1,728 | Coast, then hall from 00:12 |

These three SDR films use 3840 × 2160 Rec.709 pictures, stereo audio at 48 kHz and optional English descriptions of sounds. The films are original computer animation. They interpret views taken in different years.

## Reusable Codex skills

Use these skills in this checkout or copy either directory from [.agents/skills](.agents/skills) into another project's `.agents/skills/`. Each includes a workflow, troubleshooting notes and a standalone Python 3.10+ checker. The location film checker also requires ffmpeg and ffprobe.

- [Blender MetaHuman](.agents/skills/blender-metahuman/SKILL.md) — Try “$blender-metahuman check the collar during this climbing shot and compare grip stability before and after retargeting.” Supply your own licensed character, rig and motion.
- [Blender Location Film](.agents/skills/blender-location-film/SKILL.md) — Try “$blender-location-film reconstruct this railway station from the attached photos and make a 20-second tour at 24 fps.” Choose the location, camera path and delivery settings for each production.

The commands below are specific to the Sutro Baths films.

## Render a frame

Use Python 3.10 or newer and Blender 4.5 LTS. The helper scripts use only Python’s standard library and the Python API bundled with Blender. They default to the CPU. Set `BLENDER` to the Blender executable or pass `--blender PATH` if it is outside your PATH.

Put your copies of the projects in a local directory named `shots`, or supply their absolute paths. Try a small exposure first.

```bash
python3 tools/frame.py shots/Sutro-Baths.blend 416 --preview
python3 tools/frame.py shots/Sutro-Baths-Western-Shore.blend 272 --shore --preview
```

The previews are linear RGB, half-float OpenEXRs at 960 × 540. For a full-size exposure omit `--preview`. On an NVIDIA machine with a supported GPU, a full-size section can be rendered with

```bash
python3 tools/frame.py shots/Sutro-Baths.blend 414 --last 424 --device OPTIX
```

Files go to `renders/hall` or `renders/shore`. The preview directories have a separate suffix. The launcher refuses to replace an existing output frame, leaves the input project untouched and disables automatic script execution. Use `--dry-run` to print the Blender command. The camera projects are large. Check available RAM and GPU memory with a single frame before queuing a range.

## Finish a shot

If you have `Sutro-Baths-finishing.zip`, extract it outside the checkout. The archive contains the matching audio, camera-window data and an example exposure. [Picture and sound instructions](production/atelier/Sutro-Finishing/README.md) cover developing linear EXRs, matching adjoining frames, the water film on the lens, sound mixes and captions.

The playable Blender files have their animation, geometry, images and sound packed internally. The release color transform and optical processing run after the render. The production directory includes earlier stages of the scene. Rebuilding from raw ingredients requires the external inputs and intermediate bakes described in the [production notes](docs/production.md).

## Verify a film

Install FFmpeg and FFprobe and put your copies of the videos in `outputs`. Use the optional decoding pass to check every presentation timestamp and catch repeated frames.

```bash
python3 -m unittest discover -s tests
python3 tools/verify.py hall outputs/Sutro-Baths-4K.mp4 --decode
python3 tools/verify.py shore outputs/Sutro-Baths-Western-Shore-4K.mp4 --decode
python3 tools/verify.py combined outputs/Sutro-Baths-Coast-and-Hall-4K.mp4 --decode
```

[Production notes](docs/production.md) · [Evidence and credits](docs/evidence.md)
