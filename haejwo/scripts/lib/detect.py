#!/usr/bin/env python3
"""Post-run change detection and the artifact guard for haejwo's two reviewer runners.

  snapshot  <workdir> <outfile> [artifact...]   file-backed BEFORE/AFTER state
  compare   <before.json> <after.json>          the verdict + coverage flags
  artifacts [--dir] <cwd> <path>...             refuse artifacts inside the repo (2.21)
  receipt   <reply> <repo> <base> <before.json> [counts] prepend the review receipt to the reply (3.0.0)

Scope: HEAD, tracked status AND per-path fingerprints, `git diff`/`--cached` digests, untracked CONTENTS
(sorted, first 2000; presence for all); the entrypoint's artifacts are excluded. NOT covered: global/user
config, ignored files, anything outside the repo; concurrent writers are not distinguished. A git, HEAD or
structural error exits non-zero (never "nothing changed"); an unreadable FILE is recorded, counted and
disclosed, and one unreadable before and after compares equal. `artifacts` exits 0 when every path lies outside
the worktree of <cwd> and its git dirs (lexically and resolved), else 2 with one line; other worktrees and a
hostile concurrent replacement are not covered.
*[origin: `-o` naming a tracked file was truncated silently — change detection excludes artifacts BY DESIGN]*
"""
import hashlib
import json
import os
import stat
import subprocess
import sys
import tempfile

# LC_ALL=C: the unborn check matches git's diagnostics. *[origin: cold-loop 2 B1 — an inherited GIT_DIR aimed detection elsewhere]*
GIT_ENV = dict((k, v) for k, v in os.environ.items() if k not in ("GIT_DIR", "GIT_WORK_TREE", "GIT_INDEX_FILE"))
GIT_ENV.update(LC_ALL="C", LANG="C")


def cmd_snapshot(argv):
    workdir, outfile = argv[0], argv[1]
    artifacts = [p for p in argv[2:] if p]

    def git(*args):
        # *[origin: `git status` may refresh the reviewed repo's .git/index — an indirect write and lock contention]*
        r = subprocess.run(["git", "--no-optional-locks", "-C", workdir] + list(args), capture_output=True, env=GIT_ENV)
        if r.returncode != 0:
            detail = r.stderr.decode("utf-8", "replace").strip() or ("rc=%d" % r.returncode)
            raise RuntimeError("git %s: %s" % (" ".join(args), detail))
        return r.stdout

    def dec(b):
        return b.decode("utf-8", "surrogateescape")

    state = {"unreadable": 0}

    def fingerprint(path_abs):
        try:
            if os.path.islink(path_abs):
                return "link:" + hashlib.sha1(
                    os.readlink(path_abs).encode("utf-8", "surrogateescape")).hexdigest()
            h = hashlib.sha1()
            with open(path_abs, "rb") as f:
                for chunk in iter(lambda: f.read(1 << 20), b""):
                    h.update(chunk)
            return h.hexdigest()
        except Exception:
            state["unreadable"] += 1
            return "unreadable"

    try:
        # Paths are repo-ROOT relative (the runner may run from a subdir); strip ONLY git's trailing newline.
        root = dec(git("rev-parse", "--show-toplevel"))
        if root.endswith("\n"):
            root = root[:-1]
        workdir = root
        root_real = os.path.realpath(root)

        excluded = set(os.path.realpath(p) for p in artifacts)
        rel_excludes = []
        for p in sorted(excluded):
            rel = os.path.relpath(p, root_real)
            if rel != ".." and not rel.startswith(".." + os.sep):
                rel_excludes.append(rel)

        def is_excluded(rel):
            return os.path.realpath(os.path.join(root_real, rel)) in excluded

        try:
            head = dec(git("rev-parse", "--verify", "HEAD")).strip()
        except RuntimeError as exc:
            # Unborn only when git says so AND HEAD is a symref (a broken ref prints the same message).
            if not any(m in str(exc) for m in
                       ("unknown revision", "ambiguous argument 'HEAD'", "Needed a single revision")):
                raise
            git("symbolic-ref", "-q", "HEAD")
            head = "unborn"

        # --untracked-files=all: a collapsed `newdir/` would hide which files appeared and defeat exclusion.
        status_raw = git("status", "--porcelain=v1", "-z", "--untracked-files=all")
        # Artifacts excluded by pathspec: a reply written over a TRACKED path would otherwise self-trip the gate.
        pathspec = []
        if rel_excludes:
            pathspec = ["--", "."] + [":(exclude,literal)%s" % r for r in rel_excludes]
        diff_sha = hashlib.sha1(git(*(["diff"] + pathspec))).hexdigest()
        cached_sha = hashlib.sha1(git(*(["diff", "--cached"] + pathspec))).hexdigest()
        others_raw = git("ls-files", "--others", "--exclude-standard", "-z")

        entries = [e for e in status_raw.split(b"\0") if e]
        paths = {}
        i = 0
        while i < len(entries):
            e = dec(entries[i])
            xy, path = e[:2], e[3:]
            i += 1
            origin = None
            if xy and ("R" in xy or "C" in xy) and i < len(entries):
                origin = dec(entries[i])
                i += 1
            for p in (path, origin):
                if not p or is_excluded(p):
                    continue
                if xy == "??":
                    # presence only; contents live in the capped untracked map
                    paths[p] = [xy, None]
                elif "D" in xy:
                    paths[p] = [xy, "deleted"]
                else:
                    paths[p] = [xy, fingerprint(os.path.join(root_real, p))]

        others = sorted(set(dec(p) for p in others_raw.split(b"\0") if p))
        others = [p for p in others if not is_excluded(p)]
        truncated = len(others) > 2000
        if truncated:
            others = others[:2000]
        untracked = dict((p, fingerprint(os.path.join(root_real, p))) for p in others)

        # Across tracked AND untracked: "opaque files" is a different limitation from "the list was cut".
        coverage = {"truncated": truncated, "unreadable": state["unreadable"]}

        snap = {"head": head, "paths": paths, "untracked": untracked,
                "diff": diff_sha, "cached": cached_sha, "coverage": coverage}
        os.makedirs(os.path.dirname(os.path.abspath(outfile)), exist_ok=True)
        with open(outfile, "w", encoding="ascii") as f:
            json.dump(snap, f, ensure_ascii=True)
    except Exception as exc:
        sys.stderr.write("change detection: %s\n" % exc)
        sys.exit(1)


