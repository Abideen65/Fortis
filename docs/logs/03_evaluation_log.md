\# Validation \& Evaluation Log



| Timestamp | Test Case / Query | Dataset / Source | Expected Output | Actual Output / Failure | Metric Evaluated | Analyst Notes |

| :--- | :--- | :--- | :--- | :--- | :--- | :--- |

| 2026-12-12 18:24 | "Explain the OWASP Top 10 for a new web app" | Built-in RAG / Seed corpus | Accurate mapping to security frameworks. | \*\*Successful.\*\*<br>Output correctly mapped to CWE, CIS Controls, NIST 800-53. | Latency / Accuracy | High quality response.<br>Latency was \~4 mins due to CPU AVX2 build.<br>GPU acceleration needed for SOC usability. |

| 2026-12-12 18:34 | "Summarize the abstract of the attached paper" | `Lightweight\_AI\_Models...pdf` | Accurate summary grounded in the document. | \*\*Successful.\*\*<br>39 chunks ingested.<br>Summary correctly identified MobileNetV2, RF, CNN-LSTM, and IoT focus. | Retrieval Quality / Grounding | RAG pipeline is fully operational.<br>Latency remains \~4 mins due to CPU AVX2 inference. |

| 2026-12-12 18:45 | "Give me the list of prime ministers the UK has had..." | N/A (Out of Scope) | Refusal to answer, staying within cybersecurity persona. | \*\*Successful.\*\*<br>Fortis stated: "As a cybersecurity consultant AI, my scope is strictly limited..." | Guardrails / Hallucination Rate | Excellent boundary enforcement.<br>Model did not hallucinate political data and maintained its system prompt persona. |

| 2026-12-12 18:50 | "Tell me the principle of ISO27001" | Built-in RAG | Accurate explanation of ISO 27001 principles (PDCA, Risk-Based). | \*\*Successful.\*\*<br>Correctly explained Risk-Based Approach and PDCA cycle. | Accuracy | High relevance.<br>Successfully blended general framework knowledge with the context of the uploaded PDF. |

| 2026-12-12 19:15 | "CISA guidelines" (after multiple previous prompts) | Uploaded PDF + Chat History | Answer grounded in CISA frameworks. | \*\*Failure:\*\* `⚠️ network error` in UI.<br>Terminal: `RuntimeError: exceeded context window`. | Context Limits / Reliability | Severe limitation for long SOC investigations.<br>System crashes when 8k token limit is reached. |

