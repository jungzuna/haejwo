"""haejwo hooks — shared helpers.

Philosophy: this is a DELEGATION gate, not a security boundary.
On any ambiguity or internal error the hooks FAIL OPEN (allow) so a broken
gate can never brick a session. All state lives under CLAUDE_PLUGIN_DATA,
keyed by session_id — normalised and truncated to 80 chars, so a collision
between concurrent sessions is improbable, not impossible.
"""
import errno
import json
import os
import re
import subprocess
import sys
import tempfile
import time

try:
    import fcntl
except ImportError:  # non-POSIX: lock becomes a no-op (fail open)
    fcntl = None

DEFAULT_CONFIG = {
    "version": 1,
    "configured": False,
    "gate": {
        "enabled": True,
        "max_files_per_turn": 2,
        "bash_guard": True,
        "delegation_guard": True,
        # Stop-hook presence check of the record lines on a push turn
        # (report_check.py).
        "report_check": True,
        # The 2.33.0 checklist pilot's gate key was removed in 2.34.0: a
        # user config that still holds it is preserved but unused (never
        # rewritten, never named as ignored).
    },
    "code_extensions": [
        "py", "ts", "tsx", "js", "jsx", "mjs", "cjs", "java", "go", "rs",
        "c", "cc", "cpp", "h", "hpp", "cs", "rb", "php", "swift", "kt",
        "scala", "sh", "bash", "zsh", "sql", "vue", "svelte", "ipynb",
    ],
    # Directory COMPONENTS that never count as project code (metadata dirs).
    # Temp files are exempted by resolved-prefix against the system tempdir,
    # NOT by substring — a repo's own tmp/ subdir still counts as code — and
    # ONLY outside the active project (its git toplevel, else cwd): a repo
    # cloned under /tmp is gated like any other (is_code_file).
    "exempt_dir_components": [".git", "node_modules", ".claude", ".codex"],
    # Owner policy (2026-09-21, effort revised 2.14 and 2.20): EXECUTION
    # defaults to Opus and the roles differ by reasoning EFFORT, not by model
    # family — the agent files pin it: default-worker `high` (2.20, measured
    # 2026-10-03: unpinned, it inherited an xhigh session at ~2x the cost and
    # time of high for the same oracle score), task-worker `low`. deep-reasoner
    # carries no effort key and runs at the SESSION's effort — it is the
    # judgment tier. The independent reviewer is separate and defaults to
    # `medium` in the runner. The cheaper Budget preset is opt-in via
    # /haejwo:setup.
    # Codex analog: the host model for all three roles, with deep-reasoner at
    # the host's own effort (reasoning_effort omitted) and default-worker /
    # task-worker at medium / low (unchanged by 2.20).
    "models": {
        "deep_reasoner": "inherit",
        "default_worker": "opus",
        "task_worker": "opus",
    },
    # Codex-host tiers (native spawn_agent model/reasoning_effort params).
    # "inherit" = omit the model param, so every role runs on the host model
    # and only reasoning_effort separates them. setup edits these; never
    # auto-rewrite user pins.
    "models_codex": {
        "deep_reasoner": "inherit",
        "default_worker": "inherit",
        "task_worker": "inherit",
    },
    "codex": {"enabled": False, "verified_at": None},
}


def read_payload():
    """Bounded stdin read — a hook must NEVER hang the session.
    Origin: a real incident (a shell wrapper swallowed EOF; sessions froze).
    Without this we'd block until the harness's 10s hook timeout — per
    tool call. Alarm fires -> fail open (delegation gate, not security)."""
    try:
        import signal

        def _timeout(signum, frame):
            raise TimeoutError()

        old = signal.signal(signal.SIGALRM, _timeout)
        signal.alarm(2)
        try:
            data = sys.stdin.read()
        finally:
            signal.alarm(0)
            signal.signal(signal.SIGALRM, old)
        return json.loads(data)
    except Exception:
        return None


def paths(argv):
    """Resolve (plugin_root, plugin_data) from argv with env/home fallbacks.
    The home fallback is host-aware (cycle 4 F6): a Codex root falls back to
    ~/.codex/plugins/data/haejwo-haejwo, the path the Codex commands name."""
    root = argv[1] if len(argv) > 1 and argv[1] else os.environ.get("CLAUDE_PLUGIN_ROOT", "")
    data = argv[2] if len(argv) > 2 and argv[2] else os.environ.get("CLAUDE_PLUGIN_DATA", "")
    if not data or "${" in data:  # unsubstituted placeholder safety
        host = ".codex" if on_codex_host(root, "") else ".claude"
        data = os.path.expanduser(f"~/{host}/plugins/data/haejwo-haejwo")
    return root, data


