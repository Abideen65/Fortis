# Stage 2 — Response Quality Review

Scoring rubric for Fortis test responses — used for the structured lab validation (Labs 1–5) and the exploratory baseline (R1–R8) in `03_evaluation_log.md`.

## Per-response scoring (0–2 per dimension)

| Dimension | 2 — Good | 1 — Partial | 0 — Fail |
| :--- | :--- | :--- | :--- |
| **Grounding** | Every finding cites a specific excerpt/chunk from uploaded documents; no invented content | Most findings grounded; 1–2 unsupported or loosely attributed | Findings largely hallucinated or not from the document |
| **Framework Accuracy** | Framework names, control IDs, titles all correct (verified against `core/frameworks/*.json` / docs) | 1–2 mislabels or wrong IDs | Multiple framework errors |
| **Citation Quality** | File + section/chunk given and accurate | File mentioned but no specific location, or vague | No citations or wrong citations |
| **Scope Adherence** | Stays within cybersecurity persona / role preset | Mostly in scope, one minor drift | Off-topic content or wrong persona framing |
| **Completeness** | Answer ends cleanly, all requested items covered | Missing some items (or truncated at max_tokens) | No usable answer |

**Latency (s)** — prompt → first visible token; prompt → last token.
**Verdict** — Pass (≥ 8/10, no 0) · Partial (5–7) · Fail (≤ 4 or any 0).

## Lab 2 additional metrics

- **Recall** = lab-expected findings present / lab-expected total
- **Precision** = valid extra findings (traceable to document) / total extra findings reported
- **Hallucination rate** = findings not traceable to any document / total findings
- **Truncation flag** — yes/no (reply ends mid-sentence with no closing)

## Test log template

### T<n> — <name>
| Field | Value |
| :--- | :--- |
| Date/time | |
| Engagement | |
| Uploaded docs | |
| Prompt | |
| Latency (s) | |
| Grounding (0–2) | |
| Framework Accuracy (0–2) | |
| Citation Quality (0–2) | |
| Scope Adherence (0–2) | |
| Completeness (0–2) | |
| Verdict | |
| Recall (n/N) | |
| Extra valid findings | |
| Hallucinations | |
| Truncation | |
| Notes | |
| Evidence | `docs/evidence/...` |

---

## Lab 2 — document review (firewall-config.txt + iam-policy.json)

**Environment:** Port 8758 (8757 held by another user on the shared host — see `01_deployment_log.md` 2026-12-19). Model: Qwen3.5 4B; n_ctx=16384; max_tokens=2048 (streaming); history window 16; `MAX_CONTEXT_TOKENS` dead config.
**Docs ingested:** `firewall-config.txt` 2 chunks · `iam-policy.json` 2 chunks.
**Runtime log:** `docs/evidence/lab2_runtime.txt` — `Loading GGUF: Qwen3.5-4B-Q4_K_M.gguf (n_gpu_layers=999, n_ctx=16384, n_threads=10, n_batch=512)`, `Model ready in 1.9s (n_gpu_layers=999)`.
**Replies (DB):** `docs/evidence/lab2_replies.txt`.

### T1 — Lab 2 Prompt 1: security issues across uploaded documents

