# Location production

## Evidence and scale

Build a shot-specific ledger with source identifier, date range, view direction, rights, visible features, measured anchors, uncertainty and intended use. Group duplicates and later reproductions. Separate alterations across eras. For an invented site, substitute a design sheet and explicit scale assumptions.

Choose an origin, vertical datum, north and one reliable dimension. Establish the ground profile and large silhouettes first. Solve verticals, horizon, vanishing directions, focal length and camera position from straight lines and anchors. Account for cropped scans or lens distortion. Overlay the blockout on the reference and record residuals at corners withheld from the solve. Check a second viewpoint before changing geometry to improve a single image. Mark inferred off-camera areas and avoid claiming unsupported historical precision.

## Shot design and realism

Build a shot table with edit in/out, local frame range, camera, subject, intended speed, lighting state, simulation preroll and audio cue. Animate camera distance along the path for predictable speed. Offset the aim target so the camera leads a turn naturally. Scrub the frustum through walls, railings and crowds. Review motion blur at actual playback speed. Check the first and last shots independently.

| Symptom | Test | Correction |
| --- | --- | --- |
| Miniature or weightless | Compare doors, human height, stride distance and camera speed in meters | Fix world scale before adjusting focal length and depth of field |
| Exterior resembles a backdrop | Move laterally and inspect near, middle and distant silhouettes | Model the terrain break, neighboring structures and distant occluders. Match atmosphere to depth. |
| Interior feels flat | Render diffuse and specular passes with neutral walls | Restore plausible daylight openings, bounce, contact shadows, glass thickness and edge bevels |
| Surfaces look newly stamped | Inspect the nearest grazing view and repeated modules | Match texel density and material scale. Vary roughness and wear around actual traffic, joints and drainage. |
| Water or foliage seems disconnected | Compare forces, contacts and response timing | Drive ripples from moving bodies, align foam with breaking edges, or vary wind response by stiffness |
| Crowd appears copied | Track several silhouettes for an entire shot | Vary start phases, tasks, gaze and routes. Check foot plants and collisions from the delivery camera. |
| Sparkle or boiling detail | Compare consecutive full-size crops before and after denoising | Isolate thin geometry, unstable simulations, undersampling and animated noise. Retest a sequence. |

## Render, recover and hand off

- Pin the scene revision, Blender version, engine, device, color configuration, frame rate, camera and seed policy. Estimate cost from measured fast and slow frames. Test a worker with the same environment before scaling out.
- Bake stateful simulations with sufficient preroll and shutter handles. Compare the same boundary frame rendered sequentially and from a fresh worker. If state differs, fix the bake or render sequentially.
- Give each shot a unique frame directory. Record expected frame numbers, size and channels. Write to temporary names and rename after successful decoding. Resume from missing or corrupt frames only when the manifest matches. Ensure exactly one selected frame per edit index before encoding.
- For linear EXR intermediates apply the chosen display transform once. For display-referred frames verify the baked transform first. Deliver SDR unless another format is requested. Check actual conversion and color tags against a known reference. Inspect shadows, highlights, skin, glass and water after encoding.
- Match ambience to camera position and room transitions. Compare first and last sync cues, listen across joins, check channel layout and clipping, and measure stream durations including encoder padding.
- For editable delivery, inspect linked libraries, image sequences, packed sounds, fonts, simulation caches, geometry caches and external animation data. A stored path can remain after packing. Verify the packed payload and open a clean copy without the original search paths. Render a frame near each dependency change. Document required licensed dependencies separately.
- For review, record timecode, visible defect, likely cause, change and matching before/after crop. Keep the same lens, exposure and time when testing one change. Verify that the fix holds from adjacent viewpoints.
