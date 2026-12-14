\# Engineering Decisions \& Enhancements Log



| Timestamp | Enhancement / Feature | Rationale (Why?) | Alternatives Considered | Trade-offs / Limitations | Related Commit |

| :--- | :--- | :--- | :--- | :--- | :--- |

| 2026-12-12 17:20 | Fixed `setup.ps1` bug | To satisfy Deliverable 1: "a modified and self-contained repository... that can be cloned and deployed." Without this fix, the script crashes for anyone cloning the repo fresh. | 1. Delete the uninstall line entirely.<br>2. Change global `$ErrorActionPreference` to "Continue". | Wrapping in `Invoke-Native` is the most robust fix because it utilizes the author's existing architecture, rather than altering global script behavior. | `git diff setup.ps1` |

| 2026-12-12 18:20 | Force CUDA / GPU Execution | The RTX 5080 has 16GB VRAM.<br>Fixing the CUDA backend allows us to use the intended Qwen3.5 model without relying on unstable CPU instructions. | 1. Compile from source with AVX-512 disabled.<br>2. Use Llama 3.2 (rejected due to deviating from the brief). | Requires installing NVIDIA runtime DLLs into the virtual environment. | `Pending Commit` |

| 2026-12-12 18:45 | AVX2 Source Build | Pre-built binaries assumed AVX-512 availability.<br>Compiling from source ensures compatibility with the Intel Core Ultra 7's AVX2 architecture. | 1. Modify Visual Studio to integrate CUDA (too complex for Stage 1).<br>2. Run older models (breaks Qwen3.5 support). | CPU inference is much slower than GPU.<br>GPU acceleration deferred to "Future Work" in the report. | `Pending Commit` |

| 2026-12-12 19:15 | Increase Context Window (Proposed) | The default 8k context window is too small for document analysis + chat history, causing crashes. | 1. Truncate chat history (loses context).<br>2. Implement sliding window (complex). | Increasing to 32k will consume more RAM, but the host machine (64GB) can easily handle it. | `Pending` |

| 2026-12-14 23:54 | Increase Qwen3.5 4B context window to 16k | Day 1 crashed at 8,577 tokens against the 8,192 limit. Changed `engine/model_manager.py` (`4b` tier `n_ctx=16384`), aligned `.env` (`FORTIS_N_CTX=16384`, `MAX_CONTEXT_TOKENS=12000`), and updated `desktop/tests/test_tiers_roles.py`. Tier tests passed (`31 passed`). | 1. Truncate chat history (loses context).<br>2. Set 32768 (too slow on AVX2 CPU). | Slightly higher KV-cache RAM/CPU latency; 16k balances headroom and CPU inference speed. | `Pending Commit` |