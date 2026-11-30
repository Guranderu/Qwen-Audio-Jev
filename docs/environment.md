# HF Runtime and Model Weights

Inference uses one process and one GPU with a complete Jev checkpoint in the
Hugging Face safetensors format.

| Component | Requirement |
| --- | --- |
| Operating system | Linux. The reference environment uses x86_64. |
| Python | 3.10–3.12. The GPU reference environment uses 3.12. |
| PyTorch and TorchAudio | Matching CUDA builds. Transformers requires PyTorch 2.4 or later. |
| Transformers | 5.3.0 |
| Model | A complete HF Jev checkpoint with its configuration, safetensors, tokenizer, mel filters, and decision heads. |
| GPU | One visible CUDA GPU per inference process. |

## BF16 Weight Sizes

| Variant | BF16 weight size |
| --- | ---: |
| Qwen-Audio-3.1-Jev (35B-A3B) | Approximately 64.9 GiB |
| Qwen-Audio-3.1-Jev-Tiny (0.8B language backbone) | Approximately 1.73 GiB |

These sizes exclude the AR text output head, which is absent from both variants.
Inference also uses GPU memory for audio features, intermediate activations,
and runtime allocations. Actual usage depends on audio duration and sequence length.

```bash
export CUDA_VISIBLE_DEVICES=0
export JEV_CHECKPOINT=/path/to/jev-hf
```

To use physical GPU 1, set `CUDA_VISIBLE_DEVICES=1`. The process sees it as
`cuda:0`. The CLI and Python API support single-GPU inference. Use an explicit
single-device map when loading the model directly.

See [HF Models and Loading](huggingface.md) for the Qwen-Audio-3.1-Jev and Qwen-Audio-3.1-Jev-Tiny download
links and checkpoint layout. Prepare the complete checkpoint directory
for your chosen variant before running inference.

Install PyTorch as described in [Dependency Installation](dependencies.md), then
run `scripts/setup_hf.py`. Keep the source checkout and install it in editable
mode. The audio frontend uses the bundled FunASR source and reads the tokenizer
and mel filters from the HF checkpoint. Start with a local WAV file. Compressed
audio formats require FFmpeg. Keep private audio and requests out of source control.
