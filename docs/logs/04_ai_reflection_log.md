\# AI Engineering Reflection Log



| Timestamp | AI Tool / Prompt Used | AI Output / Code Generated | Error / Hallucination Identified | Validation / Fix Applied | Lesson Learned |

| :--- | :--- | :--- | :--- | :--- | :--- |

| 2026-12-12 15:50 | DeepSeek (AI Partner) | Guided setup process, Git verification, and created logging templates. | AI initially suggested Docker, but the README specified a native Windows setup. | Relied on repository README over AI's general assumption. | AI will default to industry-standard patterns (like Docker) unless strictly constrained by the specific project brief. |

| 2026-12-12 16:30 | DeepSeek (AI Partner) | Suggested using Python 3.10 for AI library stability. | Python 3.10 reached End-of-Life (EOL) in 2026. Using it introduces security risks. | User identified the EOL status and installed \*\*Python 3.12.10\*\* instead. | AI may suggest legacy versions based on historical training data. Engineers must validate software lifecycles against current security standards. |

| 2026-12-12 16:40 | DeepSeek (AI Partner) | Suggested manual copy-pasting of setup logs for documentation. | AI defaulted to a cross-platform manual method and overlooked the native Windows `Start-Transcript` cmdlet. | User suggested `Start-Transcript` to capture an unedited, timestamped artifact. | AI models often default to common cross-platform solutions. Human engineers must apply context-specific (OS-native) best practices. |

| 2026-12-12 18:30 | DeepSeek (AI Partner) | Suggested downgrading `llama-cpp-python` to v0.2.90 or switching to Llama 3.2 to bypass the AVX-512 crash. | AI suggested "workarounds" (older engine/model) rather than fixing the underlying architecture. | User rejected workarounds and insisted on troubleshooting the actual engineering issue (CMake/Source build). | AI can be overly pragmatic and suggest quick fixes that violate the project brief. Engineers must prioritize architectural integrity over temporary workarounds. |

| 2026-12-12 20:00 | DeepSeek (AI Partner) | AI referred to itself as "Gemini" in a suggested log entry. | Model identity hallucination. The AI incorrectly attributed its underlying architecture. | User caught the error and corrected the logs to explicitly state "DeepSeek". | LLMs can hallucinate their own identity. This highlights the risk of blindly trusting AI-generated documentation without human review. |

