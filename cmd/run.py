#!/usr/bin/env python3
"""Temperature 0 on a CPU: does the answer depend on how the server batches work?

Two experiments against llama.cpp's server, standard library only:
  knobs  one request at a time; only the -ub setting changes between servers
  crowd  one fixed server; the same request alone, then among other requests
Every results file starts with a header line describing the server it came from.
"""
import argparse, collections, hashlib, json, os, platform, random, subprocess, threading, time, urllib.request

IMG = "ghcr.io/ggml-org/llama.cpp@sha256:e36f75e3d26605eb046942c5b1c3fff9d589664b2935e07f0c775d0792ca8be5"
MODEL = "Qwen3-1.7B-Q8_0.gguf"
PORT, NAME = 8097, "tz-run"
URL = f"http://127.0.0.1:{PORT}"
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

def notes(k, n=60):
    return " ".join(f"Item {i}: the reading was {(i * k) % 101}." for i in range(1, n + 1))

PROMPTS = [
    "Here are some notes. " + notes(37) + " Using the notes, write a careful paragraph about what the readings show, then tell me about Richard Feynman.",
    "Here are some notes. " + notes(53) + " Using the notes, describe any pattern you see, then explain how a bicycle stays upright.",
    "Here are some notes. " + notes(71) + " Summarise the notes for a manager, then write a short history of tea.",
    "Here are some notes. " + notes(89) + " Which readings look unusual and why? Then describe the water cycle.",
    "Here are some notes. " + notes(29) + " Write a report on the readings, then explain what a compiler does.",
]

def http(path, body=None, timeout=1800):
    req = urllib.request.Request(URL + path, json.dumps(body).encode() if body else None, {"content-type": "application/json"})
    with urllib.request.urlopen(req, timeout=timeout) as r:
        raw = r.read()
    return json.loads(raw) if raw[:1] in (b"{", b"[") else raw.decode()

def ask(prompt, max_tokens):
    d = http("/v1/chat/completions", {
        "messages": [{"role": "user", "content": prompt + " /no_think"}],
        "temperature": 0, "max_tokens": max_tokens, "cache_prompt": False, "logprobs": True})
    c = d["choices"][0]
    toks = [t["token"] for t in c["logprobs"]["content"]]
    assert toks, "server returned no token list"
    return {"tokens": toks, "text": c["message"]["content"], "prompt_tokens": d["usage"]["prompt_tokens"], "finish": c["finish_reason"]}

def server(args):
    subprocess.run(["docker", "rm", "-f", NAME], capture_output=True)
    cmd = ["docker", "run", "-d", "--name", NAME, "-p", f"127.0.0.1:{PORT}:8080", "-v", f"{ROOT}/models:/models:ro", IMG,
           "-m", f"/models/{MODEL}", "--host", "0.0.0.0", "--port", "8080", "--no-webui", "--metrics"] + args
    subprocess.run(cmd, check=True, capture_output=True)
    for _ in range(180):
        try:
            if http("/health", timeout=3).get("status") == "ok":
                return
        except Exception:
            time.sleep(1)
    raise SystemExit("server did not start")

