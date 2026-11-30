# Example Audio

The bundled requests use the following public benchmark clips. Streaming
examples reuse these clips:

| Example | Dataset and sample | Attribution |
| --- | --- | --- |
| Choice | [NSynth Test](https://magenta.withgoogle.com/datasets/nsynth), `bass_electronic_018-022-100` | Google Magenta, Jesse Engel et al. |
| Noul | [LibriSpeech test-clean](https://www.openslr.org/12), `6930-75918-0000` and `6930-76324-0000` (same speaker) | Vassil Panayotov, Guoguo Chen, Daniel Povey, and Sanjeev Khudanpur |
| Score | [NISQA_TEST_LIVETALK](https://github.com/gabrielmittag/NISQA/wiki/NISQA-Corpus#nisqa_test_livetalk), `c01_f1.wav` | Gabriel Mittag, Babak Naderi, Assmaa Chehadi, and Sebastian Möller |

The clips are distributed under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).
They are packaged as mono PCM WAV files at their original sample rates.

## Additional Demo Clips

`python examples/task_demo.py --download-demo-audio` fetches six clips from
the official [Qwen-Audio-Jev demo](https://qwenaudio.github.io/qwen-audio-jev/).
The downloaded clips are local, ignored files in `examples/demo-audios/`; they
are not part of this repository's bundled audio. The fixed URLs, byte counts,
and SHA256 values are in [tasks/catalog.json](tasks/catalog.json).

| Local filename | Dataset / source sample | Source terms recorded by the demo |
| --- | --- | --- |
| `qa-sound-0.wav` | MMAU-mini, `b6fd8b14-ea4e-4b8f-a045-0a93b29752e8` | Original dataset terms |
| `qa-music-0.wav` | MMSU, `casual_reasoning_6a6c98a9-8bc4-4991-af73-3c720dfeef1a` | Original dataset terms |
| `intent-0.wav` | MINDS-14, `en-US~ADDRESS_602baaa805f96973d67944af` | CC BY 4.0 |
| `dialect-0.wav` | Chinese dialect coarse labels, `coarse_choice/4a0fce4097df1d76faf9f032` | Original dataset terms |
| `clotho-0.wav` | Clotho-AQA, `Fast food soda with ice, sip slurp straw.wav/88c604f459e7947e` | CC0 1.0 |
| `turn-0.wav` | Smart Turn v3.2 official, `e00150015` | Original dataset terms |

These files retain their source-specific terms; the bundled clips' CC BY 4.0
statement above does not apply to every additional download.