REQUIRED = ("head", "paths", "untracked", "diff", "cached", "coverage")


def cmd_compare(argv):
    def load(path):
        with open(path, encoding="ascii") as f:
            snap = json.load(f)
        if not isinstance(snap, dict):
            raise ValueError("snapshot is not an object: %s" % path)
        for key in REQUIRED:
            if key not in snap:
                raise KeyError("%s missing %r" % (path, key))
        if not isinstance(snap["coverage"], dict):
            raise ValueError("%s: coverage is not an object" % path)
        return snap

    try:
        before, after = load(argv[0]), load(argv[1])
    except Exception as exc:
        sys.stderr.write("change detection: unreadable snapshot: %s\n" % exc)
        sys.exit(2)

    def esc(path):
        # Keep the failure message ONE line: repr only paths carrying line-breaking characters.
        if any(ch in path for ch in "\n\r\t") or any(ord(ch) < 32 for ch in path):
            return repr(path)
        return path

    items = []
    if before["head"] != after["head"]:
        items.append("HEAD %s→%s" % (before["head"][:7], after["head"][:7]))

    for key in ("paths", "untracked"):
        b, a = before[key], after[key]
        if not isinstance(b, dict) or not isinstance(a, dict):
            sys.stderr.write("change detection: malformed %s map\n" % key)
            sys.exit(2)
        for p in sorted(set(b) | set(a)):
            if b.get(p) != a.get(p):
                items.append(esc(p))

    # Aggregate digests only when no path-level item was found (they add nothing otherwise).
    if not items:
        if before["diff"] != after["diff"]:
            items.append("tracked contents (git diff)")
        if before["cached"] != after["cached"]:
            items.append("staged contents (git diff --cached)")

    seen, uniq = set(), []
    for item in items:
        if item not in seen:
            seen.add(item)
            uniq.append(item)
    if len(uniq) > 20:
        rest = len(uniq) - 20
        uniq = uniq[:20] + ["+%d more" % rest]

    truncated = 0
    unreadable = 0
    for snap in (before, after):
        cov = snap["coverage"]
        if cov.get("truncated"):
            truncated = 1
        try:
            unreadable = max(unreadable, int(cov.get("unreadable") or 0))
        except Exception:
            pass

    sys.stdout.write("truncated=%d\nunreadable=%d\nchanged=%s\n"
                     % (truncated, unreadable, ", ".join(uniq)))


