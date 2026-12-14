# temp-zero

[Experiment summary and limitations](https://deavgprime.github.io/#temp-zero) · [Research evidence index](https://deavgprime.github.io/)

**Does a language model give the same answer twice at temperature 0? Measured on an ordinary CPU.**

[![License](https://img.shields.io/badge/license-Apache--2.0-blue.svg)](LICENSE)

At temperature 0 a model always takes the highest-scoring next token, so nothing in the recipe is random. The scores themselves can still differ between two runs of the same prompt, because computers round after every addition and the order of the additions depends on how the server batches its work.

This repository measures that on a machine with no graphics card, using [llama.cpp](https://github.com/ggml-org/llama.cpp)'s server and a small open model. It is measurement code, not a library.

## Results

Everything is at temperature 0, with Qwen3 1.7B (8-bit) and llama.cpp build `b13151`.

| What changed | Machine | What happened |
|---|---|---|
| Nothing: same setting, fresh server, three times | A and B | Identical answers every time |
| `-ub` (prompt chunk size), 1 to 512 | A | 4 distinct answers for four prompts, 2 for the fifth |
| `-ub`, 1 to 512 | B | 4 distinct answers for three prompts, 3 for two |
| The processor, at the same setting | A against B | Different answers for four of five prompts |
| Thread count: 1, 2, 4, 8 | B | 4 distinct answers for three prompts |
| Nothing, but with 3 other requests running | B | 14 distinct answers in 15 runs, then 7 in 10 |

- **Machine A:** AMD EPYC 7B12, 8 virtual CPUs, AVX2. Raw output in [`results/machine-a`](results/machine-a), tables in its `SUMMARY.md`.
- **Machine B:** Intel Xeon Platinum 8581C, 8 virtual CPUs, AVX-512. Raw output in [`results/machine-b`](results/machine-b), tables in its `SUMMARY.md`.

## What it measures

- **knobs**: one request at a time. The only thing that changes between servers is `-ub`, the number of prompt tokens llama.cpp processes in one step. Five prompts, seven settings, three repetitions, each repetition on a freshly started server.
- **threads**: the same five prompts at the default `-ub 512` with 1, 2, 4 and 8 threads.
- **crowd**: one fixed server. The same request several times alone, then the same number of times while other clients keep sending requests of their own.

Every results file starts with a header line that records the container image digest, the llama.cpp build, the server arguments, the CPU and the model checksum.

## Run it

You need Docker, Python 3 and about 2 GB of disk.

```bash
mkdir -p models results
curl -L -o models/Qwen3-1.7B-Q8_0.gguf https://huggingface.co/Qwen/Qwen3-1.7B-GGUF/resolve/main/Qwen3-1.7B-Q8_0.gguf
python3 cmd/run.py all
python3 cmd/analyse.py
```

The container image is pinned by digest in `cmd/run.py`. `run.py` writes to `results/` and `analyse.py` prints the tables; pass a folder to analyse another set, for example `python3 cmd/analyse.py results/machine-b`. The published crowd runs used `crowd --crowd 3 --n 15` and `--n 10`.

## Limits

- One small model at 8-bit precision, two x86 CPUs, one llama.cpp build.
- The crowd and thread tests ran on machine B only. The crowd was three scripted clients and one prompt, not a production service.
- Nothing here measures a graphics card or a hosted API.
- The cause was not traced: these are observations of which answers came out, not of which arithmetic differed.

## License

Apache-2.0. The model has its own license; see its page.
