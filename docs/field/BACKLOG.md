# Backlog — mechanisms not built

Source: debate 6 K3 ("Not built → backlog with an explicit reject option") and K4
([2026-10-27-consensus-finish.md](2026-10-27-consensus-finish.md)). These items never
reopen a release on their own: only T1 or T2 does, verbatim from K4:

> T1 — a confirmed material safety or authorization incident caused or materially
> enabled by the plugin, or demonstrating failure of its declared coverage; or a
> reproducible material regression against the frozen contract, including misleading
> evidence (wrong counters/records), permission interference, or loss of required
> review artifacts.
> T2 — demonstrated failure of a declared supported host/path assumption. A new
> upstream version alone is not demonstrated drift.

The backlog is reviewed at most quarterly. Declining an item is a recorded outcome
(K6): choosing `Reject:` moves it to `## Closed` with the date and the reason.

Each item: what it would do, why it was not built, the evidence that would reopen it,
and the options.

## 1. Missing-marker note
- Would: a nonblocking note on a delegation whose brief lacks `Plan:` / `No plan because:` (respecting read-only and mechanical exemptions).
- Not built: a new delivery assumption and obligation; the marker's PRESENCE is already recorded (a record, not adequacy). *Dated note 2026-11-11: no longer true; 2.36.0 (F2) deleted the plan-marker record and its display, so nothing records marker presence now.*
- Reopen evidence: a T1 incident traced to an unplanned feature-scale brief, or a field audit with a predeclared denominator showing missing markers on risk-classed briefs that led to material rework.
- Options: Build (bounded, measured delivery) · Defer · `Reject:` remove the item; the presence record stays the only mechanism. *Dated note 2026-11-11: since 2.36.0 there is no presence record; on `Reject:` the plan-first norm and the worker's one clarifying question are the only levers.*

## 2. Acceptance-record reminder
- Would: a compact reminder of both record labels (`Final-diff review:` / `Outward actions:`) at the detected acceptance point, no Stop block.
- Not built: its delivery point was the hand-back turn, which async launches never reached in 2.33.0; the push-turn Stop check already covers the outward case.
- Reopen evidence: a T1 incident where an acceptance without a review record enabled a material defect, plus a measured delivery point on the installed host.
- Options: Build · Defer · `Reject:` remove the item; the rules' template stays norm-only for non-push acceptances.

## 3. Hand-back detector (debate-5 C2(a))
- Would: detect worker hand-backs on UserPromptSubmit from the measured envelopes, deduplicated across channels.
- Not built: its only consumer was the removed turn checklist; mid-turn notifications without UserPromptSubmit stay invisible; correlation needs a hand-back identity across resumes (unproven).
- Reopen evidence: a retained mechanism that needs hand-back facts, plus a measured identity that survives resumes and duplicate channels.
- Options: Build · Defer · `Reject:` remove the item.

## 4. Completion ledger
- Would: record which reviewer run covered which change, so a review count means reviewed changes.
- Not built: needs a change identity and failure semantics that are not specified.
- Reopen evidence: a T1 incident caused by a misleading review count or record (K6), or a specified change identity with a measured failure mode.
- 3.0.0 (2026-11-11; [consensus](2026-11-11-consensus-v3.md) F6): PARTIALLY BUILT as the review receipt. Each returned reply file now starts with runner facts: repository, the caller's base or `unavailable`, HEAD, the snapshot schema and digest, and the line "A snapshot identifies the observed state, not reviewer coverage. No inheritance through a merge." Still not built: any link from a receipt to a later change, a pointer file or repository-wide "last review" state, comparison with a pushed HEAD, verdict parsing, any block. A digest identifies a state; it does not establish that the reviewer read it.
- Options: Build (the remaining ledger, on the reopen evidence above) · Defer · `Reject:` remove the item; the receipt stays the whole mechanism and the runner note keeps stating only "detected runner call".

## 5. Round detector
- Would: notice review/fix rounds that repeat without convergence.
- Not built: no countable definition of a round; debate 5 dropped it (C4).
- Reopen evidence: a countable round definition and a field case where a non-converging loop caused material cost the user did not authorize.
- Field evidence (session 2, project E, 2026-11-02; [consensus](2026-11-03-consensus-field-2.md) H4):
  - Ten diff-review rounds: reviewer verdict reject in rounds 1–9, about 6 h with no owner checkpoint.
  - A same-vendor classification of the stored replies found 57 findings, 35 of them blocking. It is not independent, and nothing was re-run.
    - By class: gaps in the previous round's fix 34; already present in the base 9; beyond the brief or plan 6; regressions 4; non-actionable 4; invented 0.
    - Blocking findings worse than the base: 11, all in rounds 1–6. Rounds 7–10: 0.
  - From round 3 the host tightened its own acceptance criterion beyond the plan without owner input. A redesign departing from the plan would first have tripped a "departs from the reviewed plan" trigger at round 3.
  - The estimate that the loop could have stopped after round 7 is SPECULATION.
