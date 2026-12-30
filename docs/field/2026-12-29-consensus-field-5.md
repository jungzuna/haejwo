# Field round 5: debate consensus (Claude × Codex, 2026-12-29)

**Owner's question:** every session kept running 3.0.0 after field round 4 — review all of them again, then debate, within the philosophy, whether anything more should be supplemented.

**Sessions evaluated:** twelve sessions in two workspaces, 2026-12-18 → 2026-12-29 (project M2: `8842436d`, `982213e2`; project E features A `14679c9b`, B `9cb9c031`, C `7571f689`, D `75707976`; project R `39c04dab`, `e68ee1ba`; `2c12052a`; three short sessions `7912439c`, `50cf6c25`, `f5fefb7f`); plugin 3.0.0 throughout, interactive, installed cache.
- Method: the round-3 extractor, limited to the period, produced counts and redacted digests (main thread only). Eleven same-vendor readers each read one session or one turn range against the rules in force and the pending 3.1.0 text. The host (Claude, fable-5-2) measured the worker transcripts and verified the sandbox comparison below; the reviewer (Codex, gpt-6-astra, effort high) answered one sign-or-reject round on nine host positions and one plan critique.
- Limits: readers are same-vendor, one reader per range; nothing but the sandbox comparison and the worker counts was re-verified; no counterfactual exists; the period measures 3.0.0 again. Evidence withheld: transcripts, digests, reader reports.