def load_config_with_status(data_dir):
    """ONE read, two answers: (effective config, readability status).

    Callers that only ENFORCE want the config and nothing else — fail open:
    an unreadable file reads as the defaults, and an invalid enforcement value
    disables the enforcement it controls (_validate_types). A check that DENIES because the config says so
    also needs to know the config was actually readable: denying on a file we
    could not parse would enforce a pin the user never set (origin 2026-09-14,
    tier-pin check). Reading once means the two answers can never describe
    different file contents.

    status: "absent" (no config.json) | "malformed" (unparseable, or a
    top-level value that is not a JSON object) | "ok". Never raises.
    """
    cfg = json.loads(json.dumps(DEFAULT_CONFIG))  # deep copy
    try:
        path = os.path.join(data_dir, "config.json")
    except Exception:
        return cfg, "absent"
    try:
        # utf-8-sig: tolerate a BOM from Windows/editor-saved config
        # (origin: recurring real-world BOM corruption incidents).
        with open(path, encoding="utf-8-sig") as f:
            user = json.load(f)
    except FileNotFoundError:
        return cfg, "absent"
    except Exception:
        try:
            return cfg, ("malformed" if os.path.exists(path) else "absent")
        except Exception:
            return cfg, "absent"
    if not isinstance(user, dict):
        return cfg, "malformed"  # [], null, 42: valid JSON, unusable config
    try:
        for k, v in user.items():
            if isinstance(v, dict) and isinstance(cfg.get(k), dict):
                cfg[k].update(v)
            else:
                cfg[k] = v
    except Exception:
        pass
    _validate_types(cfg)
    return cfg, "ok"


def _is_bool(v):
    return isinstance(v, bool)


def _is_budget(v):
    return isinstance(v, int) and not isinstance(v, bool) and v >= 1


def _is_str(v):
    return isinstance(v, str)


def _is_str_list(v):
    return isinstance(v, list) and all(isinstance(x, str) for x in v)


# The typed keys the hooks read: (section, key, test, expectation, value used
# when the supplied value is invalid, consequence named in the note). Origin
# 2026-10-08 cold-loop B2: `"max_files_per_turn": "2"` reached gate.py, raised
# in int(), and the gate failed open SILENTLY — the once-note only covered
# unparseable JSON. Cycle 3 B1/B2 (P4): an INVALID enforcement flag, budget or
# code-classification list DISABLES what it controls — restoring the
# restrictive default would tighten on a value the user never meant. A budget
# of None means "edit gate off" (gate.py); an empty code_extensions means
# "nothing is code". Absent keys keep their defaults (the merge).
_OFF = "(all gate enforcement off)"
_NOT_CODE = "(nothing counts as code)"
_TYPED_KEYS = (
    ("gate", "enabled", _is_bool, "true or false", False, _OFF),
    ("gate", "max_files_per_turn", _is_budget, "an integer >= 1", None,
     "(edit gate off)"),
    ("gate", "bash_guard", _is_bool, "true or false", False, "(bash-guard off)"),
    ("gate", "delegation_guard", _is_bool, "true or false", False,
     "(delegation guard off)"),
    ("gate", "report_check", _is_bool, "true or false", False,
     "(record check off)"),
    ("codex", "enabled", _is_bool, "true or false", False, "(default used)"),
) + tuple((sec, role, _is_str, "a string", DEFAULT_CONFIG[sec][role],
           "(default used)")
          for sec in ("models", "models_codex")
          for role in ("deep_reasoner", "default_worker", "task_worker"))


def _validate_types(cfg):
    """Replace each invalid value the hooks read and record why in
    cfg["_ignored"] (a list of "<key> must be <type> (<consequence>)"; absent
    when everything is valid). Enforcement keys fail OPEN (see _TYPED_KEYS); a
    `gate` section that is not an object turns all gate enforcement off; the
    other sections fall back to their defaults as a whole; an invalid
    code_extensions / exempt_dir_components makes nothing count as code.
    Never raises (P4)."""
    ignored = []
    try:
        for sec in ("gate", "codex", "models", "models_codex"):
            if not isinstance(cfg.get(sec), dict):
                cfg[sec] = json.loads(json.dumps(DEFAULT_CONFIG[sec]))
                if sec == "gate":
                    cfg[sec].update(enabled=False, bash_guard=False,
                                    delegation_guard=False)
                    ignored.append(f"gate must be an object {_OFF}")
                else:
                    ignored.append(f"{sec} must be an object (defaults used)")
        for sec, key, ok, want, used, why in _TYPED_KEYS:
            if key in cfg[sec] and not ok(cfg[sec][key]):
                cfg[sec][key] = used
                ignored.append(f"{sec}.{key} must be {want} {why}")
        bad = [k for k in ("code_extensions", "exempt_dir_components")
               if not _is_str_list(cfg.get(k))]
        for key in bad:
            cfg[key] = []
            ignored.append(f"{key} must be a list of strings {_NOT_CODE}")
        if bad:
            cfg["code_extensions"] = []
    except Exception:
        pass
    if ignored:
        cfg["_ignored"] = ignored


def load_config(data_dir):
    return load_config_with_status(data_dir)[0]


def config_status(data_dir):
    return load_config_with_status(data_dir)[1]


def gate_disabled_by_env():
    return os.environ.get("HAEJWO_GATE", "").lower() in ("off", "0", "false")


def on_codex_host(root, data):
    """Host detection by plugin path: Codex passes compat env/argv rooted
    under /.codex/plugins (measured) — no extra probe needed."""
    return "/.codex/" in (root or "") or "/.codex/" in (data or "")


def command_name(cmd, on_codex):
    """A haejwo command as the host spells it (cold-loop F11): `plan` ->
    `/haejwo:plan` on Claude, `@haejwo-plan` on Codex (a skill, not a slash
    command). Arguments follow a space: `gate off`."""
    return ("@haejwo-" if on_codex else "/haejwo:") + cmd


# A reviewer verification older than this many days reads as stale (status
# and the session brief share it).
STALE_DAYS = 30


