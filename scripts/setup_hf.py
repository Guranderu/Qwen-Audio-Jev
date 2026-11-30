#!/usr/bin/env python3
"""Prepare native HF inference around a caller-selected torch/torchaudio pair."""
import argparse
import json
import os
from pathlib import Path
import platform
import shutil
import subprocess
import sys
import venv

ROOT = Path(__file__).resolve().parents[1]


OWNER = "qwen-audio-jev-gpu-environment-v1"


def prepare_venv(destination):
    destination = Path(destination).expanduser().absolute()
    marker = destination / ".jev-environment.json"
    if destination.exists():
        if not marker.is_file() or json.loads(marker.read_text()).get("owner") != OWNER:
            raise ValueError("The venv destination already exists and is not owned by this setup tool; "
                             "choose a new --venv directory")
    else:
        destination.parent.mkdir(parents=True, exist_ok=True)
        venv.EnvBuilder(with_pip=True, system_site_packages=True).create(destination)
        marker.write_text(json.dumps({"owner": OWNER, "base_python": sys.executable,
                                      "python_version": platform.python_version()}, indent=2) + "\n")
    python = destination / "bin" / "python"
    if not python.is_file():
        raise ValueError("The managed venv is incomplete; choose a new --venv directory")
    return destination, python


def ffmpeg_works(executable, env):
    try:
        result = subprocess.run([str(executable), "-version"], env=env,
                                capture_output=True, text=True, timeout=15, check=False)
        return result.returncode == 0 and result.stdout.startswith("ffmpeg version")
    except (OSError, subprocess.TimeoutExpired):
        return False


def ensure_ffmpeg(python, destination, env):
    executable = shutil.which("ffmpeg", path=env["PATH"])
    if executable and ffmpeg_works(executable, env):
        return {"status": "PASS", "source": "existing", "executable": executable}
    subprocess.run([str(python), "-m", "pip", "install", "imageio-ffmpeg==0.6.0"],
                   env=env, check=True)
    # Select the pinned wheel's bundled binary, rather than an environment
    # override that could point back at the broken system ffmpeg.
    code = ("import importlib.util,json,pathlib; "
            "root=pathlib.Path(importlib.util.find_spec('imageio_ffmpeg').origin).parent; "
            "print(json.dumps([str(p) for p in (root/'binaries').glob('ffmpeg-linux-x86_64-*') "
            "if p.is_file()]))")
    candidates = json.loads(subprocess.check_output([str(python), "-c", code], env=env, text=True))
    if len(candidates) != 1 or not ffmpeg_works(candidates[0], env):
        raise RuntimeError("The bundled FFmpeg could not run; install a working system FFmpeg")
    link = destination / "bin" / "ffmpeg"
    if link.exists() or link.is_symlink():
        if not link.is_symlink() or link.resolve() != Path(candidates[0]).resolve():
            raise ValueError("Refusing to replace an existing venv/bin/ffmpeg; choose a new --venv")
    else:
        link.symlink_to(candidates[0])
    if not ffmpeg_works(link, env):
        raise RuntimeError("FFmpeg failed after installation")
    return {"status": "PASS", "source": "imageio-ffmpeg==0.6.0", "executable": str(link)}


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--venv", type=Path, default=ROOT / ".venv")
    parser.add_argument("--allow-existing-conflicts", action="store_true")
    parser.add_argument("--skip-cuda-check", action="store_true")
    args = parser.parse_args(argv)
    if not (3, 10) <= sys.version_info[:2] <= (3, 12) or platform.system() != "Linux":
        raise ValueError("Use Python 3.10–3.12 on Linux with a compatible torch/torchaudio pair")
    from install_dependencies import torch_constraints

    preserved = torch_constraints()
    destination, python = prepare_venv(args.venv)
    env = dict(os.environ, PATH=str(destination / "bin") + os.pathsep + os.environ.get("PATH", ""),
               PYTHONDONTWRITEBYTECODE="1", HF_HUB_OFFLINE="1", TRANSFORMERS_OFFLINE="1")
    subprocess.run([str(python), "-m", "pip", "install", "-e", str(ROOT)], env=env, check=True)
    command = [str(python), str(ROOT / "scripts/install_dependencies.py"), "--profile", "hf", "--install"]
    if args.allow_existing_conflicts:
        command.append("--allow-existing-conflicts")
    subprocess.run(command, env=env, check=True)
    ffmpeg = ensure_ffmpeg(python, destination, env)
    env["PYTHONPATH"] = str(ROOT / "src")
    check = "import torch,torchaudio,transformers; from qwen_audio_jev.hf import JevForAudioDecision; assert transformers.__version__=='5.3.0'"
    if not args.skip_cuda_check:
        check += "; assert torch.cuda.is_available(), 'CUDA unavailable'"
    else:
        env["CUDA_VISIBLE_DEVICES"] = ""
    subprocess.run([str(python), "-c", check], env=env, check=True)
    report = {"status": "FRONTEND_READY" if args.skip_cuda_check else "HF_GPU_READY", "backend": "huggingface",
              "venv": str(destination), "preserved_packages": preserved, "ffmpeg": ffmpeg,
              "model_loaded": False, "worker_started": False}
    (destination / "jev-hf-setup-result.json").write_text(json.dumps(report, indent=2) + "\n")
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
