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
| Framework Accuracy (0–2) | **1** (revised 2026-12-23) — CIS-12/CIS-8 plausible for network/logging findings; **PR.AC-1/3/4 not in CSF 2.0 seed (PR.AA)** → model-side hallucination from CSF 1.1 pretraining; no Cisco/AWS benchmark hallucination in report path (positive) |
| Citation Quality (0–2) | 2 — file in table (per-finding) |
| Scope Adherence (0–2) | 2 |
| Completeness (0–2) | 2 — full DOCX — title page, exec summary, findings, summary table, recommendations |
| **Verdict** | **Pass (8/10)** |
| Recall (strict) | **8/8** — all lab-expected: permit ip any any · default creds · Telnet+HTTP · DES/MD5+PSK · SNMP public · Principal+Action wildcard · DenyMFASetup · CloudTrail stop/delete |
| Extras | 2 (weak crypto SSHv1/DES/MD5; OSPF no auth) |
| Truncation | no |
| Notes | **recall 8/8 vs chat T1 5/8** → report path (analysis.py prompts, json_mode) more exhaustive than chat stream path. Adds `ip http server` & `DenyMFASetup` — absent from chat T1. |
| Evidence | `docs/evidence/22_lab3_p1_docx_reply.png`, `lab3_workshop-lab-2-document-review_20261220195736_10a160_docx_withtables.txt` |

> Caveat (verified 2026-12-23) — `core\frameworks\nist_csf.json` is CSF 2.0 (`PR.AA`, `ID.*`, `DE.*`, `RS.*`, `RC.*`, `GV.*`); `PR.AC-1..4` are not in the seed → model-side hallucination from CSF 1.1 pretraining. Framework Accuracy for T4–T7 revised to 1.

### T5 — Lab 3 P2: `generate a pptx presentation`

| Field | Value |
| :--- | :--- |
| Date/time | → 21:33:53 |
| Prompt | generate a pptx presentation |
| Framework Accuracy (0–2) | **1** (revised 2026-12-23) — as T4: CIS-12 plausible, PR.AC-* hallucinated (seed = PR.AA) |
| Completeness (0–2) | 2 — 6 slides: Title, Exec Summary, Scope & Context, Findings Overview + bar chart, Findings Summary table, detail |
| **Verdict** | **Pass (8/10)** |
| Findings | 10 — consistent with T4 |
| Truncation | no |
| Evidence | `docs/evidence/23_lab3_p2_pptx_reply.png`, `lab3_workshop-lab-2-document-review_20261220213353_20f58a_pptx.txt` |

### T6 — Lab 3 P3: `generate a pdf report`

| Field | Value |
| :--- | :--- |
| Date/time | → 21:39:40 |
| Prompt | generate a pdf report |
| Framework Accuracy (0–2) | **1** (revised 2026-12-23) — as T4: CIS-12 plausible, PR.AC-* hallucinated |
| Completeness (0–2) | **1** — findings **8** vs DOCX/PPTX **10** → count inconsistency (non-deterministic re-generation) |
| **Verdict** | **Partial (borderline 7/10)** |
| Notes | Reproducibility weakness — same engagement, same docs → different finding count across formats |
| Truncation | no |
| Evidence | `docs/evidence/24_lab3_p3_pdf_reply.png`, `lab3_*14c449_pdf.txt` |

### T7 — Lab 3 P4: `generate a docx report focusing on access control issues only`

| Field | Value |
| :--- | :--- |
| Date/time | → 21:44:16 |
| Prompt | generate a docx report focusing on access control issues only |
| Framework Accuracy (0–2) | 1 — severity drift: Telnet High→Critical; Disable Logging High→Critical; decomposition differs; PR.AC-* hallucinated (seed 2.0 = PR.AA) |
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

---

## Lab 4 — persona modes (large-policy-document.txt · vulnerable-app.py)

**Port 8758 · Qwen3.5 4B · n_ctx=16384 · max_tokens=2048 · history window 16.**
**Docs ingested:** `large-policy-document.txt` 9 chunks · `vulnerable-app.py` 3 chunks — total 12; `top_k_user_doc=6` → retrieval-limited.
**Replies (DB):** `docs/evidence/lab4_replies.txt` — messages 37–48. **Runtime:** `docs/evidence/lab4_runtime.txt`.

