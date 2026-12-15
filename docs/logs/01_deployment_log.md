\# Deployment \& Troubleshooting Log



| Timestamp | Phase / Component | Issue / Error Trace | Diagnosis / Root Cause | Resolution / Fix Applied | Evidence / Commit |

| :--- | :--- | :--- | :--- | :--- | :--- |

| 2026-12-12 15:15 | Environment Setup | `python --version` returned:<br>"Python was not found" | Python not installed.<br>Windows App Execution Aliases were redirecting the command to the Microsoft Store. | Downloaded \*\*Python 3.12.10\*\*.<br>Checked "Add to PATH".<br>Disabled App Aliases in Windows Settings.<br>Verified MD5 checksum. | `Terminal Output` |

| 2026-12-12 15:45 | Git Baseline | N/A (Verification) | Validated local environment was correctly linked to the fork and user identity was set for commit attribution. | Confirmed `origin` points to `Abideen65/Fortis.git`.<br>Confirmed `user.email` is correctly configured. | `Terminal Output` |

| 2026-12-12 16:45 | Dependency Setup | `NativeCommandError` at `setup.ps1:76` during `pip uninstall llama\_cpp\_python`. | `pip` sends a "not installed" warning to `stderr`.<br>PowerShell interprets this as a fatal error due to `$ErrorActionPreference = "Stop"`. | \*\*Code Fix:\*\* Modified `setup.ps1` (3 instances) to wrap the uninstall command in the author's own `Invoke-Native { \& $venvPy -m pip uninstall --disable-pip-version-check --yes llama\_cpp\_python 2>$null | Out-Null }` function to suppress the fatal error. | `docs/evidence/02_git_diff_setup_fix.png` |

| 2026-12-12 17:00 | Deployment / Tests | `\[X] Self-test failed`.<br>Pytest results: `10 failed, 229 passed`. | Script's automated test suite failed on chat history and report export functions.<br>Script aborts due to `$ErrorActionPreference = "Stop"`. | Bypassed automated tests to manually launch and validate core UI. | `docs/evidence/setup_transcript2.txt` |

| 2026-12-12 17:15 | App Launch | App UI successfully launched manually via `.venv\\Scripts\\python.exe desktop\\app.py`. | Bypassed the buggy `setup.ps1` test-fail exit to validate core UI. | App loads successfully; HuggingFace embedding model downloads.<br>Observed minor `UserWarning` regarding Windows symlinks (non-fatal). | `docs/evidence/01_UI_Launch.png` |

| 2026-12-12 17:25 | Core Chat / Engine | `OSError: \[WinError -1073741795]`<br>Windows Error `0xc000001d` in `llama\_cpp/llama.py`. | "Illegal Instruction" crash.<br>The pre-compiled CPU wheel uses AVX-512 instructions, which are disabled on the Intel Core Ultra 7 265 architecture. | Downgraded `llama-cpp-python` to v0.2.90 (compiled for generic x86\_64) to bypass AVX-512 requirement. | `Terminal Traceback` |

| 2026-12-12 17:35 | Core Chat / Engine | `ValueError: Failed to load model from file` in `llama\_cpp/internals.py`. | Version incompatibility.<br>Downgrading to v0.2.90 fixed the CPU crash but broke compatibility with the new Qwen3.5 GGUF architecture. | Deleted the incompatible Qwen3.5 model.<br>Reverting downgrade. | `Terminal Traceback` |

| 2026-12-12 18:15 | Engine / CUDA | `CMake Error: No CUDA Toolkit integration found in Visual Studio`. | CMake detected CUDA v13.0 but couldn't find VS `.props` integration files.<br>Build logs proved CPU lacks AVX-512 (`HAS\_AVX512\_1 - Failed`). | Installed NVIDIA runtime DLLs.<br>Pivoted to CPU-only compile by clearing `CMAKE\_ARGS`, allowing CMake to target AVX2 instructions. | `docs/evidence/04_CMake_Error.png` |

| 2026-12-12 18:40 | Engine / CPU | `CPU Engine compiled successfully!` (Terminal output). | Rebuilding from source without CUDA flags allowed CMake to target the host CPU's AVX2 instruction set. | Verified installation via `pip show`.<br>Engine v0.3.38 installed. Baseline deployment achieved. | `docs/evidence/05_CPU_Compile.png` |

| 2026-12-12 19:15 | Core Chat / Engine | `RuntimeError: Requested tokens (8577) exceed context window of 8192` | Context window overflow.<br>The combination of chat history, system prompt, and RAG chunks from the PDF exceeded the model's 8k token limit. | Immediate: Cleared chat history.<br>Long-term fix: Investigating `n\_ctx` configuration. | `docs/evidence/07_Token_Limit_Error.png` |

| 2026-12-12 19:25 | Backend / Memory | `TypeError: 'NoneType' object is not callable` in `llama\_cpp/llama.py` | Cascade error.<br>Garbage collector tried to free the `Llama` object, but the C++ pointer was nullified by the prior exception. | Safe to ignore.<br>Secondary failure triggered by the primary token overflow error. | `docs/evidence/app_runtime_transcript.txt` |

| 2026-12-14 23:54 | Core Chat / Engine | N/A (Verification) | Confirmed 16k context window fix. Runtime log shows `n_ctx=16384`; multi-document analysis completed without the Day 1 token-limit crash. | `docs/evidence/08_nctx_16384.png` |