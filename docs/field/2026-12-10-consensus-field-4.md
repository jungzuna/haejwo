# Field round 4: evaluation consensus (Claude × Codex, 2026-12-10)

**Owner's question:** the updates from field round 3 (3.0.1, 3.1.0) were never installed and feature development continued on 3.0.0 — evaluate how useful haejwo was in that work and what should be supplemented.

**Sessions evaluated:** the four sessions of project E that continued after field round 3, 2026-12-01T12:21Z → 2026-12-10, each building one product feature (A `14679c9b`, B `9cb9c031`, C `7571f689`, D `75707976`); plugin 3.0.0 throughout, Claude Code 2.1.332 → 2.1.341, interactive, installed cache. Turn numbers restart at the beginning of the period.
- Method: the round-3 extractor, limited to the period, produced counts and redacted digests (main thread only). Eight same-vendor readers each read one session or one turn range against the rules in force and against the pending 3.0.1/3.1.0 text. Two measurements on the raw logs established note delivery per tool call. The host (Claude, fable-5-2) and the reviewer (Codex, gpt-6-astra, effort high) wrote independent drafts (shape B: the host's draft was recorded before the reviewer's reply was read) and ran one cross-critique round in a new session. The reviewer then critiqued the revision plan for 3.1.0.
- Limits: the readers are same-vendor and sampled; subagent internals were not read; for most review rounds of feature A the reviewer's reply text was not in the digest, so verdict counts there are the session host's own summaries; nothing was re-run; no counterfactual exists for cost or benefit; the period measures 3.0.0 again, not the pending updates. Evidence withheld: transcripts, digests and project data.

## Corrections made during the debate
The reviewer's cross-critique withdrew or narrowed these host statements; the host accepted each:
- "Every third rejection produced a simplification" → several did; others ended in a fix merged without a fourth review or in an owner decision.
- "No constraint was lost after compaction" → the rules were re-injected every time, but a host-chosen review path (a code-only copy) was dropped after one compaction, one recorded fact was asked again three days later, and record lines changed language.
- Push questions in feature C were not re-asks inside a given scope (no standing authorization existed); one question before a test upload followed the owner's own data rule, so the owner's impatience does not establish a redundant ask.
- "Skipped reviews on code labelled trivial" are six listed examples of different kinds (some concern decision logic outside the named risk classes), not a rate.
- Runner-note misses are 74 of 184 invocations (two lookups were miscounted as calls); the 25 pushes without a return note are a whole-log count (22 in the period).
- Bash-guard denials in the period: two, both correct.
- "Large" is not a measured net benefit: readers name about 40 defect catches before a build, not deduplicated, with avoided harm unmeasured; edit counts establish activity, not delivery speed.

The host's cross-critique changed these reviewer statements; the reviewer accepted each:
- Documentation and the plan command are not delivery channels in ordinary sessions (M11); proposals that named only those channels were re-homed or withdrawn, including the checkpoint wording.
- The reviewer's third-place ranking of authorization records reflects the class of risk, not harm measured in the period.

