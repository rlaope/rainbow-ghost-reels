#!/usr/bin/env python3
"""Parallel image generation through Nous Portal.

usage: nous_image_batch.py jobs.json [workers]
  jobs.json: [{"out": "dir/name.png", "prompt": "...", "refs": ["ref.png", ...], "model": optional}]
  Paths are relative to the jobs file's directory.
env: NOUS_KEY_FILE (default ~/.hermes/profiles/kami/workspace/secrets/nous-key)
     NOUS_IMG_MODEL (default google/gemini-nano-banana-3)
     NOUS_STYLE     (optional text appended to every prompt)
Prints one line per job: OK/NOIMG/ERR, path, seconds, cost. Appends costs to <out dir>/cost.log.
"""
import base64, json, os, sys, time, urllib.request
from concurrent.futures import ThreadPoolExecutor

URL = "https://inference-api.nousresearch.com/v1/chat/completions"
KEY = open(os.path.expanduser(os.environ.get(
    "NOUS_KEY_FILE", "~/.hermes/profiles/kami/workspace/secrets/nous-key"))).read().strip()
MODEL = os.environ.get("NOUS_IMG_MODEL", "google/gemini-nano-banana-3")
STYLE = os.environ.get("NOUS_STYLE", "")


def data_url(path):
    mime = "image/png" if path.lower().endswith(".png") else "image/jpeg"
    return f"data:{mime};base64," + base64.b64encode(open(path, "rb").read()).decode()


def run(job, base):
    out = os.path.join(base, job["out"])
    os.makedirs(os.path.dirname(out), exist_ok=True)
    content = [{"type": "text", "text": job["prompt"] + (("\n\n" + STYLE) if STYLE else "")}]
    content += [{"type": "image_url", "image_url": {"url": data_url(os.path.join(base, r))}}
                for r in job.get("refs", [])]
    body = json.dumps({"model": job.get("model", MODEL), "modalities": ["image", "text"],
                       "messages": [{"role": "user", "content": content}]}).encode()
    req = urllib.request.Request(URL, body, {"Authorization": "Bearer " + KEY,
                                             "Content-Type": "application/json"})
    t = time.time()
    try:
        d = json.load(urllib.request.urlopen(req, timeout=300))
    except Exception as e:  # report, do not hide
        return f"ERR {out} {str(e)[:200]}"
    if "error" in d:
        return f"ERR {out} {json.dumps(d['error'])[:200]}"
    ch = d["choices"][0]
    imgs = ch["message"].get("images") or []
    if not imgs:
        return f"NOIMG {out} finish={ch.get('finish_reason')} native={ch.get('native_finish_reason')}"
    open(out, "wb").write(base64.b64decode(imgs[0]["image_url"]["url"].split(",", 1)[1]))
    cost = d.get("usage", {}).get("cost")
    with open(os.path.join(os.path.dirname(out), "cost.log"), "a") as f:
        f.write(f"{os.path.basename(out)}\t{cost}\n")
    return f"OK {out} {time.time() - t:.0f}s cost {cost}"


if __name__ == "__main__":
    jobs_path = os.path.abspath(sys.argv[1])
    base = os.path.dirname(jobs_path)
    jobs = json.load(open(jobs_path))
    workers = int(sys.argv[2]) if len(sys.argv) > 2 else 7
    with ThreadPoolExecutor(workers) as ex:
        for line in ex.map(lambda j: run(j, base), jobs):
            print(line, flush=True)
