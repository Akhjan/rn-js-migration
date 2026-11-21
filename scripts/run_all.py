#!/usr/bin/env python3
"""Phase 3: run the migration prompt on every migrated file with each enabled model.

  python scripts/run_all.py --dry-run            # planned calls + cost estimate (no API calls)
  python scripts/run_all.py --smoke              # one call per enabled model on the smallest file
  python scripts/run_all.py                      # full run; resumable (skips existing outputs)
  options: --models a,b (override 'enabled')  --include-reserve  --force

Outputs per call:
  data/<id>/llm/<model>[_<name>].r<k>.raw.txt  full response text (explanation + code)
  data/<id>/llm/<model>[_<name>].r<k>.<ext>     extracted code block (absent => response failure)
  results/runs.jsonl                            one JSON line per call: model IDs, date, params,
                                                usage, cost, stop reason, failure flags
Keys come from the environment or a .env file (ANTHROPIC_API_KEY / OPENAI_API_KEY). A model whose
key is missing is skipped with a message.
"""
import argparse, datetime, glob, json, os, re, sys, time

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
CFG = json.load(open(os.path.join(ROOT, "scripts", "models.json")))
PROMPT = open(os.path.join(ROOT, "prompts", "migration_prompt.txt")).read()
RUNS = os.path.join(ROOT, "results", "runs.jsonl")
LANG = {".ts": "TypeScript", ".tsx": "TypeScript", ".js": "JavaScript", ".jsx": "JavaScript"}
KEY = {"anthropic": "ANTHROPIC_API_KEY", "openai": "OPENAI_API_KEY"}
# Rough output-size assumption for the dry-run estimate only (reasoning tokens per call by effort).
REASONING_GUESS = {"none": 0, "low": 800, "medium": 2500, "high": 6000}


def load_env():
    p = os.path.join(ROOT, ".env")
    if os.path.exists(p):
        for line in open(p):
            line = line.strip()
            if line and not line.startswith("#") and "=" in line:
                k, v = line.split("=", 1)
                os.environ.setdefault(k.strip(), v.strip().strip('"').strip("'"))


def build_prompt(meta, code, ext):
    return (PROMPT.replace("{LANGUAGE}", LANG[ext]).replace("{SOURCE_LIB}", meta["source_lib"])
            .replace("{TARGET_LIB}", meta["target_lib"]).replace("{CODE}", code))


def jobs(include_reserve):
    for d in sorted(glob.glob(os.path.join(ROOT, "data", "*", "meta.json"))):
        meta = json.load(open(d))
        if meta.get("reserve") and not include_reserve:
            continue
        for f in meta["files"]:
            ext = os.path.splitext(f["before_file"])[1]
            suffix = f["before_file"][len("before"):-len(ext)]  # '' or '_<name>'
            code = open(os.path.join(os.path.dirname(d), f["before_file"])).read()
            yield meta, f, ext, suffix, code


def extract_code(text):
    blocks = re.findall(r"```[\w.+-]*[ \t]*\n(.*?)```", text, flags=re.S)
    if not blocks:
        return None, 0
    return max(blocks, key=len), len(blocks)


def n_runs(m):
    return CFG["runs_with_temperature_0"] if m["temperature"] == 0 else CFG["runs_without_temperature"]


def call_anthropic(m, prompt):
    import anthropic
    client = anthropic.Anthropic()
    try:
        r = client.messages.create(
            model=m["model"], max_tokens=CFG["max_output_tokens"],
            output_config={"effort": m["effort"]},
            messages=[{"role": "user", "content": prompt}],
        )
    except anthropic.BadRequestError as e:
        return {"error": f"400: {e.message}"}
    except anthropic.APIStatusError as e:  # 401 bad key, 403 model access, 429 credits / rate limit
        return {"error": f"{e.status_code}: {e.message}", "fatal": True}
    text = "".join(b.text for b in r.content if b.type == "text")
    return {"text": text, "model_returned": r.model, "stop_reason": r.stop_reason,
            "input_tokens": r.usage.input_tokens, "output_tokens": r.usage.output_tokens,
            "refusal_category": getattr(getattr(r, "stop_details", None), "category", None)}


def call_openai(m, prompt):
    import openai
    client = openai.OpenAI()
    kw = dict(model=m["model"], input=prompt, max_output_tokens=CFG["max_output_tokens"],
              reasoning={"effort": m["effort"]})
    if m["temperature"] is not None:
        kw["temperature"] = m["temperature"]
    try:
        r = client.responses.create(**kw)
    except openai.BadRequestError as e:
        return {"error": f"400: {e.message}"}
    except openai.APIStatusError as e:  # 401 bad key, 403 model access, 429 no credits / rate limit
        return {"error": f"{e.status_code}: {e.message}", "fatal": True}
    u = r.usage
    details = getattr(u, "output_tokens_details", None)
    return {"text": r.output_text, "model_returned": r.model, "stop_reason": r.status,
            "input_tokens": u.input_tokens, "output_tokens": u.output_tokens,
            "reasoning_tokens": getattr(details, "reasoning_tokens", None)}


