# CB-02 Learning Guide — Contract Intelligence Agent

This guide captures the knowledge needed to rebuild CB-02 from the capstone
handbook and the Atlas Copilot scaffold. It is intentionally practical: each
section names the concept, the file that implements it, and the command or code
snippet you can reuse for the next brief.

## 1. Capstone framing

CB-02 is the **Contract Intelligence Agent** brief. The agent must:

- extract obligations, dates, and risk clauses across a contract set,
- answer counsel's questions with citations,
- use advanced RAG and structured output,
- render citations in the UI,
- stay inside cost, latency, and safety guardrails.

The capstone is not a tutorial. The scaffold proves the method; the brief proves
transfer. Keep the architecture, replace the domain language, and defend every
design decision.

## 2. Scaffold-to-brief workflow

The reusable workflow for all six CBs is:

1. Extract the handbook PDF to text.
2. Read the brief bank and pick the assigned CB.
3. Copy the Atlas Copilot scaffold into the CB folder.
4. Rename package, project, env prefix, product, CLI, class prefix, and
   description.
5. Adapt prompts, tools, eval data, README, and learning guide to the domain.
6. Run Python and web gates.
7. Commit only implementation files, README, and guides.

The rename helper lives at the capstone root:

```powershell
python rename_capstone.py `
  "contract_intelligence_agent" `
  "contract_intelligence" `
  "contract-intelligence" `
  "CONTRACT" `
  "Contract Intelligence" `
  "contract" `
  "Contract" `
  "Contract obligation, date, and risk extraction copilot"
```

Important: the helper renames identifiers and product strings, but it does not
invent domain behavior. You still have to update prompts, eval cases, tool
descriptions, and documentation.

## 3. Python backend architecture

### 3.1 FastAPI service

`src/contract_intelligence/api.py` is the composition root. It creates `_State`,
which owns settings, HTTP clients, corpus, vector store, LLM client, telemetry,
memory, RAG pipeline, agent tools, and checkpointer.

```python
class _State:
    def __init__(self) -> None:
        self.settings = Settings()
        self.rest_client = httpx.Client(base_url=self.settings.rest_base_url)
        self.corpus = Corpus()
        self.telemetry = TelemetryStore(self.settings.llm_telemetry_path)
        self.vector_store = VectorStore(
            self.settings.vector_db_path,
            embedding_function=embedding,
        )
        self.rag_pipeline = LCELRAGPipeline(
            self.vector_store, self.llm_client, self.settings, memory=self.memory
        )
        self.agent_tools = AgentTools(self.vector_store, self.corpus)
        self.agent_checkpointer = MemorySaver()
```

The lifespan hook stores state on `app.state.contract`:

```python
@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncIterator[None]:
    app.state.contract = _State()
    yield
    await app.state.contract.aclose()
```

### 3.2 Settings and secrets

`src/contract_intelligence/ingest/settings.py` uses `pydantic-settings` with the
`CONTRACT_` prefix. Secrets are `SecretStr`, so they do not leak into logs.

```python
class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_prefix="CONTRACT_",
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    llm_provider: Literal["openai-compatible", "disabled"] = "openai-compatible"
    llm_api_key: SecretStr | None = None
    llm_model: str = "gpt-4o-mini"
    llm_max_cost_usd: float = Field(default=0.01, ge=0)
    vector_db_path: str = ".contract_vectors"
```

For CB-02, the vector path and collection were renamed to contract-specific
values. Keep generated vector directories gitignored.

### 3.3 Ingestion

`src/contract_intelligence/ingest/` normalizes markdown, CSV, and REST payloads
into `Corpus`, `Document`, and `Ticket` models. The corpus is the shared state
for RAG retrieval and agent tools.

For contract work, treat `Ticket` as a contract record. The internal name is
still `ticket_id` because renaming the model would break many tests; the API and
UI language is contract-first.

### 3.4 RAG pipeline

The RAG stack has three layers:

- `rag/chunking.py` — deterministic document chunking.
- `rag/store.py` — Chroma vector store with cosine metadata.
- `rag/lcel.py` — LangChain LCEL chain with prompt, model, parser, memory, and
  citation metadata.

CB-02 retrieval was tuned for contract language in
`src/contract_intelligence/rag/retrieval.py`:

```python
_SYNONYMS: dict[str, list[str]] = {
    "contract": ["clause", "obligation", "agreement"],
    "clause": ["contract", "obligation", "term"],
    "obligation": ["clause", "contract", "duty"],
    "risk": ["liability", "termination", "penalty"],
    "liability": ["risk", "damages", "indemnity"],
    "termination": ["clause", "notice", "exit"],
    "date": ["deadline", "term", "renewal"],
}
```

The eval corpus in `eval/corpus.json` now includes contract documents such as
`DOC-CONTRACT-MSA`, `DOC-CONTRACT-SOW`, `DOC-CONTRACT-DPA`, and
`DOC-CONTRACT-RISK`.

### 3.5 LLM client and guardrails

`src/contract_intelligence/llm/client.py` wraps the provider with retries,
timeout, structured output validation, cost caps, and telemetry.
`ContractChatModel` in `llm/chat_model.py` adapts that client to LangChain
without bypassing guardrails.

Key guardrails:

- `llm_timeout_seconds`
- `llm_max_retries`
- `llm_max_tokens`
- `llm_max_cost_usd`
- `TelemetryStore` records prompt/completion tokens and estimated cost

### 3.6 Agents

There are three agent styles in the scaffold:

1. **ReAct** — `agent/react.py`, hand-written Thought/Action/Observation loop.
2. **LangGraph** — `agent/graph.py`, explicit state machine with checkpointing
   and `interrupt()` for approval.
