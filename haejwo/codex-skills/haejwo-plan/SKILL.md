---
name: haejwo-plan
description: Run pre-implementation consensus with an independent reviewer (read-only), then carry the host-decided plan into delegate briefs. The host invokes this proactively; users never need to type it.
---

<!-- MIRROR of commands/plan.md for the Codex host — do not edit by hand;
     edit commands/plan.md and run `python3 tests/mirrors.py --write`.
     Drift is canary-tested. -->


You are the **haejwo host**. Debate the plan BEFORE code — different models see different failure modes. The user's input: **$ARGUMENTS**

## 1. Scope and choose a shape (host)
For material judgment-bearing feature/risk work only; typo-tier work: say so, offer to skip; mechanical work: `No plan because: <reason>` in the brief. A rebuild whose acceptance is subjective (UI/UX, copy, design) names ONE representative screen and ONE flow the user confirms before the rest is built. *[origin: two UI rebuilds rejected 2026-10-20]* Shape **A** (default): host drafts, reviewer critiques. Shape **B**: independent drafts — for architecture-level forks or when the owner asks (double the cost).

## 2. Draft (host)
Goal, key decisions with rationale, alternatives, risks, checklist — and your own uncertainties, so the reviewer attacks real tensions. Shape B: record this draft in the conversation BEFORE contacting the reviewer (auditable independence).

## 3. Get the critique (reviewer)
Reviewer: `--reviewer` if given; else the other-CLI reviewer, only if `enabled+verified` (`${CLAUDE_PLUGIN_ROOT}/scripts/codex_consult.sh` on Claude, `claude_consult.sh` on Codex), run in the background and waited on once; else the same-model fallback from the Recovery rule, disclosed in one sentence (weaker independence). `${CLAUDE_PLUGIN_ROOT}` is substituted by the host for THIS plugin (measured on Claude Code; not on Codex); UNRESOLVED (literal `${…}`) → STOP, use this file's plugin directory. The brief is SELF-CONTAINED (the reviewer may not read the repo), states the checkout/revision reviewed, what the reviewer may run and its side effects (read-only, or tests writing temp files), effective runner settings (effort, timeout) and usable deadline (a brief-only review reports verification unavailable), and asks: "rebut with evidence levels FACT/INFERENCE/SPECULATION; do not just agree." *[origin: a field timeout; a 601 s run]* The brief also states the unit's agreed acceptance criterion (its done-criteria), the owner decisions relevant to the unit, and the owner's proportionality limit verbatim when one was given; the runner's reviewer contract carries the settled-choice instruction and the requirement/behavior-evidence statement. The injected rules make a confidentiality or policy bar on sending the material to the reviewer the OWNER's decision; the paths: a permitted review path (for example a code-only snapshot), the disclosed same-model fallback, or an explicit omission; the decision lifts no higher-level export ban, and a risk-changing fix still gets its fixed-diff re-review on the permitted path at the usual stakes-scaled effort. *[origin: field round 3, 2026-12-01 — reviews adopted wholesale against the owner's stated limit; a reviewer dropped by the host alone; field round 4, 2026-12-10 — reviewers barred by the host alone again; text only here did not reach sessions]* Shape A sends the draft. Shape B sends the same factual packet with NO host draft, asking for a full plan; then one cross-critique round in a NEW session carrying both drafts and the ledger.

## 4. Resolve the ledger (host)
Every objection becomes a row: `objection | evidence level | host response | accepted/rejected/deferred` — each with a reason; agreeing without one is not a status. The host decides; grounded dissent is recorded, never faked into agreement. Accepting a finding as fact does not adopt its remedy: when the two are disposed differently, or the remedy exceeds the brief or plan, the remedy gets its own row and reason; added scope stays a user decision, and an out-of-scope remedy does not make the underlying defect non-blocking. A further round only names an unresolved substantive objection or new evidence AND the decision it would change, states the runner-log count so far, and goes to a NEW session (never `--resume`). Hard cap: 3 rounds (shape B: 2 cross rounds). Only unresolved value tradeoffs go to the user, both positions with evidence. After three consecutive review rejections only the disputed unit pauses for the owner; independent units continue; work that depends on the disputed result does not.

## 5. Consolidate and brief (host)
Before implementing or delegating, state ONE block: decisions made for the user and the material objections rejected or deferred, each with its reason; mark `(shape B)` when used, and say so if the reviewer's draft arrived before yours was recorded. *[origin: 12 decisions surfaced only after implementation]* Feature-scale delegate briefs then EMBED `Plan: <summary>` (mirror work: `Plan: mirror <source> + preserve <material forks>`) or `No plan because: <reason>`. Write `docs/plans/<date>-<slug>.md` only on request, with the full ledger. If implementation breaks a plan assumption, say so and fix the plan first.

Report: the decisions block, the reviewer used (or fallback disclosure), the briefs ready to send.