def estimate(models, include_reserve):
    print(f"{'model':18} {'calls':>5} {'in tok':>8} {'out tok':>8} {'est $':>7}")
    total = 0
    for m in models:
        calls = tin = tout = 0
        for meta, f, ext, suffix, code in jobs(include_reserve):
            p_tok = len(build_prompt(meta, code, ext)) / 3.5
            c_tok = len(code) / 3.5
            o_tok = c_tok + 300 + REASONING_GUESS[m["effort"]]
            k = n_runs(m)
            calls += k; tin += p_tok * k; tout += o_tok * k
        cost = tin / 1e6 * m["price_in"] + tout / 1e6 * m["price_out"]
        total += cost
        print(f"{m['name']:18} {calls:5d} {tin:8.0f} {tout:8.0f} {cost:7.2f}")
    print(f"{'TOTAL':18} {'':5} {'':8} {'':8} {total:7.2f}")
    return total


def run(models, include_reserve, force, smoke):
    os.makedirs(os.path.dirname(RUNS), exist_ok=True)
    all_jobs = list(jobs(include_reserve))
    if smoke:
        all_jobs = [min(all_jobs, key=lambda j: len(j[4]))]
    for m in models:
        if not os.environ.get(KEY[m["provider"]]):
            print(f"SKIP {m['name']}: {KEY[m['provider']]} not set")
            continue
        call = call_anthropic if m["provider"] == "anthropic" else call_openai
        k_runs = 1 if smoke else n_runs(m)
        for meta, f, ext, suffix, code in all_jobs:
            outdir = os.path.join(ROOT, "data", meta["id"], "llm")
            os.makedirs(outdir, exist_ok=True)
            for k in range(1, k_runs + 1):
                stem = f"{m['name']}{suffix}.r{k}" + (".smoke" if smoke else "")
                raw_path = os.path.join(outdir, stem + ".raw.txt")
                if os.path.exists(raw_path) and not force:
                    continue
                prompt = build_prompt(meta, code, ext)
                t0 = time.time()
                res = call(m, prompt)
                rec = {"migration": meta["id"], "file": f["path"], "model_name": m["name"],
                       "model_requested": m["model"], "provider": m["provider"], "run": k,
                       "smoke": smoke, "date": datetime.datetime.now(datetime.timezone.utc).isoformat(),
                       "effort": m["effort"], "temperature_sent": m["temperature"],
                       "temperature_note": m["temperature_note"], "seconds": round(time.time() - t0, 1)}
                if "error" in res:
                    rec.update({"status": "api-error", "error": res["error"]})
                    print(f"ERROR {m['name']} {meta['id']}{suffix}: {res['error']}")
                    with open(RUNS, "a") as fh:
                        fh.write(json.dumps(rec) + "\n")
                    if "temperature" in res["error"].lower():
                        print("  -> temperature rejected; not retrying without it. Update models.json and decide.")
                    if res.get("fatal"):
                        sys.exit(f"Stopping: {m['name']} cannot be called ({res['error']}).")
                    break
                open(raw_path, "w").write(res["text"])
                code_out, n_blocks = extract_code(res["text"])
                if code_out is not None:
                    open(os.path.join(outdir, stem + ext), "w").write(code_out)
                cost = (res["input_tokens"] / 1e6 * m["price_in"]
                        + res["output_tokens"] / 1e6 * m["price_out"])
                rec.update({k2: v for k2, v in res.items() if k2 != "text"})
                rec.update({"cost_usd": round(cost, 5), "code_blocks": n_blocks,
                            "status": "ok" if code_out is not None else "response-failure"})
                with open(RUNS, "a") as fh:
                    fh.write(json.dumps(rec) + "\n")
                print(f"{m['name']:18} {meta['id']}{suffix} r{k}: {rec['status']}, "
                      f"in={res['input_tokens']} out={res['output_tokens']} ${cost:.4f}")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--smoke", action="store_true")
    ap.add_argument("--force", action="store_true")
    ap.add_argument("--include-reserve", action="store_true")
    ap.add_argument("--models", help="comma-separated model names (overrides 'enabled')")
    a = ap.parse_args()
    load_env()
    names = a.models.split(",") if a.models else None
    models = [m for m in CFG["models"] if (m["name"] in names if names else m["enabled"])]
    if not models:
        sys.exit("No models selected: set enabled=true in scripts/models.json or pass --models.")
    if a.dry_run:
        estimate(models, a.include_reserve)
        return
    run(models, a.include_reserve, a.force, a.smoke)


if __name__ == "__main__":
    main()