3. **Team graph** — `agent/team.py`, supervisor routes to Researcher, Resolver,
   and Writer specialists with scoped tools.

For CB-02, the important guardrail is the write approval gate. Write tools are
only exposed to the Resolver specialist, and the team graph interrupts before
executing them:

```python
payload = {
    "type": "write_approval",
    "tool": tool_name,
    "args": args,
    "reason": reason,
}
interrupt(payload)
```

The React client resumes with `/agent/team/resume` after Approve or Reject.

### 3.7 Tools

`agent/tools.py` defines MCP-style tools. Names and parameters are stable because
tests depend on them; descriptions were updated for contract language.

```python
"knowledge_search": "Search contract clauses and knowledge passages..."
"ticket_lookup": "Look up a contract record by its ID."
"update_ticket_status": "Change a contract record's status... CONSEQUENTIAL"
"add_ticket_note": "Append a counsel note... CONSEQUENTIAL"
```

The calculator uses `_safe_eval`, an AST whitelist, not Python `eval`.

## 4. Web frontend

`web/` is React 19 + TypeScript + Vite + TanStack Query. Important files:

- `src/api/client.ts` — typed API client; base URL from `VITE_CONTRACT_API_URL`.
- `src/api/schema.d.ts` — generated from FastAPI OpenAPI.
- `src/components/StreamingChatPanel.tsx` — SSE chat UI.
- `src/components/AgentPanel.tsx` — ReAct agent trace UI.
- `src/components/GraphAgentPanel.tsx` — LangGraph interrupt/resume UI.
- `src/components/TeamAgentPanel.tsx` — supervisor/team approval UI.
- `src/auth/token.ts` — demo bearer token storage (`contract_auth_token`).

The UI was updated to say `Contract Intelligence`, `CB-02`, `Open contracts`,
`High risk`, and `Awaiting counsel`.

## 5. Evaluation harnesses

### 5.1 Prompt golden sets

`golden/chat.json` and `golden/ticket_summary.json` contain deterministic cases.
`src/contract_intelligence/prompts/golden.py` renders prompts, scores outputs,
and reports accuracy/latency/cost/version mismatches.

CB-02 golden cases cover:

- payment obligation clause lookup,
- liability cap review,
- citation of source contracts,
- MSA payment terms,
- SOW termination notice,
- DPA subprocessors and audit rights.

### 5.2 RAG evaluation

`eval/rag_eval.json` contains retrieval cases with `relevant_document_ids`,
`answer_keywords`, and optional `allowed_document_ids`. Run:

```powershell
uv run python scripts/rag_eval.py
```

The report is written to `eval/report.json`. For CB-02 it should show contract
clause cases alongside the original support cases.

## 6. Commands

Python gate:

```powershell
uv run ruff check .
uv run ruff format --check .
uv run mypy
uv run pytest
```

Expected: `139 passed`, coverage above 80%.

Web gate:

```powershell
cd web
npm.cmd ci
npm.cmd run check
npm.cmd run test:coverage
```

Use `npm.cmd`, not `npm`, in PowerShell.

## 7. CB-02-specific changes checklist

- [x] Package renamed to `contract_intelligence`.
- [x] Project renamed to `contract-intelligence`.
- [x] Env prefix renamed to `CONTRACT_`.
- [x] Product renamed to `Contract Intelligence`.
- [x] CLI renamed to `contract`.
- [x] Error classes renamed to `ContractError` / `ContractInternalError`.
- [x] Chat model renamed to `ContractChatModel`.
- [x] App state renamed to `app.state.contract`.
- [x] Vector path renamed to `.contract_vectors`.
- [x] Chroma collection renamed to `contract_documents`.
- [x] Prompts updated to contract analysis language.
- [x] Tool descriptions updated to clause/counsel language.
- [x] Eval corpus extended with contract documents.
- [x] RAG eval extended with contract cases.
- [x] Retrieval synonyms extended for contract terms.
- [x] Golden sets replaced with contract cases.
- [x] README rewritten for CB-02.
- [x] Web UI labels updated for contract intelligence.

## 8. Pitfalls and fixes

- **PowerShell `&&`**: Windows PowerShell does not support `&&`. Run gate
  commands separately or use `;` with explicit exit-code checks.
- **PDF extraction encoding**: set `PYTHONIOENCODING=utf-8` before running
  `extract_pdf.py` on Windows.
- **Rename leftovers**: search for `atlas`, `Atlas`, `ATLAS`, `app.state.atlas`,
  `.atlas_vectors`, and `atlas_documents` after renaming.
- **Scaffold docs**: do not copy `docs/`, `learning-guides/`, `HANDOFF.md`, or
  `.coverage` from the Atlas project; they are course material, not capstone
  implementation.
- **Line length**: product names can make prompt strings exceed Ruff's 100-char
  limit; wrap strings with `\`.
- **Generated files**: do not commit `.venv`, `node_modules`, `dist`,
  `.contract_vectors`, `eval/_vectors`, caches, or `.env`.
- **Domain depth**: renaming is only the first step. Add domain eval cases,
  synonyms, prompts, and README mapping or the capstone will look like a reskin.

## 9. How to reuse this for CB-03 through CB-06

1. Copy the Atlas scaffold to the next CB folder, excluding `docs/`,
   `learning-guides/`, `HANDOFF.md`, `.coverage`, `.git`, `node_modules`,
   `dist`, caches, `.atlas_vectors`, `_vectors`, `.env`, and `uv.lock`.
2. Run `rename_capstone.py` with the next package/project/env/product/CLI/class
   prefix/description.
3. Replace the domain nouns in prompts, tools, eval corpus, golden sets, and
   retrieval synonyms.
4. Keep the agent topology unless the brief demands a different one.
5. Keep the approval gate for any consequential write.
6. Run both gates before committing.
