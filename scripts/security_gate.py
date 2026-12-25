#!/usr/bin/env python3
"""Fail-closed publish gate with redacted diagnostics and external trust."""
import collections
import hashlib
import json
import os
from pathlib import Path
import re
import stat
import subprocess
import sys

BASELINE = "scripts/security/metadata-baseline.json"
POLICY_FILES = ("scripts/check.sh", "scripts/security_gate.py", "scripts/guarded_push.py",
                "scripts/security-hooks/pre-push", BASELINE)
FIELDS = ("AUTHOR_NAME", "AUTHOR_EMAIL", "COMMITTER_NAME", "COMMITTER_EMAIL")
COUNTS = {"AUTHOR_NAME": 7, "AUTHOR_EMAIL": 2, "COMMITTER_NAME": 3, "COMMITTER_EMAIL": 2}
OID = re.compile(r"(?:[0-9a-f]{40}|[0-9a-f]{64})\Z")
DIGEST = re.compile(r"[0-9a-f]{64}\Z")
PATTERNS = (
    ("access-key", re.compile(rb"(?:AKIA|ASIA)[A-Z0-9]{16}", re.I)),
    ("credential", re.compile(rb'''(?:aws_secret_access_key|secret_key|api_key|token|password)["']?\s*[:=]\s*["']?[!#-&(-~]{16,}''', re.I)),
    ("private-key", re.compile(rb"-----BEGIN [A-Z0-9 ]*PRIVATE KEY-----", re.I)),
    ("email", re.compile(rb"[a-z0-9_.%+-]+@[a-z0-9.-]+\.[a-z]{2,}", re.I)),
)


class Rejected(Exception):
    pass


def emit(**data):
    print(json.dumps(data, sort_keys=True, separators=(",", ":")), flush=True)


