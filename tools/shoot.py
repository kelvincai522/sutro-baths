"""Blender entry point for tools/frame.py. All changes are in memory."""
from pathlib import Path
import sys


def exposure(shore, frame):
    """Maximum samples, adaptive lower limit and noise threshold for a released exposure."""
    if shore:
        return 84, 10, 0.040
    if frame <= 95 or 433 <= frame <= 504:
        return 88, 11, 0.036
    if 96 <= frame <= 143 or 216 <= frame <= 231 or frame in (432, 505):
        return 116, 14, 0.031
    if 506 <= frame <= 516:
        return 116, 14, 0.032
    return 88, 9, 0.041


def shoot(kind, folder, first, last, device, quality):
    import bpy

    scene = bpy.context.scene
    shore = kind == "shore"
    expected = 288 if shore else 1440
    render = scene.render
    if (scene.frame_start, scene.frame_end) != (1, expected):
        raise RuntimeError(f"Select the {kind} project with {expected} frames.")
    if (render.fps, render.fps_base) != (24, 1.0) or not scene.camera:
        raise RuntimeError("A camera and the original 24 fps time base are required.")
    if device != "CPU":
        prefs = bpy.context.preferences.addons["cycles"].preferences
        prefs.compute_device_type = device
        prefs.refresh_devices()
        for item in prefs.devices:
            item.use = item.type == device
        if not any(item.use for item in prefs.devices):
            raise RuntimeError(f"No available {device} device.")
    preview = quality == "preview"
    base = Path(folder) / (kind + ("-preview" if preview else ""))
    base.mkdir(parents=True, exist_ok=True)
    stem = "Coast_" if shore else "Sutro_"
    files = [(i, base / f"{stem}{i:04d}.exr") for i in range(int(first), int(last)+1)]
    for _, path in files:
        if path.exists() or path.with_suffix(".partial.exr").exists():
            raise FileExistsError(f"Choose a new output directory. Existing frame {path.name}")
    render.engine = "CYCLES"
    render.resolution_x, render.resolution_y = (960, 540) if preview else (3840, 2160)
    render.resolution_percentage = 100
    render.image_settings.file_format = "OPEN_EXR"
    render.image_settings.exr_codec = "PIZ"
    render.image_settings.color_depth = "16"
    render.image_settings.color_mode = "RGB"
    render.use_border = render.use_sequencer = False
    render.use_motion_blur = True
    render.motion_blur_shutter = 0.247 if shore else 0.328
    render.use_persistent_data = True
    cycles = scene.cycles
    cycles.device = "CPU" if device == "CPU" else "GPU"
    cycles.use_denoising = cycles.use_adaptive_sampling = True
    cycles.denoiser = "OPENIMAGEDENOISE"
    cycles.denoising_use_gpu = device != "CPU"
    for n, out in files:
        scene.frame_set(n)
        samples, minimum, noise = exposure(shore, n)
        cycles.samples = 8 if preview else samples
        cycles.adaptive_min_samples = 4 if preview else minimum
        cycles.adaptive_threshold = .1 if preview else noise
        tmp = out.with_suffix(".partial.exr")
        render.filepath = str(tmp)
        result = bpy.ops.render.render(write_still=True)
        if "FINISHED" not in result or not tmp.is_file():
            raise RuntimeError(f"Failed to render frame {n}")
        tmp.rename(out)
        print("Wrote", out, flush=True)


if __name__ == "__main__":
    shoot(*sys.argv[sys.argv.index("--")+1:])
