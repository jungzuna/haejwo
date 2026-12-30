#!/usr/bin/env python3
"""haejwo turn-reset — UserPromptSubmit.

A user prompt = a new turn: reset this session's distinct-file counter.
(gate.py also lazy-resets on prompt_id change, so either mechanism alone
is sufficient — this is belt and braces.) Emits no per-turn context.

One conditional, rare line (3.1.0): when another live Claude Code process on
this machine has the SAME session open, the first prompt that sees it carries
LIVE_ELSEWHERE, once per pair of processes and session
(hjw_common.track_instance).
Origin: field rounds 4 and 5, at least six cases of one session live in two
terminals — workers restarted while the other window's copies still ran and
both edited the same worktrees; one window stopped at the third-rejection
pause while the other decided; the same question asked nine times in a row.
It runs after the reset and the reset never depends on it. Silent for a
subagent, on a Codex host, without a readable process identity, and — the
switches of post_bash.py's notes — with HAEJWO_GATE=off, `gate.enabled` not
true or a malformed config; under those switches this process is still
recorded, so other windows can see it.

Origin of the no-per-turn-context shape: the 2.33.0 turn-checklist pilot (a
per-turn context line with session counts) was removed in 2.34.0 (debate 6, 2026-10-27):
delivery was measured but no benefit was, and its session counters had no
other consumer. Stale state files holding the pilot's keys still load; the
keys are simply not carried across the reset.
"""
import os
import sys

sys.path.insert(0, __file__.rsplit("/", 1)[0])
from hjw_common import (  # noqa: E402
    carry_session_flags, emit_context, gate_disabled_by_env, is_subagent,
    load_config_with_status, load_state, paths, prune_state, read_payload,
    save_state, state_lock, track_instance,
)

LIVE_ELSEWHERE = (
    "[haejwo] this session also appears live in another host process (last "
    "seen {minutes} min ago): it may still be running workers or waiting on "
    "the same question — check before restarting workers or deciding for it. "
    "A warning only; nothing is coordinated.")


def main():
    os.umask(0o077)  # cold-loop F15: state files are per-user
    payload = read_payload()
    if not payload or is_subagent(payload):
        sys.exit(0)
    root, data = paths(sys.argv)
    sid = payload.get("session_id", "unknown")
    # The turn counter resets; SESSION-scoped once-note flags and dedupe id
    # lists must survive it (hjw_common.carry_session_flags); TURN-scoped
    # flags (`outward_attempt`, `outward_calls`, `outward_ids`,
    # `report_nudged` — report_check.py) are not carried. Held under the same
    # session lock the other writers use, so a concurrent gate/delegation
    # write between our read and save cannot be lost. A lock not taken within
    # its bound means no session-bookkeeping write at all — not even the
    # prune (never unlocked); gate.py's lazy prompt_id/turn_id reset still
    # starts the new turn.
    with state_lock(data, sid) as lk:
        if not lk.acquired:
            sys.exit(0)
        state = carry_session_flags(
            load_state(data, sid),
            {"prompt_id": payload.get("prompt_id"), "files": []})
        save_state(data, sid, state)
    prune_state(data)
    cfg, status = load_config_with_status(data)
    warn = (not gate_disabled_by_env() and status != "malformed"
            and cfg["gate"]["enabled"] is True)
    minutes = track_instance(root, data, payload, detect=warn)
    if minutes is not None:
        emit_context("UserPromptSubmit", LIVE_ELSEWHERE.format(minutes=minutes))
    sys.exit(0)


if __name__ == "__main__":
    try:
        main()
    except SystemExit:
        raise
    except Exception:
        sys.exit(0)
