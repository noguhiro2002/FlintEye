"""H.264 encoder capabilities and FFmpeg arguments shared by camera publishers."""

from __future__ import annotations

from dataclasses import dataclass
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys
import threading
import time

from flinteye_app import process_lifetime
from flinteye_app.subprocess_utils import background_process_options


CPU_ENCODERS = ("libx264", "libopenh264")
WINDOWS_ENCODERS = ("h264_qsv", "h264_amf", "h264_nvenc", "h264_mf", *CPU_ENCODERS)
MACOS_ENCODERS = ("h264_videotoolbox", *CPU_ENCODERS)
LINUX_ENCODERS = ("h264_v4l2m2m", "h264_nvenc", "h264_qsv", "h264_amf", "h264_vaapi", *CPU_ENCODERS)
ENCODER_STATUS_PREFIX = "[flinteye-video-encoder] "


def preferred_encoders_for_platform() -> tuple[str, ...]:
    if sys.platform.startswith("win"):
        return WINDOWS_ENCODERS
    if sys.platform == "darwin":
        return MACOS_ENCODERS
    return LINUX_ENCODERS


def get_available_encoders(ffmpeg_bin: str, *, cwd: str | None = None) -> set[str]:
    result = process_lifetime.run_background(
        [ffmpeg_bin, "-hide_banner", "-encoders"], **background_process_options(),
        cwd=cwd, capture_output=True, text=True, check=False, timeout=5,
    )
    if result.returncode:
        return set()
    return set(re.findall(r"^\s*V[A-Z.]{5}\s+(\S+)\s", result.stdout or "", re.MULTILINE))


def supported_selection(encoder: str) -> bool:
    return encoder == "auto" or encoder in preferred_encoders_for_platform()


def build_encoder_candidates(available: set[str], requested: str) -> list[str]:
    if requested != "auto":
        if requested not in available:
            raise ValueError(f"Requested encoder '{requested}' is not available in this ffmpeg build.")
        return [requested]
    candidates = [name for name in preferred_encoders_for_platform() if name in available]
    if not candidates:
        raise ValueError("No supported H.264 encoder found in this ffmpeg build.")
    return candidates


def _uses_linux_render_node(encoder: str) -> bool:
    return sys.platform.startswith("linux") and encoder in {"h264_vaapi", "h264_qsv"}


def _render_nodes() -> tuple[str, ...]:
    return tuple(str(path) for path in sorted(Path("/dev/dri").glob("renderD[0-9]*")))


def encoder_device_args(encoder: str, device: str | None = None) -> list[str]:
    if encoder == "h264_vaapi":
        init = f"vaapi=flinteye_video:{device or '/dev/dri/renderD128'}"
    elif encoder == "h264_qsv":
        init = "qsv=flinteye_video:hw"
        if sys.platform.startswith("linux"):
            init += f",child_device_type=vaapi,child_device={device or '/dev/dri/renderD128'}"
        elif sys.platform.startswith("win"):
            return ["-init_hw_device", init + ",child_device_type=d3d11va"]
    else:
        return []
    return ["-init_hw_device", init, "-filter_hw_device", "flinteye_video"]


def encoder_upload_filter(encoder: str) -> str:
    if encoder == "h264_vaapi":
        return "format=nv12,hwupload"
    # With system-memory input on Windows, oneVPL manages the D3D11 surfaces.
    if encoder == "h264_qsv" and not sys.platform.startswith("win"):
        return "format=nv12,hwupload=extra_hw_frames=16"
    return ""


def encoder_output_args(encoder: str) -> list[str]:
    args = [] if encoder_upload_filter(encoder) else [
        "-pix_fmt", "nv12" if encoder in {"h264_amf", "h264_qsv"} else "yuv420p",
    ]
    args += ["-c:v", encoder]
    if encoder == "h264_videotoolbox":
        args += ["-allow_sw", "0"]
    elif encoder == "h264_mf":
        args += ["-hw_encoding", "1"]
    return args


def encoder_process_environment(encoder: str) -> dict[str, str] | None:
    if not (sys.platform.startswith("linux") and getattr(sys, "frozen", False) and encoder in LINUX_ENCODERS
            and encoder not in CPU_ENCODERS):
        return None
    # GPU drivers use the host libraries. A frozen app prepends its own runtime
    # libraries to the loader path, which can shadow the driver's newer libraries.
    env = os.environ.copy()
    original = env.pop("LD_LIBRARY_PATH_ORIG", None)
    if original is None:
        env.pop("LD_LIBRARY_PATH", None)
    else:
        env["LD_LIBRARY_PATH"] = original
    return env


