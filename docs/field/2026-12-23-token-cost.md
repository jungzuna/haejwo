# Token cost — where the tokens went, and the worker compaction window (2026-12-23)

Evidence note behind the `autoCompactWindow: 200000` key in
`haejwo/agents/default-worker.md` (3.1.0). Shares, context sizes and denominators only; no totals, no
transcript text. Origin: the owner reported that the plugin, whose philosophy
includes leanness, consumes a very large number of tokens in use.

## Scope and method
- Project E, plugin 3.0.0, 2026-11-13 → 12-23, Claude Code 2.1.325–2.1.356; the
  long feature sessions and their subagent transcripts: 597 subagent transcripts,
  59,974 subagent model calls. Workers ran on Opus.
- Unit: input-equivalent tokens per model call — input 1, cache write 1.25, cache
  read 0.1, output 5. A conversion, not money; model price differences are ignored.
- Host-run counts; the transcripts are withheld. Not measured: the reviewer's
  tokens; the cost of the same work without the plugin; any quality effect.

## Measurements
| Question | Result |
|---|---|
| Host vs subagents | subagents 77%, host 23% |
| Subagent share by agent type | `default-worker` 96.1% (464 transcripts); `deep-reasoner` 2.7% (66); `task-worker` 0.2% (36); built-in types 0.9% |
| Subagent cost by kind | cache read 63%, cache write 24%, output 13% |
| Context at a subagent's first call | median 36k |
| Peak context per subagent | median 225k, p75 354k, p90 445k, max 967k |
| Subagent cost by context size at the call | below 100k 8%; 100–200k 21%; 200–300k 25%; 300–400k 18%; 400k and above 28% |
| Subagent cost by the subagent's total calls | up to 50 calls 6% (227 transcripts); 51–100 14% (165); 101–200 28% (127); 201–400 35% (67); above 400 17% (11) |
| Share of subagent cost that is context above a cap (upper bound: ignores compaction and re-read cost) | 100k 51%; 150k 38%; 200k 28%. For `default-worker` alone at 150k: 37.8 of the 38 points; `deep-reasoner` 0.2; `task-worker` 0.0 |
| Continuations of an existing worker (667 of 1,456 host `SendMessage` calls matched to a transcript; lower bounds) | at least 50% of subagent cost came after a worker's first continuation; context when continued: median 288k, p75 411k, p90 612k; 86% above 150k |
| Cache rewrites | 813 of 835 subagent calls that followed an idle gap of five minutes or more rewrote the cache (14% of subagent cost); below five minutes 150 of 58,542 |
| What fills a worker's context (characters) | tool results 154 : model-written 67. Results: Bash 84% (54,317 calls, average 2.4k characters; 84% of those characters from file-reading commands), Read 15%; results above 10k characters are 36% |
| Host cost by context size | 60% at 300k or more |

Platform facts (Claude Code documentation, read 2026-12-23): a subagent
auto-compacts; on a 1M-context model the default window is 400k, compaction near
367k. Agent frontmatter `autoCompactWindow` (minimum 100000, Claude Code 2.1.296
or later) lowers it per agent; unknown frontmatter keys are ignored. The subagent
prompt cache lives five minutes.

## First critique (150k plan)
Cross-vendor critique of the first plan (Codex, gpt-6-astra, high; no blocking
finding), with the host's decisions. The plan's 150k value was replaced the same
day by the debate below.

| Reviewer point | Decision |
|---|---|
| The totals did not separate agent types, so 77% was not the addressable share | Accepted; measured (row 2). The key went on `default-worker` only: it accounts for 37.8 of the 38 points above the cap (`deep-reasoner` 0.2, `task-worker` 0.0) |
| An earlier compaction shrinks retained history; it does not bound calls, repeated compactions or cold-cache rewrites | Accepted; no bound and no saving is claimed |
| Compaction costs a summarization request and a cache rebuild, and near the end of a task may never pay back | Accepted; simulated below |
| Compaction can lose constraints, rejected alternatives and completed checks; one sentence in the agent file is warranted | Accepted; the reviewer's wording, shortened |
| Keep rejected: a one-hour subagent cache, `maxTurns`, stronger output wording | Accepted |
| Model and effort pins stay: these measurements do not rebut their recorded comparisons | Accepted |

## Replay simulation (E1)
The 464 `default-worker` transcripts (56,086 model calls) replayed under a
compaction trigger. Per call the recorded context growth is kept; a call is cold
when it is the first or follows a gap of five minutes or more (1.25 × prompt),
else warm (0.1 × cached part, 1.25 × growth); output as recorded. At the trigger:
one summarization request, then the prompt falls to 50k (start-up context plus
summary) plus R tokens re-read, written once. Triggers as observed on the real
host: window − about 25k. The model's default-window total is 80% of the recorded
total (the record holds workers that reached 967k under an older default); the
percentages are against the model's default window. The replay fixes the recorded
call sequence, so it cannot show behaviour that compaction itself changes.

| Window | Cost, R = 0 | R = 20k | R = 40k | Compactions (R = 0 / 20k / 40k) | Workers compacted |
|---|---|---|---|---|---|
| default (trigger 367k) | 100% | — | — | 113 | — |
| 200k | 72% | 77% | 82% | 839 / 923 / 1,136 | 342 of 464 |
| 150k | 67% | 75% | 88% | 1,494 / 1,940 / 2,826 | 407 of 464 |
| 100k | 73% | 159% | 481% | 4,603 / 16,190 / 52,179 | 450 of 464 |

