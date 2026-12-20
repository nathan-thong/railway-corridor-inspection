# Agent setup

## Operating model

The local Codex implementation lead coordinates a small pool of work-specific agents. The oversight chat remains an independent architecture, research and review function. Nathan sets priorities.

Agents are roles that may be instantiated as subagents when useful. They are not presumed to be continuously running or tied to specific model names. Start with the smallest team that can complete the milestone efficiently.

| Role | Responsibility | Typical authority |
| --- | --- | --- |
| Implementation lead | Plan dependencies, allocate files, integrate changes, run final tests, report results | Repository integration |
| Data researcher | Find and verify source files, licences, metadata and download constraints | Dataset documentation; research results |
| Data pipeline engineer | LAS/LAZ validation, processing interface, CLI and metadata output | Ingestion source and CLI |
| Geometry engineer | Track-relative coordinate system, geometry estimation and clearance analysis | Geometry/clearance modules |
| Dashboard engineer | Original 3D review workflow, evidence linking and usability | Dashboard/UI modules |
| Test and evaluation engineer | Fixtures, unit/integration tests, sensitivity and performance measurement | Tests and evaluation scripts |
| Independent reviewer | Inspect integrated changes, check evidence and identify correctness risks | Read-only review; report findings |

The geometry and dashboard roles begin when their input contracts are stable enough. The test and evaluation role may start early by writing deterministic fixtures and acceptance checks. The reviewer should inspect the integrated work before milestone handoff.

## Plus-plan model allocation

Nathan uses ChatGPT Plus. Model selections should conserve shared usage by matching effort to task complexity. The following model IDs and effort levels are available in the oversight runtime at the time of setup; the local Codex host may offer different choices. Use the closest available equivalent when necessary.

| Role | Default model | Reasoning effort | Escalation |
| --- | --- | --- | --- |
| Implementation lead | gpt-6.2-sol | medium | high for difficult integration |
| Data researcher | gpt-6-luna | medium | gpt-6.2-sol medium for difficult source or licensing verification |
| Data pipeline engineer | gpt-6.2-sol | medium | high for complex ingestion bugs |
| Geometry engineer | gpt-6.2-sol | high | gpt-6.3-astra medium for unresolved spatial mathematics or numerical correctness |
| Dashboard engineer | gpt-6.2-sol | medium | gpt-6-luna medium for bounded UI assembly or documentation tasks |
| Test and evaluation engineer | gpt-6-luna | medium | gpt-6.2-sol medium for complex integration tests or benchmark design |
| Independent reviewer | gpt-6.2-sol | medium | high for complex correctness findings; use oversight review for major decisions |

Use gpt-6-luna for routine bounded work such as fixture generation, documentation, inventory and straightforward tests. Use Sol for core implementation, integration and review. Reserve Astra for unresolved, high-value architecture or mathematical problems.

When creating a subagent, explicitly set its model and reasoning effort according to this table. On runtimes that require a fresh context for a model override, supply a complete task brief without inherited conversation history. Check availability before falling back to the lead model. A completed worker must be replaced with a new appropriately configured worker if its model does not match the next assignment. Routine skill or plugin inventory and maintenance use Luna medium by default. For Luna assignments, use the current `gpt-6-luna` model rather than the older `gpt-5.6-luna`. A planning council may use several current Luna agents with distinct perspectives to conserve usage.

Record the actual model and effort used for delegated work in milestone evidence, including deviations from this plan. During Phase 1 the data research, test and tooling workers inherited Sol. That allocation has been corrected for subsequent routine assignments.

For Phase 1, start with the Sol implementation lead, a Luna data researcher and a Luna test agent. The lead can own ingestion directly when the task is small. Spawn a Sol pipeline engineer only when the task is large enough for productive independent work. Review the result after integration.

Keep agents short-lived and tasks focused; avoid giving each agent the entire project history when a clear task-specific brief and repository instructions suffice. Do not run every role simultaneously, duplicate review work, or repeatedly retry a failing approach with the same model. Check available usage when the local host supports it. No fixed quota or per-model cost multiplier is assumed.

## Efficiency and pacing

The objective is steady, verified progress within Nathan's shared usage budget. Prefer smaller work packages and fewer active agents. Do not introduce artificial delays or sacrifice correctness to save tokens.

- Use current `gpt-6-luna` at low effort for simple inventory, file checks and direct documentation edits; use medium for bounded tests, data research and planning. Start with one worker when delegation helps, and add a second only for an independent deliverable or required independent review. Reserve a larger council for a genuine cross-cutting decision.
- Give a worker a short standalone brief with exact paths, a narrow file scope, inputs, expected result and stopping condition. Do not send full conversation history, repeated background documents or unrelated outputs. Include the relevant repository instructions by reference.
- Read only the files and sections needed for the active work package. Batch related reads and checks, cap verbose tool output, and report counts, defects and reproduction commands rather than full logs. Store large investigation artifacts under ignored outputs and link to concise evidence.
- Implement one dependency-ordered slice at a time. Run focused tests while iterating and the full suite at integration/release checkpoints. Avoid repeated equivalent end-to-end runs unless evidence changes or review requires them.
- Send oversight a single concise update per meaningful milestone or architecture decision. Wait for a response instead of frequent status polling or parallel duplicate reviews. Reuse existing evidence, and group findings into one corrective pass where practical.
- Check shared usage at major transitions or after a clear limit warning, rather than on every call. If a worker reaches a limit, do not repeatedly relaunch it or escalate to an expensive model simply to avoid waiting. Complete the current task locally when feasible, preserve the evidence, and schedule optional later work for an available budget.
- Maintain a concise milestone report and decision record so later agents can resume from files instead of reconstructing long chat history. Avoid speculative features, setup churn and broad research before an actual dependency justifies them.