def announce_encoder(encoder: str, output: str = "") -> None:
    """Report each actual publish attempt to the owning supervisor."""
    print(f"{ENCODER_STATUS_PREFIX}{encoder} {output}".rstrip(), file=sys.stderr, flush=True)


def _verify_encode(
    ffmpeg_bin: str, encoder: str, device: str | None, *,
    size: tuple[int, int], cwd: str | None, timeout: float,
) -> bool:
    command = [
        ffmpeg_bin, "-hide_banner", "-nostdin", "-v", "error", "-xerror", "-filter_threads", "1",
        *encoder_device_args(encoder, device),
        "-f", "lavfi", "-i", f"testsrc2=size={size[0]}x{size[1]}:rate=15",
    ]
    upload = encoder_upload_filter(encoder)
    if upload:
        command += ["-vf", upload]
    command += [
        "-an", *encoder_output_args(encoder), "-threads", "1", "-bf", "0",
        "-b:v", "1M", "-frames:v", "8", "-f", "h264", "pipe:1",
    ]
    try:
        result = process_lifetime.run_background(
            command, **background_process_options(), cwd=cwd, env=encoder_process_environment(encoder), capture_output=True,
            check=False, timeout=timeout,
        )
    except (OSError, subprocess.TimeoutExpired):
        return False
    return result.returncode == 0 and bool(result.stdout)


def publisher_encoder_devices(
    ffmpeg_bin: str, candidates: list[str], *, size: tuple[int | None, int | None], dry_run: bool = False,
) -> dict[str, str]:
    """Use the working Linux render node, including on systems with several GPUs."""
    if dry_run or not any(_uses_linux_render_node(name) for name in candidates):
        return {}
    nodes = _render_nodes()
    result = {}
    probe_size = (size[0] or 640, size[1] or 480)
    deadline = time.monotonic() + 10
    for name in candidates:
        if _uses_linux_render_node(name):
            for node in nodes:
                timeout = min(2.5, deadline - time.monotonic())
                if timeout <= 0:
                    return result
                if _verify_encode(ffmpeg_bin, name, node, size=probe_size, cwd=None, timeout=timeout):
                    result[name] = node
                    break
    return result


@dataclass(frozen=True)
class EncoderCapability:
    name: str
    kind: str


class EncoderProbeCache:
    """Share bounded test encodes among Settings requests on the same server."""

    def __init__(self) -> None:
        self._lock = threading.Lock()
        self._entries: dict[tuple, tuple[float, tuple[EncoderCapability, ...]]] = {}

    def get(
        self, ffmpeg_bin: str, *, cwd: str, size: tuple[int, int], refresh: bool = False,
    ) -> tuple[EncoderCapability, ...]:
        if not os.path.isabs(ffmpeg_bin) and os.path.dirname(ffmpeg_bin):
            ffmpeg_bin = str(Path(cwd) / ffmpeg_bin)
        executable = shutil.which(ffmpeg_bin) or ffmpeg_bin
        try:
            info = Path(executable).stat()
            binary_stamp = (info.st_dev, info.st_ino, info.st_mtime_ns, info.st_size)
        except OSError:
            binary_stamp = None
        nodes = _render_nodes() if sys.platform.startswith("linux") else ()
        key = executable, binary_stamp, cwd, size, nodes

        with self._lock:
            previous = self._entries.get(key)
            if previous and not refresh and time.monotonic() - previous[0] < 60:
                return previous[1]
            available = get_available_encoders(executable, cwd=cwd)
            capabilities = []
            deadline = time.monotonic() + 12
            for name in dict.fromkeys((*CPU_ENCODERS, *preferred_encoders_for_platform())):
                if name not in available:
                    continue
                devices = nodes if _uses_linux_render_node(name) else (None,)
                for device in devices:
                    timeout = min(2.5, deadline - time.monotonic())
                    if timeout <= 0:
                        break
                    if _verify_encode(executable, name, device, size=size, cwd=cwd, timeout=timeout):
                        kind = "cpu" if name in CPU_ENCODERS else "hardware" if name == "h264_v4l2m2m" else "gpu"
                        capabilities.append(EncoderCapability(name, kind))
                        break
            result = tuple(capabilities)
            if len(self._entries) >= 32:
                self._entries.pop(min(self._entries, key=lambda item: self._entries[item][0]))
            self._entries[key] = time.monotonic(), result
            return result