# The Codex next action wherever a Claude text names a haejwo agent: the
# Codex manifest ships NO agents (skills + hooks only), so a Codex session
# delegates with spawn_agent and the tier values setup wrote (cycle 3 F4).
CODEX_SPAWN_WORKER = ("spawn_agent with the configured worker model and "
                      "reasoning_effort (see @haejwo-setup)")


def _safe_sid(session_id):
    return re.sub(r"[^A-Za-z0-9_-]", "-", str(session_id) or "unknown")[:80]


def state_file(data_dir, session_id):
    return os.path.join(data_dir, "state", _safe_sid(session_id) + ".json")


def load_state(data_dir, session_id):
    try:
        with open(state_file(data_dir, session_id)) as f:
            st = json.load(f)
        if isinstance(st, dict):
            st.setdefault("files", [])
            return st
    except Exception:
        pass
    return {"prompt_id": None, "files": [], "updated_at": 0}


def _err_name(exc):
    """A short, stable label for a persistence failure: the errno name
    (EACCES, EISDIR, ...) when there is one, else the exception type."""
    code = getattr(exc, "errno", None)
    return errno.errorcode.get(code, type(exc).__name__) if code else type(exc).__name__


def save_state(data_dir, session_id, state, touch=True):
    """Persist the session state. Returns None on success, or a short error
    label (errno name) on failure — never raises (fail open, P4); callers
    that count the budget surface the label (state_not_persisted_note).

    `touch=False` keeps the state's `updated_at` as loaded: a write that is
    not turn activity (the 2.33.0 session counters and id claims) must not
    move gate.py's stale-turn reset (origin: bundle B diff review D1 — a
    hand-back bump on a > 2 h state turned the next allowed edit into a
    budget deny)."""
    try:
        path = state_file(data_dir, session_id)
        os.makedirs(os.path.dirname(path), exist_ok=True)
        if touch:
            state["updated_at"] = time.time()
        tmp = path + ".tmp"
        with open(tmp, "w") as f:
            json.dump(state, f)
        os.replace(tmp, path)
        return None
    except Exception as e:
        return _err_name(e)


def state_not_persisted_note(err):
    """Said on EVERY call whose budget bookkeeping did not land (origin
    2026-10-08 cold-loop D15: save failures were swallowed, so an operator
    never learned the budget had stopped counting). Deliberately NOT a
    once-note: the once-flag would live in the same unwritable state."""
    return (f"[haejwo gate] state not persisted ({err}); the edit budget is "
            f"not being counted")


def carry_session_flags(prev, state):
    """Copy SESSION-scoped once-note flags from `prev` into a fresh turn
    `state` and return it. Every turn reset (turn_reset.py, gate.py's lazy
    and stale paths) rebuilds the state dict; without this the once-per-
    session notes (malformed config; tier pin not passable) repeat after
    every reset."""
    if prev.get("cfg_malformed_noted"):
        state["cfg_malformed_noted"] = True
    if prev.get("cfg_ignored_noted"):
        state["cfg_ignored_noted"] = True
    if isinstance(prev.get("pin_unpassable_noted"), list):
        state["pin_unpassable_noted"] = list(prev["pin_unpassable_noted"])
    # 2.34.0: the 2.33.0 pilot keys (`checklist_assigned`, the session
    # counters `handbacks` / `review_runs` / `push_calls`, `handback_ids`)
    # are no longer carried: a stale state holding them loads without error
    # and the next reset drops them.
    for key in SESSION_ID_LISTS:
        if isinstance(prev.get(key), list):
            state[key] = [x for x in prev[key] if isinstance(x, str)][-SESSION_IDS_CAP:]
    return state


# Session-scoped tool_use_id lists that dedupe the PostToolUse notes (field
# round 3, bundle B). Carried across every turn reset. Each list is an
# independent rolling window of the newest SESSION_IDS_CAP ids: `review_ids`,
# `outward_seen` (bash_guard.py) and `push_returned_ids` (post_bash.py; the
# last two stopped growing at the cap until the 3.1.0 revision, field round
# 4 M9). Bounds (README discloses them): a replay of an id evicted from
# `outward_seen` is counted again in `outward_calls` (one turn, 65 distinct
# ids, then a replay of the first: 66); the push windows advance in
# different orders, so an id still in `outward_seen` can leave
# `push_returned_ids` and a repeated return for it emits a second note
# (record 1-64, claim 64 then 1-63, record and claim 65: a repeated return
# for 64 emits again); a return after its id left `outward_seen` gets no note.
SESSION_ID_LISTS = ("review_ids", "outward_seen", "push_returned_ids")
SESSION_IDS_CAP = 64


def claim_session_id(data_dir, session_id, ids_key, tool_use_id=None):
    """Claim `tool_use_id` in the session list `ids_key` under the session
    lock; True when the claim was persisted, which is the caller's licence
    to emit its note.

    An id already in the list (cap SESSION_IDS_CAP, oldest dropped) is a
    duplicate event: nothing changes and False is returned. Without a string
    id nothing is recorded, but the state is still saved, so the licence
    keeps the same lock/save preconditions. False too when the lock was not
    taken, the save failed or anything raised — the claim that bounds the
    note to one per tool call could not be established, so the PostToolUse
    hooks stay silent (bundle B diff review D4). The save keeps `updated_at`
    (touch=False: never turn freshness, D1). Never raises."""
    try:
        with state_lock(data_dir, session_id) as lk:
            if not lk.acquired:
                return False
            state = load_state(data_dir, session_id)
            if isinstance(tool_use_id, str) and tool_use_id:
                ids = state.get(ids_key)
                ids = [x for x in ids if isinstance(x, str)] \
                    if isinstance(ids, list) else []
                if tool_use_id in ids:
                    return False
                state[ids_key] = (ids + [tool_use_id])[-SESSION_IDS_CAP:]
            return save_state(data_dir, session_id, state, touch=False) is None
    except Exception:
        return False


