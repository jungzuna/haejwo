# Field record

This folder holds the evidence behind haejwo's published contract (plugin README,
`## Contract (3.0)`): the signed consensus documents of the field debates, the
sanitized measurements they rest on, the backlog of mechanisms that were NOT built,
and the stabilization ledger of the one capped 2.34.0 → 2.35.1 attempt. Debates and
measurements used to live only in session scratchpads; debate 6 (K8) moved them
here so a reader can check a claim without the session that produced it. Nothing
here contains credentials, transcript excerpts or machine-local paths; raw
transcripts stay withheld (they contain owner credentials). Client and project
identifiers in this folder were replaced with neutral labels on 2026-10-30 at the
owner's request; counts, shapes and session-id prefixes are unchanged.

| File | What it is |
|---|---|
| [2026-10-26-consensus-round-4.md](2026-10-26-consensus-round-4.md) | Debate 5, field round 4 (haejwo 2.33.0 live session): Claude x Codex consensus C1-C9, D11 open (verbatim) |
| [2026-10-26-round-4-evidence.md](2026-10-26-round-4-evidence.md) | The corrected six-obligation omission table and the live hook-payload shapes (sanitized) |
| [2026-10-27-canaries-2034.md](2026-10-27-canaries-2034.md) | Full hook sequences of the four 2.34.0 installed-host canaries, sanitized |
| [2026-10-30-consensus-field-1.md](2026-10-30-consensus-field-1.md) | Field session 1 (project M, 2.35.1 on Claude Code 2.1.314) evaluation consensus F1–F8, signed Claude × Codex, with the measurements behind it |
| [2026-10-30-consensus-improvements.md](2026-10-30-consensus-improvements.md) | After session 1: ten improvement candidates dispositioned Claude × Codex (G1–G3 signed) — no code change; one docs-only patch at acceptance; #14/#15 backlog with reject |
| [2026-11-03-consensus-field-2.md](2026-11-03-consensus-field-2.md) | Field session 2 (project E, 2.35.2) evaluation: H0–H6 signed or narrowed Claude × Codex; no T1/T2; norm omissions recorded; the two-project checkpoint is complete, but that is not acceptance |
| [2026-11-03-consensus-external-skills.md](2026-11-03-consensus-external-skills.md) | Three external skill repositories analysed Claude × Codex (two rounds): no runtime import; corroboration and counter-evidence go into #5; one conditional evaluation proposal, #16 |
| [2026-10-27-consensus-finish.md](2026-10-27-consensus-finish.md) | Debate 6, "Can haejwo be finished?": K1-K9, the contract, the 2.34.0 scope, the reopen triggers T1/T2 (verbatim) |
| [2026-11-11-consensus-v3.md](2026-11-11-consensus-v3.md) | The 3.0 lab (offline replays, installed-host fixture, file-budget pilot, suite-run trial) and the signed 2.36/3.0 scope F1–F10, Claude × Codex; what was not built and its reopen evidence |
| [2026-12-01-consensus-field-3.md](2026-12-01-consensus-field-3.md) | Field round 3 (project E, all sessions 2026-10-29 → 12-01, 2.33.0 → 3.0.0): evaluation consensus L0–L13 Claude × Codex, shape B, two rounds; no 3.0.0 regression and no T1/T2 established; one confirmed approval incident; seven dispositions (three planned for 3.0.1, four awaiting owner decisions) |
| [2026-12-10-consensus-field-4.md](2026-12-10-consensus-field-4.md) | Field round 4 (project E, four feature sessions 2026-12-01 → 12-10, 3.0.0 only; the round-3 updates were not installed): evaluation consensus M0–M14 Claude × Codex, shape B, two rounds; no regression established; two declared delivery limits found binding in long sessions; eight dispositions (one owner decision, six in the 3.1.0 revision, one documentation); 3.0.0 baselines for judging the updates |
| [2026-12-23-token-cost.md](2026-12-23-token-cost.md) | Where the tokens went (project E, 3.0.0, 2026-11-13 → 12-23): shares by agent type, context size and continuation; the `default-worker` compaction window (200k), the replay simulation, the signed Claude × Codex decisions D1–D8 and the installed-host checks; savings not measured |
| [2026-12-29-consensus-field-5.md](2026-12-29-consensus-field-5.md) | Field round 5 (twelve sessions in two workspaces, 2026-12-18 → 12-29, 3.0.0 only): blind reviews under a sandbox override (verified), the worker-model comparison, nine host positions signed or replaced Claude × Codex, the plan critique of the duplicate-session warning and its installed-host check |
| [BACKLOG.md](BACKLOG.md) | Mechanisms not built, each with an explicit reject option and the evidence that would reopen it |
| [STABILIZATION-2034.md](STABILIZATION-2034.md) | K5 ledger of the 2.34.0 → 2.35.1 attempt: budget, retained claims and their exposure, canaries, field sessions, closure |

Rules for this folder: consensus files are copied verbatim and never edited (a later
debate supersedes, it does not rewrite), so they keep their session ids (ids, not paths); evidence files carry shapes, counts and
denominators, never payload dumps; every backlog item keeps its `Reject:` line.
