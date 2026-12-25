"""Evaluation harness for the Fortis SOC triage dataset.

Usage (with Fortis running on http://127.0.0.1:8758):

    python scripts/evaluate.py --label before
    python scripts/evaluate.py --label after

Outputs:
    docs/evidence/evaluation_results.csv  (one row per case + a __SUMMARY__ row)
"""
from __future__ import annotations

import argparse
import csv
import json
import os
import sys
import time
import urllib.error
import urllib.request
from datetime import datetime, timezone

DATASET = os.path.join("docs", "datasets", "soc_triage_cases.json")
OUT_CSV = os.path.join("docs", "evidence", "evaluation_results.csv")


def _post(url: str, payload: dict, timeout: int = 900):
    data = json.dumps(payload).encode("utf-8")
    req = urllib.request.Request(
        url, data=data, headers={"Content-Type": "application/json"}, method="POST"
    )
    t0 = time.time()
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        body = resp.read().decode("utf-8")
    return json.loads(body), time.time() - t0


def _get(url: str, timeout: int = 15):
    with urllib.request.urlopen(url, timeout=timeout) as resp:
        return json.loads(resp.read().decode("utf-8"))


def _recall(text: str, keywords):
    low = (text or "").lower()
    hits = sum(1 for kw in keywords if kw.lower() in low)
    return hits, len(keywords), (hits / max(1, len(keywords)))


def _any_hit(text: str, needles):
    low = (text or "").lower()
    return 1 if any(n.lower() in low for n in needles) else 0


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--base-url", default="http://127.0.0.1:8758")
    ap.add_argument("--label", default="run")
    ap.add_argument("--dataset", default=DATASET)
    ap.add_argument("--out", default=OUT_CSV)
    ap.add_argument("--timeout", type=int, default=900)
    args = ap.parse_args()

    base = args.base_url.rstrip("/")

    try:
        health = _get(f"{base}/health")
    except Exception as e:
        print(f"[X] Fortis not reachable at {base} — start it: "
              f".\\.venv\\Scripts\\python.exe desktop\\app.py --port 8758", file=sys.stderr)
        print(f"    {e}", file=sys.stderr)
        sys.exit(1)
    print(f"[ok] health status={health.get('status')} "
          f"frameworks={len(health.get('frameworks_loaded') or [])}")

    with open(args.dataset, encoding="utf-8") as fh:
        ds = json.load(fh)
    cases = ds["cases"]
    print(f"[ok] dataset: {len(cases)} cases from {args.dataset}")

    stamp = datetime.now(timezone.utc).strftime("%Y%m%d-%H%M%S")
    eng_name = f"Evaluation {args.label} {stamp}"
    eng, _ = _post(f"{base}/engagements",
                   {"client_name": "Evaluation", "engagement_name": eng_name})
    eng_id = eng.get("id")
    if not eng_id:
        print(f"[X] could not create engagement — response: {eng}", file=sys.stderr)
        sys.exit(1)
    print(f"[ok] engagement {eng_id} — {eng_name}")

    rows = []
    for i, c in enumerate(cases, 1):
        print(f"\n[{i}/{len(cases)}] {c['id']} — {c['title']}")
        print(f"    prompt: {c['prompt'][:140]}{'…' if len(c['prompt']) > 140 else ''}")
        try:
            resp, latency = _post(
                f"{base}/chat",
                {"engagement_id": eng_id, "message": c["prompt"],
                 "history": [], "role": "general"},
                timeout=args.timeout,
            )
        except Exception as e:
            print(f"    [X] failed: {e}", file=sys.stderr)
            rows.append({
                "label": args.label, "case_id": c["id"], "title": c["title"],
                "latency_s": "", "keyword_hits": "", "keyword_total": len(c["expected_keywords"]),
                "keyword_recall": "", "framework_hit": "", "severity_match": "",
                "reply_len": 0, "error": str(e)[:200],
            })
            continue

        reply = resp.get("reply", "") or ""
        hits, total, recall = _recall(reply, c["expected_keywords"])
        fw_hit = _any_hit(reply, c["expected_frameworks"])
        sev_match = _any_hit(reply, [c["expected_severity"]])
        print(f"    latency={latency:.1f}s  recall={hits}/{total} ({recall:.0%})  "
              f"fw_hit={fw_hit}  sev_match={sev_match}  len={len(reply)}")
        rows.append({
            "label": args.label, "case_id": c["id"], "title": c["title"],
            "latency_s": round(latency, 1), "keyword_hits": hits, "keyword_total": total,
            "keyword_recall": round(recall, 3), "framework_hit": fw_hit,
            "severity_match": sev_match, "reply_len": len(reply), "error": "",
        })

    good = [r for r in rows if r["keyword_recall"] != ""]
    n = len(good) or 1
    mean_recall = sum(r["keyword_recall"] for r in good) / n if good else 0
    mean_lat = sum(r["latency_s"] for r in good) / n if good else 0
    fw_rate = sum(r["framework_hit"] for r in good) / n if good else 0
    sev_rate = sum(r["severity_match"] for r in good) / n if good else 0
    rows.append({
        "label": args.label, "case_id": "__SUMMARY__",
        "title": f"{len(good)}/{len(rows)} cases ok",
        "latency_s": round(mean_lat, 1), "keyword_hits": "", "keyword_total": "",
        "keyword_recall": round(mean_recall, 3), "framework_hit": round(fw_rate, 3),
        "severity_match": round(sev_rate, 3), "reply_len": "", "error": "",
    })

    out_dir = os.path.dirname(args.out)
    if out_dir:
        os.makedirs(out_dir, exist_ok=True)
    exists = os.path.isfile(args.out) and os.path.getsize(args.out) > 0
    fieldnames = ["label", "case_id", "title", "latency_s", "keyword_hits",
                  "keyword_total", "keyword_recall", "framework_hit",
                  "severity_match", "reply_len", "error"]
    with open(args.out, "a", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=fieldnames)
        if not exists:
            w.writeheader()
        for r in rows:
            w.writerow(r)

    print(f"\n[ok] wrote {len(rows)} rows → {args.out} (label={args.label})")
    print(f"[summary] mean_recall={mean_recall:.2%}  mean_latency={mean_lat:.1f}s  "
          f"fw_hit_rate={fw_rate:.0%}  sev_match_rate={sev_rate:.0%}")


if __name__ == "__main__":
    main()