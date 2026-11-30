# Task Demos

Complete the [Quick Start](../README.md#quick-start) and set `JEV_CHECKPOINT` to
your Qwen-Audio-3.1-Jev or Qwen-Audio-3.1-Jev-Tiny HF directory. Run commands from the repository root.
Qwen-Audio-3.1-Jev and Qwen-Audio-3.1-Jev-Tiny share the non-streaming interface; streaming requires a
streaming-trained Qwen-Audio-3.1-Jev-Tiny checkpoint and its matching tokenizer.

The catalog provides 31 task templates. The commands run the selected checkpoint
through the inference CLI.

## Audio Setup

Instrument, speaker, quality, and streaming examples reuse the repository's
[four bundled clips](README.md#bundled-audio). Six other clips can be fetched from
the official demo:

```bash
python examples/task_demo.py --download-demo-audio
python examples/task_demo.py --list

mkdir -p runs
JEV_RUN_DIR=$(mktemp -d "$PWD/runs/tasks.XXXXXX")
```

The download command needs only the Python standard library. It downloads about
3 MB into the ignored `examples/demo-audios/` directory, verifies every size and
SHA256, and preserves existing files. It does not download weights or use any
credentials. [Audio Sources and Attribution](AUDIO_ATTRIBUTION.md#additional-demo-clips)
records the clip origins and terms.

Each command prints JSON. Add `--output "$JEV_RUN_DIR/<task>.json"` to save it;
choose a new filename for every run. Add `--validate-only` to check the request
and audio paths without loading a model. That check does not measure accuracy.

Rows marked **Your audio** need `recording.wav` in the current directory, or an
absolute path to your own clip. Their candidates and rating levels are examples;
adapt them to the question and data.

## Choice

Read `answers.<task_id>.choice` and `answers.<task_id>.probabilities`.

| Task | Audio | Run |
| --- | --- | --- |
| Audio question answering | Downloaded MMAU-mini clip | `python examples/task_demo.py --task audio_qa` |
| Spoken-language understanding | Downloaded MMSU clip | `python examples/task_demo.py --task speech_understanding` |
| Banking-service intent | Downloaded MINDS-14 clip | `python examples/task_demo.py --task intent` |
| Chinese dialect classification | Downloaded dialect clip | `python examples/task_demo.py --task dialect` |
| Instrument family | Bundled NSynth clip | `python examples/task_demo.py --task instrument` |
| Acoustic scene | Your audio | `python examples/task_demo.py --task scene --audio recording.wav` |
| Human non-speech sound | Your audio | `python examples/task_demo.py --task non_speech_sound --audio recording.wav` |
| Speech emotion | Your audio | `python examples/task_demo.py --task emotion --audio recording.wav` |
| Urban sound | Your audio | `python examples/task_demo.py --task urban_sound --audio recording.wav` |
| Perceived speaker gender | Your audio | `python examples/task_demo.py --task speaker_gender --audio recording.wav` |
| Spoken command | Your audio | `python examples/task_demo.py --task speech_command --audio recording.wav` |
| Language identification | Your audio | `python examples/task_demo.py --task language --audio recording.wav` |
| Perceived speaker age group | Your audio | `python examples/task_demo.py --task speaker_age --audio recording.wav` |

For a new QA clip, replace both its question and candidates:

```bash
python examples/task_demo.py --task audio_qa --audio recording.wav \
  --question 'Which sound is most prominent in audio_0?' \
  --criteria '{"rain":"Falling rain","traffic":"Road traffic","music":"Music"}' \
  --output "$JEV_RUN_DIR/custom-qa.json"
```

Choice supports 2–64 candidates. Changing the descriptions changes the requested
decision; candidates are not fixed global class IDs.

## Noul

Read `answers.<task_id>.noul`, the probability that the stated proposition is
true. Apply an application-specific threshold for a binary action.

| Task | Audio | Run |
| --- | --- | --- |
| Speaker verification | Two bundled LibriSpeech clips | `python examples/task_demo.py --task speaker_verification` |
| Yes/no audio QA | Downloaded Clotho-AQA clip | `python examples/task_demo.py --task yes_no_qa` |
| Clip-level turn completion | Downloaded Smart Turn v3.2 clip | `python examples/task_demo.py --task turn_completion` |
| Sarcasm | Your audio | `python examples/task_demo.py --task sarcasm --audio recording.wav` |
| Synthetic speech detection | Your audio | `python examples/task_demo.py --task synthetic_speech --audio recording.wav` |
| Segment-level speech activity | Bundled LibriSpeech clip | `python examples/task_demo.py --task speech_activity` |
| Overlapping speech | Your audio | `python examples/task_demo.py --task speech_overlap --audio recording.wav` |

For your own speaker pair, preserve reference/comparison order:

```bash
python examples/task_demo.py --task speaker_verification \
  --audio reference.wav comparison.wav --output "$JEV_RUN_DIR/speaker.json"
```

Turn completion here asks about the **end of a complete clip**. The speech
activity row asks whether speech occurs in a segment. For time-varying activity,
use the Qwen-Audio-3.1-Jev-Tiny streaming VAD example below.

## Score

Read `answers.<task_id>.probabilities`, `score` (expected zero-based level index),
and `mapped_score` (the mapped 1–5 rating in these templates). All templates in
this section explicitly supply `score_values=[1,2,3,4,5]`, with higher ratings
meaning better quality or performance. These are subjective estimates.

| Task | Audio | Run |
| --- | --- | --- |
| Overall perceived quality, including MOS use cases | Bundled NISQA clip | `python examples/task_demo.py --task quality` |
| Quality with respect to noise | Bundled NISQA clip | `python examples/task_demo.py --task noisiness` |
| Quality with respect to discontinuities | Bundled NISQA clip | `python examples/task_demo.py --task discontinuity` |
| Quality with respect to coloration | Bundled NISQA clip | `python examples/task_demo.py --task coloration` |
| Quality with respect to loudness | Bundled NISQA clip | `python examples/task_demo.py --task loudness` |
| Pronunciation accuracy | Your audio | `python examples/task_demo.py --task pronunciation_accuracy --audio recording.wav` |
| Fluency | Your audio | `python examples/task_demo.py --task fluency --audio recording.wav` |
| Prosody | Your audio | `python examples/task_demo.py --task prosody --audio recording.wav` |
| Intelligibility | Your audio | `python examples/task_demo.py --task intelligibility --audio recording.wav` |

For pronunciation tasks with a known target transcript, include it in the
question and adjust the criteria to your scoring rubric:

```bash
python examples/task_demo.py --task pronunciation_accuracy --audio recording.wav \
  --question 'Rate pronunciation accuracy from 1 to 5. The target text is: The train leaves at nine.'
```

The benchmark's MAE and RMSE use normalized 0–1 ratings, not the mapped 1–5 values
printed by these demos. See [Benchmark Results](../docs/benchmarks.md#score).

## Qwen-Audio-3.1-Jev-Tiny Streaming

Set `JEV_CHECKPOINT` to a streaming-trained Qwen-Audio-3.1-Jev-Tiny HF directory. The existing
request files remain available; the task runner uses the same questions and
audio. Each result contains `steps`, with a `time_seconds` and `response` at
each completed 160 ms interval.

| Task | Audio | Run | Per-step output |
| --- | --- | --- | --- |
| Speech activity | Bundled LibriSpeech clip | `python examples/task_demo.py --task streaming_vad` | `response.answers.streaming_vad.noul` |
| Rolling SNR | Bundled NISQA clip | `python examples/task_demo.py --task streaming_snr` | `response.answers.streaming_snr.score`, level probabilities, and `score_level` |

Rolling SNR uses the preceding 1.28 seconds and ten levels, with boundaries
at −10, −5, 0, 5, 10, 15, 20, 25, and 30 dB. Its raw score is an expected
level on 0–9, not a direct dB estimate. Both examples enable final-chunk padding.

```bash
python examples/task_demo.py --task streaming_vad --audio recording.wav \
  --output "$JEV_RUN_DIR/stream-vad.json"
```

For microphone/network packets and a resident model, use the
[waveform-packet example](README.md#waveform-packets-in-python). File inference
does not simulate audio arrival, and the reference resident implementation
recomputes its causal prefix without a KV cache. See the
[streaming guide](../docs/streaming.md).

## Inspect and Adapt a Request

All task definitions are in [tasks/catalog.json](tasks/catalog.json). The
[task runner](task_demo.py) resolves default audio paths relative to `examples/`,
then delegates to the existing CLI. Overrides passed through `--audio` are
relative to your current working directory. `--question`, `--criteria`, and
`--score-values` override the corresponding request fields.

For the JSON request format, direct CLI commands, batch execution, and Python
API, see [Inference Examples](README.md) and the
[input/output protocol](../docs/input-output.md).
