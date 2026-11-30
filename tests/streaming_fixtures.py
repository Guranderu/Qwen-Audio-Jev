"""Small synthetic tokenizer with dedicated decision tokens for CPU contracts."""


def aligned_tokenizer():
    from tokenizers import Tokenizer, models, pre_tokenizers
    from transformers import PreTrainedTokenizerFast
    backend = Tokenizer(models.WordLevel({"[UNK]": 0}, unk_token="[UNK]"))
    backend.pre_tokenizer = pre_tokenizers.Whitespace()
    tokenizer = PreTrainedTokenizerFast(tokenizer_object=backend, unk_token="[UNK]")
    tokenizer.add_special_tokens({"additional_special_tokens": [
        "<|im_start|>", "<|im_end|>", "<|audio_start|>", "<|audio_end|>",
        "<decide>", "<decide_streaming>", "<think>", "</think>"]})
    return tokenizer
