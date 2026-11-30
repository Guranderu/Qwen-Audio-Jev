"""Inference-only tools for Qwen-Audio-Jev. Importing this package needs no CUDA."""

from .hf_runner import JevModel

__all__ = ["JevModel", "JevConfig", "JevForAudioDecision", "JevProcessor", "JevStreamingSession"]
__version__ = "0.1.0"


def __getattr__(name):
    if name in {"JevConfig", "JevForAudioDecision"}:
        from . import hf
        return getattr(hf, name)
    if name == "JevProcessor":
        from .hf.processing_jev import JevProcessor
        return JevProcessor
    if name == "JevStreamingSession":
        from .hf.streaming_jev import JevStreamingSession
        return JevStreamingSession
    raise AttributeError(name)