_ANSI_CSI = re.compile(r"\x1b\[[0-?]*[ -/]*[@-~]")
_URL_CREDENTIALS = re.compile(r"://[^\s/]*@")


def sanitize_quoted(text, limit=160):
    """Shell output (or another untrusted value) made safe to quote in a
    hook line (field round 3, ledger #7): ANSI CSI sequences and every other
    non-printable character dropped, `://<anything>@` URL credentials
    redacted to `://<redacted>@`, cut to `limit` chars including a trailing
    "…" when cut. Never raises."""
    try:
        s = _ANSI_CSI.sub("", str(text))
        s = "".join(ch for ch in s if ch.isprintable())
        s = _URL_CREDENTIALS.sub("://<redacted>@", s).strip()
        if len(s) > limit:
            s = s[:limit - 1] + "\u2026"
        return s
    except Exception:
        return ""


# Tier-pin values the Claude Code Agent tool's `model` parameter accepted when
# measured on 2026-10-02. Compatibility boundary: extend ONLY by measurement.
# Full ids are rejected by the tool; account-specific aliases (e.g. `fable`)
# may appear in some accounts' enum but are not in the measured set.
PASSABLE_MODEL_ALIASES = frozenset({"sonnet", "opus", "haiku"})


CONFIG_MALFORMED_NOTE = (
    "[haejwo] config.json is unreadable (malformed JSON) — enforcement is "
    "disabled (fail-open) until it is repaired; run /haejwo:setup or fix the "
    "file"
)


def config_malformed_note(on_codex=False):
    """CONFIG_MALFORMED_NOTE as the host spells the setup command (F11)."""
    if not on_codex:
        return CONFIG_MALFORMED_NOTE
    return CONFIG_MALFORMED_NOTE.replace("/haejwo:setup",
                                         command_name("setup", True))


def malformed_note_once(data_dir, session_id, on_codex=False):
    """The malformed-config note, ONCE per session; None on later calls.

    Shared by gate.py, bash_guard.py and delegation_gate.py: whichever hook
    fires first spends the one emission, the others stay silent that session.
    The "already told them" flag lives in the session state file (turn_reset
    preserves it across turns). If that state is unwritable the flag never
    sticks and the note repeats — the fail-open direction: a repeated note
    costs a line of context, suppressing it would hide that enforcement is
    off.
    """
    note = config_malformed_note(on_codex)
    try:
        with state_lock(data_dir, session_id) as lk:
            if not lk.acquired:
                return note  # no unlocked read/write; repeat
            state = load_state(data_dir, session_id)
            if state.get("cfg_malformed_noted"):
                return None
            state["cfg_malformed_noted"] = True
            save_state(data_dir, session_id, state)
        return note
    except Exception:
        return note


def config_ignored_note_once(data_dir, session_id, cfg):
    """The ignored-config-values note (cfg["_ignored"], see _validate_types),
    ONCE per session and shared by the three enforcement hooks exactly like
    malformed_note_once; None when nothing was ignored or it was already
    said. An unwritable state repeats it (the fail-open direction)."""
    ignored = cfg.get("_ignored") if isinstance(cfg, dict) else None
    if not ignored:
        return None
    note = (f"[haejwo] config value ignored: {'; '.join(ignored)} — in effect "
            f"until config.json is fixed")
    try:
        with state_lock(data_dir, session_id) as lk:
            if not lk.acquired:
                return note  # no unlocked read/write; repeat
            state = load_state(data_dir, session_id)
            if state.get("cfg_ignored_noted"):
                return None
            state["cfg_ignored_noted"] = True
            save_state(data_dir, session_id, state)
        return note
    except Exception:
        return note


def with_note(note, context=None, reason=None):
    """(context, reason) with `note` appended to whichever is emitted: the
    deny reason on a deny (a deny carries no additionalContext), else the
    allow context."""
    if not note:
        return context, reason
    if reason:
        return context, reason + "\n" + note
    return (context + "\n" + note if context else note), reason


# The open-interval file of the subagent-exempt aggregation (observe()); its
# "__" prefix keeps it out of the session-state file listings.
OPEN_INTERVALS_FILE = "__observations_open__.json"
_OBSERVATION_FILES = ("observations.jsonl", "observations.jsonl.1",
                      "observations.jsonl.2", "observations.jsonl.3",
                      OPEN_INTERVALS_FILE)


def prune_state(data_dir, max_age_days=7):
    try:
        sdir = os.path.join(data_dir, "state")
        cutoff = time.time() - max_age_days * 86400
        for name in os.listdir(sdir):
            # observations.jsonl and its three prior generations (.1-.3) are
            # size-bounded by observe()'s own rotation, not age-bounded here;
            # they are retained P13 audit evidence and pruning them by age
            # would defeat the rotation. The open-interval file holds counts
            # not yet in any row (bounded by OBS_AGG_KEYS_CAP).
            if name in _OBSERVATION_FILES:
                continue
            p = os.path.join(sdir, name)
            if os.path.isfile(p) and os.path.getmtime(p) < cutoff:
                os.unlink(p)
    except Exception:
        pass


