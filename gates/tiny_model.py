"""Build a tiny random model file for testing the machinery.

The model knows nothing: its weights are random numbers. It exists so that the
real llama.cpp code path (tokenise, decode, read logits, rewind, score) can be
tested in seconds on any machine with no download.

    python -m gates.tiny_model out.gguf
"""
from __future__ import annotations

import sys

CHATML = (
    "{% for message in messages %}"
    "{{'<|im_start|>' + message['role'] + '\\n' + message['content'] + '<|im_end|>' + '\\n'}}"
    "{% endfor %}"
    "{% if add_generation_prompt %}{{ '<|im_start|>assistant\\n' }}{% endif %}"
)
EOT_ID = 4


def build(path: str, seed: int = 0, n_embd: int = 32, n_head: int = 4,
          n_layer: int = 2, n_ff: int = 64, n_ctx: int = 4096,
          quant: str | None = None) -> str:
    """quant: None for 32-bit floats, or a GGUF quantisation name such as "Q4_0".
    Real model files are quantised, and quantised arithmetic is where results
    start to depend on how the context was built, so tests need both kinds."""
    import numpy as np
    import gguf

    T = gguf.TokenType
    tokens = ["<unk>", "<s>", "</s>", "<|im_start|>", "<|im_end|>"]
    types = [T.UNKNOWN, T.CONTROL, T.CONTROL, T.CONTROL, T.CONTROL]
    scores = [0.0] * 5
    for b in range(256):
        tokens.append(f"<0x{b:02X}>")
        types.append(T.BYTE)
        scores.append(0.0)
    for ch in ["▁"] + [chr(c) for c in range(33, 127)]:
        tokens.append(ch)
        types.append(T.NORMAL)
        scores.append(-10.0)
    for piece in ["▁the", "▁a", "▁of", "▁is", "er", "in", "on", "th"]:
        tokens.append(piece)
        types.append(T.NORMAL)
        scores.append(-1.0)
    n_vocab = len(tokens)

    rng = np.random.default_rng(seed)

    def rnd(*shape, scale=0.08):
        return (rng.standard_normal(shape) * scale).astype(np.float32)

    w = gguf.GGUFWriter(path, "llama")
    w.add_name("wake-tiny-random")
    w.add_context_length(n_ctx)
    w.add_embedding_length(n_embd)
    w.add_block_count(n_layer)
    w.add_feed_forward_length(n_ff)
    w.add_head_count(n_head)
    w.add_head_count_kv(n_head)
    w.add_layer_norm_rms_eps(1e-5)
    w.add_rope_dimension_count(n_embd // n_head)
    w.add_vocab_size(n_vocab)
    w.add_tokenizer_model("llama")
    w.add_token_list(tokens)
    w.add_token_scores(scores)
    w.add_token_types([int(t) for t in types])
    w.add_unk_token_id(0)
    w.add_bos_token_id(1)
    w.add_eos_token_id(2)
    w.add_eot_token_id(EOT_ID)
    w.add_add_bos_token(False)
    w.add_chat_template(CHATML)

    def matrix(name, arr):
        if quant:
            qtype = getattr(gguf.GGMLQuantizationType, quant)
            w.add_tensor(name, gguf.quants.quantize(arr, qtype), raw_dtype=qtype)
        else:
            w.add_tensor(name, arr)

    matrix("token_embd.weight", rnd(n_vocab, n_embd, scale=0.5))
    for i in range(n_layer):
        p = f"blk.{i}."
        w.add_tensor(p + "attn_norm.weight", np.ones(n_embd, dtype=np.float32))
        matrix(p + "attn_q.weight", rnd(n_embd, n_embd))
        matrix(p + "attn_k.weight", rnd(n_embd, n_embd))
        matrix(p + "attn_v.weight", rnd(n_embd, n_embd))
        matrix(p + "attn_output.weight", rnd(n_embd, n_embd))
        w.add_tensor(p + "ffn_norm.weight", np.ones(n_embd, dtype=np.float32))
        matrix(p + "ffn_gate.weight", rnd(n_ff, n_embd))
        matrix(p + "ffn_down.weight", rnd(n_embd, n_ff))
        matrix(p + "ffn_up.weight", rnd(n_ff, n_embd))
    w.add_tensor("output_norm.weight", np.ones(n_embd, dtype=np.float32))
    matrix("output.weight", rnd(n_vocab, n_embd, scale=0.5))

    w.write_header_to_file()
    w.write_kv_data_to_file()
    w.write_tensors_to_file()
    w.close()
    return path


if __name__ == "__main__":
    print(build(sys.argv[1] if len(sys.argv) > 1 else "tiny.gguf"))