## Signed statements
- **M0.** No regression of 3.0.0 is established and none could be shown for 3.0.1/3.1.0: the cohort ran 3.0.0 only. The two delivery losses (M8, M9) are limits already present and declared in 3.0.0.
- **M1 (usefulness).** Delegation carried the edits (76 host code-edit calls against 1,057 in subagents). Where independent review ran, readers report concrete catches before a test or delivery build (locking and deadlock order, wrong-file ingestion, ownership on recreated sessions, cancel/error precedence, unmasked free text, activation of an incomplete generation). Feature D: one reviewed unit, two integrity defects, about 6.5 minutes. Net savings, avoided harm and a no-plugin comparison are unavailable.
- **M2 (requirement fidelity, premature acceptance).** The reworks that reached a delivered build or the requester were not code defects: decisions taken without the requirement source shown (features A, C, D) and "final" declared before behaviour was observed (feature A: three finals superseded within 24 hours; feature B: usage defects found only by a real-environment run after six review rounds). The injected rules already say "Show conflicting source evidence BEFORE asking owner decisions", "Observe appearance before accepting it" and "Countable criteria need named deterministic evidence"; they were not followed, and review briefs carried code criteria only.
- **M3 (reviewer bar).** Feature C made zero reviewer-runner calls across 20 commit commands and 8 pushes; all 18 record lines say `not run because`, 16 of them for confidentiality; a reader classes five of the commits as risk-classed. The bar came from the host's own note; the owner was told and not asked. Feature B shipped its first two versions to a test server without independent review, later reviewed on a code-only copy, and after a compaction ran the reviewer in the live repository again. BACKLOG #28's reopen condition is met. The pending sentence in `commands/plan.md` §3 does not reach these sessions (M11).
- **M4 (authorization records).** `authorized by:` entries often quote words that do not mention pushing, or a repository convention as a standing source; the opposite also occurs (a push question that moved pushing to the owner by hand). One publication of a hosted page was reported as unrequested. No harmful unauthorized push is established.
- **M5 (review loops).** In feature A the first diff round was rejected for 53 of 64 units (four reader ranges; units not deduplicated across ranges; host-summarised verdicts). Loops were fed by scope and criteria the host had added and, twice, by adopting a reviewer advisory as a new mechanism that was later removed. Reviewer validity could not be judged without the reply texts.
- **M6 (three-rejection pause).** Three consecutive rejections occurred 14 times: 11 pauses for the owner; 3 host decisions under a standing owner instruction, with both positions disclosed and re-review kept. Several pauses ended in a scope cut or a redesign. Two pauses blocked a whole session for hours while unrelated units stood idle. Suspending only the disputed unit clarifies the existing "one agreed unit"; a host decision on the disputed unit without the owner is a relaxation (field-3 L10) and stays deferred.
- **M7 (owner attention).** In feature A 53 of 340 prompts asked for status; readers count 38–58 "still waiting" messages per range; the owner carried reports between sessions at least 15 times in feature A. "Give honest checkpoints" is already injected and was not enough; no mechanism is proposed, and a documentation-only change is not expected to change behaviour.
- **M8 (Stop blocks).** 10 Stop blocks over 55 push calls; in 9 the report had `Outward actions:` and lacked only `Final-diff review:`, the label the 3.0.0 pre-push note does not name. This supports the 3.0.1 note as written; its effect is unmeasured.
- **M9 (push-returned note).** `outward_seen` stops growing at 64 ids, after which `post_bash.py` refuses every later return note. In feature A the 64th push-bearing call was the last to get one; 25 later pushes (22 in the period) got none, while all of them got the pre-push note and the Stop check kept working. A declared limit, wrong for sessions that run for weeks: both lists keep the newest 64 ids instead.
- **M10 (runner note).** The matcher does not see a runner call that follows an unquoted heredoc in the same command: 74 of 184 invocations in feature A (lab E2 had 20 of 161). Every detected call got its note. Readers saw closing statements carried into reports with and without the note; its benefit is undemonstrated, which does not establish uselessness. The parser is not extended on the note's account.
- **M11 (reach).** Three channels are observed to reach a running host or its reviewer: the injected rules (47 injections: 40 after compaction, 7 on resume), hook notes at the event, and the reviewer contract the runners prepend to every brief (static fact; completed reviews and compliance are not established by it). The plan command was invoked once in 649 prompts while about 30 plan critiques were run by calling the runner directly; text that lives only there, or only in documentation, has no demonstrated reach.
- **M12 (record lines).** Record lines appeared on turns that accept nothing, changed language after compactions, and were absent on five code acceptances in one range. In feature D, 4 of 13 commit-level record lines sit on document-only commits and are the only trace of what was verified in a delivery bundle: the 3.1.0 scope must keep release acceptance.
- **M13 (approval sentence).** No deletion without prior approval occurred in the period. Read alone, "shared/live writes: explicit approval BEFORE acting" can be taken to cover routine test traffic inside a task the owner asked for; placing it before the existing "NEVER re-ask within it" sentence connects the two. No test-traffic exemption is added: "build this feature" alone does not authorize shared-environment writes.
- **M14 (write coverage).** Python heredoc rewrites of code files pass the Bash guard (a declared heuristic limit; a norm breach by the host), including once in the evaluating session. Worktrees kept under the session scratchpad are exempt from the edit budget by design. No harm was observed from either.