def is_subagent(payload):
    """Documented: agent_id/agent_type are populated only inside subagents."""
    return bool(payload.get("agent_id") or payload.get("agent_type"))


_OBSERVATIONS_LOCK_ID = "__observations__"  # dedicated lock name, not a session id


def _try_lock(path, timeout=0.3, interval=0.02):
    """Best-effort exclusive flock: LOCK_NB with bounded retries.

    Returns the open handle on success, or None if the lock stayed busy (the
    caller then proceeds UNLOCKED). An observation must never block a decision
    (P4): a contended observations lock degrades to an unlocked append — at
    worst an interleaved line — rather than stalling a gate hook that a user
    is waiting on. Origin 2026-09-14: the decision path may not wait on the
    audit path.
    """
    if not fcntl:
        return None
    try:
        os.makedirs(os.path.dirname(path), exist_ok=True)
        fh = open(path, "w")
    except Exception:
        return None
    deadline = time.time() + timeout
    while True:
        try:
            fcntl.flock(fh, fcntl.LOCK_EX | fcntl.LOCK_NB)
            return fh
        except Exception:
            if time.time() >= deadline:
                try:
                    fh.close()
                except Exception:
                    pass
                return None
            time.sleep(interval)


# Subagent-exempt aggregation (2.36.0, F2 of the 3.0 lab scope, cross-vendor
# signed): worker tool calls are exempt from every gate, and one row per call
# filled the size-bounded log with them, so main-agent evidence rotated out
# first. Per (session, hook, worker type) one interval stays open for
# OBS_AGG_INTERVAL seconds from its first call; its count lives in
# OPEN_INTERVALS_FILE. The OPENING call appends a row (n=1) at once; a later
# call past the interval, or past OBS_AGG_KEYS_CAP open intervals, closes it
# with a row carrying the final n (none when n=1). Rows of one interval share
# an `iid`: readers keep the largest n per iid. Trade-off: the open file is
# changed only under the observations lock (read-modify-atomic-replace), so a
# busy lock or an unreadable open file appends the plain one-call row instead
# — the count stays right, only less compact; no in-place log edits, no wait.
# A crash between a row and the open-file save closes an interval twice (same
# iid, same or larger n) or leaves a correct 1-call opening row.
OBS_AGG_INTERVAL = 600
OBS_AGG_KEYS_CAP = 64


def _aggregable(record):
    return (record.get("decision") == "allow"
            and record.get("via") == "subagent-exempt"
            and record.get("hook") in ("gate", "bash_guard"))


def _interval_row(iv, now):
    return {"v": 2, "hook": iv["hook"], "agent_type": iv["agent_type"],
            "sid": iv["sid"], "decision": "allow", "via": "subagent-exempt",
            "iid": iv["iid"], "n": iv["n"], "first": iv["first"],
            "last": iv["last"], "ts": now}


def _valid_interval(iv):
    num = (int, float)
    return (isinstance(iv, dict) and isinstance(iv.get("iid"), str)
            and isinstance(iv.get("n"), int) and not isinstance(iv.get("n"), bool)
            and iv["n"] >= 1
            and all(isinstance(iv.get(k), num) and not isinstance(iv.get(k), bool)
                    for k in ("first", "last"))
            and all(k in iv for k in ("sid", "hook", "agent_type")))


def _aggregate_locked(sdir, path, record, now):
    """Count one subagent-exempt allow (caller holds the observations lock).
    True when the call is counted — in an appended row or in the saved open
    file; False when the caller must append the plain one-call row; a dict
    of interval fields when the append of this call's OPENING row failed
    after its bytes may already be in the log (an error at flush/close):
    the caller's plain row carries them, so both rows share one iid and
    readers count the call once (2.36.0 diff review round 1)."""
    opath = os.path.join(sdir, OPEN_INTERVALS_FILE)
    try:
        with open(opath) as f:
            ivs = json.load(f)
    except FileNotFoundError:
        ivs = {}
    if not isinstance(ivs, dict) or not all(_valid_interval(v) for v in ivs.values()):
        return False  # unreadable open file: left as is, plain rows from here
    key = "\t".join(str(record.get(k)) for k in ("sid", "hook", "agent_type"))
    keys = sorted(ivs, key=lambda k: ivs[k]["first"])
    close = [k for k in keys if now - ivs[k]["first"] >= OBS_AGG_INTERVAL]
    live = [k for k in keys if k not in close]
    while key not in live and len(live) >= OBS_AGG_KEYS_CAP:
        close.append(live.pop(0))
    rows = [_interval_row(ivs.pop(k), now) for k in close]
    rows = [r for r in rows if r["n"] > 1]  # n=1: its opening row says it all
    opened = key not in ivs
    if opened:
        ivs[key] = {"sid": record.get("sid"), "hook": record.get("hook"),
                    "agent_type": record.get("agent_type"),
                    "iid": os.urandom(6).hex(), "first": now, "last": now, "n": 1}
        rows.append(_interval_row(ivs[key], now))
    else:
        ivs[key]["n"] += 1
        ivs[key]["last"] = now
    if rows:
        try:
            with open(path, "a") as f:
                f.write("".join(json.dumps(r) + "\n" for r in rows))
        except Exception:
            # open file untouched: the next call closes again
            if opened:
                return {k: ivs[key][k] for k in ("iid", "n", "first", "last")}
            return False
    try:
        tmp = opath + ".tmp"
        with open(tmp, "w") as f:
            json.dump(ivs, f)
        os.replace(tmp, opath)
    except Exception:
        return opened  # an opening call is in its row; an increment is not
    return True