def header(args):
    props = http("/props")
    cpu = next((l.split(":", 1)[1].strip() for l in open("/proc/cpuinfo") if l.startswith("model name")), "")
    flags = next((l for l in open("/proc/cpuinfo") if l.startswith("flags")), "")
    sha = hashlib.sha256()
    with open(f"{ROOT}/models/{MODEL}", "rb") as f:
        for b in iter(lambda: f.read(1 << 22), b""):
            sha.update(b)
    return {"header": True, "image": IMG, "model": MODEL, "model_sha256": sha.hexdigest(), "server_args": args,
            "build_info": props.get("build_info"), "total_slots": props.get("total_slots"),
            "cpu": cpu, "cores": os.cpu_count(), "avx2": " avx2" in flags, "avx512f": " avx512f" in flags,
            "kernel": platform.release(), "utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())}

def metrics():
    out = {}
    for line in http("/metrics").splitlines():
        if line.startswith("llamacpp:"):
            k, v = line.split(" ")[:2]
            out[k.split(":")[1]] = float(v)
    return out

def knobs(a):
    for rep in range(1, a.reps + 1):                       # a fresh container for every repetition
        for ub in a.ub:
            args = ["-c", "4096", "-np", "1", "-t", str(a.threads), "-b", "2048", "-ub", str(ub)]
            server(args)
            with open(f"{ROOT}/results/knobs-ub{ub}-rep{rep}.jsonl", "w") as f:
                f.write(json.dumps(header(args)) + "\n")
                for pi, p in enumerate(PROMPTS):
                    r = ask(p, a.max_tokens)
                    f.write(json.dumps({"prompt": pi, "ub": ub, "rep": rep, **r}) + "\n"); f.flush()
            print("knobs", "ub", ub, "rep", rep, "done", flush=True)
    subprocess.run(["docker", "rm", "-f", NAME], capture_output=True)

def threads(a):
    for t in a.t:
        args = ["-c", "4096", "-np", "1", "-t", str(t), "-b", "2048", "-ub", "512"]
        server(args)
        with open(f"{ROOT}/results/threads-t{t}.jsonl", "w") as f:
            f.write(json.dumps(header(args)) + "\n")
            for pi, p in enumerate(PROMPTS):
                f.write(json.dumps({"prompt": pi, "threads": t, **ask(p, a.max_tokens)}) + "\n"); f.flush()
        print("threads", t, "done", flush=True)
    subprocess.run(["docker", "rm", "-f", NAME], capture_output=True)

def crowd(a):
    args = ["-c", str(4096 * (a.crowd + 1)), "-np", str(a.crowd + 1), "-t", str(a.threads), "-b", "2048", "-ub", "512"]
    server(args)
    hdr = header(args)
    stats = collections.Counter()
    def filler(i, stop):
        rng = random.Random(i)
        while not stop.is_set():
            try:                                             # long prompts so prefill shares batches with the target
                ask("Here are some notes. " + notes(rng.randint(3, 99), rng.randint(20, 70)) + " Comment briefly.", rng.randint(8, 48))
                stats["ok"] += 1
            except Exception:
                stats["failed"] += 1
                time.sleep(0.5)
    for mode, n_fill in (("alone", 0), ("crowd", a.crowd)):
        stop = threading.Event()
        for i in range(n_fill):
            threading.Thread(target=filler, args=(i, stop), daemon=True).start()
        if n_fill:
            time.sleep(5)
        m0 = metrics()
        with open(f"{ROOT}/results/crowd-{mode}.jsonl", "w") as f:
            f.write(json.dumps({**hdr, "mode": mode, "other_requests": n_fill}) + "\n")
            for i in range(a.n):
                r = ask(PROMPTS[0], a.max_tokens)
                f.write(json.dumps({"i": i, "mode": mode, **r}) + "\n"); f.flush()
            stop.set()
            m1 = metrics()
            f.write(json.dumps({"footer": True, "mode": mode, "metrics_before": m0, "metrics_after": m1, "filler": dict(stats)}) + "\n")
        print("crowd", mode, "done", dict(stats), flush=True)
        time.sleep(3)
    subprocess.run(["docker", "rm", "-f", NAME], capture_output=True)

if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("what", choices=["knobs", "crowd", "threads", "all"])
    p.add_argument("--t", type=int, nargs="+", default=[1, 2, 4, 8])
    p.add_argument("--ub", type=int, nargs="+", default=[1, 16, 32, 64, 128, 256, 512])
    p.add_argument("--reps", type=int, default=3)
    p.add_argument("--n", type=int, default=60)
    p.add_argument("--crowd", type=int, default=7)
    p.add_argument("--threads", type=int, default=8)
    p.add_argument("--max-tokens", type=int, default=300)
    a = p.parse_args()
    if a.what in ("knobs", "all"): knobs(a)
    if a.what in ("crowd", "all"): crowd(a)
    if a.what in ("threads", "all"): threads(a)
