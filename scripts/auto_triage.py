"""Autonomous SOC triage workflow for Fortis.

Chains the multi-step triage process — findings inventory -> risk ranking ->
remediation order -> structured summary -> report generation — against the
local Fortis API, with no human input between steps.

Usage (with Fortis running at http://127.0.0.1:8758):

    python scripts/auto_triage.py --docs training/sample-lab-docs/firewall-config.txt ^
                                        training/sample-lab-docs/iam-policy.json --label lab2

    python scripts/auto_triage.py --alert "User reports suspicious invoice email with a .docm attachment" --label phish

Outputs (per run) under docs/evidence/:
    auto_triage_<label>_<ts>.md      consolidated triage report (human readable)
    auto_triage_<label>_<ts>.json    structured steps + timings
"""
from __future__ import annotations

import argparse
import json
import os
import sys
import time
import urllib.error
import urllib.request
from datetime import datetime, timezone

PROMPT_CHAIN = [
    ("findings", "What are the security issues across the documents I uploaded?"),
    ("top_risk", "Which finding is highest risk and why?"),
    ("remediation",
     "What remediation order would you recommend for the top three findings, "
     "and which NIST CSF functions do they map to?"),
    ("table", "Give me a structured summary of the findings as a table."),
]
REPORT_PROMPT = "generate a docx report"


def _post_json(url, payload, timeout=900):
    data = json.dumps(payload).encode("utf-8")
    req = urllib.request.Request(
        url, data=data, headers={"Content-Type": "application/json"}, method="POST")
    t0 = time.time()
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return json.loads(r.read().decode("utf-8")), time.time() - t0


def _get_json(url, timeout=15):
    with urllib.request.urlopen(url, timeout=timeout) as r:
        return json.loads(r.read().decode("utf-8"))


def _upload(base, engagement_id, path, timeout=120):
    """Minimal multipart/form-data POST for /upload (stdlib only)."""
    boundary = "----fortisautotriage" + datetime.now().strftime("%Y%m%d%H%M%S%f")
    fname = os.path.basename(path)
    with open(path, "rb") as fh:
        content = fh.read()
    parts = []
    parts.append(
        (f"--{boundary}\r\n"
         f"Content-Disposition: form-data; name=\"engagement_id\"\r\n\r\n"
         f"{engagement_id}\r\n").encode("utf-8"))
    parts.append(
        (f"--{boundary}\r\n"
         f"Content-Disposition: form-data; name=\"file\"; filename=\"{fname}\"\r\n"
         f"Content-Type: application/octet-stream\r\n\r\n").encode("utf-8"))
    parts.append(content)
    parts.append(f"\r\n--{boundary}--\r\n".encode("utf-8"))
    body = b"".join(parts)
    req = urllib.request.Request(
        f"{base}/upload", data=body,
        headers={"Content-Type": f"multipart/form-data; boundary={boundary}"},
        method="POST")
    t0 = time.time()
    with urllib.request.urlopen(req, timeout=timeout) as r:
        out = json.loads(r.read().decode("utf-8"))
    return out, time.time() - t0


