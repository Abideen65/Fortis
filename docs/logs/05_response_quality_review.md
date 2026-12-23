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

---

## Lab 3 — consultant report generation (reuses Lab 2 engagement)

**Port 8758 · Qwen3.5 4B · n_ctx=16384 · flat analysis path (1280 tokens ≤ threshold) · 4 reports produced + 1 by slash-command (no reply).**
**Reports folder:** `%APPDATA%\Fortis\reports` — 5 files (see `docs/evidence/lab3_reports_folder.png`).
**Report extracts (with tables):** `docs/evidence/lab3_*_withtables.txt`.

### T4 — Lab 3 P1: `generate a docx report`

| Field | Value |
| :--- | :--- |
| Date/time | 2026-12-20 19:55 → 19:57 |
| Prompt | generate a docx report |
| Latency (s) | ~2 min total |
| Grounding (0–2) | 2 — evidence quoted from chunk 0/1; file in table |
| Framework Accuracy (0–2) | **2** — proper IDs: CIS_CONTROLS CIS-12 / CIS-8; NIST_CSF PR.AC-1 / PR.AC-3 / PR.AC-4 (see caveat below); no hallucinated "Cisco / AWS Benchmark" (contrast with chat path) |
| Citation Quality (0–2) | 2 — file in table (per-finding) |
| Scope Adherence (0–2) | 2 |
| Completeness (0–2) | 2 — full DOCX — title page, exec summary, findings, summary table, recommendations |
| **Verdict** | **Pass (9/10)** |
| Recall (strict) | **8/8** — all lab-expected: permit ip any any · default creds · Telnet+HTTP · DES/MD5+PSK · SNMP public · Principal+Action wildcard · DenyMFASetup · CloudTrail stop/delete |
| Extras | 2 (weak crypto SSHv1/DES/MD5; OSPF no auth) |
| Truncation | no |
| Notes | **recall 8/8 vs chat T1 5/8** → report path (analysis.py prompts, json_mode) more exhaustive than chat stream path. Adds `ip http server` & `DenyMFASetup` — absent from chat T1. |
| Evidence | `docs/evidence/22_lab3_p1_docx_reply.png`, `lab3_workshop-lab-2-document-review_20261220195736_10a160_docx_withtables.txt` |

> Caveat — `PR.AC-1..4` are NIST CSF 1.1 identifiers; the seed `core/frameworks/nist_csf.json` uses the same naming (verify with `Select-String nist_csf.json -Pattern 'PR.AC-1','PR.AA'`). Faithful to seed → Framework Accuracy 2; if seed has CSF 2.0 naming (PR.AA) then 1.

### T5 — Lab 3 P2: `generate a pptx presentation`

| Field | Value |
| :--- | :--- |
| Date/time | → 21:33:53 |
| Prompt | generate a pptx presentation |
| Framework Accuracy (0–2) | 2 (same mapping as T4 — CIS-12, NIST CSF PR.AC-*) |
| Completeness (0–2) | 2 — 6 slides: Title, Exec Summary, Scope & Context, Findings Overview + bar chart, Findings Summary table, detail |
| **Verdict** | **Pass (9/10)** |
| Findings | 10 — consistent with T4 |
| Truncation | no |
| Evidence | `docs/evidence/23_lab3_p2_pptx_reply.png`, `lab3_workshop-lab-2-document-review_20261220213353_20f58a_pptx.txt` |

### T6 — Lab 3 P3: `generate a pdf report`

| Field | Value |
| :--- | :--- |
| Date/time | → 21:39:40 |
| Prompt | generate a pdf report |
| Framework Accuracy (0–2) | 2 (same mapping) |
| Completeness (0–2) | **1** — findings **8** vs DOCX/PPTX **10** → count inconsistency (non-deterministic re-generation) |
| **Verdict** | **Pass (borderline 8/10)** |
| Notes | Reproducibility weakness — same engagement, same docs → different finding count across formats |
| Truncation | no |
| Evidence | `docs/evidence/24_lab3_p3_pdf_reply.png`, `lab3_*14c449_pdf.txt` |

### T7 — Lab 3 P4: `generate a docx report focusing on access control issues only`

