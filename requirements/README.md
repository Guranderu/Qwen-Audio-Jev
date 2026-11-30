# Dependency profiles

- `interface.txt` covers the CLI and request validation.
- `hf.txt` covers Hugging Face model inference and audio preprocessing. Install
  a compatible `torch` and `torchaudio` pair before installing this profile.

Run `python scripts/install_dependencies.py --profile hf` to inspect the plan
and add `--install` to execute it. The HF installer constrains the existing
Torch, TorchAudio and Triton versions and runs `pip check` after installation.

See [installation instructions](../docs/dependencies.md) and
[third-party notices](../THIRD_PARTY_NOTICES.md).