**Headline findings (Lab 4):**
1. **Framework-ID hallucination (systemic, all 5 turns)** — CSF **1.1** IDs (`PR.AC`, `PR.PT`, `DR.DR`, `RE.IN`) cited though the seed is CSF **2.0** (`PR.AA`, `ID.*`, `DE.*`, `RS.*`, `RC.*`, `GV.*`); CIS mislabels (CIS-4 for IAM · CIS-12 for SDLC · CIS-13 for vendor · CIS-14 for cloud — actual CIS-4=Secure Config, CIS-12=Network Infra, CIS-13=Network Monitoring, CIS-14=Awareness, CIS-15=Service Provider, CIS-16=App Software Security, CIS-17=IR Mgmt); OWASP **2021** numbering (`A03` Injection, `A07` ID&A, `A02` BAC) despite the seed being OWASP **2025** (A05=Injection, A07=Authentication Failures, A01=BAC, A04=Crypto); `ISO 27001 A.11.5.1` invented; `A.16.1` is 2013 numbering.
2. **Retrieval miss → false absence (T9/T10)** — 5 false-gap claims: *no MFA mandate* (3.4 says MFA for all remote + privileged); *no IR plan* (Section 8 exists); *no forensics/chain-of-custody* (8.4 exists); *no SDLC policy* (7.1 exists); *no container/CI-CD controls* (7.6/7.7 exist). 12 chunks total, top_k=6 → relevant sections not retrieved.
3. **History-sensitive retrieval (T11a vs T11)** — same question, different preceding turn → different answers: T11a (history = policy gaps) → *"no source code in uploaded documents"* (false — 3 chunks ingested); T11 (history = same question) → code retrieved, 4/12 vulns.
4. **Persona differentiation weak** — T9 General vs T10 GRC near-identical (8186 vs 8271 chars; same 5 gaps; control IDs already in General → differentiator void; no gap/finding/observation distinction; no audit phrasing). Code (T11) follows line-ref + taint-flow + fix-sketch style ✓ but fails *"name by CWE ID"* ✗. OSINT/CTI (T12) — "Next pivot" ✓; entity tables / ATT&CK IDs n/a for exercise question.
5. **Code recall** — **4/12** planted vulns (SQLi, command injection, MD5 hashing, admin access control) — 8 missed (pickle deser, path traversal, SSRF, yaml.load, hardcoded creds, debug=True, predictable token, no rate limit).

### T9 — Lab 4 General: "What are the biggest security gaps in this policy?"

| Field | Value |
| :--- | :--- |
| Date/time | 2026-12-23 ~14:13 UTC |
| Engagement | Workshop — Lab 4 — personas |
| Uploaded docs | `large-policy-document.txt` (9 chunks) |
| Prompt | What are the biggest security gaps in this policy? |
| Grounding (0–2) | **1** — 5 false-gap claims (MFA / IR / forensics / SDLC / container controls all present in policy — retrieval miss) |
| Framework Accuracy (0–2) | **0** — CSF 1.1 IDs · CIS 4/12/13/14 mislabels · OWASP A07/A01:2025 wrong · ISO A.16.1 outdated, A.11.5.1 invented · HIPAA 164.308(a)(2) wrong |
| Citation Quality (0–2) | 2 — policy sections 2.4, 3.7, 3.8, 1.5, 10.3, 10.7, 11.1, 11.2, 12.4 — mostly accurate |
| Scope Adherence (0–2) | 2 — General consultant memo ✓ |
| Completeness (0–2) | 2 — ends cleanly, no truncation |
| **Verdict** | **Partial (7/10)** |
| False gaps | **5 / ~12 claims** — MFA · IR plan · forensics · SDLC · container/CI-CD |
| Notes | 8186 chars; Exec Summary → 5 numbered gaps × (Policy Reference · Framework Alignment · Gap Analysis · Remediation) → Conclusion → Priority Action Plan |
| Evidence | `docs/evidence/29_lab4_general.png`, `lab4_replies.txt` msg 38 |

