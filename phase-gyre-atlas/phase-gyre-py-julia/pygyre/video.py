# pygyre.video — frame sequence + optional MP4 assembly (ffmpeg if present),
# the offline counterpart of the archive's render_video.py. Renders |ω|
# slices and a max-intensity projection at an even temporal cadence.

from __future__ import annotations

import os
import subprocess

import numpy as np

from .render_font import configure_matplotlib


def render_video(grid, run, out_dir, n_frames=40, fps=10, mp4_name="video.mp4"):
    """Sample the run uniformly in time, render frames, assemble MP4.

    To keep the cost bounded the run is stepped once here; the frames show
    the mid-plane slices + MIP of |ω|. Requires a not-yet-run (or reset) run
    object; for an already-finished run use render3d.render3d_slices_png.
    """
    configure_matplotlib()
    import matplotlib.pyplot as plt

    os.makedirs(out_dir, exist_ok=True)
    total = run.nsteps
    if run.step != 0:
        raise RuntimeError("render_video needs a fresh run (step 0)")
    sample_every = max(1, total // n_frames)
    frame_paths = []

    while not run.done:
        run.step_once()
        if run.step % sample_every == 0 or run.done:
            w_r = grid.ifftn3(grid.curl_hat(run.u_hat))
            w_mag = np.sqrt(np.sum(np.asarray(w_r, dtype=np.float64) ** 2, axis=0))
            n = w_mag.shape[0]
            mid = n // 2
            fig, axes = plt.subplots(1, 3, figsize=(12, 4.0), constrained_layout=True)
            views = [(w_mag[mid, :, :], "x-срез"), (w_mag[:, mid, :], "y-срез"),
                     (w_mag.max(axis=2), "MIP по x")]
            t_now = run.step * run.dt
            for ax, (img, lab) in zip(axes, views):
                im = ax.imshow(img, cmap="turbo", origin="lower",
                               extent=[0, 2 * np.pi, 0, 2 * np.pi],
                               vmin=0, vmax=max(1e-9, w_mag.max()))
                ax.set_title(f"{lab}  t={t_now:.2f}", fontsize=10)
                fig.colorbar(im, ax=ax, fraction=0.046)
            p = os.path.join(out_dir, f"frame_{run.step:05d}.png")
            fig.savefig(p, dpi=110)
            plt.close(fig)
            frame_paths.append(p)

    mp4 = None
    if frame_paths:
        ffmpeg = None
        for cand in ("ffmpeg", "/usr/bin/ffmpeg"):
            if subprocess.call(["bash", "-c", f"command -v {cand}"], stdout=subprocess.DEVNULL,
                               stderr=subprocess.DEVNULL) == 0:
                ffmpeg = cand
                break
        if ffmpeg:
            mp4 = os.path.join(out_dir, mp4_name)
            subprocess.run(
                [ffmpeg, "-y", "-framerate", str(fps), "-pattern_type", "glob",
                 "-i", os.path.join(out_dir, "frame_*.png"),
                 "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "20", mp4],
                check=False, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
            if not os.path.exists(mp4):
                mp4 = None
    return {"frames": frame_paths, "mp4": mp4}