## Evidence
- **Blind reviews (verified).** On the evaluated machine `CODEX_SANDBOX=read-only` could not start its sandbox: a probe asking the reviewer to print the head of a repository file returned a sandbox start error, the same probe under the configured mode printed the file. The runner exited 0, the event stream held no command item, and the reply file's receipt said nothing about commands; the "0 completed commands, file access unverified" fact went to stdout and a log the hosts deleted. Hosts passed that override on 7 of 7 reviewer calls in feature C and 29 of 45 in M2's first session (8 of the 29 made by workers), following a note in the host's own memory. Those reviews judged pasted text only. Round 4's reading of the same symptom as a machine limitation was wrong.
- **Worker model.** The `opus` alias moved to a newer model inside the period. `default-worker` on the older model: 109 workers, 89 calls each, median context growth per call 1.8k, cost shares read 59% / write 24% / output 18%, 1.17 tool calls per model call. On the newer: 45 workers, 42 calls each, growth 6.7k, read 39% / write 36% / output 25%, 1.86 tool calls per model call. The replay puts the 200k window at 76–87% of default-window cost on the older model and 87–101% on the newer (150k: 73–97% and 87–122%). Descriptive, not causal: task mixes differ.
- **Built before the purpose was settled** (the costliest class): two views built through three review rounds from what the owner later called an example; a feature started on an owner question read as approval and shelved after one plan review and three diff reviews; a unit that took five rejections, four of six findings on a mechanism deleted the next day; every reviewer safeguard adopted on a small change, then cut to one change by the owner with a better score (9 of 9 against 7 of 9).
- **Done before the real thing ran:** a merged document reported as opening without errors on a third-party parser's word; "works in production" from retrieval counts; a feature's largest defect passed four review rounds and about 13k tests and was found by a real run.
- **Handoffs failed on first use:** commands and instruction documents given to the owner or a deploy session, at least seven times across four sessions.
- **One session live in two terminals:** three cases (six with round 4): workers restarted while the other window's copies still ran on the same worktrees; one window stopped at the third-rejection pause while the other decided; one question asked nine times in a row.
- **Workers acting outward on host briefs:** five deployments to a shared platform by workers; a worker changed a shared system interpreter (restored, disclosed); six briefs told the implementing worker to run the independent reviewer.
- **Records:** `Final-diff review:` lines in one session of twelve; the owner pushes by hand, so the push-bound note and check did not fire.
- **Value:** where the reviewer could read code it kept finding real defects (nine of ten first diff rounds rejected in feature A, at least six real; eight reviews and about 23 fixes in M2's second session); small units went from request to commit in about ten minutes.

## Signed positions
| # | Position | Result |
|---|---|---|
| H1 | The review receipt carries the reviewer's command facts; zero commands is not a failure | Signed. Correction: the facts already reached stdout; the gap is the durable reply file |
| H2 | No change to the sandbox default, no self-test in the runner | Signed |
| H3 | Re-audit the `default-worker` effort pin on the current model (P13), judged by complete accepted outcomes; the 200k window stays under its signed rule; no new token mechanism | Signed; not yet run |
| H4 | A plan sentence in the reviewer contract | Host wording rejected; the reviewer's signed: "For a plan, distinguish the requested outcome from examples or proposed mechanisms, identify unresolved decisions that could change the build, and name what can be omitted while meeting that outcome." Trial; rollback signals: redundant approval demands, deletion of required safeguards, boilerplate that changes no decision |
| H5 | No new injected rule text | Signed, with two coverage gaps recorded: "NEVER re-ask within it" concerns granted authorization, not an unanswered question repeated; "Observe appearance" does not clearly cover executable handoffs |
| H6 | A warning when the session is live in another host process | Direction signed: another host process instance, not a bare pid; fail open on uncertain identity; a warning, not coordination; measured on a real host before shipping |
| H7 | Worker definitions: no installs into shared or system environments; the host runs the independent reviewer | Signed. Two distinct reasons: model independence (P9) and the implementer's summary not becoming the host's only evidence |
| H8 | The record form stays until a version newer than 3.0.0 has been observed | Signed |
| H9 | Ship the additions inside 3.1.0 | Rejected by the reviewer (a new mechanism must not become a dependency of the release); the owner, informed of that objection, decided to add them to 3.1.0. Kept as a condition: the duplicate-session warning ships only if its real-host check passes, and is dropped alone otherwise |

## The reviewer's additions
- A stale host note is the source of the blind reviews; the receipt makes them visible, it does not stop them.
- Evidence is lost in handoff, not only in collection: a worker discloses a substituted test or an unresolved path and the host's acceptance or answer drops it.
- The duplicate-session note is awareness; duplicate questions and conflicting decisions are not solved by it.
- What five rounds support: independent challenge tied to an agreed outcome, with the host deciding findings; bounded delegation with stated constraints and disclosed judgment calls; honest acceptance and outward boundaries. Not demonstrated: the exact routing threshold and edit budget, generic memory and reporting exhortations, the runner reminder beyond the reply itself; repeated record labels outside acceptance are noise. None of this deletes a safety obligation or a gate without its re-audit.

## Plan critique (the reviewer, same day)
Three defects in the first design of the duplicate-session warning, all accepted: deduplicate by receiving instance, other instance and session (a third process must still be warned); identity is local to a boot and a pid namespace (records from another are ignored, never judged dead or alive); age must not remove a record whose process still verifies. Receipt wording: "observed", and the limitation sentence added, not assumed. The reviewer clause for workers holds even when a host brief assigns the review.

**Reviewer's closing statements.** Debate: read the philosophy, injected rules, Codex runner, three agent definitions, consensuses 1–4, the token-cost note and relevant backlog sections; read-only inspection; no suite, experiment or installation; transcripts, the lab harness and outcomes on 3.1.0 not available. Plan: read the runners, receipt helpers, hook and state code, worker definitions, relevant tests and field records; no suite or real-host run; the implementation and the planned host check not available.

## Installed-host check of the duplicate-session warning (mechanism only)
Claude Code 2.1.358, headless (`claude -p`), plugin loaded from the working tree, installed copy disabled; one session id across three processes.
| Step | Observed |
|---|---|
| Process 1 alone, running a 100-second command | no warning; one instance record |
| Process 2 resumes the session while process 1 is alive | one warning ("last seen 0 min ago") as UserPromptSubmit hook context; two instance records |
| A third resume after both exited | no warning; only the new record remains |
Not observed: interactive terminals; a first process being told on its later prompt (by design it is, once); any effect on what the host then does. Each side learns only at its own next prompt, so a window in a long autonomous turn is not told mid-turn; a host process not named `claude`, another container or pid namespace, or a system without `/proc` gets no warning.

## Final-diff review (the reviewer, same day)
- `429d784..6e21984`: no finding on the receipt, the contract sentence, the worker clauses, the version or the unchanged rules, hooks and configuration surface. Two blocking findings on the warning, both accepted: the history was cleared when the process changed session, so returning repeated a warning (the host's brief had asked for that reset, against the signed tuple); a record that existed but could not be read counted as absent, so an error could produce a warning. One comment claimed more than the code about the injection. The concurrency structure was otherwise found sound: one directory lock over read, modify and replace, persistence before emission.
- `6e21984..16da3d4` (re-review of the fix): both resolved, one remaining path — a dangling symlink raises the same error as an absent file. Fixed with the reviewer's minimum remedy and a check that fails against the previous helper; not sent to a third round.
- Not built (the reviewer's optional hardening): a monotonic clock in the shared lock helper; a bound on listing the records directory.
- Receipt on a real reviewer run: both reply files carried `reviewer commands observed: 8 completed` and `4 completed`.
- Second installed-host check, on the fixed code: a second process and then a third, each resuming while the first still ran, each received exactly one warning; the control resume after all had exited received none.
- Reviewer's closing statements: read the complete diffs, maintainer guidance, this note, the relevant helpers, runners, hooks and tests; `git diff --check` only; no suite, hook or host run; transcripts, interactive delivery and timeout-output handling not available.