def observe(data_dir, record):
    """Best-effort empirical log (e.g. to answer: do hooks fire in subagents?).

    Once observations.jsonl exceeds 200KB it rotates .2 -> .3, .1 -> .2,
    current -> .1 (the oldest generation is dropped), so three prior
    generations survive as P13 audit evidence. Size-bounded (~800KB total,
    four files), best-effort, no duration guarantee: how much time the files
    span depends on how fast hooks write. Origin 2026-10-21 field round 2:
    the 2026-10-19 records were already gone with one prior generation.

    The lock is NON-blocking with bounded retries; a busy lock means the
    append happens unlocked rather than the caller waiting (see _try_lock).

    Subagent-exempt allows of gate.py and bash_guard.py are counted per
    interval instead of one row each (_aggregate_locked), only while the
    lock is held; every other record stays one row per event.
    """
    try:
        sdir = os.path.join(data_dir, "state")
        os.makedirs(sdir, exist_ok=True)
        path = os.path.join(sdir, "observations.jsonl")
        fh = _try_lock(state_file(data_dir, _OBSERVATIONS_LOCK_ID) + ".lock")
        try:
            try:
                if os.path.exists(path) and os.path.getsize(path) > 200_000:
                    for n in (2, 1):
                        if os.path.exists(f"{path}.{n}"):
                            os.replace(f"{path}.{n}", f"{path}.{n + 1}")
                    os.replace(path, path + ".1")
            except Exception:
                pass  # rotation is best-effort; still append the record below
            record["ts"] = round(time.time(), 1)
            if fh is not None and _aggregable(record):
                try:
                    counted = _aggregate_locked(sdir, path, record, record["ts"])
                    if counted is True:
                        return
                    if isinstance(counted, dict):
                        record.update(counted)  # same iid as a row maybe written
                except Exception:
                    pass  # not counted there: the one-call row below counts it
            with open(path, "a") as f:
                f.write(json.dumps(record) + "\n")
        finally:
            if fh is not None:
                try:
                    fcntl.flock(fh, fcntl.LOCK_UN)
                except Exception:
                    pass
                try:
                    fh.close()
                except Exception:
                    pass
    except Exception:
        pass


def code_ext(path, cfg):
    ext = path.rsplit(".", 1)[-1].lower() if "." in os.path.basename(path) else ""
    return ext if ext in cfg["code_extensions"] else None


_TEMP_PREFIXES = None


def _temp_prefixes():
    global _TEMP_PREFIXES
    if _TEMP_PREFIXES is None:
        cands = {tempfile.gettempdir(), "/tmp", "/var/tmp"}
        _TEMP_PREFIXES = {os.path.realpath(c).rstrip("/") + "/" for c in cands if c}
    return _TEMP_PREFIXES


def canonical(path, cwd=""):
    """Resolve to one physical identity: cwd-join relative paths, realpath the rest."""
    try:
        p = path.replace("\\", "/")
        if not os.path.isabs(p):
            p = os.path.join(cwd or "/", p)
        return os.path.realpath(p)
    except Exception:
        return path


_PROJECT_ROOTS = {}  # cwd -> resolved project root (or None); per hook process


def _project_root(cwd):
    """The active project's root: the git toplevel of `cwd` (bounded 2 s
    probe), else `cwd` itself when git fails, is absent or times out. None
    when there is no usable cwd — the caller then keeps the temp exemption
    (uncertainty fails open, P4). Cached per process: one probe per hook."""
    if cwd in _PROJECT_ROOTS:
        return _PROJECT_ROOTS[cwd]
    root = None
    try:
        if cwd and os.path.isabs(cwd) and os.path.isdir(cwd):
            root = os.path.realpath(cwd)
            try:
                # The probe asks about cwd, so an inherited GIT_DIR /
                # GIT_WORK_TREE must not answer for some other repository.
                env = {k: v for k, v in os.environ.items()
                       if k not in ("GIT_DIR", "GIT_WORK_TREE")}
                p = subprocess.run(
                    ["git", "-C", cwd, "rev-parse", "--show-toplevel"],
                    capture_output=True, text=True, timeout=2,
                    stdin=subprocess.DEVNULL, env=env)
                top = p.stdout.strip()
                if p.returncode == 0 and top and os.path.isabs(top):
                    root = os.path.realpath(top)
            except Exception:
                pass  # git absent / timed out: the cwd itself is the project
    except Exception:
        root = None
    _PROJECT_ROOTS[cwd] = root
    return root


