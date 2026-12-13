# Sutro Baths · Picture and sound

The film is ready to watch as an MP4. This folder is for editing the scene, re-rendering a shot, or remixing the soundtrack. You can use the WAV files immediately.

To see how the camera sheds water as it comes back into the air, develop the example frame once with the wet window and once with a dry one. Look at the edges of the windows and the reflection of the clock.

## 1. Set up the color tools

Use a 64-bit Python environment on a machine with several GB of free memory. The included package versions were tested under Python 3.10 on Linux. You also need Blender 4.5 and its color data. The scripts read the AgX configuration from the Blender installation. They run outside Blender.

Extract the ZIP, open a terminal in `Sutro-Finishing` and install into a virtual environment.

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
```

In Windows PowerShell use `py -3.10 -m venv .venv` and then `.venv\Scripts\Activate.ps1`. Run the same pip command.

Blender can be on your PATH, at its usual application location, or at a path you specify. If the tools cannot locate the color files, append `--blender` and the path to your Blender executable or to its `4.5/datafiles/colormanagement/config.ocio` file. Keep the color files together with their lookup tables.

## 2. Try the example

The folder `example` holds one scene-linear, half-float camera exposure at native 4K. These two commands use the same source.

```bash
python develop.py example -o Wet
python develop.py example -o Dry --dry
```

Compare `Wet/SDR/0526.png` with `Dry/SDR/0526.png`. The difference comes from the water on the camera port. The water in the pool is already in the Blender image. The first wet frame takes longer as Numba compiles the optical calculation for your CPU. You can use `--hdr` to generate 16-bit PQ images as well. Standard image viewers may display PQ as dim or desaturated.

## 3. Render a change in Blender

Open `Sutro-Baths.blend` in Blender 4.5 LTS. Use the main scene in the Scene menu. Its animation starts at frame 1 and ends at 1440. Keep the 24 fps timing, 16∶9 aspect, camera, and linear RGB OpenEXR output. Save an edited copy in a separate folder before rendering. The supplied scene uses Cycles, 144 samples maximum, 20 samples minimum, 0.024 adaptive threshold, a 0.328-frame shutter and denoising. It is set to use a high-memory GPU. CPU rendering also works. For a quick test use 25% resolution and 16 samples.

Use **Render → Render Animation** for the selected range. The default path puts `Sutro_0001.exr` and subsequent frames in a folder named `Frames` beside the blend file. The scripts also accept names such as `0001.exr`. Keep a single view in that folder. The four stationary archival studies have their own aspect ratios and framing.

Run the following commands from this folder, substituting the path to your Frames directory. The first command grades a single image. The second processes a range. The third prepares both versions of an entire sequence.

```bash
python develop.py Frames/Sutro_0414.exr -o Springboard
python develop.py Frames -o Dive --range 385 576 --hdr
python develop.py Frames -o Feature --hdr
```

The endpoints are inclusive. Each 4K image uses about 40 MB per grade. Allow around 60 GB for 1,440 standard PNGs and the same again for HDR, plus space for EXRs and MP4s. The EXRs stay untouched. Each output folder contains frame records with source and output checksums. Repeating a command checks its finished frames before skipping them. Choose a fresh output folder after editing the inputs or color recipe.

For a cut from a longer shot, render an extra frame on either side of the requested range when feasible. The color correction uses those exposures only if they are available. To work with independent stills, use `--still`. If you change the water surface, camera path or timing, use `--dry` and revisit the synchronized splashes and sound.

## 4. Make an MP4

Install FFmpeg and ffprobe with zscale and the libx264 and libx265 encoders available on your PATH. The program checks the source PNGs and verifies the video dimensions, frame count, frame rate, timing, chapters and audio duration. It writes to a new MP4 only.

```bash
python assemble.py Dive Dive.mp4
python assemble.py Feature Sutro.mp4
python assemble.py Feature Sutro-HD.mp4 --hd
python assemble.py Feature Sutro-HDR.mp4 --hdr
python assemble.py Feature Gallery.mp4 --range 910 1015 --audio hall
```

Choose `--audio mix`, `--audio hall`, `--audio score` or `--audio none`. The default is the full mix. Extracted ranges stay synchronized to the original timeline and have straight cuts at both ends. Use a video editor for fades or retiming.

## How the look works

- **Lens and light.** The input is a linear Rec.709 exposure. The lens model spreads the red and blue channels slightly at the edges of the image, softens off-axis detail and adds a faint warm halo around bright reflections. Exposure and color change as the camera goes through the surface. Fine grain varies with picture brightness. Its pattern is fixed for each frame so reprocessing the same frame reproduces it.
- **Water on the window.** Frames 522 to 551 model a thinning film, capillary ripples and moving drops on a window 193 mm ahead of the lens. The measured waterline comes from the animated camera and pool surface. Refraction uses a nine-blade aperture with eleven shutter times and 73 pupil samples per time at 4K. This CPU implementation follows the production GPU calculation. Minor floating-point differences are expected.
- **Motion.** A bounded correction reduces color noise in diffuse light. It uses a check against neighboring exposures, fades near edges and moving glints, and turns off during the dive. Every output frame follows the corresponding render.
- **Standard version.** A custom print curve follows Blender’s AgX Medium High Contrast view. The stills are sRGB. The 8-bit H.264 movies preserve the graded code values in a limited-range BT.709 encode.
- **HDR version.** A separate grade starts from the linear scene, with ACES 2.0 at 1,000 nits for P3-D65. The PQ images use Rec.2020 primaries. The 10-bit HEVC film includes HDR10 mastering data and measured content light levels. The grain tapers off in specular highlights and deep shadows.

## Camera settings for the hall

The movie uses 1,440 distinct Cycles exposures at 24 frames per second. Its first frame is Blender frame 1 at time zero. To locate a particular exposure, subtract one from the Blender frame number and divide by 24. Motion blur uses a shutter of 0.328 frame, about 1/73 second. The stills use a shorter exposure to show details in motion.

The project opens with a 144-sample limit for examining individual frames. To reproduce the adaptive sampling settings of the film, use these inclusive ranges with Open Image Denoise.

| Blender frames | Maximum samples | Minimum | Noise threshold |
| --- | ---: | ---: | ---: |
| 1–95, 433–504 | 88 | 11 | 0.036 |
| 96–143, 216–231, 432, 505 | 116 | 14 | 0.031 |
| 144–215, 232–431, 517–1440 | 88 | 9 | 0.041 |
| 506–516 | 116 | 14 | 0.032 |

The final Blender scene brings together work from successive render passes. The chosen takes follow one camera path. Some sections predate the last revisions to the swimmers, wet hair, crowd and spray. A fresh render may show small differences in these details, reflections and noise. Device choice and denoising can also change individual pixels. The supplied movies include the optical and color treatment described above.

## The western shore

Use a separate directory for this twelve-second shot. The 4K exterior uses a 0.247-frame shutter, a limit of 84 samples, a minimum of 10 and a noise threshold of 0.040. The source scene is `Sutro-Baths-Western-Shore.blend`. Render the frames to RGB OpenEXR with Blender’s sequencer disabled, as in the hall. Pass `--shore` to use the daylight exposure for coastal haze, wet stone, glass and foam. A frame range can be as short as one image.

```sh
python develop.py shore-exr -o shore-print --shore --range 86 121
python assemble.py shore-print shore-extract.mp4 --range 86 121
```

Omit both ranges for the complete 288 frames. The developed files identify the camera, so assembly uses `shore/Coast.wav` automatically. The full mix also carries five optional sound captions. For a silent copy use `--audio none`. The two hall stems and HDR10 settings apply to the interior. Keep its files in a different directory.

## Sound in the hall

The three stereo Broadcast WAV files in `audio` are 24-bit, 48 kHz, one minute long. Frame 1 begins at sample 0. Each frame lasts 2,000 samples per channel. For a remix, align the two parts and start with both at unity gain. The file `Sutro-Baths.vtt` carries English sound captions for the full minute. When you assemble all 1,440 frames with the stereo mix, the script includes these captions as a selectable track in the MP4. Shorter edits and isolated stems omit the track.

| File | Content |
| --- | --- |
| `Sutro-Baths-stereo.wav` | Finished stereo mix |
| `Water-and-gallery.wav` | Pool, voices, movement, echoes and underwater sound |
| `An-afternoon-at-Sutro-Baths.wav` | Original instrumental score |

The score uses [Versilian Studios Chamber Orchestra 2 Community Edition](https://github.com/sgossner/VSCO-2-CE). The sound design layers original synthesis and spatial effects with [stephan’s pool recording](https://commons.wikimedia.org/wiki/File:Indoor_swimming_pool_hall.ogg), water sounds by [rubberduck](https://opengameart.org/content/40-cc0-water-splash-slime-sfx), [Peludo](https://opengameart.org/content/water-splash-and-sand-footsteps) and [Thimras](https://opengameart.org/content/ocean-splash), and [SpritePilot’s movement sounds](https://spritepilot.com/free-game-assets/sound-effects/movement). See the companion guide for architecture, costume and texture references.