def _chat(base, engagement_id, message, timeout=900):
    try:
        resp, latency = _post_json(
            f"{base}/chat",
            {"engagement_id": engagement_id, "message": message,
             "history": [], "role": "general"},
            timeout=timeout)
        return (resp.get("reply", "") or ""), latency
    except urllib.error.HTTPError as e:
        body = e.read().decode("utf-8", errors="replace")
        raise RuntimeError(f"HTTP {e.code}: {body[:500]}")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--base-url", default="http://127.0.0.1:8758")
    ap.add_argument("--docs", nargs="*", default=[], help="files to upload for triage")
    ap.add_argument("--alert", default="", help="inline SOC alert text (no docs)")
    ap.add_argument("--label", default="run")
    ap.add_argument("--out-dir", default=os.path.join("docs", "evidence"))
    ap.add_argument("--timeout", type=int, default=900)
    args = ap.parse_args()

    base = args.base_url.rstrip("/")
    if not args.docs and not args.alert:
        print("[X] nothing to triage — pass --docs <file...> and/or --alert '...'", file=sys.stderr)
        sys.exit(1)

    try:
        health = _get_json(f"{base}/health")
    except Exception as e:
        print(f"[X] Fortis not reachable at {base} — start it first", file=sys.stderr)
        print(f"    {e}", file=sys.stderr)
        sys.exit(1)
    print(f"[ok] health status={health.get('status')} frameworks={len(health.get('frameworks_loaded') or [])}")

    stamp = datetime.now(timezone.utc).strftime("%Y%m%d-%H%M%S")
    eng_name = f"Auto-Triage {args.label} {stamp}"
    eng, _ = _post_json(f"{base}/engagements",
                        {"client_name": "Auto-Triage", "engagement_name": eng_name})
    eng_id = eng.get("id")
    if not eng_id:
        print(f"[X] engagement create failed: {eng}", file=sys.stderr)
        sys.exit(1)
    print(f"[ok] engagement {eng_id} — {eng_name}")

    ingest_report = []
    for d in args.docs:
        try:
            up, dt = _upload(base, eng_id, d)
            ingest_report.append({"file": d, "response": up, "latency_s": round(dt, 1)})
            print(f"[ok] uploaded {os.path.basename(d)}  ({dt:.1f}s) → {up}")
        except Exception as e:
            print(f"[!] upload failed for {d}: {e}", file=sys.stderr)
            ingest_report.append({"file": d, "error": str(e)})

    steps = []
    if args.alert.strip():
        alert_q = ("SOC alert triage — analyse the following alert and give the "
                   "vulnerability class / ATT&CK technique / remediation:\n"
                   + args.alert.strip())
        reply, lat = _chat(base, eng_id, alert_q, args.timeout)
        steps.append({"step": "alert_triage", "prompt": alert_q,
                      "reply": reply, "latency_s": round(lat, 1)})
        print(f"[step] alert_triage  {lat:.1f}s  len={len(reply)}")

    for sid, prompt in PROMPT_CHAIN:
        try:
            reply, lat = _chat(base, eng_id, prompt, args.timeout)
            steps.append({"step": sid, "prompt": prompt, "reply": reply,
                          "latency_s": round(lat, 1)})
            print(f"[step] {sid}  {lat:.1f}s  len={len(reply)}")
        except Exception as e:
            steps.append({"step": sid, "prompt": prompt, "error": str(e)})
            print(f"[!] step {sid} failed: {e}", file=sys.stderr)

    report_reply = ""
    last_err = None
    for attempt in range(1, 3):  # up to 2 attempts — the report JSON can occasionally fail to parse
        try:
            report_reply, lat = _chat(base, eng_id, REPORT_PROMPT, args.timeout)
            steps.append({"step": "report", "prompt": REPORT_PROMPT,
                          "reply": report_reply, "latency_s": round(lat, 1),
                          "attempt": attempt})
            print(f"[step] report  {lat:.1f}s  len={len(report_reply)}  attempt={attempt}")
            last_err = None
            break
        except Exception as e:
            last_err = str(e)
            print(f"[!] report step attempt {attempt} failed: {e}", file=sys.stderr)
            time.sleep(5)
    if last_err is not None:
        steps.append({"step": "report", "prompt": REPORT_PROMPT, "error": last_err})

    os.makedirs(args.out_dir, exist_ok=True)
    md_path = os.path.join(args.out_dir, f"auto_triage_{args.label}_{stamp}.md")
    js_path = os.path.join(args.out_dir, f"auto_triage_{args.label}_{stamp}.json")

    with open(js_path, "w", encoding="utf-8") as fh:
        json.dump({"label": args.label, "engagement_id": eng_id,
                   "engagement_name": eng_name, "docs": args.docs,
                   "alert": args.alert, "ingest": ingest_report,
                   "steps": steps, "created": stamp}, fh,
                  ensure_ascii=False, indent=2)

    with open(md_path, "w", encoding="utf-8") as fh:
        fh.write(f"# Autonomous Triage — {args.label} — {stamp}\n\n")
        fh.write(f"**Engagement:** `{eng_id}` — {eng_name}\n\n")
        if args.docs:
            fh.write("**Docs:** " + ", ".join(f"`{os.path.basename(d)}`" for d in args.docs) + "\n\n")
        if args.alert:
            fh.write(f"**Alert:** {args.alert}\n\n")
        for s in steps:
            fh.write(f"## {s['step']}  ({s.get('latency_s', '?')}s)\n\n")
            fh.write(f"**Prompt:** {s['prompt']}\n\n")
            if "error" in s:
                fh.write(f"**Error:** {s['error']}\n\n")
            else:
                fh.write(s["reply"] + "\n\n")

    print(f"\n[ok] wrote {md_path}")
    print(f"[ok] wrote {js_path}")


if __name__ == "__main__":
    main()