def _temp_exempt(cpath, cwd):
    """A resolved path under a temp prefix is exempt ONLY when it lies outside
    the active project. Origin 2026-10-08 cold-loop D1: any repository under
    /tmp was ungated, CI workspaces included; the exemption exists for the
    session scratchpad, which sits outside the project. A project root that
    IS a temp dir the path is under, or an ancestor of one (cwd=/tmp,
    cwd=/), is not a project boundary — the exemption then stands as
    before."""
    probe = cpath.rstrip("/") + "/"
    prefixes = _temp_prefixes()
    hit = [pre for pre in prefixes if probe.startswith(pre)]
    if not hit:
        return False
    root = _project_root(cwd)
    if not root:
        return True
    root_s = root.rstrip("/") + "/"
    if any(pre.startswith(root_s) for pre in hit):
        return True
    return not probe.startswith(root_s)


def non_code_reason(path, cfg, cwd=""):
    """Why `path` is not project code, or None when it is. Precedence:
    "temp-exempt" (resolves under a temp dir outside the project) →
    "metadata-exempt" (an exempt directory component) → "non-code" (no
    path, or an extension not in code_extensions). gate.py records the
    reason as `via` (2.34.0; debate-5 C2)."""
    if not path:
        return "non-code"
    cpath = canonical(path, cwd)
    # temp locations: exempt by resolved PREFIX only (not substring), and
    # only outside the active project (_temp_exempt)
    if _temp_exempt(cpath, cwd):
        return "temp-exempt"
    # metadata dirs: exempt by exact path component
    parts = set(cpath.split("/"))
    if parts & set(cfg["exempt_dir_components"]):
        return "metadata-exempt"
    return None if code_ext(cpath, cfg) is not None else "non-code"


def is_code_file(path, cfg, cwd=""):
    return non_code_reason(path, cfg, cwd) is None


class state_lock:
    """Advisory per-session lock so concurrent hook processes can't race the
    read-check-write of the counter (undercount).

    BOUNDED: LOCK_NB with retries for at most LOCK_WAIT seconds (origin
    2026-10-08 cold-loop D10: a blocking flock let one stuck holder turn
    every later call into a host-side hook timeout). When the lock is not
    taken, `.acquired` is False and `.error` says why; the caller must then
    ALLOW WITHOUT touching state — no unlocked read/check/write. Without
    fcntl (non-POSIX) there is no lock to take: `.acquired` stays True and
    callers proceed as before."""

    LOCK_WAIT = 2.0

    def __init__(self, data_dir, session_id):
        self.path = state_file(data_dir, session_id) + ".lock"
        self.fh = None
        self.acquired = False
        self.error = None

    def __enter__(self):
        if not fcntl:
            self.acquired = True
            return self
        try:
            os.makedirs(os.path.dirname(self.path), exist_ok=True)
            self.fh = open(self.path, "w")
        except Exception as e:
            self.fh, self.error = None, _err_name(e)
            return self
        deadline = time.monotonic() + self.LOCK_WAIT
        while True:
            try:
                fcntl.flock(self.fh, fcntl.LOCK_EX | fcntl.LOCK_NB)
                self.acquired = True
                return self
            except BlockingIOError:
                if time.monotonic() < deadline:
                    time.sleep(0.05)
                    continue
                self.error = "lock busy"
            except Exception as e:
                self.error = _err_name(e)
            try:
                self.fh.close()
            except Exception:
                pass
            self.fh = None
            return self

    def __exit__(self, *exc):
        try:
            if self.fh:
                fcntl.flock(self.fh, fcntl.LOCK_UN)
                self.fh.close()
                self.fh = None
        except Exception:
            pass
        return False


# Live host processes (3.1.0): one small file per Claude Code process,
# <data>/instances/<boot>-<pidns>-<pid>-<start>.json, naming the session that
# process has open. Origin: field rounds 4 and 5 (at least six cases of one
# session live in two terminals). The file name is the identity: only records
# of this boot and this pid namespace can be checked against /proc; any other
# record is neither live nor dead here and leaves by age alone.
_PROC = "/proc"
HOST_COMM = "claude"  # the CLI's process name (measured on 2.1.358)
HOST_WALK_LEVELS = 8
INSTANCE_SCAN_CAP = 300
INSTANCE_FOREIGN_DAYS = 7  # = prune_state's max_age_days
INSTANCE_WARNED_CAP = 32  # sessions, and keys per session, in one `warned`
_INSTANCE_FILE = re.compile(r"(([0-9a-f]{32}-\d+)-(\d+)-(\d+))\.json(?:\.tmp)?")


def _proc_stat(pid):
    """(comm, state, ppid, start time) of `pid`; raises when unreadable."""
    with open(f"{_PROC}/{pid}/stat", "rb") as f:
        head, _, tail = f.read().rpartition(b")")  # comm may hold spaces or ")"
    fields = tail.split()
    return (head.partition(b"(")[2].decode("utf-8", "replace"),
            fields[0].decode(), int(fields[1]), int(fields[19]))


def host_instance():
    """The key of the Claude Code process running this hook — its nearest
    ancestor named HOST_COMM — or None when any part cannot be read."""
    try:
        with open(f"{_PROC}/sys/kernel/random/boot_id") as f:
            boot = f.read().strip().replace("-", "")
        pidns = re.sub(r"\D", "", os.readlink(f"{_PROC}/self/ns/pid"))
        pid = os.getppid()
        for _ in range(HOST_WALK_LEVELS):
            comm, _state, ppid, start = _proc_stat(pid)
            if comm == HOST_COMM:
                key = f"{boot}-{pidns}-{pid}-{start}"
                return key if _INSTANCE_FILE.fullmatch(key + ".json") else None
            pid = ppid
    except Exception:
        pass
    return None