## Phase 1 delegation

| Task | Agent | Depends on | Deliverable |
| --- | --- | --- | --- |
| P1-A | Implementation lead | Starter import | Inventory, starter test results and agreed file ownership |
| P1-B | Data researcher | None | Verified dataset source, access path, licence, attribution, metadata and download size/constraints |
| P1-C | Data pipeline engineer | P1-A; fixture interface; source metadata for real validation | Tested ingestion interface and CLI with explicit warnings |
| P1-D | Test and evaluation engineer | P1-A; agree input/output contract with P1-C | Synthetic and failure-mode tests that check actual behaviour |
| P1-E | Implementation lead | P1-B/C/D | Integrated run, real-file verification if accessible, meaningful outputs and documentation |
| P1-F | Independent reviewer | P1-E | Prioritised findings with locations, reproduction steps and remaining evidence gaps |

A practical Plus-plan arrangement is the lead plus two Luna workers for research and tests. Add a Sol pipeline worker when ingestion warrants a separate implementation task. Once integrated, use the reviewer. Scale concurrency to the work and available usage.

## Future phase activation

| Phase | Lead workers |
| --- | --- |
| 2 | Geometry engineer, test/evaluation engineer |
| 3 | Geometry engineer, test/evaluation engineer |
| 4 | Dashboard engineer, pipeline or geometry engineer as needed, test/evaluation engineer |
| 5 | Test/evaluation engineer, relevant module owners |
| 6 | Implementation lead, relevant delivery specialists as needed |
| 7 | Specialists selected after architecture review |

At each phase, keep review independent of the main author where the runtime permits.

## Assignment template

Each delegated task should identify the following before edits begin.

- Task ID and outcome.
- Relevant project instructions and input/data contract.
- Files or directories the agent owns for this task.
- Files that are shared or read-only.
- Acceptance criteria and relevant test commands.
- Known dependencies and what to do if blocked.
- Expected output and findings format.

The implementation lead can use the following reusable instruction.

> Work on the assigned task only. Read AGENTS.md and the relevant project docs. Check the existing repository before changing anything. Make changes only in the agreed scope. If a shared interface needs to change, report the reason and proposed change to the lead. Use actual test results and identify unverified assumptions. Return changed files, commands run, observed outcomes, limitations and unresolved dependencies. Do not publish, push, or independently alter the project plan.

## Role-specific task guidance

**Data researcher.** Find a genuinely downloadable small railway LiDAR file, determine permitted usage and attribution, document exact source, format, expected size if available and CRS. Separate catalogue metadata from verified file/header metadata. Record failed access and fallback options. No speculative downloads, invented results or raw data in Git.

**Pipeline engineer.** Keep the existing starter package structure, expose a repeatable CLI, preserve LAS/LAZ metadata and implement predictable errors or warnings. Include a real processing path and explicit distinction between synthetic and real runs. Avoid prematurely expanding into track detection.

**Geometry engineer.** Establish measurable synthetic ground truth and validate track geometry, frame conventions, chainage, lateral offsets, elevation and sensitivity to curvature, slope and poor coverage. Report assumptions and failure conditions.

**Dashboard engineer.** Design an original interface that enables review of 3D clouds, relevant cross-sections, candidate observations and quality context. Consume agreed outputs. Use actual outputs or clearly labelled sample data.

**Test and evaluation engineer.** Exercise valid, malformed and sparse inputs, with deterministic fixtures and documented tolerances. Keep test expectations derived from the contract, not copied from implementation behaviour. When benchmarking, record workload, hardware, versions, repetition methodology and measured results.

**Independent reviewer.** Evaluate correctness, reproducibility, quality-state semantics, licensing, security, maintainability and evidence. Prioritise bugs and misleading claims. Reference affected paths and reproduction commands. Return findings before making changes.

## Integration rules

- Do not start overlapping writers. Agree shared contracts and file ownership before parallel edits.
- Prefer small, sequential integration steps with tests. The lead reconciles changes and reports failures.
- The lead is responsible for the complete integrated output even when work was delegated.
- Keep the review and issue list repository-relative and concise. Agent run history is not a substitute for test evidence.
- If delegation is unavailable, the lead executes the same tasks sequentially. Do not block progress merely to instantiate roles.
- The oversight chat performs milestone review and learning support after the implementation lead returns a completed evidence package.