def git(*args, input=None, optional=False):
    p = subprocess.run(["git", "--no-replace-objects", *args], input=input,
                       stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    if p.returncode and not optional:
        raise Rejected("git-operation-failed")
    return p.stdout if not p.returncode else None


def canonical(data):
    return json.dumps(data, sort_keys=True, separators=(",", ":")).encode()


def unique_object(pairs):
    d = {}
    for key, value in pairs:
        if key in d:
            raise Rejected("duplicate-json-key")
        d[key] = value
    return d


def parse_baseline(raw):
    try:
        data = json.loads(raw, object_pairs_hook=unique_object)
    except (ValueError, UnicodeError):
        raise Rejected("invalid-baseline-json") from None
    if (not isinstance(data, dict) or set(data) != {"version", "repository", "scope", "entries"}
            or type(data["version"]) is not int or data["version"] != 1
            or data["repository"] != "AustinF02/technical-content-studio"
            or data["scope"] != "publishable author/committer metadata baseline"
            or not isinstance(data["entries"], list) or len(data["entries"]) != 9):
        raise Rejected("invalid-baseline-schema")
    entries = set()
    counts = collections.Counter()
    previous = ""
    for entry in data["entries"]:
        if (not isinstance(entry, dict) or set(entry) != {"commit", "fields"}
                or not isinstance(entry["commit"], str) or not OID.fullmatch(entry["commit"])
                or not isinstance(entry["fields"], list) or not entry["fields"]
                or any(not isinstance(f, str) or f not in FIELDS for f in entry["fields"])
                or entry["fields"] != sorted(set(entry["fields"])) or entry["commit"] <= previous):
            raise Rejected("invalid-baseline-entry")
        previous = entry["commit"]
        for field in entry["fields"]:
            entries.add((entry["commit"], field))
            counts[field] += 1
    if dict(counts) != COUNTS:
        raise Rejected("invalid-baseline-field-counts")
    return data, entries


def policy_trust(require_policy=False):
    """Authority comes from the trusted caller, never candidate configuration."""
    trusted = os.environ.get("TCS_TRUSTED_POLICY", "")
    bootstrap = os.environ.get("TCS_BOOTSTRAP_BASELINE_SHA256", "")
    if trusted:
        if bootstrap or not OID.fullmatch(trusted):
            raise Rejected("trust-must-be-one-pinned-commit")
        raw_commit = git("cat-file", "commit", trusted)
        if git("hash-object", "-t", "commit", "--stdin", input=raw_commit).decode().strip() != trusted:
            raise Rejected("trusted-commit-object-mismatch")
        for name in POLICY_FILES:
            expected = git("show", f"{trusted}:{name}")
            path = Path(name)
            if path.is_symlink() or path.read_bytes() != expected:
                raise Rejected("working-policy-differs-from-trusted-commit")
            if git("show", f":{name}", optional=True) != expected:
                raise Rejected("index-policy-differs-from-trusted-commit")
        data, _ = parse_baseline(git("show", f"{trusted}:{BASELINE}"))
        expected_digest = hashlib.sha256(canonical(data)).hexdigest()
    elif not require_policy and DIGEST.fullmatch(bootstrap):
        expected_digest = bootstrap
    else:
        raise Rejected("external-reviewed-policy-or-bootstrap-trust-required")
    if Path(BASELINE).is_symlink():
        raise Rejected("baseline-must-be-regular-file")
    data, entries = parse_baseline(Path(BASELINE).read_bytes())
    if hashlib.sha256(canonical(data)).hexdigest() != expected_digest:
        raise Rejected("baseline-differs-from-external-approval")
    staged = git("show", f":{BASELINE}", optional=True)
    if staged is not None:
        staged_data, _ = parse_baseline(staged)
        if hashlib.sha256(canonical(staged_data)).hexdigest() != expected_digest:
            raise Rejected("staged-baseline-differs-from-external-approval")
    return entries


class Scanner:
    def __init__(self, baseline):
        path = Path(".blocklist")
        if path.is_symlink() or stat.S_IMODE(path.stat().st_mode) != 0o600 or not path.is_file():
            raise Rejected("runtime-blocklist-must-be-regular-mode-600")
        if git("ls-files", "--", ".blocklist").strip():
            raise Rejected("runtime-blocklist-must-be-untracked")
        if git("check-ignore", ".blocklist", optional=True) is None:
            raise Rejected("runtime-blocklist-must-be-ignored")
        self.words = [line.removesuffix(b"\r").lower() for line in path.read_bytes().split(b"\n") if line.strip()]
        if not self.words:
            raise Rejected("runtime-blocklist-must-not-be-empty")
        self.baseline = baseline
        self.blobs = {}
        self.commits = {}

    def categories(self, value, metadata=False):
        hits = [kind for kind, pattern in PATTERNS
                if (not metadata or kind != "email") and pattern.search(value)]
        if any(word in value.lower() for word in self.words):
            hits.append("blocklist")
        if any(len(n) == 12 and n not in (b"123456789012", b"000000000000")
               for n in re.findall(rb"[0-9]+", value)):
            hits.append("account")
        return hits

    def content(self, data):
        return [(i, kind) for i, line in enumerate(data.split(b"\n"), 1) for kind in self.categories(line)]

    def blob(self, oid):
        if oid not in self.blobs:
            self.blobs[oid] = self.content(git("cat-file", "blob", oid))
        return self.blobs[oid]

    def commit(self, oid):
        if oid in self.commits:
            return self.commits[oid]
        findings = []
        raw = git("cat-file", "commit", oid)
        if git("hash-object", "-t", "commit", "--stdin", input=raw).decode().strip() != oid:
            raise Rejected("commit-object-mismatch")
        values = git("show", "-s", "--format=%an%x00%ae%x00%cn%x00%ce%x00%B", oid).split(b"\0", 4)
        if len(values) != 5:
            raise Rejected("malformed-commit-metadata")
        for field, value in zip(FIELDS, values[:4]):
            for kind in self.categories(value, metadata=True):
                findings.append({"commit": oid, "field": field, "category": kind,
                                 "fingerprint": hashlib.sha256((oid + "\0" + field).encode()).hexdigest()})
        for line, kind in self.content(values[4]):
            findings.append({"commit": oid, "field": "MESSAGE", "line": line, "category": kind})
        for record in git("ls-tree", "-r", "-z", oid).split(b"\0"):
            if not record:
                continue
            header, path = record.split(b"\t", 1)
            mode, kind, obj = header.split()
            if kind != b"blob":
                raise Rejected("unsupported-gitlink-in-history")
            for line, category in self.blob(obj.decode()):
                findings.append({"commit": oid, "path_sha256": hashlib.sha256(path).hexdigest(),
                                 "line": line, "category": category})
        self.commits[oid] = findings
        return findings

    def verify_inherited(self, remote_commits):
        for oid in sorted({oid for oid, field in self.baseline}):
            if oid not in remote_commits:
                raise Rejected("baseline-commit-not-public-remote-reachable")
            findings = self.commit(oid)
            expected = {field for commit, field in self.baseline if commit == oid}
            if (any(f.get("field") not in FIELDS or f["category"] != "blocklist" for f in findings)
                    or {f["field"] for f in findings} != expected):
                raise Rejected("baseline-classification-mismatch")

    def current(self):
        findings = []
        for record in git("ls-files", "--stage", "-z").split(b"\0"):
            if not record:
                continue
            header, raw_path = record.split(b"\t", 1)
            mode, oid, stage = header.split()
            if stage != b"0" or mode == b"160000":
                raise Rejected("unmerged-index-or-gitlink")
            label = hashlib.sha256(raw_path).hexdigest()
            for line, category in self.blob(oid.decode()):
                findings.append({"scope": "index", "path_sha256": label, "line": line, "category": category})
            path = Path(os.fsdecode(raw_path))
            if any(parent.is_symlink() for parent in path.parents):
                raise Rejected("symlink-directory-in-working-tree")
            if path.is_symlink():
                data = os.fsencode(os.readlink(path))
            elif path.exists():
                if not path.is_file():
                    raise Rejected("nonregular-tracked-file")
                data = path.read_bytes()
            else:
                continue
            for line, category in self.content(data):
                findings.append({"scope": "working", "path_sha256": label, "line": line, "category": category})
        return findings


def reachable(refs):
    if not refs:
        return set()
    for ref in refs:
        # A tag/ref pointing directly at a tree/blob must never evade history scanning.
        git("rev-parse", "--verify", ref + "^{commit}")
    return set(git("rev-list", "--stdin", input=("\n".join(refs) + "\n").encode()).decode().splitlines())


def run(mode="check"):
    os.chdir(git("rev-parse", "--show-toplevel").decode().strip())
    if git("rev-parse", "--is-shallow-repository").strip() != b"false":
        raise Rejected("complete-history-required")
    graft = Path(os.fsdecode(git("rev-parse", "--git-path", "info/grafts").strip()))
    if graft.exists():
        raise Rejected("grafts-not-supported")
    baseline = policy_trust(require_policy=mode == "pre-push")
    refs = git("for-each-ref", "--format=%(refname)").decode().splitlines()
    publish_refs = [ref for ref in refs if not ref.startswith("refs/orca/")]
    if git("rev-parse", "--verify", "HEAD", optional=True):
        publish_refs.append("HEAD")
    additional = []
    if mode == "pre-push":
        for line in sys.stdin:
            parts = line.split()
            if len(parts) != 4:
                raise Rejected("malformed-pre-push-input")
            source, oid, dest, old = parts
            if source.startswith("refs/orca/") or dest.startswith("refs/orca/"):
                raise Rejected("orca-ref-publication-forbidden")
            if not OID.fullmatch(oid) or not OID.fullmatch(old):
                raise Rejected("invalid-push-object")
            if set(oid) != {"0"}:
                additional.append(oid)
    published = reachable(publish_refs + additional)
    host = reachable([ref for ref in refs if ref.startswith("refs/orca/")]) - published
    scanner = Scanner(baseline)
    scanner.verify_inherited(reachable([ref for ref in refs if ref.startswith("refs/remotes/")]))
    current = scanner.current()
    for finding in current:
        emit(**finding, disposition="blocking")
    blocking, inherited, host_findings = len(current), 0, 0
    for scope, commits in (("publish", published), ("host-only", host)):
        for oid in sorted(commits):
            for finding in scanner.commit(oid):
                accepted = (finding.get("field") in FIELDS and finding["category"] == "blocklist"
                            and (oid, finding.get("field")) in baseline)
                if scope == "host-only":
                    host_findings += 1
                    disposition = "unresolved-host-only"
                elif accepted:
                    inherited += 1
                    disposition = "approved-inherited-metadata"
                else:
                    blocking += 1
                    disposition = "blocking"
                emit(**finding, scope=scope, disposition=disposition)
    unresolved = blocking + inherited + host_findings
    emit(result="blocked" if blocking or (mode == "audit" and unresolved) else "publish-gate-passed",
         blocking=blocking, inherited_metadata=inherited, host_only_findings=host_findings,
         all_history="unresolved" if unresolved else "no-findings", published_commits=len(published),
         host_only_commits=len(host), mode=mode)
    return int(bool(blocking or (mode == "audit" and unresolved)))


def main():
    try:
        if len(sys.argv) > 2 or (len(sys.argv) == 2 and sys.argv[1] not in ("check", "audit", "pre-push")):
            raise Rejected("invalid-mode")
        return run(sys.argv[1] if len(sys.argv) == 2 else "check")
    except Rejected as error:
        emit(result="blocked", reason=str(error))
        return 1
    except (OSError, ValueError, KeyError, TypeError):
        emit(result="blocked", reason="security-input-or-trust-validation-failed")
        return 1


if __name__ == "__main__":
    sys.exit(main())
