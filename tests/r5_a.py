"""3.1.0 U4: the live-elsewhere warning — the same session open in another
Claude Code process on this machine (hjw_common.track_instance, emitted by
turn_reset.py, recorded by session_brief.py too). Wired into
tests/test_hooks.py main(); standalone:
cd tests && python3 -c "import r5_a as m; m.run_section()"

The host processes are real: a shell started under the name `claude` runs the
hook as its child, so the identity is read from /proc exactly as in the field
(no identity knob in the shipped code). The warning text is spelled out here,
not imported: it is a byte-exact contract.
"""
import contextlib
import io
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import threading
import time

import test_hooks as T
from hjw_common import state_file

WARNING = (
    "[haejwo] this session also appears live in another host process (last "
    "seen {} min ago): it may still be running workers or waiting on the same "
    "question — check before restarting workers or deciding for it. A warning "
    "only; nothing is coordinated.")
SID = "sess-R5"
DAY = 86400


class Host:
    """A live process named `claude` that runs hooks as its children."""

    def __init__(self, tmp):
        link = os.path.join(tmp, "claude")
        if not os.path.lexists(link):
            os.symlink(shutil.which("bash"), link)
        env = dict(os.environ)
        env.pop("HAEJWO_GATE", None)
        self.p = subprocess.Popen([link, "--norc", "-s"], stdin=subprocess.PIPE,
                                  stdout=subprocess.PIPE, text=True, env=env)

    def hook(self, script, payload, data, root=None, env=""):
        """(rc, raw stdout) of one hook run; `env` is a `NAME=value` prefix."""
        args = [os.path.join(T.SCRIPTS, script), root or T.PLUGIN, data]
        self.p.stdin.write(
            "{} python3 '{}' '{}' '{}' <<'HJW_EOF'\n{}\nHJW_EOF\n".format(
                env, *args, json.dumps(payload)) + "printf '@@rc=%s\\n' $?\n")
        self.p.stdin.flush()
        out = ""
        while True:
            line = self.p.stdout.readline()
            if not line:
                return None, out
            head, mark, rc = line.partition("@@rc=")
            out += head
            if mark:
                return int(rc), out

    def prompt(self, data, sid=SID, env="", **extra):
        return self.hook("turn_reset.py", _payload(sid, **extra), data, env=env)

    def key(self):
        """The file-name stem the hooks must use for this process."""
        with open("/proc/sys/kernel/random/boot_id") as f:
            boot = f.read().strip().replace("-", "")
        ns = re.sub(r"\D", "", os.readlink("/proc/self/ns/pid"))
        with open(f"/proc/{self.p.pid}/stat") as f:
            start = f.read().rpartition(")")[2].split()[19]
        return f"{boot}-{ns}-{self.p.pid}-{start}"

    def close(self, reap=True):
        if self.p.returncode is None:
            self.p.kill()
            if reap:
                self.p.wait()


def _payload(sid=SID, event="UserPromptSubmit", **extra):
    return dict({"session_id": sid, "prompt_id": "p1", "hook_event_name": event}, **extra)


def _start(**extra):
    return _payload(event="SessionStart", **dict({"source": "resume"}, **extra))


def _warning(raw):
    """The minutes of the exact warning JSON; None for silence; else the raw."""
    if raw == "":
        return None
    try:
        out = json.loads(raw)
        text = out["hookSpecificOutput"]["additionalContext"]
        n = int(re.search(r"last seen (\d+) min ago", text).group(1))
        if out == {"hookSpecificOutput": {"hookEventName": "UserPromptSubmit",
                                          "additionalContext": WARNING.format(n)}}:
            return n
    except Exception:
        pass
    return raw


def _path(data, key):
    return os.path.join(data, "instances", key + ".json")


def _record(data, key, sid=SID, age_s=0.0, warned=None):
    path = _path(data, key)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    seen = time.time() - age_s
    with open(path, "w") as f:
        json.dump({"session_id": sid, "last_seen": seen, "warned": warned or {}}, f)
    os.utime(path, (seen, seen))
    return path


def _names(data):
    try:
        return sorted(n for n in os.listdir(os.path.join(data, "instances"))
                      if n != ".lock")
    except FileNotFoundError:
        return []


def _reset_done(data, sid=SID):
    try:
        with open(state_file(data, sid)) as f:
            st = json.load(f)
        return st.get("prompt_id") == "p1" and st.get("files") == []
    except Exception:
        return False


def _main_in_process(mod, payload, data, root=None):
    """(exit code, stdout) of a hook's main(), for tests that patch functions."""
    buf = io.StringIO()
    argv, stdin, mask = sys.argv, sys.stdin, os.umask(0o022)
    sys.argv, sys.stdin = ["hook", root or T.PLUGIN, data], io.StringIO(json.dumps(payload))
    code = "returned"
    try:
        with contextlib.redirect_stdout(buf):
            mod.main()
    except SystemExit as e:
        code = e.code
    finally:
        sys.argv, sys.stdin = argv, stdin
        os.umask(mask)
    return code, buf.getvalue()


