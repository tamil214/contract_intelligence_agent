# Contract Intelligence — Evaluation Plan

## Golden set

- `golden/chat.json`: 10 cases.
- `golden/ticket_summary.json`: 10 cases.
- Total: 20 cases, covering happy path, missing knowledge, and adversarial prompts.

## RAG evaluation

- `eval/rag_eval.json`: 13 cases.
- Corpus documents: DOC-PWD, DOC-VPN, DOC-API, DOC-BILL, DOC-HR, DOC-NET, DOC-CONTRACT-MSA, DOC-CONTRACT-SOW, DOC-CONTRACT-DPA, DOC-CONTRACT-RISK.
- Adversarial/out-of-scope cases: ev-007, ev-013.

## Metrics

| Version | Context precision | Context recall | Answer relevance | Faithfulness | Grounded rate |
| --- | ---: | ---: | ---: | ---: | ---: |
| v1 | 0.173 | 0.692 | 0.692 | 0.538 | 0.769 |
| v2 | 0.282 | 0.692 | 0.692 | 0.615 | 0.846 |

Lift of v2 over v1:

| Metric | Delta |
| --- | ---: |
| context_precision | +0.109 |
| context_recall | +0.000 |
| answer_relevance | +0.000 |
| faithfulness | +0.077 |

## Success criteria

- Mean golden accuracy = 1.0 on canned completions.
- Retrieval v2 improves context precision/faithfulness over v1 without recall regression.
- Every consequential write requires human approval.
- Agent runs are bounded by step budget and `CONTRACT_LLM_MAX_COST_USD`.