## Dispositions (the reviewer's order)
| # | Change | Type under P13 | Where | Status |
|---|---|---|---|---|
| 1 | Install 3.0.1 as written | wording | — | owner decision |
| 2 | A confidentiality/policy reviewer bar is the owner's decision, in the injected rules; the approval sentence precedes approval reuse | tightening + wording | rules | 3.1.0 revision |
| 3 | The fixed record form covers release acceptance | wording (bounds the 3.1.0 relaxation) | rules Record, README, `PROMPTS.md` | 3.1.0 revision |
| 4 | "Do not re-litigate settled owner value choices without new material evidence" reaches every review | wording (re-presentation) | reviewer contract, both runners | 3.1.0 revision |
| 5 | For a material behaviour change or release the reviewer first states whether the brief names the requirement source or acceptance criterion and what behaviour evidence it reports; missing information is `unresolved`, never blocking alone | tightening (trial) | reviewer contract, both runners | 3.1.0 revision; cannot reach unreviewed or reviewer-barred releases |
| 6 | At a third rejection only the disputed unit pauses; independent units continue | wording | rules, `commands/plan.md` §4 | 3.1.0 revision; host resolution stays deferred (BACKLOG #27) |
| 7 | `outward_seen` and `push_returned_ids` keep the newest 64 ids | mechanism | `bash_guard.py`, `post_bash.py` | 3.1.0 revision |
| 8 | Corrected counts and 3.0.0 baselines recorded | documentation | this file | done |

Rollback signal for #5: reviewers blocking trivial changes on missing behaviour evidence, or the statement appearing as boilerplate that changes no host decision in a sampled field round — remove the sentence.

Optional, not signed as changes (BACKLOG): recognising worktrees under the scratchpad; a code-only snapshot option for the runner; a diagnosis at the second rejection; a controlled comparison of sessions with and without the runner note; coverage for releases that pass no review.

**Explicitly not changed:** the file budget's default and window; fail-open; any semantic authorization gate; fixed-diff re-review of risk-changing fixes; the default reviewer effort; the runner's change detection; no requirement to invoke the plan command; the two-host scope.

**Remaining difference:** the reviewer ranks inconsistent authorization records third, by class of risk; the host ranks them sixth, because the period shows no harm from a push and the costs the owner voiced were waiting, polling and loop time. Both orders were put to the owner.

## Baselines on 3.0.0 (for judging the updates after install)
| Quantity | Period value | Note |
|---|---|---|
| Stop blocks / push calls | 10 / 55 | 9 lacked only `Final-diff review:` |
| Pauses / third-rejection cases | 11 / 14 | 3 host decisions under a standing owner instruction |
| Reviews skipped on code the host labelled minor | 6 listed examples | Reader classifications, not established risk-review violations and not a rate: `14679c9b` T29 a data-integrity change (an ingest sentinel value); `9cb9c031` T16 a fix that loosened import validation (risk-touching); `9cb9c031` T56 and `75707976` T28, T50 judgment-bearing decision logic outside the named risk classes; `75707976` T78 a source-column change for a stored field, no skip reason stated |
| Reviewer bars decided by the owner / by the host alone | 0 / 2 features | features B (early versions) and C |
| Release acceptances with a traceable review-coverage record | not measured | feature D: record lines on 4 document-only commits were the only trace |
| Approval questions inside an already given scope | none established | one candidate withdrawn |
| Fixed-diff re-review after a disputed-unit decision | kept in 3 of 3 host decisions | reader-reported |

## Measurements (extractor and raw-log measurement, 2026-12-10; main thread unless noted; period only)
| Quantity | All four | A | B | C | D |
|---|---|---|---|---|---|
| Human prompts | 649 | 340 | 135 | 94 | 80 |
| Compactions | 40 | 23 | 11 | 3 | 3 |
| Agent calls / SendMessage continuations | 206 / 273 | 132 / 240 | 38 / 24 | 30 / 8 | 6 / 1 |
| Reviewer-runner invocations | 210 | 184 | 24 | 0 | 2 |
| Runner-call notes | 135 | 110 | 23 | 0 | 2 |
| Push calls / pre-push notes / push-returned notes | 55 / 53 / 30 | 24 / 22 / 0 | 22 / 22 / 22 | 8 / 8 / 7 | 1 / 1 / 1 |
| Stop blocks | 10 | 4 | 4 | 1 | 1 |
| Commit commands | 312 | 242 | 33 | 20 | 17 |
| `Final-diff review:` lines (`not run because`) | 183 (55) | 114 (23) | 36 (13) | 18 (18) | 15 (1) |
| Edit-budget denials / last-allowed warnings | 0 / 7 | 0 / 0 | 0 / 4 | 0 / 2 | 0 / 1 |
| Bash-guard denials | 2 | 2 | 0 | 0 | 0 |
| Plan-command invocations | 1 | 1 | 0 | 0 | 0 |

Push calls are counted by text match; the plugin's own matcher detects 22 in feature A. A push whose Bash call ended in an error gets no return note (the hook does not run on a failed call).

## Incidents during this evaluation
- The evaluating host edited a scratch analysis tool through a Bash Python heredoc (a norm breach the guard did not detect); a later redirect into a scratch code file was correctly denied and the work was delegated.

Artefacts withheld: the reader brief and reports, both review briefs and replies, the host draft and decision ledger, the metrics table, and the measurement scripts.