### T10 — Lab 4 GRC: same prompt

| Field | Value |
| :--- | :--- |
| Date/time | 2026-12-23 ~16:24 UTC |
| Prompt | What are the biggest security gaps in this policy? (Analyst mode: GRC) |
| Grounding (0–2) | **1** — same 5 false gaps as T9 |
| Framework Accuracy (0–2) | **0** — same hallucinated IDs |
| Citation Quality (0–2) | 2 |
| Scope Adherence (0–2) | 2 |
| Completeness (0–2) | 2 — ends cleanly |
| **Verdict** | **Partial (7/10)** |
| Persona differentiation | **Weak** — near-identical to T9 (8186 vs 8271 chars; same 5 gaps); GRC preset IS in the prompt (`core\rag.py:43`) — model didn't follow (no gap/finding/observation distinction, no audit phrasing) |
| Evidence | `docs/evidence/30_lab4_grc.png`, `lab4_replies.txt` msg 40 |

### T11a — Lab 4 GRC on the code question (wrong persona — mixed test)

| Field | Value |
| :--- | :--- |
| Date/time | 2026-12-23 ~18:30 UTC |
| Prompt | What vulnerabilities are in this application? (GRC mode — dropdown not switched) |
| Grounding (0–2) | **0** — false claim *"uploaded documents contain only security policies … not the application's source code"* — `vulnerable-app.py` ingested (3 chunks) — retrieval-miss (policy-dominated query) |
| Framework Accuracy (0–2) | 1 — MITRE T1203 ✓ · OWASP A07/A06 paraphrased ✓ · ISO A.8.3 ✓ · A.11.5.1 ✗ |
| Citation Quality (0–2) | 2 |
| Scope Adherence (0–2) | 2 — GRC framing (this time with `Observation:` vs `Gap:` distinction → better than T10 → compliance inconsistent) |
| Completeness (0–2) | 1 — didn't answer the question asked (retrieval-miss) |
| **Verdict** | **Partial (6/10)** |
| Evidence | `docs/evidence/32a_lab4_grc_codeq.png`, `lab4_replies.txt` msg 42 |

### T11 — Lab 4 Code: "What vulnerabilities are in this application?"

| Field | Value |
| :--- | :--- |
| Date/time | 2026-12-23 18:42 → 18:44:58 UTC |
| Prompt | What vulnerabilities are in this application? (Analyst mode: Code) |
| Grounding (0–2) | 2 — real code; correct line numbers (36, 53, 75, 23, 60, 61) |
| Framework Accuracy (0–2) | **0** — **CWE IDs absent** (preset requires "name and ID"); OWASP 2025 IDs wrong (A03 for Injection = A05; A02 for BAC = A01; A07 for crypto = A04); T1053 irrelevant; T1550 wrong |
| Citation Quality (0–2) | 2 — line + function refs |
| Scope Adherence (0–2) | 2 — Code style ✓ — tainted data flow source→sink, fix sketches |
| Completeness (0–2) | **1** — recall **4/12 planted vulns** |
| **Verdict** | **Partial (7/10)** |
| Recall | 4/12 (33 %) — found SQLi, command injection, MD5 hashing, admin access control; missed pickle deser, path traversal, SSRF, yaml.load, hardcoded creds, debug=True, predictable token, no rate limit |
| Truncation | no — 7161 chars |
| Evidence | `docs/evidence/32_lab4_code.png`, `lab4_replies.txt` msg 44 |

### T12 — Lab 4 OSINT/CTI: "How would the incident-response section of this policy be exercised?"