# Review receipt (3.0.0 F6): FACTS the runner observed, prepended to the returned reply; no coverage claim,
# no verdict, no stored state. SNAPSHOT_SCHEMA names the snapshot fields above (bump when they change); the digest
# is SHA-256 over the canonical JSON of the BEFORE snapshot change detection already took (no second scan).
SNAPSHOT_SCHEMA = 1
RECEIPT_LIMITS = ("A snapshot identifies the observed state, not reviewer coverage. No inheritance through a merge. "
                  "Command counts are event facts, not evidence of what was read.")


def one_line(v):
    v = v.replace("\n", "\\n").replace("\r", "\\r").replace("\t", "\\t")
    return "".join("?" if ord(ch) < 32 or ord(ch) == 127 else ch for ch in v)


def command_fact(counts):
    # *[origin: field round 5 (2026-12-29): on one machine the `read-only` sandbox could not start, the runner exited 0,
    # the reviewer ran no command, and the fact reached only stdout and a log the host deleted — 7 of 7 reviewer calls
    # in one feature and 29 of 45 in another project's session judged pasted text only (P7)]*
    if not counts:
        return "reviewer commands: command counts not recorded by this runner"
    done, nonzero, unfinished = map(int, counts)
    return ("reviewer commands observed: %d completed" % done + (", %d exited nonzero" % nonzero if nonzero else "")
            + (", %d started without observed completion" % unfinished if unfinished else "")
            + ("" if done else " — file access unverified by command events"))


def cmd_receipt(argv):
    # receipt <reply> <repo> <base> <before.json> [<done> <nonzero> <open>]: receipt + reviewer bytes -> hidden temp
    # beside the reply (`.` + <=100 name bytes, whole chars, `.*.receipt-tmp`: fits NAME_MAX), its mode, fsynced; ONE
    # os.replace keeps it byte-exact.
    out, repo, base, snap_path, *counts = argv
    head = snapshot = "unavailable"
    try:
        with open(snap_path, encoding="ascii") as f:
            snap = json.load(f)
        cov = snap["coverage"]
        digest = hashlib.sha256(json.dumps(snap, sort_keys=True, separators=(",", ":")).encode("ascii"))
        head, snapshot = one_line(str(snap["head"])), "schema=%d sha256=%s truncated=%d unreadable=%s" % (
            SNAPSHOT_SCHEMA, digest.hexdigest(), 1 if cov.get("truncated") else 0, cov.get("unreadable", 0))
    except Exception:
        pass
    header = "\n".join(("---- haejwo review receipt (runner facts; not a verdict) ----",
                        "repository: " + (one_line(repo) or "unavailable"),
                        ("base (caller-supplied, not verified): " + one_line(base)) if base else "base: unavailable",
                        "HEAD: " + head, "snapshot: " + snapshot, command_fact(counts),
                        "limitations: " + RECEIPT_LIMITS, "---- end receipt ----", "", "")).encode("utf-8", "surrogateescape")
    tmp, target = None, os.path.realpath(out)  # a symlinked reply keeps its link; the file it names is replaced
    try:
        with open(target, "rb") as f:
            data, mode = f.read(), stat.S_IMODE(os.fstat(f.fileno()).st_mode)
        name = os.fsencode(os.path.basename(target))[:100].decode("utf-8", "ignore")
        fd, tmp = tempfile.mkstemp(".receipt-tmp", "." + name + ".", os.path.dirname(target))
        try:
            view = memoryview(header + data)
            while view:
                view = view[os.write(fd, view):]
            os.fchmod(fd, mode)
            os.fsync(fd)
        finally:
            os.close(fd)
        os.replace(tmp, target)
    except Exception as exc:
        if tmp is not None and os.path.lexists(tmp):  # handled error: no temp left (a kill leaves it)
            os.unlink(tmp)
        sys.stderr.write("review receipt: %s\n" % exc)
        sys.exit(1)


ARTIFACT_HINT = "pass -o with a path outside it (the session scratchpad, for example)"
ARTIFACT_DIR_HINT = "set TMPDIR to a directory outside it"