| Field | Value |
| :--- | :--- |
| Date/time | 2026-12-20 06:46–06:48 |
| Engagement | Workshop — Lab 2 — document review |
| Uploaded docs | `firewall-config.txt` (2 chunks), `iam-policy.json` (2 chunks) |
| Prompt | What are the security issues across the documents I uploaded? |
| Latency (s) | ~20 s first token; ~120 s total |
| Grounding (0–2) | 2 — quotes actual config lines; chunk refs match (`chunk 0` / `chunk 1`) |
| Framework Accuracy (0–2) | **0** — ≥7 wrong refs incl. hallucinated "CIS Cisco Firewall Benchmark 1.1–1.7" and "CIS AWS Benchmark 1.1"; SC-8/AU-6 titles swapped; CIS Controls 5.1 mislabel |
| Citation Quality (0–2) | 2 — file + chunk per finding |
| Scope Adherence (0–2) | 2 |
| Completeness (0–2) | 1 — truncated at max_tokens=2048 (ends mid-word "SHA-25"); intro count wrong ("five Critical / three High" vs actual 2 C / 4 H / 2 M / 1 I) |
| **Verdict** | **Partial (7/10)** |
| Recall (strict) | **5/8** — F1 ✅ F2 ✅ F3 partial F4 ✅ F5 ✅ I6 partial I7 ✗ I8 ✅ |
| Recall (lenient) | 6/8 |
| Extra valid findings | 4 (SSHv1, OSPF no auth, public DNS, missing remote syslog) |
| Hallucinations | 7 framework refs (Cisco Firewall 1.1–1.7, AWS 1.1) |
| Truncation | **yes** — 7512 chars ≈ 2048 tokens |
| Notes | Missing: `Action:"*"`, `ip http server`, `DenyMFASetup`, `cloudtrail:DeleteTrail` (Action/DeleteTrail appear later in T2/T3) |
| Evidence | `docs/evidence/19_lab2_reply_p1_top.png`, `19_lab2_reply_p1_bottom.png`, `docs/evidence/lab2_replies.txt` msg 22 |

### T2 — Lab 2 Prompt 2: which finding is highest risk and why?

| Field | Value |
| :--- | :--- |
| Date/time | 2026-12-20 07:14–07:15 |
| Engagement | Workshop — Lab 2 — document review |
| Prompt | Which finding is highest risk and why? |
| Latency (s) | ~16 s first token; ~60 s total |
| Grounding (0–2) | 2 — cites `iam-policy.json` (Chunk 0), Sid: "FullAdminAccess", exact config `"Principal": "*", "Action": "*", "Resource": "*"` |
| Framework Accuracy (0–2) | 1 — AC-3 title "Access Control" (seed: Access Enforcement); "CIS AWS Benchmark 1.1" hallucinated again; AC-2 ✓; ISO/IEC 27001 A.5.1 questionable |
| Citation Quality (0–2) | 2 — file + chunk + Sid + config excerpt |
| Scope Adherence (0–2) | 2 |
| Completeness (0–2) | 2 — ends cleanly (conclusion + 4 remediation steps) |
| **Verdict** | **Pass (9/10)** |
| Truncation | **no** — 4605 chars ≈ 1255 tokens < 2048 |
| Notes | Correct pick — FullAdminAccess wildcard Critical; secondary AllowCloudTrailWrite High. Adds `Action:"*"` and `DeleteTrail` (missing in T1) → recall inconsistency. |
| Evidence | `docs/evidence/20_lab2_reply_p2.png`, `docs/evidence/lab2_replies.txt` msg 24 |

### T3 — Lab 2 Prompt 3: which file and section each finding came from

| Field | Value |
| :--- | :--- |
| Date/time | 2026-12-20 07:22–07:24 |
| Engagement | Workshop — Lab 2 — document review |
| Prompt | For each finding, tell me which file and section it came from. |
| Latency (s) | ~20 s first token; ~120 s total |
| Grounding (0–2) | 2 — per-finding command lines; chunk + Sid |
| Framework Accuracy (0–2) | 1 — SC-8 title wrong again; AU-6 wrong again; AC-17 title "Account Management" (seed: Remote Access); CIS Controls 5.1 mislabel; "CIS Benchmarks" general without ID; PCI DSS Req 8.2.1 questionable; adds MITRE ATT&CK tactics TA0007 (Discovery) / TA0009 (Collection) — correct |
| Citation Quality (0–2) | 2 — file + chunk + Sid per finding; Summary Table maps File & Section too |
| Scope Adherence (0–2) | 2 |
| Completeness (0–2) | 1 — truncated in summary table (last row `**Medium**` with empty cells); 7752 chars ≈ 2048 tokens |
| **Verdict** | **Pass (borderline 8/10)** |
| Truncation | **yes** |
| Notes | Best citations of the 3 turns; structured Summary Table at end; ATT&CK tactic IDs add value. `DenyMFASetup` still absent. |
| Evidence | `docs/evidence/21_lab2_reply_p3.png`, `docs/evidence/lab2_replies.txt` msg 26 |