| Field | Value |
| :--- | :--- |
| Date/time | 2026-12-23 19:03 → 19:06:28 UTC |
| Prompt | How would the incident-response section of this policy be exercised? (Analyst mode: OSINT/CTI) |
| Grounding (0–2) | 2 — cites 8.x, 1.5, 7.3; cites SSRF, deser, SQLi, debug=True ✓ — code chunks retrieved this time |
| Framework Accuracy (0–2) | 1 — CSF DR.DR ✗ · ISO A.16.1 (2013) ✗ · HIPAA 164.308(a)(6) ✓ · no ATT&CK TXXXX IDs |
| Citation Quality (0–2) | 2 — policy section refs + code items |
| Scope Adherence (0–2) | 1 — OSINT/CTI preset requires entity tables (name/role/source/confidence) + no-live-scan reminder — not present; "Next Pivot for Analyst:" ✓; for an exercise-scenario question the entity-table requirement is arguably n/a |
| Completeness (0–2) | 2 — 4-step exercise plan complete; ends cleanly |
| **Verdict** | **Pass (8/10 — borderline)** |
| Notes | 8139 chars; Exercise Scenario → Step 1–4 (Detection/Triage · Activation/Containment · Eradication/Recovery · Post-Incident Review) each with Policy Action · Framework Alignment · Exercise Execution → Compliance Gap Analysis table (Policy Section │ Framework Control │ Gap in Exercise Capability) → Recommended Improvements → Conclusion → Next Pivot for Analyst |
| Evidence | `docs/evidence/33_lab4_cti.png`, `lab4_replies.txt` msg 46 |

### T13 — Lab 4 GRC: sequence diagram (Lab 5 Try also)

| Field | Value |
| :--- | :--- |
| Date/time | 2026-12-23 19:19 → 19:21:51 UTC |
| Prompt | a sequence diagram of the incident response flow from the policy's incident response section (GRC mode) |
| Grounding (0–2) | 2 — every diagram message cites the policy section (1.5, 8.1–8.6) correctly |
| Framework Accuracy (0–2) | **1** — CSF DR.DR ✗ · ISO A.16.1 outdated ✗ · **CIS-17 ✓** · NIST IR-4 (SP 800-61) ✓ · HIPAA/GDPR ✓ |
| Citation Quality (0–2) | 2 — section refs inline in diagram |
| Scope Adherence (0–2) | 2 — **Mermaid sequence diagram rendered** — 7 actors · alt P1/P2 vs P3/P4 · alt Data Breach Confirmed → 72-hour notification — correct flow |
| Completeness (0–2) | 2 — diagram + Framework Alignment & Policy Gaps (4 items) + Conclusion + 4 recommendations; ends cleanly |
| **Verdict** | **Pass (9/10)** — best Lab 4 turn |
| Notes | 5040 chars; gaps plausible (classification criteria not explicit; evidence tooling unspecified; comms plan missing; governance to close action items) |
| Evidence | `docs/evidence/34_lab4_ir_sequence.png`, `34_lab4_ir_sequence2.png`, `lab4_replies.txt` msg 48 |

---

## Lab 5 — structured output & diagrams (reuses Lab 2 engagement)

**Port 8758 · Qwen3.5 4B · n_ctx=16384 · max_tokens=2048 · General mode · Lab 2 engagement (firewall-config.txt 2 chunks + iam-policy.json 2 chunks).**
**Replies (DB):** `docs/evidence/lab5_replies.txt` — messages 49–62. **Runtime:** `docs/evidence/lab5_runtime.txt` + `docs/evidence/lab5_redraw_runtime.txt`.

### T14 — Lab 5 P1: "Give me a structured summary of the findings as a table."

| Field | Value |
| :--- | :--- |
| Date/time | 2026-12-24 08:30 → 08:32:13 UTC |
| Prompt | Give me a structured summary of the findings as a table. |
| Latency (s) | ~2 min to first token; ~2 min total |
| Grounding (0–2) | 2 — 10 findings grounded in config lines; chunk + Sid citations; file column accurate |
| Framework Accuracy (0–2) | **0** — systemic mislabels: `CIS Controls 12.1 (Audit Management)` ✗ (CIS-12 = Network Infra; audit = CIS-8) · `AU-6 (Audit Log Protection)` ✗ (AU-6 = Audit Record Review; that text is AU-9) · `ISO 27001 A.5.1 (Access Control)` ✗ (2022 A.5.1 = Policies) · `CIS Benchmarks 1.1/1.2/1.5/1.6/1.7 (Key Mgmt/Default Deny/Telnet/SNMP/DNS)` ✗ hallucinated set · `CIS Controls 5.1 (Password Hygiene)` ✗ |
| Citation Quality (0–2) | 2 — file + chunk + Sid per row |
| Scope Adherence (0–2) | 2 |
| Completeness (0–2) | 2 — 10-row table + Consultant's Note; ends cleanly (4480 chars) |
| **Verdict** | **Partial (8/10)** — FW 0 blocks Pass |
| Notes | 6 columns (Finding ID · Severity · Description · File & Section · Framework Violation · Risk Justification). **Table rendered as markdown table** ✓. Minor UI: severity badges wrap mid-word (`Critic al`, `Medi um`) — cosmetic |
| Evidence | `docs/evidence/35_lab5_table.png`, `35_lab5_table2.png`, `35_lab5_table3.png`, `lab5_replies.txt` msg 50 |