def cmd_artifacts(argv):
    # Default: each <path> is a FILE (refused inside the repo, or existing as anything but a single-link
    # regular file). --dir: each is a mktemp DIRECTORY — only containment (mktemp picks an unknown name).
    def esc(path):
        # One refusal LINE, whatever the path holds.
        if any(ord(ch) < 32 for ch in path):
            return repr(path)
        return path

    def refuse(reason, path, hint=ARTIFACT_HINT):
        sys.stderr.write("%s: %s — %s\n" % (reason, esc(path), hint))
        sys.exit(2)

    dir_mode = bool(argv) and argv[0] == "--dir"
    if dir_mode:
        argv = argv[1:]
    if not argv:
        sys.stderr.write("detect.py: usage: detect.py artifacts [--dir] <cwd> <path>...\n")
        sys.exit(2)
    try:
        cwd = os.path.abspath(argv[0] or os.getcwd())
    except Exception as exc:
        sys.stderr.write("cannot resolve the invoking directory: %s\n" % exc)
        sys.exit(2)
    paths = [p for p in argv[1:] if p]

    def git(*args):
        r = subprocess.run(["git", "-C", cwd] + list(args), capture_output=True, env=GIT_ENV)
        out = r.stdout.decode("utf-8", "surrogateescape")
        # ONLY the newline git appends: a directory name may end in whitespace.
        if out.endswith("\n"):
            out = out[:-1]
        return r.returncode, out, r.stderr.decode("utf-8", "replace").strip()

    rc, inside, err = git("rev-parse", "--is-inside-work-tree")
    if rc != 0:
        if rc == 128 and "not a git repository" in err:
            sys.exit(0)  # nothing to protect
        sys.stderr.write("cannot determine the reviewed repository (git rev-parse rc=%d): %s\n"
                         % (rc, err or "no detail"))
        sys.exit(2)
    queries = [("--absolute-git-dir",), ("--git-common-dir",)]
    if inside == "true":
        queries.insert(0, ("--show-toplevel",))
    roots = []
    for q in queries:
        rc, out, err = git("rev-parse", *q)
        if rc != 0 or not out:
            sys.stderr.write("cannot determine the reviewed repository (git rev-parse %s rc=%d): %s\n"
                             % (q[0], rc, err or "no output"))
            sys.exit(2)
        root = os.path.normpath(os.path.join(cwd, out))  # --git-common-dir may be relative to <cwd>
        roots.extend([root, os.path.realpath(root)])
    roots = sorted(set(roots))

    def inside_any(p):
        for root in roots:
            try:
                if os.path.commonpath([p, root]) == root:
                    return True
            except ValueError:
                continue  # different drives: never inside
        return False

    for path in paths:
        try:
            joined = os.path.join(cwd, path)
            candidates = (os.path.normpath(os.path.abspath(joined)), os.path.realpath(joined))
        except Exception as exc:
            refuse("cannot resolve artifact path (%s)" % exc, path)
        if dir_mode:
            if any(inside_any(c) for c in candidates):
                refuse("artifact directory is inside the reviewed repository", path,
                       ARTIFACT_DIR_HINT)
            continue
        if any(inside_any(c) for c in candidates):
            refuse("artifact path is inside the reviewed repository", path)
        # Followed through symlinks: a link to an outside file is the file; a dangling one was judged above.
        try:
            if os.path.exists(joined):
                st = os.stat(joined)
                if not stat.S_ISREG(st.st_mode):
                    refuse("artifact path exists and is not a regular file", path)
                if st.st_nlink > 1:
                    refuse("artifact path has more than one hard link", path)
        except SystemExit:
            raise
        except Exception as exc:
            refuse("cannot inspect artifact path (%s)" % exc, path)
    sys.exit(0)


MODES = {"snapshot": cmd_snapshot, "compare": cmd_compare, "artifacts": cmd_artifacts,
         "receipt": cmd_receipt}


def main():
    if len(sys.argv) < 2 or sys.argv[1] not in MODES:
        sys.stderr.write("detect.py: usage: detect.py snapshot|compare|artifacts|receipt ...\n")
        sys.exit(2)
    MODES[sys.argv[1]](sys.argv[2:])


if __name__ == "__main__":
    main()