def run_section():
    print("== 3.1.0 U4: session live in another host process ==")
    if not os.path.exists("/proc/self/stat") or not shutil.which("bash"):
        print("  skipped (no /proc or bash) U4 live-process fixtures")
        return
    import hjw_common as H
    import session_brief
    import turn_reset

    check = T.check
    tmp = tempfile.mkdtemp(prefix="hjw-r5a-")
    hosts, n = [], [0]

    def fresh(sub=""):
        n[0] += 1
        d = os.path.join(tmp, f"d{n[0]}", sub)
        os.makedirs(d)
        return d

    def host():
        hosts.append(Host(tmp))
        return hosts[-1]

    try:
        a, b, c = host(), host(), host()

        # (a) one process alone
        d = fresh()
        got = [a.hook("session_brief.py", _start(), d)[0], a.prompt(d), a.prompt(d)]
        check("U4 (a) one process alone: no context, reset done",
              got == [0, (0, ""), (0, "")] and _reset_done(d), str(got))
        with open(_path(d, a.key())) as f:
            rec = json.load(f)
        check("U4 (a) one record, named by boot id, pid namespace, pid and start time",
              _names(d) == [a.key() + ".json"] and rec["session_id"] == SID
              and rec["warned"] == {} and abs(time.time() - rec["last_seen"]) < 60,
              str((_names(d), rec)))
        modes = [os.stat(p).st_mode & 0o077
                 for p in (_path(d, a.key()), os.path.join(d, "instances"))]
        check("U4 record and directory are per-user", modes == [0, 0], str(modes))

        # (b) a second live process on the same session
        started = b.hook("session_brief.py", _start(), d)
        check("U4 (b) SessionStart never carries the warning",
              started[0] == 0 and "also appears live" not in started[1], started[1][-200:])
        first, second = b.prompt(d), b.prompt(d)
        check("U4 (b) second live process: exactly one warning, the next prompt none",
              first[0] == 0 and _warning(first[1]) == 0 and second == (0, ""),
              str((first, second)))
        b.hook("session_brief.py", _start(source="compact"), d)
        check("U4 (b) a compact of the same session does not re-arm the warning",
              b.prompt(d) == (0, ""))
        back = a.prompt(d), a.prompt(d)
        check("U4 (b) the first process is told once too (its own pair)",
              _warning(back[0][1]) == 0 and back[1] == (0, ""), str(back))
        text = WARNING.format(99999)
        check("U4 warning <= 300 chars at a 5-digit age", len(text) <= 300, len(text))

        # (e) replacement receiver: B gone, C resumes while A lives
        b.close()
        third = c.prompt(d), c.prompt(d)
        check("U4 (e) a third process is warned although B already was",
              _warning(third[0][1]) == 0 and third[1] == (0, ""), str(third))
        check("U4 (e) B's record is pruned, the live ones stay",
              _names(d) == sorted([a.key() + ".json", c.key() + ".json"]), str(_names(d)))

        # (c) another session; and the history survives a session change
        d = fresh()
        a.prompt(d, sid="sess-other")
        check("U4 (c) the other process has another session: none",
              c.prompt(d) == (0, "") and len(_names(d)) == 2)
        a.prompt(d)
        w1 = c.prompt(d)
        c.prompt(d, sid="sess-third")
        w2 = c.prompt(d)
        a.prompt(d, sid="sess-third")
        w3 = c.prompt(d, sid="sess-third"), c.prompt(d, sid="sess-third")
        a.prompt(d)
        w4 = c.prompt(d)
        check("U4 (c) told about A in S, away to T and back to S: not told again",
              _warning(w1[1]) == 0 and w2 == (0, "") and w4 == (0, ""), str((w1, w2, w4)))
        check("U4 (c) the same pair in another session is its own warning, once",
              _warning(w3[0][1]) == 0 and w3[1] == (0, ""), str(w3))

        cap = H.INSTANCE_WARNED_CAP
        d = fresh()
        _record(d, a.key())
        _record(d, c.key(), warned=dict({SID: [f"k{i}" for i in range(cap)]},
                                        **{f"s{i}": ["k"] for i in range(cap)}))
        got = c.prompt(d)
        with open(_path(d, c.key())) as f:
            hist = json.load(f)["warned"]
        check(f"U4 (c) the history is bounded ({cap} sessions, {cap} keys), oldest dropped",
              _warning(got[1]) == 0 and len(hist) == cap and "s0" not in hist
              and hist[SID] == [f"k{i}" for i in range(1, cap)] + [a.key()], str((got, hist)))
        d = fresh()
        _record(d, a.key())
        _record(d, c.key(), warned=["k"])
        got = c.prompt(d), c.prompt(d)
        check("U4 (c) an old list-shaped `warned` loads as empty history: told once",
              _warning(got[0][1]) == 0 and got[1] == (0, ""), str(got))

        # (d) other process dead, or its pid reused (start time differs)
        d = fresh()
        z = host()
        z.prompt(d)
        zkey = z.key()
        z.close(reap=False)
        for _ in range(100):  # killed, not yet reaped
            with open(f"/proc/{z.p.pid}/stat") as f:
                zombie = f.read().rpartition(")")[2].split()[0] == "Z"
            if zombie:
                break
            time.sleep(0.02)
        got = c.prompt(d)
        check("U4 (d) a zombie is not live: none, record pruned",
              zombie and got == (0, "") and zkey + ".json" not in _names(d), str(got))
        z.p.wait()
        _record(d, zkey)
        stem, start = a.key().rsplit("-", 1)
        reused = f"{stem}-{int(start) + 1}"
        _record(d, reused)
        got = c.prompt(d)
        check("U4 (d) pid gone / start time differs: none, both records pruned",
              got == (0, "") and _names(d) == [c.key() + ".json"], str((got, _names(d))))

        # (f) a record this machine state cannot check
        d = fresh()
        boot, ns, pid, start = a.key().split("-")
        foreign = [f"{'0' * 32}-{ns}-{pid}-{start}", f"{boot}-1-{pid}-{start}"]
        for key in foreign:
            _record(d, key, age_s=6 * DAY)
        got = c.prompt(d)
        check("U4 (f) another boot id / pid namespace: ignored and kept under 7 days",
              got == (0, "") and all(k + ".json" in _names(d) for k in foreign), str(got))
        for key in foreign:
            _record(d, key, age_s=8 * DAY)
        got = c.prompt(d)
        check("U4 (f) the same records past 7 days: removed, still no warning",
              got == (0, "") and _names(d) == [c.key() + ".json"], str((got, _names(d))))

        # (g) age never retires a verified process
        d = fresh()
        path = _record(d, a.key(), age_s=10 * DAY)
        got = c.prompt(d)
        check("U4 (g) a live record older than 7 days: kept and still warns",
              _warning(got[1]) == 10 * 1440 and os.path.exists(path), str(got))

        # (h) subagent payloads
        d = fresh()
        _record(d, a.key())
        got = [c.prompt(d, agent_id="a1", agent_type="w"),
               c.hook("session_brief.py", _start(agent_id="a1", agent_type="w"), d)[0]]
        check("U4 (h) subagent payload: nothing written, nothing emitted",
              got == [(0, ""), 0] and _names(d) == [a.key() + ".json"], str(got))

        # (i) no identity -> silent, the reset still happens
        saved = (H._PROC, H.host_instance)
        for label, proc, inst in (("no /proc", os.path.join(tmp, "none"), saved[1]),
                                  ("identity None", saved[0], lambda: None)):
            d = fresh()
            _record(d, a.key())
            try:
                H._PROC, H.host_instance = proc, inst
                got = _main_in_process(turn_reset, _payload(), d)
            finally:
                H._PROC, H.host_instance = saved
            check(f"U4 (i) {label}: silent, reset performed, nothing written",
                  got == (0, "") and _reset_done(d) and _names(d) == [a.key() + ".json"],
                  str(got))

        # (j) Codex host
        d = fresh(".codex/data")
        _record(d, a.key())
        got = [c.prompt(d), c.hook("session_brief.py", _start(), d)[0]]
        check("U4 (j) Codex host: nothing written, nothing emitted",
              got == [(0, ""), 0] and _names(d) == [a.key() + ".json"], str(got))

        # the off switches of post_bash.py's notes: silent, still recorded, and
        # the pair is not spent — the warning comes once the switch is back
        for label, env, cfg in (
                ("HAEJWO_GATE=off", "HAEJWO_GATE=off", None),
                ("gate.enabled=false", "", '{"gate": {"enabled": false}}'),
                ("malformed config", "", "{")):
            d = fresh()
            _record(d, a.key())
            cfg_path = os.path.join(d, "config.json")
            if cfg:
                with open(cfg_path, "w") as f:
                    f.write(cfg)
            got = c.prompt(d, env=env)
            recorded = c.key() + ".json" in _names(d)
            if cfg:
                os.unlink(cfg_path)
            after = c.prompt(d)
            check(f"U4 {label}: second live process -> no warning, reset performed, still "
                  "recorded; warned once switched back",
                  got == (0, "") and _reset_done(d) and recorded
                  and _warning(after[1]) == 0, str((got, recorded, after)))

        # (k) the rules injection is untouched by the bookkeeping
        def boom(*_a, **_k):
            raise RuntimeError("injected")

        real = session_brief.track_instance
        d = fresh()
        try:
            session_brief.track_instance = lambda *_a, **_k: None
            without = _main_in_process(session_brief, _start(), d)
            session_brief.track_instance = boom
            raising = _main_in_process(session_brief, _start(), d)
        finally:
            session_brief.track_instance = real
        with_ = c.hook("session_brief.py", _start(), d)
        blocked = fresh()
        with open(os.path.join(blocked, "instances"), "w"):
            pass  # the directory's name is taken: every write fails
        failing = c.hook("session_brief.py", _start(), blocked)
        check("U4 (k) SessionStart output byte-identical: without, with, raising and "
              "failing bookkeeping",
              without[0] == 0 and len(without[1]) > 1000 and _names(d) == [c.key() + ".json"]
              and without == with_ == raising == failing, str([x[0] for x in (
                  without, with_, raising, failing)]))
        got = c.prompt(blocked)
        check("U4 fail open: unwritable instances path -> silent, reset performed",
              got == (0, "") and _reset_done(blocked), str(got))

        # a record that exists but cannot be read is unknown, not absent
        def junk(path):
            with open(path, "w") as f:
                f.write('{"session_id": "')

        def loop(path):  # open() fails (ELOOP) for root too; os.replace would not
            os.unlink(path)
            os.symlink(path, path)

        def dangling(path):  # open() raises FileNotFoundError although the entry exists
            os.unlink(path)
            os.symlink(path + ".gone", path)

        def denied(path):
            os.chmod(path, 0)

        for label, spoil in (("invalid JSON", junk), ("unreadable (symlink loop)", loop),
                             ("unreadable (dangling symlink)", dangling),
                             ("unreadable (mode 000)", denied)):
            if spoil is denied and os.geteuid() == 0:
                print("  skipped (root) U4 mode-000 record: root reads it anyway")
                continue
            d = fresh()
            a.prompt(d)
            first = c.prompt(d)
            own, kept = _path(d, c.key()), os.path.join(d, "kept")
            shutil.copy(own, kept)
            spoil(own)
            before = os.lstat(own)
            got = [c.prompt(d), c.hook("session_brief.py", _start(), d)[0], c.prompt(d)]
            now = os.lstat(own)
            check(f"U4 own record {label}: no warning, reset performed, file left as it is",
                  _warning(first[1]) == 0 and got == [(0, ""), 0, (0, "")]
                  and _reset_done(d) and (now.st_ino, now.st_mtime_ns, now.st_mode)
                  == (before.st_ino, before.st_mtime_ns, before.st_mode), str((first, got)))
            os.replace(kept, own)
            got = c.prompt(d)
            check(f"U4 own record {label}: readable again -> the history holds, no repeat",
                  got == (0, ""), str(got))
            d = fresh()
            spoil(_record(d, a.key()))
            got = c.prompt(d)
            check(f"U4 the other live process's record {label}: no warning, not pruned",
                  got == (0, "") and _names(d) == sorted([a.key() + ".json", c.key() + ".json"]),
                  str((got, _names(d))))

        # locking and persistence
        d = fresh()
        _record(d, a.key())
        held = H._try_lock(os.path.join(d, "instances", ".lock"))
        got = c.prompt(d)
        held.close()
        after = c.prompt(d)
        check("U4 busy lock: silent, nothing written, reset performed; the next prompt warns",
              got == (0, "") and _reset_done(d) and _warning(after[1]) == 0,
              str((got, after)))
        d = fresh()
        _record(d, a.key())
        os.makedirs(_path(d, c.key()) + ".tmp")  # own record cannot be written
        got = c.prompt(d)
        check("U4 a warning whose record did not land is not given (it would repeat)",
              got == (0, "") and _reset_done(d), str(got))

        d = fresh()
        for h in (a, c):
            h.hook("session_brief.py", _start(), d)
        told = {0: [], 1: []}

        def rounds(i, h):
            for _ in range(4):
                told[i].append(_warning(h.prompt(d)[1]))
        threads = [threading.Thread(target=rounds, args=(i, h)) for i, h in enumerate((a, c))]
        for t in threads:
            t.start()
        for t in threads:
            t.join()
        check("U4 concurrent prompts in two processes: each is told exactly once",
              all(sorted(v, key=str) == [0, None, None, None] for v in told.values()), str(told))
    finally:
        for h in hosts:
            h.close()
            for pipe in (h.p.stdin, h.p.stdout):
                with contextlib.suppress(OSError):
                    pipe.close()
        shutil.rmtree(tmp, ignore_errors=True)