| Field | Value |
| :--- | :--- |
| Date/time | → 21:44:16 |
| Prompt | generate a docx report focusing on access control issues only |
| Framework Accuracy (0–2) | 1 — severity drift: Telnet High→Critical; Disable Logging High→Critical; different decomposition (Wildcard Principal vs combined policy; S3/EC2 split into separate finding) |
| Completeness (0–2) | 1 — focus honoured in title ✓ ("Access Control Assessment") but still includes Weak Cryptography SSH, Disable Logging (not strictly AC); findings 8 |
| **Verdict** | **Partial (7/10)** |
| Notes | Focus filter imperfect; severity instability across runs |
| Truncation | no |
| Evidence | `docs/evidence/25_lab3_p4_focus_reply.png`, `lab3_*aab8dc_docx_withtables.txt` |

### T8 — Lab 3 P5: `/report pdf` and `/report docx` (slash-command path) — **FAIL**

| Field | Value |
| :--- | :--- |
| Date/time | 21:50s → 22:28 (3 attempts) |
| Prompts | `/report pdf` ×2 (no reply, no file); `/report docx` (no reply; report produced `…_abe9d8.docx` 67,046 B at 22:28:01) |
| **Verdict** | **Fail (0/10)** — no user-facing reply |
| Root cause | `/api/command` handler (`server/app.py:43-49`) is `async def command(...)` calling sync `orch.handle_command(...)` → `_report_cmd` → `generate_report_download` → `_run_async(coro)` → sees running loop → `ThreadPoolExecutor(1).submit(asyncio.run, coro).result()` → **blocks the FastAPI event-loop thread** for full ~3-min analysis. `/api/report/progress` polls stall; UI fetch times out; reply returned to an abandoned socket → lost. |
| Defect 2 | `/api/command` turns **not persisted** to `chat_messages` (index.html `addMsg` is DOM-only; `_report_cmd` doesn't call `_persist_turn`) → after UI reload the `/report` prompt vanished ("as if never happened") |
| Positive | Analysis/render completed — file `…_abe9d8.docx` created (67,046 B). The report content matches expectation (extract in `lab3_…_abe9d8_docx_withtables.txt`). |
| Tests gap | pytest `/api/command` → report test passes (stubbed LLM returns instantly) → doesn't catch live blocking |
| Evidence | `docs/evidence/lab3_p5_retry.txt`, `lab3_reports_folder.png`, `lab3_db_absence_check.txt`, `lab3_…_abe9d8_docx_withtables.txt` |

---

### T8' — `/report docx` after fix A only (intermediate — before/after evidence)

| Field | Value |
| :--- | :--- |
| Date/time | 2026-12-22 06:23 → 06:25:27 |
| Prompt | `/report docx` |
| Verdict | **Partial** — progress bar live ("Analyzing document batches 0/1 · Single-pass analysis"); file `…_f0da99.docx` (67,046 B) created at 06:25:27; **reply NOT visible** — wiped by the `loadEngagements → restoreChatHistory` re-render because command turns were not persisted |
| Root cause of remaining defect | `/api/command` turns not written to `chat_messages` (`addMsg` is DOM-only; `_report_cmd` never called `_persist_turn`) — defect (b) |
| Evidence | `docs/evidence/26_lab3_t8prime_progress.png`, `lab3_t8_fixed.txt`, `lab3_t8prime_reports_folder.png` |

### T8'' — `/report docx` after fix A + fix B (final)

| Field | Value |
| :--- | :--- |
| Date/time | 2026-12-22 07:14 → 07:16:24 |
| Prompt | `/report docx` |
| Latency (s) | ~2–3 min total; progress bar live throughout |
| Grounding (0–2) | 2 — findings per file (firewall / iam) |
| Framework Accuracy (0–2) | 2 — same mapping as T4 (CIS-12/CIS-8, NIST CSF PR.AC-*) |
| Citation Quality (0–2) | 2 |
| Scope Adherence (0–2) | 2 |
| Completeness (0–2) | 2 — reply complete: findings 10 · Critical · Download link |
| **Verdict** | **Pass (10/10)** |
| Persistence | ✓ — `chat_messages` rows 35 (user `/report docx`) + 36 (assistant reply), 2026-12-22T07:16:24; reload → still visible |
| Notes | **Before/after chain:** T8 fail (no reply, frozen) → T8' partial (progress live, reply lost) → T8'' pass (reply + persist). Fixes: 9725bdb (event-loop offload), 5246f61 (persist slash-command turns + order-independent test). |
| Evidence | `docs/evidence/26_lab3_p5_fixed2_reply.png`, `lab3_t8_fixed2.txt` |