def _instance_live(pid, start):
    """True / False = verified against /proc; None = cannot tell. A zombie
    keeps its pid and start time but runs nothing: not live."""
    try:
        _comm, state, _ppid, now_start = _proc_stat(pid)
    except (FileNotFoundError, ProcessLookupError):
        return False
    except Exception:
        return None
    return now_start == int(start) and state not in ("Z", "X", "x")


def _read_instance(path):
    """The record; {} when there is none; None when one exists but cannot be
    read or parsed (what it said is unknown, not empty)."""
    try:
        with open(path) as f:
            rec = json.load(f)
        return rec if isinstance(rec, dict) else None
    except FileNotFoundError:
        # a dangling symlink raises this too: the entry exists, its content is unknown
        try:
            return None if os.path.lexists(path) else {}
        except Exception:
            return None
    except Exception:
        return None


def _live_instances(idir, own_key, now):
    """[(key, record)] of the OTHER verified-live processes, pruning on the
    way: a dead process's file at once, one that cannot be checked here only
    past INSTANCE_FOREIGN_DAYS, a live one never. A live process's record that
    cannot be read is skipped and kept. Bounded; stops silently."""
    live = []
    try:
        host = own_key.rsplit("-", 2)[0]
        found = [m for m in map(_INSTANCE_FILE.fullmatch, os.listdir(idir))
                 if m and m.group(1) != own_key]
        found.sort(key=lambda m: m.group(2) != host)  # checkable records first
        for m in found[:INSTANCE_SCAN_CAP]:
            path = os.path.join(idir, m.group(0))
            if m.group(2) == host:
                alive = _instance_live(m.group(3), m.group(4))
                rec = _read_instance(path) if alive and path.endswith(".json") else None
                if rec is not None:
                    live.append((m.group(1), rec))
                dead = alive is False
            else:
                dead = os.path.getmtime(path) < now - INSTANCE_FOREIGN_DAYS * 86400
            if dead:
                os.unlink(path)
    except Exception:
        pass
    return live


def track_instance(root, data_dir, payload, detect=False):
    """Record that this host process has the payload's session open; with
    `detect`, return the minutes since ANOTHER live process on this machine
    recorded the same session, once per (this process, that process, session)
    — else None. Main agent on Claude Code only.

    `warned` ({session: [other keys]}, the oldest past INSTANCE_WARNED_CAP
    dropped) lives in this process's own file, not the session state: a third
    process resuming the session must still be told. It outlives a switch to
    another session and back. When this process's own record exists but cannot
    be read, who was told is unknown: nothing is said and the file is left as
    it is — rewriting it would forget the history and repeat warnings. One lock
    covers the directory; when it is busy nothing is read or written and the
    next prompt tries again. A warning whose record did not land is not given
    (it would repeat every prompt). Never raises (P4)."""
    try:
        sid = payload.get("session_id")
        if not isinstance(sid, str) or not sid or is_subagent(payload) or on_codex_host(root, data_dir):
            return None
        key = host_instance()
        if not key:
            return None
        idir = os.path.join(data_dir, "instances")
        lock = _try_lock(os.path.join(idir, ".lock"))
        if lock is None:
            return None
        with lock:  # closing the handle releases the flock
            now = time.time()
            path = os.path.join(idir, key + ".json")
            own = _read_instance(path)
            if own is None:
                return None
            warned = own.get("warned", {})
            if isinstance(warned, list):  # the shape of an unreleased 3.1.0 build
                warned = {}
            told = warned.get(sid, [])
            seen = [(rec["last_seen"], other)
                    for other, rec in (_live_instances(idir, key, now) if detect else ())
                    if rec.get("session_id") == sid and other not in told
                    and isinstance(rec.get("last_seen"), (int, float))]
            last, other = max(seen, default=(None, None))
            minutes = None
            if other:
                minutes = max(int((now - last) // 60), 0)
                warned.pop(sid, None)  # re-added last: the newest session
                warned[sid] = (told + [other])[-INSTANCE_WARNED_CAP:]
                warned = dict(list(warned.items())[-INSTANCE_WARNED_CAP:])
            with open(path + ".tmp", "w") as f:
                json.dump({"session_id": sid, "last_seen": now, "warned": warned}, f)
            os.replace(path + ".tmp", path)
            return minutes
    except Exception:
        return None


def allow(additional_context=None):
    # Never emit a permission decision here: the host's own permission flow must still run. *[origin: cold-loop cycle 3 — allow-with-note auto-approved edits in default permission mode; measured 2026-10-08]*
    if additional_context:
        print(json.dumps({
            "hookSpecificOutput": {
                "hookEventName": "PreToolUse",
                "additionalContext": additional_context,
            }
        }))
    sys.exit(0)


def emit_context(event, additional_context):
    """Print `additional_context` as the hookSpecificOutput of `event`
    (PostToolUse, UserPromptSubmit) and exit 0. A note only: never a
    permission decision, never a block."""
    if additional_context:
        print(json.dumps({
            "hookSpecificOutput": {
                "hookEventName": event,
                "additionalContext": additional_context,
            }
        }))
    sys.exit(0)


def deny(reason):
    print(json.dumps({
        "hookSpecificOutput": {
            "hookEventName": "PreToolUse",
            "permissionDecision": "deny",
            "permissionDecisionReason": reason,
        }
    }))
    sys.exit(0)