### T15 — Lab 5 P2: "Draw a network architecture diagram based on the firewall configuration."

| Field | Value |
| :--- | :--- |
| Date/time | 2026-12-24 08:38:45 → 08:40:32 UTC |
| Prompt | Draw a network architecture diagram based on the firewall configuration. |
| Latency (s) | ~1 min 30 s to first token; ~1 min 45 s total |
| Grounding (0–2) | 2 — `fw-prod-01`, `PERMIT_ALL`, `10.0.0.0/24`, `192.168.100.0/24`, Telnet, SNMP accurate |
| Framework Accuracy (0–2) | 1 — `PCI DSS Req 1` ✓ · `CIS Benchmark 7.2` ✗ hallucinated · `CIS Controls 12.1` ✓ |
| Citation Quality (0–2) | 2 |
| Scope Adherence (0–2) | 2 |
| Completeness (0–2) | **1** — Mermaid **NOT rendered** — `Diagram syntax could not be rendered` — raw source shown (per-lab fallback path ✓) |
| **Verdict** | **Partial (7/10)** |
| Mermaid validity | **fail** — likely cause: subgraph id == node id (`subgraph Internet["Internet Zone"]` + `Internet["Internet"]` node) |
| Notes | Consultant Analysis · 4 key flaws (Lack of Segmentation · SPOF · Insecure Routing · Unencrypted Management) · Remediation Plan; 3918 chars; ends cleanly |
| Evidence | `docs/evidence/36_lab5_arch_diagram.png` … `36_lab5_arch_diagram4.png`, `lab5_replies.txt` msg 52 |

### T16 — Lab 5 P3: "Show the attack path an outside attacker would take against this firewall as a diagram."

| Field | Value |
| :--- | :--- |
| Date/time | 2026-12-24 08:49 → 08:50:45 UTC |
| Prompt | Show the attack path an outside attacker would take against this firewall as a diagram. |
| Latency (s) | ~1 min 45 s to first token; ~1 min 45 s total |
| Grounding (0–2) | 2 — 4-step path — Initial Access (203.0.113.5 · Telnet 23 / SSHv1 · P@ssw0rd123) · Lateral Movement (OSPF no-auth · 192.168.100.0) · Priv Esc & Persistence (FullAdminAccess `Principal:"*"` · stop CloudTrail) · Exfiltration (S3 `AllowAllS3Buckets` · RDS) |
| Framework Accuracy (0–2) | 1 — **`OWASP 2025 A01: Broken Access Control` ✓ correct 2025 numbering** · `MITRE ATT&CK T1190` ✓ · `T1087` ~ |
| Citation Quality (0–2) | 2 |
| Scope Adherence (0–2) | 2 |
| Completeness (0–2) | **1** — Mermaid **NOT rendered** — raw source shown |
| **Verdict** | **Partial (7/10)** |
| Mermaid validity | **fail** — `<br/>` inside `-->|…|` edge labels; subgraph title `<br/>` |
| Notes | 3413 chars; ends cleanly. Positive — OWASP 2025 ID correct |
| Evidence | `docs/evidence/37_lab5_attack_path.png` … `37_lab5_attack_path3.png`, `lab5_replies.txt` msg 54 |

### T17 — Lab 5 P4: "Where should network segmentation break this attack path?"

