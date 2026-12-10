# temp-zero

**Does a language model give the same answer twice at temperature 0? Measured on an ordinary CPU.**

[![License](https://img.shields.io/badge/license-Apache--2.0-blue.svg)](LICENSE)

At temperature 0 a model always takes the highest-scoring next token, so nothing in the recipe is random. The scores themselves can still differ between two runs of the same prompt, because computers round after every addition and the order of the additions depends on how the server batches its work.

This repository measures that on a machine with no graphics card, using [llama.cpp](https://github.com/ggml-org/llama.cpp)'s server and a small open model. It is measurement code, not a library.

## Status

The measurement is running. Results and the tables that go with them will be added to `results/` when it finishes. Until then this repository holds the code only.

## What it measures

- **knobs**: one request at a time. The only thing that changes between servers is `-ub`, the number of prompt tokens llama.cpp processes in one step. Five prompts, seven settings, three repetitions, each repetition on a freshly started server.
- **crowd**: one fixed server. The same request 60 times alone, then 60 times while seven other requests are running.

Every results file starts with a header line that records the container image digest, the llama.cpp build, the server arguments, the CPU and the model checksum.

## Run it

You need Docker, Python 3 and about 2 GB of disk.

```bash
mkdir -p models results
curl -L -o models/Qwen3-1.7B-Q8_0.gguf https://huggingface.co/Qwen/Qwen3-1.7B-GGUF/resolve/main/Qwen3-1.7B-Q8_0.gguf
python3 cmd/run.py all
```

The container image is pinned by digest in `cmd/run.py`. On 8 CPU cores the full run takes a few hours.

## Limits

- One small model (Qwen3 1.7B, 8-bit) on one CPU and one llama.cpp build. A different CPU may give different answers.
- On a CPU the batch shape comes from the operator's settings. This says nothing about graphics cards or hosted APIs.

## License

Apache-2.0. The model has its own license; see its page.
