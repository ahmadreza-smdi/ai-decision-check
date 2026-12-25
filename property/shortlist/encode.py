"""Rebuild embeddings from two local model files. No download step."""
import argparse
import hashlib
import json
import platform
import time
import zipfile
from pathlib import Path
from labels import LANGUAGES, texts

HERE = Path(__file__).resolve().parent


def infer(folder, dest):
    import numpy as np
    import onnxruntime as rt
    import tokenizers
    rt.disable_telemetry_events()
    settings = json.loads((HERE / "inputs.json").read_text(encoding="utf-8"))
    for name, details in settings["model"].items():
        blob = (folder / name).read_bytes()
        if hashlib.sha256(blob).hexdigest() != details["sha256"]:
            raise ValueError("Wrong input file " + name)
    tokenizer = tokenizers.Tokenizer.from_file(str(folder / "tokenizer.json"))
    tokenizer.no_padding()
    tokenizer.no_truncation()
    opts = rt.SessionOptions()
    opts.inter_op_num_threads = opts.intra_op_num_threads = 1
    opts.execution_mode = rt.ExecutionMode.ORT_SEQUENTIAL
    session = rt.InferenceSession(str(folder / "model_qint8_arm64.onnx"), opts,
                                  providers=["CPUExecutionProvider"])
    report = dict(python=platform.python_version(), machine=platform.machine(),
                  numpy=np.__version__, tokenizers=tokenizers.__version__,
                  onnxruntime=rt.__version__, providers=session.get_providers(), labels={})

    def vector(text):
        seq = tokenizer.encode(text, add_special_tokens=True)
        if len(seq.ids) >= 128 or seq.tokens[0] != "<s>" or seq.tokens[-1] != "</s>":
            raise ValueError("Unexpected tokenizer output")
        x = np.array([seq.ids], dtype=np.int64)
        args = dict(input_ids=x, attention_mask=np.ones_like(x), token_type_ids=np.zeros_like(x))
        hidden = session.run(["last_hidden_state"], args)[0][0]
        if hidden.shape != (len(seq.ids), 384):
            raise ValueError("Unexpected shape")
        v = hidden.mean(axis=0, dtype=np.float64)
        v /= np.linalg.norm(v)
        if not np.isfinite(v).all():
            raise ValueError("Invalid vector")
        return v.astype("<f4"), len(seq.ids)

    dest.mkdir()
    start = time.monotonic()
    with zipfile.ZipFile(dest / "vectors.zip", "x") as z:
        for lang in LANGUAGES:
            lines = texts(lang)
            forward = [vector(t) for t in lines]
            arr = np.stack([row[0] for row in forward]).astype("<f4")
            print(lang, "encoded", len(arr), round(time.monotonic()-start, 2), flush=True)
            for i in reversed(range(len(lines))):
                if not np.array_equal(vector(lines[i])[0], arr[i]):
                    raise ValueError("Nonrepeatable vector " + lines[i])
            raw = arr.tobytes()
            info = zipfile.ZipInfo(lang+".f32", (2026, 12, 24, 0, 0, 0))
            info.compress_type = zipfile.ZIP_DEFLATED
            z.writestr(info, raw)
            report["labels"][lang] = dict(count=len(lines), reverse_verified=True,
                    longest=max(row[1] for row in forward),
                    text_sha256=hashlib.sha256("\n".join(lines).encode()).hexdigest(),
                    data_sha256=hashlib.sha256(raw).hexdigest())
            print(lang, "verified", round(time.monotonic()-start, 2), flush=True)
    (dest / "runtime.json").write_text(json.dumps(report, indent=2)+"\n", encoding="utf-8")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("model_folder", type=Path)
    parser.add_argument("new_directory", type=Path)
    opt = parser.parse_args()
    infer(opt.model_folder, opt.new_directory)