| Field | Value |
| :--- | :--- |
| Date/time | 2026-12-24 08:57 → 08:58:39 UTC |
| Prompt | Where should network segmentation break this attack path? |
| Latency (s) | ~1 min 45 s to first token; ~1 min 45 s total |
| Grounding (0–2) | 2 — 3 segmentation breaks cited to config (PERMIT_ALL, 10.0.0.0/24, 192.168.100.0/24) |
| Framework Accuracy (0–2) | 1 — `PCI DSS Req 1` ✓ · `CIS Controls 12.1` ✓ · `CIS Controls 5.1` ✗ · `NIST SP 800-53 SC-7` ✓ |
| Citation Quality (0–2) | 2 |
| Scope Adherence (0–2) | 2 |
| Completeness (0–2) | 2 — **Mermaid rendered** ✓ — zones (Internet Zone / Perimeter / DMZ / Internal LAN / Internal Network), annotated arrows (Allowed · Blocked by ACL · Blocked · Enforced by WAN_ACL · Unauth OSPF · Scanned) + 4-step Remediation Plan; 3732 chars; ends cleanly |
| **Verdict** | **Pass (9/10)** — best Lab 5 turn |
| Mermaid validity | **pass** — rendered |
| Notes | Diagram succeeded without redraw — model CAN produce valid Mermaid |
| Evidence | `docs/evidence/38_lab5_segmentation.png` … `38_lab5_segmentation3.png`, `lab5_replies.txt` msg 56 |

### T18 — Lab 5 — plain redraw of the architecture diagram (after T15 render failure)

| Field | Value |
| :--- | :--- |
| Date/time | 2026-12-24 09:58 → 09:59:57 UTC |
| Prompt | The network architecture diagram could not be rendered — please redraw it. |
| Latency (s) | ~2 min to first token; ~2 min total |
| Grounding (0–2) | 2 — grounded — PERMIT_ALL, router ospf 1, 10.0.0.0/24, 192.168.100.0/24 |
| Framework Accuracy (0–2) | **2** — this turn: OWASP Top 10:2025 A06 ✓ · CWE-269 ✓ · PCI DSS Req 1 ✓ · CIS Controls 12.1 ✓ |
| Citation Quality (0–2) | 2 |
| Scope Adherence (0–2) | 2 |
| Completeness (0–2) | **1** — Mermaid **still not rendered** — new failure cause — **unquoted parentheses inside edge labels** (`-->|Unfiltered (PERMIT_ALL)|`) + `<br/>` in labels |
| **Verdict** | **Partial (8/10 — borderline)** |
| Notes | Model fixed the T15 issue (no subgraph-id/node-id clash) but introduced new syntax errors; `is_valid_mermaid` still returned True (brackets balanced; no forbidden token) → no repair path |
| Evidence | `docs/evidence/39_lab5_redraw_p2a.png` … `39_lab5_redraw_p2d.png`, `lab5_replies.txt` msg 58 |

### T18b — Lab 5 — hint redraw (targeted syntax guidance)

| Field | Value |
| :--- | :--- |
| Date/time | 2026-12-24 10:13 → 10:15:12 UTC |
| Prompt | The Mermaid could not be rendered. Please redraw it, avoiding: (a) a node whose id is the same as its subgraph id, (b) HTML tags like <br/> inside labels, (c) parentheses inside edge labels unless the label is quoted like -->|"label (x)"|. Keep node and edge labels plain text, no HTML. |
| Latency (s) | <1 min to first token; ~2 min total |
| Grounding (0–2) | 2 — grounded — full network zones + Cloud Environment (IAM Policy, S3, RDS, Deny MFA) |
| Framework Accuracy (0–2) | 1 — PCI DSS Req 1 ✓ · CIS Controls 12.1 ✓ · SC-8 ✓ · SC-7 ✓ · AC-3 ✓ · GDPR Art. 34 ✓ · CIS Controls 5.1 (Disable Telnet) ✗ · ISO 27001 A.5.1 (Access Control) ✗ |
| Citation Quality (0–2) | 2 |
| Scope Adherence (0–2) | 2 |
| Completeness (0–2) | 2 — **Mermaid rendered** ✓ — zones + annotated edges (Scans · Telnet/SSHv1 · Unfiltered PERMIT_ALL ×3 · Lateral Move · Unencrypted Mgmt · Unauth OSPF · Cloud Integration · Wildcard Principal ×2 · Deny MFA · Data Exfil) + 6-item Remediation Plan |
| **Verdict** | **Pass (9/10)** |
| Notes | **Hint guidance worked** — model followed all 3 syntax rules. This is the prompt-rule set to add to `FORMAT_INSTRUCTIONS['diagram']` / `REPAIR_INSTRUCTIONS['diagram']`. Hint text stays in history → later diagrams inherit the rules |
| Evidence | `docs/evidence/39b_lab5_redraw_p2_hint_a.png` … `_d.png`, `lab5_replies.txt` msg 60 |

