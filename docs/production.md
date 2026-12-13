# From the survey to the finished film

## Working with a delivered scene

Open the hall or the shore project in Blender and use its active scene. Both use metric geometry and one-based frame numbers. Frame 1 is time zero. At 24 frames per second, frame *f* starts at (*f* − 1) ÷ 24 seconds. Each picture accounts for 2,000 stereo samples at 48 kHz.

The camera, light, cloth, bubbles and figures live in the Blender files. A new exposure uses the latest integrated scene. The film draws from a series of checked versions of that scene. The exact look of a fresh render can change with the Cycles version and device, particularly around reflections and the edges of moving spray.

The [frame launcher](../tools/frame.py) sets up a separate Blender process. The [Blender entry point](../tools/shoot.py) selects motion blur and sampling by frame. Keep the linear files until color processing is complete. For a cut from the middle of the film, render a spare frame on both sides to give the color stabilizer its neighbors.

## Reading the production code

The original scripts share a working directory. The tree under [production](../production) preserves that layout. Entry points that import `bpy` run inside Blender. Standalone numerical and packaging programs use a separate Python interpreter.

| Area | Starting points |
| --- | --- |
| Architectural shell, deck and galleries | [build](../production/build.py), [hall](../production/hall.py), [pools](../production/pools.py), [gallery](../production/gallery.py) |
| Scene construction and camera | [master](../production/master.py), [shot plan](../production/shotplan.py), [camera correction](../production/boweye.py) |
| Performers | [casting details](../production/castdetails.py), [wet clothing](../production/wetwool.py), [deck gestures](../production/turnheads.py), [walk cycles](../production/gathering.py), [gallery](../production/gentleman.py) |
| Water and contact | [entry](../production/impact), [slides](../production/rushing), [swimmer trails](../production/whitecap), [recovery](../production/turnstroke), [bubbles](../production/aeration) |
| Coast | [surveyed ground](../production/windows/outcrop.py), [breakwater](../production/windows/stonewall.py), [exposed rock](../production/windows/foreland.py), [spray](../production/windows/spume.py) |
| Final integrated projects | [hall](../production/alder.py), [shore](../production/farallon.py), [independent reload checks](../production/atelier/openbook.py) |
| Sound | [composition and recording](../production/sound), [balance and alignment](../production/balcony), [final chapters](../production/post/cues.py) |
| Post-production | [grade](../production/post/grade.py), [temporal adjustment](../production/post/stable.py), [water on the camera](../production/post/filmwater.py), [coastal print](../production/post/foreshore.py), [joining the films](../production/post/joinreels.py) |
| Delivery | [AVC stream](../production/post/loadpress.py), [10-bit HEVC stream](../production/post/earlypq.py), [PQ measurements](../production/post/hdrqc.py), [timing and playback checks](../tools/verify.py) |
| Evidence and inspection | [archive](../production/guide/archive.py), [paired takes](../production/guide/retakes.py), [stereoscopic reference viewer](../production/stereo), [full decode](../production/post/screenqc.py) |

The checked camera versions in the hall proceed through `Delta`, `Pond` and `Alder`. Earlier versions also supply selected frames. The camera coordinates and frame numbers stay fixed across the later performance changes. A change at a shot boundary can affect the previous and next graded frame. [The cut switch](../production/newcut.py) therefore retires both affected exposures and the color calculations that depend on them. [The audit](../production/post/unbroken.py) checks the identities of those neighbors.

The shore has a separate 288-frame timeline. The elevated ground patch shares its boundary with the survey mesh. Loose fragments are set into its new slopes using their actual triangle surfaces. The combined edition cuts to the unabridged hall at frame 289. It copies the video packets, encodes the stereo mix once, moves the captions and chapters to their new times and verifies that the coded picture data is preserved.

## Recreating the original production environment

The simplest editable starting point is the pair of delivered Blender projects. The original builders are an archive of the build process. A clean source checkout alone cannot recreate the master scenes. The working data included the following inputs.

- `assets/` held body meshes, skin and hair definitions, fonts, environment lighting, material maps and rock scans.
- `research/` and `windows/ground/` held catalog responses, survey grids, bathymetry, thumbnails and historic plans.
- `geometry/`, `data/` and the animation and solver directories held rig samples, camera arrays, collision meshes and numerical caches. The solver programs bake geometry and EXR atlases. Blender consumes these results as animated surfaces and packed data.
- `scene/`, `logs/`, `frames/`, `digital/` and `edit/` held progressive Blender saves, checkpoint hashes, EXRs, display-ready planar RGB and video streams. The original shell drivers expect those checkpoints. Some scripts regenerate files or transfer an earlier edit to a new version. Run them only in a separate scratch tree with the matching inputs.

The production system used 64-bit Linux, Blender 4.5.4, Python 3.10, NumPy, SciPy, Numba, OpenEXR, OpenColorIO, OpenCV, Pillow, FFmpeg and FFprobe. Terrain work also used Rasterio, pyproj, laspy, Shapely and trimesh. The native solvers use C, C++ and CUDA. Rendering the already packed projects does not require compiling them. See the [pinned color tools](../production/atelier/Sutro-Finishing/requirements.txt) for the smaller finishing environment.


## Local survey inputs

The coast scripts read local copies of USGS San Francisco B23 elevation data. Use the public [National Map](https://apps.nationalmap.gov/downloader/) to identify the relevant tiles. Nothing in the survey reader needs a remote account or a network connection.

In `production/windows/ground`, provide the following files.

| File | Data |
| --- | --- |
| `ept/ept.json` | Entwine Point Tile metadata for the B23 survey in EPSG 3857 |
| `ept/ept-hierarchy/` and `ept/ept-data/` | Hierarchy JSON and LAZ tiles covering Point Lobos |
| `nearshore.tif` | One-meter terrain grid in UTM 10N, EPSG 26910, covering easting 540000 to 550000 and northing 4180000 to 4190000 |
| `N38W123.tif` | The one-third arc-second grid for the far shore |

Run `python3 windows/listtiles.py` from `production` to verify the files. `windows/lobosept.py` reads the local point cloud. `windows/marin.py` reads the distant grid. Both write derived data under `windows/ground`.

The comparison viewer accepts local screening notes in `production/guide/assessment.json`. Git ignores this local file. It is created when you add a note to a clip using `production/guide/ruling.py`.