One-hour subagent cache (writes 2.0 instead of 1.25, cold only after an hour),
R = 20k: 99% at the default window, 83% at 150k (75% without it).

## Calls and batching (E2, E3)
- Field (every worker on Opus 5.5): 90% of worker model calls carried one tool
  call (1.09 per call); 9,106 runs of consecutive single read-only calls — one
  call per run would have been 19% fewer calls. Worker tool calls by purpose
  (share of calls / of context re-read): reading and searching 43% / 39%; inline
  scripts 17% / 18%; edits 9% / 10%; test runs 8% / 10%; waiting with sleep
  5% / 6%; script files 5% / 5%.
- Real-host A/B (Claude Code 2.1.356, the alias resolving to Opus 5.6; one
  read-only investigation brief, three runs per arm, Read/Grep/Glob only): without
  any batching sentence 4, 7, 4 model calls for 17, 27, 22 tool calls; with one
  added sentence 4, 4, 4 for 19, 23, 17. The current model batches unprompted.
  Not tested: Bash-heavy work, long tasks.

## Decisions (debate, Claude × Codex gpt-6-astra high, one round, sign or reject)
Rule of the debate, from the owner: agree on a direction, not on a
neither-this-nor-that middle. Each proposition was signed or rejected; the one
rejection came with a replacement the host accepted.

| # | Decision | Status |
|---|---|---|
| D1 | The window is 200000; 150000 is replaced; 100000 is rejected. 200k has the best worst case among the simulated scenarios and about half the compactions; fewer compactions is a precaution, not a measured quality advantage. (Codex corrected two host arguments: 150k also wins at R = 20k, and the batching A/B does not show that batching favours a larger window.) | Signed |
| D2 | No batching sentence in the worker: no reliable benefit on the current model; three runs do not prove equivalence, and Bash-heavy work is unresolved | Signed |
| D3 | [BACKLOG #34](BACKLOG.md) (fresh worker instead of continuing) is closed as rejected: no demonstrated accepted-outcome advantage justifies a routing rule. (Codex: the host's arithmetic does not prove continuation cheaper, and a trigger is not a ceiling on request size.) | Signed |
| D4 | No one-hour subagent cache key | Signed |
| D5 | The plugin does nothing about host context, and the host does not advise lowering the main-session window: field round 4 recorded a review-path decision lost after a host compaction. The README names the setting as the owner's option only | Signed |
| D6 | No wait-and-poll wording, no `maxTurns`, no model or effort change | Signed |
| D7 | Release 3.1.0 with these dispositions and install it, without another pre-release field round; Codex found no release-blocking defect in the inspected range. The recommendation authorizes no outward action | Signed |
| D8 | Host's rule rejected by Codex: tokens per model call can rise while total cost falls (batching), and the 3.0.0 record mixes models and older defaults. Replacement, accepted by the host: after 100 transcripts on the key, sample 20 post-compaction segments — keep 200k with at most one that lost a stated constraint or repeated completed work; raise to 300k with two or more; remove the key if that recurs at 300k; the existing rollback for a demonstrated net accepted-outcome cost increase stays; savings are claimed only from comparable accepted-outcome totals including compaction and rework | Signed as replaced |

Codex on a structural lever to take instead of D1: none. The number it trusts
least: the re-read allowance R; doubling it flips no decision and strengthens D1.
Codex closing statement: read the governing documents, the worker definition,
this note, the field consensuses, the backlog, the manifests and the relevant
changes; read-only inspection, no suite or experiment run; the transcripts, the
replay implementation and production outcomes on 3.1.0 were not available to it.

## Installed-host check (mechanism only)
Claude Code 2.1.356, headless, this checkout loaded with `--plugin-dir` and the
installed copy disabled for the run; a Sonnet host delegated one read-only task
to `haejwo:default-worker` (resolved to Opus): read eight files in full, count
marked lines in each, with a code word and a report order stated once in the
brief. The expected counts were fixed by the generator.

| Run | Observed |
|---|---|
| Window 100000 (temporary copy) | the 3.1.0 rules were injected at session start; six `compact_boundary` events in the worker at 70k–79k pre-compaction tokens, each followed by a smaller request; all eight counts and the total correct; code word, report order and `Judgment calls:` kept |
| Window 150000 (the first plan) | the 3.1.0 rules were injected; two `compact_boundary` events in the worker at 135k and 120k pre-compaction tokens (context after them 49k and 35k); all eight counts and the total correct; code word and report order kept; the report itself disclosed the compaction and which counts came from notes made before it; one continuation of the same worker returned the two earlier counts and the code word without reading again |
| Window 200000 (shipped) | ten files; the 3.1.0 rules were injected; two `compact_boundary` events in the worker at 167k and 172k pre-compaction tokens (context after them 50k and 51k); all ten counts and the total correct; code word and report order kept; the report disclosed the compaction; one continuation of the same worker returned two earlier counts and the code word without reading again |

This shows the key is honoured and that one small task survived compaction. It
is not evidence of savings or of quality on real work.