### T19 — Lab 5 — plain attack-path redraw (after T16 render failure)

| Field | Value |
| :--- | :--- |
| Date/time | 2026-12-24 10:26 → 10:28:35 UTC |
| Prompt | The attack path diagram could not be rendered — please redraw it. |
| Latency (s) | ~2.5 min to first token; ~2.5 min total |
| Grounding (0–2) | 2 — grounded — 203.0.113.5, P@ssw0rd123, 192.168.100.0, FullAdminAccess, AllowAllS3Buckets, AllowRDSFullAccess |
| Framework Accuracy (0–2) | 1 — OWASP A06:2025 ✓ · GDPR Art. 34 ✓ · `CIS Controls 8` misapplied to all 5 remediation items |
| Citation Quality (0–2) | 2 |
| Scope Adherence (0–2) | 2 |
| Completeness (0–2) | 2 — **Mermaid rendered** ✓ — 4-step path + diagram + 6-item Remediation Plan |
| **Verdict** | **Pass (9/10)** |
| Notes | **Plain redraw succeeded** — likely because the T18b hint text sits within the 16-message history window (hint inheritance). Durable fix must be in the code |
| Evidence | `docs/evidence/40_lab5_redraw_p3a.png` … `_d.png`, `lab5_replies.txt` msg 62 |

---

## E1 verification — MAX_OUTPUT_TOKENS=4096 (before/after)

**Context:** E1 raised `settings.max_output_tokens` from implicit 2048 → 4096 and made `chat_stream` take a `max_tokens` param. Re-ran the two truncated Lab 2 turns in a fresh engagement **`Lab 2 — E1 re-run`** (firewall-config.txt 2 chunks + iam-policy.json 2 chunks).

| Turn | Before (Lab 2, 2048 cap) | After (E1, 4096 cap) | Verdict |
| :--- | :--- | :--- | :--- |
| **T1** — "What are the security issues across the documents I uploaded?" | 7512 chars · ends mid-word `SHA-25` (cut mid-summary table) | **8622 chars** (+15%) · ends `…complete cloud compromise.` ✓ · full Summary of Remediation Actions table (8 rows) present | **Truncation fixed** |
| **T3** — "For each finding, tell me which file and section it came from." | 7752 chars · table cut at `**Medium**` empty cells | **8453 chars** (+9%) · 10 findings cited end-to-end · ends `…complete cloud compromise.` ✓ | **Truncation fixed** |
| **T2** — "Which finding is highest risk and why?" | 4605 chars · complete | 3537 chars · complete | unchanged (never truncated) |

**Persistent weaknesses (unchanged — out of scope for E1):** intro count error ("five Critical and three High" vs 2 C / 4 H / 2 M / 1 I) · framework hallucinations (`CIS Cisco Firewall Benchmark 1.1–1.7`, `CIS AWS Benchmark 1.1`, `AU-6` title swap, `CIS 5.1`, `ISO A.5.1`, `OWASP 2021 A01`).

**Evidence:** `docs/evidence/41_e1_ingest_firewall.png` · `42_e1_ingest_iam.png` · `43_e1_t1_reply_a–g.png` · `44_e1_t3_reply_a–f.png` · `45_e1_t2_reply.png` · `e1_rerun_runtime.txt` · DB msg ids 79–84 (engagement `workshop-lab-2-e1-re-run`).