- External material ([debate 10](2026-11-03-consensus-external-skills.md); all labelled, none measured for this purpose):
  - For a cap: addyosmani/agent-skills "3 cycles, escalate to the user" (unmeasured; its eval does not test it). mattpocock/skills has a cap in an unshipped skill.
  - Against a cap: pstack's unlinked anecdote of a real defect on review pass 7 after every earlier pass was fixed. mattpocock/skills separately rejects numeric question caps.
- Candidate policy (not implemented; host wording, after Codex's suggestion):
  - (a) A fix that changes an agreed design decision revisits the plan before implementation.
  - (b) After K consecutive diff-review rounds with reviewer verdict reject, pause automatic review and return to the owner with both positions and their evidence.
  - K is a cost policy. Reaching it establishes neither correctness nor permission to ship.
  - Host change to Codex's draft: the draft counted only rounds whose findings were all *rejected* by the host, which would not fire on session 2, where every finding was accepted.
  - Related, adopted in 2.35.3: the reviewer now labels provenance and flags beyond-brief remedies (#19), which exposes (a) without enforcing it.
- 3.0.0 (2026-11-11; [consensus](2026-11-11-consensus-v3.md) F7): candidate (b) ADOPTED as a norm with K = 3: "After 3 consecutive review rejections on one agreed unit, pause for owner with both positions; renaming NEVER resets count." It displaced bytes (the rules are at 3,749/3,750). No detector, no counter and no hook: rounds are still not countable by the plugin, so this item's detector stays unbuilt. No benefit is claimed. Candidate (a) is not adopted as written; the plan-first and brief-traceability norms remain its only lever.
- Field round 3 (2026-12-01; [consensus](2026-12-01-consensus-field-3.md) L10): The round-2 reviewer confirmed a report at `4cff99ac T24` that three units had paused after their third rejection, followed by resumption after the owner's T26 instruction. Readers report compliance in 14 of 17 units; that denominator was not independently recounted. A candidate on owner delegation and the pause (L10) awaits an owner decision; the detector stays unbuilt.
- 3.1.0 (2026-12-02; [consensus](2026-12-01-consensus-field-3.md) L1): the reviewer brief now carries the agreed acceptance criterion, the relevant owner decisions and the owner's proportionality limit, and the ledger separates accepting a fact from adopting its remedy (`commands/plan.md` §3–§4). Wording only; no detector, no counter; no benefit is claimed.
- Options: Build (the detector, on the reopen evidence above) · Defer · `Reject:` remove the item; the rules sentence stays norm-only.

## 6. Interpreter reminders
- Would: re-present the scratch-delegation obligation on main-agent inline interpreter calls (`python -c`, `python - <<EOF`).
- Not built: most inline runs are eligible direct work (setup, config, narrow reads); a blanket reminder is noise (debate 5 D9).
- Reopen evidence: a T1 incident caused by host-run project-exercising code on shared infrastructure, plus a predicate separating such code from reads, measured for false positives.
- Options: Build · Defer · `Reject:` remove the item; obligation 6 stays norm-only.

## 7. Credential detector
- Would: record credential syntax classes (never values) in main-agent Bash and note writes to a file named exactly `.env`.
- Not built: broad detection deferred; even the bounded pilot reports after the fact (notes land after the tool ran) and prevents nothing.
- Reopen evidence: a T1 credential exposure the plugin materially enabled, or an owner decision to run the bounded pilot as a separately measured experiment (debate 5 C4).
- Options: Build the bounded pilot · Defer · `Reject:` remove the item; credential exposure stays in the owner's incident process (K7).

## 8. Status shows a pending verification
- Would: `/haejwo:status` prints `verification_pending` (and `verify_fingerprint` presence) on the reviewer line, so a failed or interrupted verify reads differently from a deliberate Skip (internal docs audit #14, 2026-10-28).
- Not built: a behaviour change to `status_collect.py`; 2.35.1 is a wording-only patch. Today the setup re-run's keep-check already reports "reviewer verification pending or failed".
- Reopen evidence: a user or field session misreading a failed verification as an opt-out, or the next minor release touching `status_collect.py`.
- Options: Build (one field on the reviewer line + one clause in `commands/status.md`) · Defer · `Reject:` the keep-check reason stays the only surface.

## 9. Setup helper drops `--mode consult`
- Would: `setup_probe.py` calls the runner without `--mode consult`, matching the documented 2.34.0 usage (internal docs audit #18).
- Not built: a code change; the flag is accepted on the runner's compatibility path, so behaviour is identical.
- Reopen evidence: the compatibility path is removed, or the next release that edits `setup_probe.py`.
- Options: Build (drop two arguments, re-run the setup canaries) · Defer · `Reject:` keep the flag; the compatibility path stays.

## 10. Status uses the setup preflight
- Would: `commands/status.md` item 3 calls `setup_probe.py preflight` instead of a hand-rolled CLI probe (one source for login/version/sandbox; internal docs audit #13).
- Not built: changes what the host runs during `/haejwo:status` (a behaviour change, and preflight adds the 5 s sandbox probe).
- Reopen evidence: a field report where the hand-rolled probe and keep-check disagree.
- Options: Build · Defer · `Reject:` keep the hand-rolled probe.

## 11. PHILOSOPHY wording (K8-deferred)
- Would: (a) narrow the P7 origin clause — the PreToolUse/SessionStart paths were proven on both hosts, the PostToolUse notes and the Stop check only on Claude Code (internal docs audit #1); (b) add Docs-map rows for `AGENTS.md` (maintainer hard rules; per incident) and `docs/field/` (field evidence; per field session) (#17).
- Not built: debate 6 K8 keeps `PHILOSOPHY.md` unchanged; the plugin README Contract already states the measured host/path matrix.
- Reopen evidence: the next constitutional amendment (amendment rule), which should carry both edits.
- Options: Build at the next amendment · Defer · `Reject:` keep the current wording; the README Contract remains the measured source.

## 14. Bash guard: heredoc bodies in the write scan
- Would: the in-place/redirect write scan skips quoted-delimiter heredoc bodies (as the push and runner matchers already do), so a `;` or a code-looking word inside a Python/stdin heredoc no longer desyncs the segment split and names prose as a target. Field session 1 (project M, 2026-10-30 13:39 KST): one wrong deny on a Markdown memory edit, recovered with Edit in 5.4 s; the maintainer's read-only analysis command was blocked the same way (`cmd.find("sed -i")` → `fanout`).
- Not built: long-standing behaviour (identical 2.31.0 → 2.35.1), declared heuristic, below the 2.20 reopen bar ("more than one retry"); the one-line candidate (`_skip_quoted_heredocs` before the scan) flips pinned adversarial cases deny→allow — 7 of 10 in the same-vendor reproduction, 6 of 10 in Codex's (SF9 stays denied); either count violates the 2.26 signed stop condition — so there is no safe fix without a shell parser. Evidence: session 4c990b2c scratchpad impl/F/repro_F.md.
- Reopen evidence: a second field session with a wrong deny that costs more than one retry, or a shell-parser-based scan reviewed cross-vendor (P13).
- Field round 3 (2026-12-01; [consensus](2026-12-01-consensus-field-3.md) L8): two further wrong denials — a memory-file `sed` whose expression contained a code file name (3.0.0 field session) and, in the maintainer's evaluating session on 3.0.0 (host-provided), a quoted-heredoc JSON payload that contained an in-place-edit command as data. One retry each: the bar is not met. Open separately: in one 2.35.3 session in-place edits of project Python files were not denied; cause unknown (matcher, hook state or extraction).
- Options: Build (parser-based scan + the SF rows kept) · Defer · `Reject:` the heuristic stays as declared; hosts use Edit/Write for non-code files too.

## 15. Runner note: literal-assignment resolver for the NOTE matcher only
- Would: `review_runner_invoked` resolves `NAME=/path/codex_consult.sh; … $NAME -o …` (a literal assignment earlier in the same command) for the runner NOTE only, never for any deny path. Field session 1: 13 of 14 runner invocations used that spelling → 0 notes, so the obligation the note re-presents (per-finding fact vs remedy; carry the closing statement, scope, verification, omissions into the report) was never shown; reviewer omissions reached the host's reports in 0/2 messages — co-occurrence, not causality.
- Argument for: the 2.32 resolver was withdrawn because cross-vendor review reproduced wrong DENIES (`declare -n`, …); a wrong NOTE costs ≤ 400 chars of context and no blocked action, so that withdrawal reason does not transfer.
- Against (debate 8, Codex): K1 (each surprise → a new delivery assumption), K3 (no new mechanism in this attempt), K4/K5 (reopen only on T1/T2 or the owner's explicit amendment; "after acceptance" is not an automatic 2.36); 400 chars bounds neither cumulative attention nor maintenance cost; the benefit for omission carry-over is SPECULATION.
- Not built. Reopen evidence: the owner's explicit amendment, with a canary on the installed host and cross-vendor review of the resolver's grammar (P13).
- Options: Build (resolver + canary + review) · Defer · `Reject:` the documented limit stands and #12's wording is the whole fix.

## 16. Behavioural evaluation with `claude plugin eval`
- Would: measure haejwo's effect on norm-only obligations by comparing runs with and without the plugin. The obligations: credential and side-effect disclosure, decisions stated before delegation, and delegation of suites and probes.
- Design conditions ([debate 10](2026-11-03-consensus-external-skills.md) P4):
  - blinded judging, with a different-model judge (cross-vendor where available)
  - a predeclared rubric and an opportunity denominator per obligation
  - attributed host, plugin, executor and judge revisions
  - a fixed run and cost budget
  - incomplete traces kept and reported separately
  - `--judge-model` alone establishes no independence
- Feasibility, measured 2026-11-03 (owner-authorized; Claude Code 2.1.317; a copy of the installed 2.35.2 cache — every tracked plugin file equal to tag v2.35.2, tree `haejwo/` = d86b537, compared by the Codex diff review; evidence kept in maintainer session fa7810bd scratchpad `exp16/`; 1 run per arm; $0.10; not published):
  - SessionStart injection and the edit-budget deny work inside eval children. The no-plugin arm had neither.
  - Children run with an isolated HOME: user config is not read and the reviewer is disabled.
  - On this pod any shell grant is refused (no `bwrap` or `socat`). So the bash guard, the Codex runner and every Bash-mediated norm cannot be measured here.
- Not built: the obligations of interest are Bash-mediated, so measuring them needs a system install (an owner and system decision) and then a bounded, owner-amended experiment. It has no automatic schedule and never reopens a release by itself.
- 2026-11-11 lab ([consensus](2026-11-11-consensus-v3.md)): with `claude plugin eval` children still lacking a shell, the lab ran its headless experiments (E4, E6, E7; US$ figures are the CLI's API-price equivalent, drawn from a subscription, nothing billed) on a `claude -p` harness instead: Claude Code 2.1.322 headless, a fresh HOME and config dir per run, the token passed only by environment, `--setting-sources project,local`, `--strict-mcp-config`, parent `CLAUDE*` variables stripped, every arm copied to the same neutral path. Bash worked there, so the bash guard and Bash-mediated writes were exercised. It could NOT measure: interactive sessions, the installed cache with user config, the cross-vendor reviewer (off in every arm), Codex hosts, the field host model (fable-5-1; the lab used fable-5-2), long sessions with compaction, real owners, and the disclosure norms (credential, side-effect and decision disclosure), whose opportunities the tiny tasks did not contain.
- Options: Build (install the sandbox prerequisites, then one bounded experiment) · Defer · `Reject:` field sessions and the `claude -p` lab stay the only behavioural evidence.

## 17. Stale long-running sessions after a plugin update
- Observed: a session started on 2.33.0 kept its plugin root after the cache moved to 2.35.x and the old directory was removed. From 2026-10-30 every haejwo hook in that session failed with "Plugin directory does not exist". Hooks fail open (P4), so the session ran ungated with no notice to the model. A new session loaded 2.35.2 cleanly.
- Coverage disposition: this is outside the declared support boundary, not T2. The plugin and root READMEs already say "restart after install/update". The silent part is the host's hook-failure handling, not a haejwo path.
- Not built: haejwo cannot run code in a session whose plugin directory is gone.
- Reopen evidence: a declared path that breaks without a plugin update, or a host mechanism that could surface the failure.
- Options: Build (a louder restart notice in the install docs or the update release notes) · Defer · `Reject:` the existing "restart after install/update" line stands.

## 20. Decisive file-budget experiment
- Would: settle whether the file budget (counter, warning and deny as one removal target) changes outcomes, with at least 29 paired A2/A3 runs (zero harms then bounds paired harm at 10%, one-sided 95%) under the 2026-11-11 protocol's Amendment 1 rule.
- Not built: the 2026-11-11 E6 pilot had 12 pairs (harm bound 22%), declared descriptive before it ran; extending that batch would be optional stopping. The budget stays default-on.
- Reopen evidence: an owner decision to fund a new, separately declared and budgeted experiment (about US$65–75 by the protocol's smoke-based estimate, Amendment 2; the pilot's A2/A3 mean costs imply about US$51 for 29 pairs before smoke, preflight and descriptive-arm overhead), with frozen tasks and a blinded cross-vendor diff review.
- 2026-11-12, run on the owner's word as protocol Amendment 3 (E8; [consensus §11](2026-11-11-consensus-v3.md)): 32 fresh A2/A3 pairs, 64 runs, US$55.83 (API-price equivalent). 32/32 passed in both arms; 0 paired harms (bound 8.9%); code-writing delegation 24/24 in both; mean cost 0.874 vs 0.871; 0 denies and 10 warnings in A3; blinded cross-vendor review 0 critical defects after the reviewer withdrew a first verdict of 12. All five criteria hold. Limits: v2.35.3 arms, four small tasks, one host model, reviewer off.
- Open now (owner decision, not a build): keep the budget default-on, or make it opt-in with these numbers printed in the Contract. Rollback signal if it becomes opt-in: protocol Amendment 1, P13.
- Decided 2026-11-12 (owner-delegated debate, Codex gpt-6-astra; [consensus §12](2026-11-11-consensus-v3.md)): **default-on in 3.0.0**, as a policy choice despite the pass.
- Reopen evidence, fixed now so it is the last test asked for: a separately budgeted, frozen comparison on the actual 3.x rules with long sessions that demonstrably reach compaction and realistic editing work after it; routing identical between arms; the same complete budget surface removed as in E8; at least 29 fresh pairs; Amendment 1's acceptance, harm, delegation and cost thresholds; incomplete runs count as failures; blinded cross-vendor review. A pass supports opt-in without another speculative veto (rollback signal: Amendment 1, P13). A reproducible budget-caused failure or material rework reopens it earlier.
- Field round 3 (2026-12-01; [consensus](2026-12-01-consensus-field-3.md) L9), descriptive only: 28 sessions (2.33.0 to 3.0.0), 0 budget denials, 40 last-allowed warnings; the window restarted on task notifications (up to five distinct code files in one human turn). Not the comparison this item names; the reopen evidence is unchanged.
- Options: Build (the 3.x test) · Defer · `Reject:` keep the budget and close the question.

## 21. Routing by judgment instead of file count
- Would: replace "3+ files → delegate" with a judgment-bearing/mechanical distinction (E6: plugin arms cost more on mechanical or tightly specified tasks for no visible quality gain).
- Not built: it collides with the file budget. The gate as built denies a direct 5-file rename, so the routing line and the budget cannot change separately; a semantic exemption would put judgment inside a countable gate (P5) and change the measured removal target. The reviewer signed "wait" (2026-11-11).
- Reopen evidence: #20's result, or an owner decision to change the routing line and the budget together under P13 (evidence-bearing re-audit plus a rollback signal).
- Options: Build (routing and budget changed together, cross-vendor reviewed) · Defer · `Reject:` keep the file-count routing and the budget.

## 22. Quotation-source reader
- Would: on a push turn, check that the `authorized by:` quotation is a substring of an earlier human-typed message and nudge once if not.
- Not built: the lab's offline replay (E3) missed the predeclared pass line of zero erroneous nudges. Simulated nudges: project E session A 6 blocks, all 6 wrong; session B 43 blocks (50 with the 2.36.0 matcher), 0 wrong, 5 colliding with a nudge the turn had already spent. Quoted spans matched an earlier human message in 4/11 (A) and 4/61 (B). Push turns sit 85–136 MB into session A's transcript.
- Qualification (the reviewer's): the six session-A nudges were on real owner quotations that the host had shortened with an ellipsis, not classification errors or invented permission; under 3.0's verbatim norm those records would need correction. E3 therefore does not establish that a reader cannot satisfy the new norm. Stop already supplies `last_assistant_message`, so the final message's absence from the transcript at Stop is not itself a blocker.
- Reopen evidence: a frozen matcher validated on fresh sessions from other projects, with independently labelled quotation cases and adversarial ellipsis cases (the two lab sessions are now development data).
- Options: Build (after that validation; cross-vendor reviewed, P13) · Defer · `Reject:` the verbatim norm stays norm-only.

## 23. Restructuring `tests/test_hooks.py`
- Would: split the suite's single `main()` (5,982 lines at v2.35.3) into separately runnable groups.
- Not built: no defect traced to the structure; the 2.36/3.0 releases froze it (signed F10).
- Reopen evidence: a maintainer or worker failure traced to the suite's structure (a missed failure, a fixture interaction), or a release that must touch most of the suite anyway.
- Options: Build (mechanical split, counts unchanged, cross-checked) · Defer · `Reject:` keep the one `main()`; new tests follow the existing style.

## 24. Comment guidance
- Would: guidance against comments that narrate a change or record process history.
- Not built: the reviewer's reading of both field sessions found 0 sessions misled by a stale comment and 0 owner complaints about comment length; the E6 blinded review found no such comment in 48 diffs. The plugin's own long comments follow `PROMPTS.md` ("scars belong next to code"), so plugin-level guidance would need that law amended first.
- Reopen evidence: a project-level trial first (one line in a project instruction file, plus one line in the diff-review brief) that shows an effect, then an owner amendment of `PROMPTS.md`.
- Options: Build (after the trial and the amendment) · Defer · `Reject:` no comment guidance; `PROMPTS.md` stands.

## 25. Runner change detection under concurrent sessions
- Would: let a consult run survive a repository change outside a declared review scope (a path scope, or a disclosed warning instead of a failure), for owners who run several sessions in one repository.
- Not built: the failure is the declared contract (under concurrent writers a change has attribution unknown), and a path list cannot exclude shared configuration, dependencies or files the reviewer read; field round 3 ([consensus](2026-12-01-consensus-field-3.md) L5): seven runs failed this way across four sessions; the host-side remedy is a fixed tree.
- Reopen evidence: a measured cost of preparing fixed trees that the owner finds material, plus a scope definition re-audited under P13 for dependencies, renames, symlinks and shared files, with a receipt limitation line and a rollback signal (a wrong success, or a missed change to reviewed material, restores the failure).
- Field round 4 (2026-12-10; [consensus](2026-12-10-consensus-field-4.md)): 0 change-detection failures in 210 runner invocations; hosts reviewed one worktree per unit.
- Options: Build (scope option, cross-vendor reviewed) · Defer · `Reject:` the fail-closed check stands; hosts review fixed trees.

## 26. Report-language restatement
- Would: restate, in one report-time note, that the record labels stay literal while the explanation is written in the user's language.
- Not built: the duty already exists in the rules (3.0); whether any plugin text contributes to the failure is unresolved; field round 3 ([consensus](2026-12-01-consensus-field-3.md) L7): 11 owner corrections in one 3.0-only session, continuing after the preference was saved; the host's association count is confounded and was not independently recomputed.
- Reopen evidence: a blinded comparison on the same model, task, memory and tool length (existing notes vs a restating note) scoring user-facing language, owner corrections and lost meaning; or an owner amendment.
- Field round 4 (2026-12-10; [consensus](2026-12-10-consensus-field-4.md) M12): one owner correction of report language in the period; record lines changed language after compactions.
- Options: Build (after that comparison; P13 if it adds a demand) · Defer · `Reject:` the rules sentence stays the only lever.

## 27. Owner delegation and the three-rejection pause
- Would: let a recorded owner delegation to decide an agreed unit turn the third-rejection pause into "disclose both positions with reasons, decide", never waiving the fixed-diff re-review of a risk-changing fix ([consensus](2026-12-01-consensus-field-3.md) L10; rules clause reviewed 2026-12-02: `(recorded owner delegation to decide this unit: disclose both with reasons, decide; risk re-review stays)`).
- Not built: +106 bytes do not fit the injected rules under the 5,000-char ceiling beside the 3.1.0 approval sentence (owner decision 2026-12-02: ceiling kept), and a `plan.md`-only wording would contradict the injected pause; it relaxes the pause (P13 rollback signal: a delegation stretched beyond its unit, or a risk-changing fix accepted without re-review on its strength).
- Reopen evidence: the existing L10 evidence already supports a cross-vendor review of a replacement that fits the budget; further field cases strengthen the cost judgment; or an owner decision to raise the ceiling, with every combination re-measured.
- Field round 4 (2026-12-10; [consensus](2026-12-10-consensus-field-4.md) M6): the unit-local pause shipped in the 3.1.0 revision as a clarification of "one agreed unit" (only the disputed unit pauses; independent units continue); the host-resolution relaxation stays deferred. Evidence: 11 pauses in 14 third-rejection cases; 3 host decisions under a standing owner instruction, with both positions disclosed and re-review kept.
- Options: Build · Defer · `Reject:` the pause stays unconditional; an owner who wants the host to decide says so at the pause.

## 29. Runner note after an unquoted heredoc
- Would: let the runner-note matcher see a runner call that follows an unquoted heredoc (`<<EOF`) in the same Bash command, for the NOTE only, never for a deny path. Distinct from #15 (a runner path held in a shell variable).
- Not built: field round 4 ([consensus](2026-12-10-consensus-field-4.md) M10) measured the miss at 74 of 184 runner invocations in one session (lab E2: 20 of 161); every detected call got its note, and readers saw closing statements carried into reports with and without it, so the note's benefit is undemonstrated (which does not establish uselessness) and the parser is not extended on its account.
- Reopen evidence: a controlled comparison (same model, task and reviewer replies; sessions with and without the runner note) showing the note changes host behaviour, plus cross-vendor review of the heredoc grammar (P13).
- Options: Build (heredoc-aware NOTE matcher + canary) · Defer · `Reject:` the documented miss stands; the README lists it.

## 30. Edit budget: worktrees under the session scratchpad
- Would: recognise a git worktree kept under the session scratchpad as project code, so the main agent's edits there count toward the file budget instead of taking the scratch exemption.
- Not built: the exemption is by design (throwaway work stays cheap); field round 4 ([consensus](2026-12-10-consensus-field-4.md) M14) observed such worktrees and no harm from them; this is a tightening (P13: field evidence AND cross-vendor review), and telling a worktree from scratch needs a git probe inside a hook that must fail open.
- Reopen evidence: a field case where main-agent edits in a scratchpad worktree skipped delegation for work that reached a commit with a material defect, plus a detection reviewed cross-vendor that fails open.
- Options: Build · Defer · `Reject:` the scratch exemption stays as declared.

## 31. Runner: code-only snapshot option
- Would: a runner option that sends the reviewer a code-only copy of the repository, for owners whose confidentiality or policy bars sending data or documents.
- Not built: field round 4 ([consensus](2026-12-10-consensus-field-4.md) M3): one feature was reviewed on a host-made code-only copy and the path was dropped after a compaction; 2.22 removed `--snapshot`. Risks: tracked secrets in code, history, symlinks and submodules carrying material past the boundary; a copy that silently falls back to the live repository would breach the owner's bar. The bar itself is now the owner's decision in the injected rules (#28, closed).
- Reopen evidence: an owner request for the option, plus a design reviewed cross-vendor that defines the included set, excludes history, resolves symlinks and submodules, NEVER falls back silently to the live repository, and states its limits in the review receipt.
- Options: Build · Defer · `Reject:` hosts prepare permitted copies themselves; the owner decision names the path.

## 32. Diagnosis at the second rejection
- Would: at the second consecutive rejection on one unit, the host states why the unit keeps failing (scope or criteria the host added, a reviewer advisory adopted as a mechanism, a criterion never agreed) before a third round.
- Not built: field round 4 ([consensus](2026-12-10-consensus-field-4.md) M5, M6): in one feature most units' first diff round was rejected, loops were fed by host-added scope and adopted advisories, and reviewer validity could not be judged without the reply texts; the injected rules have no bytes for it, and text outside them has no demonstrated reach (M11).
- Reopen evidence: reply texts showing loops a second-round diagnosis would have cut, plus a byte-fitting wording reviewed cross-vendor (P13: a tightening).
- Options: Build · Defer · `Reject:` the three-rejection pause stays the only checkpoint.

## 33. Coverage for releases that pass no review
- Would: reach releases that pass no independent review (no runner call, or a barred reviewer), so the requirement-source and behaviour-evidence question is asked of them too.
- Not built: unsolved. The 3.1.0 revision trial lives in the reviewer contract and reaches only reviewed work; field round 4 ([consensus](2026-12-10-consensus-field-4.md) M2, M3): one feature made no reviewer-runner call across 20 commit commands and 8 pushes, and another's first two versions reached a test server without review. The fixed record form now covers release acceptance, which records an omission but reviews nothing.
- Reopen evidence: a proposal that reaches unreviewed releases without a semantic authorization gate, reviewed cross-vendor, with field evidence of a release defect a requirement check would have caught.
- Options: Build · Defer · `Reject:` the record form's stated omission is the whole coverage.

## 35. Repeating an unanswered question
- Would: stop the host re-asking the same open question on every wake-up while the owner is away (ask once, list it as open, continue independent work).
- Not built: field round 5 ([consensus](2026-12-29-consensus-field-5.md) H5): one question asked 13 times over two hours and another 13 times unanswered; the rules' "NEVER re-ask within it" concerns authorization already given, not an unanswered question, and no evidence shows another injected sentence would be followed (the rules file has four bytes free).
- Reopen evidence: the pattern recurring on a version newer than 3.0.0, plus a byte-neutral wording reviewed cross-vendor (P13: a tightening).
- Options: Build · Defer · `Reject:` host and model behaviour outside a lubricant layer.

## 36. Executable handoffs verified before delivery
- Would: have the host run, or state as not run, any command or instruction document it hands to the owner or to another session.
- Not built: field round 5 (H5): handoffs failed on first use at least seven times across four sessions; "Observe appearance before accepting it" does not clearly cover them. The 3.1.0 contract's behaviour-evidence question reaches reviewed work only.
- Reopen evidence: handoff failures on 3.1.0 or later in work that passed the contract's behaviour-evidence question, plus a byte-neutral wording reviewed cross-vendor.
- Options: Build · Defer · `Reject:` the behaviour-evidence question is the whole coverage.

## 37. Re-audit of the `default-worker` effort pin
- Would: re-measure `effort: high` against medium on the current worker model with frozen tasks, judged by complete accepted outcomes including corrections (P13: a role's model change re-audits the constraints calibrated to it).
- Not built: signed in field round 5 (H3) and not yet run; the pin was calibrated 2026-10-03 on an older model, and in this round output was 25% of the worker's input-equivalent cost on the newer model against 18% on the older.
- Reopen evidence: none needed: run it before the next change to worker tiers or tokens.
- Options: Build · Defer · `Reject:` the pin stays until a field defect names it.

## 38. Duplicate-session warning outside the prompt event
- Would: tell a host about a second live process on its session when a task notification or a long autonomous turn arrives before its next prompt.
- Not built: the 3.1.0 warning fires at UserPromptSubmit only (field round 5, H6; plan critique: earlier delivery is an additional requirement); item 3 already records that notifications carry no prompt event.
- Reopen evidence: a field case where the warning came too late to prevent duplicate workers or a bypassed pause.
- Options: Build · Defer · `Reject:` awareness at the next prompt is the whole coverage.

## Closed
- 12. Runner note: the unresolved-variable limit stated where the note is described. CLOSED 2026-12-01: the README Notes paragraph states the variable-held runner-path limit, and the plan-marker record was deleted in 2.36.0 (F2), so the clarification has no object.
  - Would: the plugin README's Notes paragraph says, as the bash-guard paragraph already does for write targets, that a runner path held in a shell variable (`S=…/codex_consult.sh; $S -o …`) is not detected (no note). Field session 1 (project M, 2026-10-30): 13 of 14 runner invocations used that spelling (the 14th was `--help`, excluded by design) → 0 notes. Same patch: one README clarification that the plan-marker record scans the Agent prompt itself, so a `Plan:` line only in a referenced brief file is invisible (field session 1: 6 of 7 records `none` while the brief files carried the marker; debate 8 C3).
  - Not built: documentation only; the detection limit is the 2.32 withdrawn-resolver decision and is unchanged.
  - Reopen evidence: none needed — take it with the next README wording patch (word cap 2,620).
  - Options: Build (one clause) · Defer · `Reject:` the bash-guard sentence covers the shared grammar.
- 13. Norm-only table: credential-use disclosure row. CLOSED 2026-12-01: the norm-only table has carried both sessions' rows since 2.35.3; no mechanism was built.
  - Would: add "Credential use stated before use (`.env` sourcing/printing)" to the README's norm-only table with the measured rate — field session 1: 0/13 disclosures ("13 sourcing calls without prior disclosure observed", not necessarily 13 independent decisions; the host sourced production `.env` files in Bash, printed key names once with values stripped, never values); project E round 4 saw the same class. The rules already require the statement; no mechanism claims it.
  - Not built: a README change at acceptance (after field session 2), not a mechanism — K3 forbids new enforcement in this attempt. Debate 8 (2026-10-30, Codex) rejected both a post-use NOTE (a note after sourcing cannot satisfy a before-use obligation, and syntax detection cannot honestly say "sourced" — a conditional segment may never run) and a deny (tightening; K3). P13's condition is field evidence AND independent cross-vendor review — one session can supply the evidence; a second incident is not required (the earlier "needs more than one session" wording was the host's error).
  - Owner-process candidate (K7, outside haejwo): a Claude Code permission deny rule in the project for Bash commands that source or read `.env` — a real control, but UNVERIFIED on this host until measured against compound commands and the supported access paths (debate 8 C4).
  - Reopen evidence: a measured, declared coverage failure (T1), or the owner's explicit amendment.
  - Session 2 (project E, 2026-11-02; [consensus](2026-11-03-consensus-field-2.md) H1): there were 0 sourcing opportunities. The owner asked for the app to be run, the app read its own configured env, and the host listed key names once with the values masked. The omission that did occur was different: 1 episode of substantial test writes into a shared environment, not announced beforehand. Whether those writes were authorized is unresolved and stays in the owner's process (K7).
  - 2.35.3: the README table carries both sessions' rows in these units.
  - Options: Build (table row at acceptance) · Defer · `Reject:` keep the table at the round-4 rows.
- 18. Setup guidance when the account rejects the reviewer model. BUILT in 3.0.1 (2026-12-01; [consensus](2026-12-01-consensus-field-3.md) L13): the second report arrived (a model listed by the reviewer CLI was rejected before execution; the runner failed once with its hint, unretried). One sentence each in `commands/setup.md` and `docs/runners.md`. No automatic model discovery, downgrade or retry.
  - Observed (2026-11-02): an external user on a lower-tier ChatGPT plan reported that the reviewer "does not work because model 5.3 is missing".
    - haejwo hard-codes no model; the runner resolves `CODEX_MODEL` > `codex.model` > the CLI default.
    - The runner already prints a "model … was rejected before execution" hint.
    - The setup flow does not tell the user to pick a model their plan allows (setup → Custom → reviewer model, or `model=` in the Codex config).
  - Not built: documentation only, and a single report.
  - Reopen evidence: a second report, or the owner's word. It can then ride the next wording patch.
  - Options: Build (one sentence in `commands/setup.md` and `docs/runners.md`) · Defer · `Reject:` the runner hint is enough.
- 19. Reviewer contract: provenance labels. ADOPTED in 2.35.3 (owner amendment 2026-11-03; [debate 10](2026-11-03-consensus-external-skills.md) P1 → the plan critique in the ledger).
  - Both runners' REVIEWER CONTRACT now asks: "For each finding, label provenance as regression (introduced by this change), base (already present), or unresolved (baseline unavailable, inapplicable, or insufficient), and flag any requested remedy beyond the brief or plan."
  - Source idea: addyosmani/agent-skills (MIT), paraphrased and narrowed.
  - Evidence: the session-2 classification in #5.
  - The "zero findings is valid / do not invent" half was dropped, because 0 invented findings were observed.
  - The labels are the reviewer's claims. They block, waive and route nothing. No benefit (for example, fewer rounds) is claimed.
- 28. Reviewer-bar decision in the injected rules. BUILT in the 3.1.0 revision ([consensus](2026-12-10-consensus-field-4.md) M3): the injected User-decisions list names a confidentiality/policy reviewer bar as the owner's decision (`confidentiality/policy reviewer bars (owner decides)`), paid for by compressions within the 3,810-byte ratchet; `commands/plan.md` §3 names the permitted paths. The reopen condition was met: in field round 4 the host alone barred the reviewer in two features.
  - Would: put `barred by confidentiality/policy: owner decides` into the injected Recovery rule (+49 bytes), so the decision is in front of the host in ordinary turns.
  - Not built (3.1.0): `commands/plan.md` §3 and the README Contract only (owner decision 2026-12-02: ceiling kept; the approval sentence took the available bytes); outside a plan run the host does not see it ([consensus](2026-12-01-consensus-field-3.md) L3).
  - Reopen evidence: a second field case of a reviewer barred by the host alone, a byte-fitting replacement reviewed cross-vendor, or an owner decision on the ceiling.
  - Options: Build · Defer · `Reject:` `plan.md` and the README stay the only places.
- D11 (preserve the edit budget across hand-back turns): CLOSED as not adopted (debate 6) — a tightening without demonstrated need. Reopen only under T1/T2.
- 34. Fresh worker instead of continuing a large or idle one. CLOSED 2026-12-23 as rejected ([token cost](2026-12-23-token-cost.md) D3, signed Claude × Codex): no demonstrated accepted-outcome advantage justifies a new routing rule.
  - Would: tell the host when to brief a fresh worker instead of continuing an existing one (a large context, or an idle gap past the subagent cache lifetime).
  - Not built: at least half of subagent input-equivalent tokens came after a worker's first continuation and the median continued worker held 288k of context, but that share also describes useful work, a fresh worker pays start-up and rediscovery, the compaction window shrinks what a continued worker retains, and the injected rules have 4 bytes free.
  - Reopen evidence: sampled continuations on 3.1.0 that retain unrelated history or repeat completed work, where a fresh brief plausibly lowers total accepted-outcome cost; plus a byte-fitting wording reviewed cross-vendor.
  - Options: Build · Defer · `Reject:` the compaction window stays the only lever (chosen).

## Rejected alternatives
- 2.35.0 — keep the current setup flow + documentation only (say setup is once per machine): rejected because the measured cost is in the flow itself — on project E ≈ 4–5 min, ≈ 10 model turns, three question rounds and a read-only attempt plus retry that a 36 ms preflight already shows cannot succeed here — and documentation removes none of it (owner amendment, docs/field/STABILIZATION-2034.md).
