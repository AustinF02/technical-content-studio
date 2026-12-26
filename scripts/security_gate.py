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
MERGE_EXCEPTION = "scripts/security/merge-metadata-exception.json"
MERGE_EXCEPTION_SHA256 = "08dac3132855b75f0a3a5513ae2cdecc3f7f4e60cbac3ed5635666d7ed7e633a"
POLICY_FILES = ("scripts/check.sh", "scripts/security_gate.py", "scripts/guarded_push.py",
                "scripts/security-hooks/pre-push", BASELINE, MERGE_EXCEPTION)
FIELDS = ("AUTHOR_NAME", "AUTHOR_EMAIL", "COMMITTER_NAME", "COMMITTER_EMAIL")
COUNTS = {"AUTHOR_NAME": 7, "AUTHOR_EMAIL": 2, "COMMITTER_NAME": 3, "COMMITTER_EMAIL": 2}
OID = re.compile(r"(?:[0-9a-f]{40}|[0-9a-f]{64})\Z")
DIGEST = re.compile(r"[0-9a-f]{64}\Z")
IDENTITY = re.compile(rb"([^\x00\r\n<>]*) <([^\x00\r\n<>]*)> (-?[0-9]+ [+-][0-9]{4})\Z")
MAX_TAG_DEPTH = 64
MAX_STRUCTURED_OBJECT_BYTES = 8 * 1024 * 1024
SHA256_VALUE = rb'(?:"(?P<quoted>[a-f0-9]{64})"|(?P<bare>[a-f0-9]{64})(?![a-z0-9_]))'
TYPED_SHA256 = re.compile(
    rb'(?<![a-z0-9_])(?:"(?:[a-z][a-z0-9_]*_)?sha256"|(?:[a-z][a-z0-9_]*_)?sha256)\s*[:=]\s*'
    + SHA256_VALUE, re.I)
SCALAR_SHA256 = re.compile(rb'\A\s*' + SHA256_VALUE + rb'\s*,?\s*\Z', re.I)


def account_runs(value):
    """Classify decimal runs without treating the interior of a typed digest as an account."""
    spans = []
    for pattern in (TYPED_SHA256, SCALAR_SHA256):
        for match in pattern.finditer(value):
            group = "quoted" if match.group("quoted") is not None else "bare"
            # An all-decimal value is ambiguous, even when labelled as a digest.
            if re.search(rb"[a-f]", match.group(group), re.I):
                spans.append(match.span(group))
    for match in re.finditer(rb"[0-9]+", value):
        if not any(start <= match.start() and match.end() <= end for start, end in spans):
            yield match.group()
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


def structured_object(oid, kind):
    if int(git("cat-file", "-s", oid)) > MAX_STRUCTURED_OBJECT_BYTES:
        raise Rejected("structured-object-size-limit")
    raw = git("cat-file", kind, oid)
    if git("hash-object", "-t", kind, "--stdin", input=raw).decode().strip() != oid:
        raise Rejected("structured-object-hash-mismatch")
    if b"\0" in raw or b"\n\n" not in raw:
        raise Rejected("malformed-structured-object")
    head, message = raw.split(b"\n\n", 1)
    headers = []
    for line in head.split(b"\n"):
        if b"\r" in line:
            raise Rejected("unsupported-header-newline")
        if line.startswith(b" "):
            if not headers:
                raise Rejected("orphan-header-continuation")
            key, value = headers[-1]
            headers[-1] = (key, value + b"\n" + line[1:])
        else:
            key, sep, value = line.partition(b" ")
            if not sep or not re.fullmatch(rb"[A-Za-z0-9-]+", key):
                raise Rejected("malformed-object-header")
            headers.append((key, value))
    return headers, message


def tag_object(oid):
    headers, message = structured_object(oid, "tag")
    values = dict(headers)
    if (len(values) != len(headers) or not {b"object", b"type", b"tag"} <= set(values)
            or set(values) - {b"object", b"type", b"tag", b"tagger"}
            or any(b"\n" in value or not value for value in values.values())
            or not OID.fullmatch(values[b"object"].decode("ascii"))
            or values[b"type"] not in (b"tag", b"commit")):
        raise Rejected("unsupported-or-malformed-tag")
    target = values[b"object"].decode()
    if git("cat-file", "-t", target).strip() != values[b"type"]:
        raise Rejected("tag-target-type-mismatch")
    return target, headers, message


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


def parse_merge_exception(raw):
    # This immutable control needs a newly reviewed external policy anchor.
    # Neither bootstrap input nor a candidate-selected digest can extend it.
    if hashlib.sha256(raw).hexdigest() != MERGE_EXCEPTION_SHA256:
        raise Rejected("merge-exception-bytes-differ-from-approval")
    return json.loads(raw, object_pairs_hook=unique_object)


def owner_acknowledged(finding):
    approved = parse_merge_exception(Path(MERGE_EXCEPTION).read_bytes())
    return all(finding.get(key) == value for key, value in approved.items())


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
        if Path(__file__).read_bytes() != git("show", f"{trusted}:scripts/security_gate.py"):
            raise Rejected("runtime-scanner-differs-from-trusted-commit")
        for name in POLICY_FILES:
            expected = git("show", f"{trusted}:{name}")
            path = Path(name)
            if path.is_symlink() or path.read_bytes() != expected:
                raise Rejected("working-policy-differs-from-trusted-commit")
            if git("show", f":{name}", optional=True) != expected:
                raise Rejected("index-policy-differs-from-trusted-commit")
        trusted_raw = git("show", f"{trusted}:{BASELINE}")
        data, _ = parse_baseline(trusted_raw)
        expected_digest = hashlib.sha256(canonical(data)).hexdigest()
        if hashlib.sha256(trusted_raw).hexdigest() != expected_digest:
            raise Rejected("trusted-baseline-not-exact-canonical-bytes")
    elif not require_policy and DIGEST.fullmatch(bootstrap):
        expected_digest = bootstrap
    else:
        raise Rejected("external-reviewed-policy-or-bootstrap-trust-required")
    if Path(BASELINE).is_symlink():
        raise Rejected("baseline-must-be-regular-file")
    raw = Path(BASELINE).read_bytes()
    if hashlib.sha256(raw).hexdigest() != expected_digest:
        raise Rejected("baseline-bytes-differ-from-external-approval")
    data, entries = parse_baseline(raw)
    if hashlib.sha256(canonical(data)).hexdigest() != expected_digest:
        raise Rejected("baseline-differs-from-external-approval")
    staged = git("show", f":{BASELINE}", optional=True)
    if staged is not None:
        if hashlib.sha256(staged).hexdigest() != expected_digest:
            raise Rejected("staged-baseline-bytes-differ-from-external-approval")
        staged_data, _ = parse_baseline(staged)
        if hashlib.sha256(canonical(staged_data)).hexdigest() != expected_digest:
            raise Rejected("staged-baseline-differs-from-external-approval")
    path = Path(MERGE_EXCEPTION)
    if path.is_symlink() or not path.is_file():
        raise Rejected("merge-exception-must-be-regular-file")
    parse_merge_exception(path.read_bytes())
    staged_exception = git("show", f":{MERGE_EXCEPTION}", optional=True)
    if staged_exception is not None:
        parse_merge_exception(staged_exception)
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
        self.tags = {}

    def categories(self, value, metadata=False):
        hits = [kind for kind, pattern in PATTERNS
                if (not metadata or kind != "email") and pattern.search(value)]
        if any(word in value.lower() for word in self.words):
            hits.append("blocklist")
        if any(len(n) == 12 and n not in (b"123456789012", b"000000000000")
               for n in account_runs(value)):
            hits.append("account")
        return hits

    def content(self, data):
        return [(i, kind) for i, line in enumerate(data.split(b"\n"), 1) for kind in self.categories(line)]

    def blob(self, oid):
        if oid not in self.blobs:
            self.blobs[oid] = self.content(git("cat-file", "blob", oid))
        return self.blobs[oid]

    def raw_header(self, oid, key, value):
        raw = key + b" " + value
        hits = set(self.content(raw))
        # Scan both raw continuation lines and unfolded representations.
        for joined in (raw.replace(b"\n", b""), raw.replace(b"\n", b" ")):
            hits.update((1, category) for category in self.categories(joined))
        return [{"commit": oid, "field": "RAW_HEADER", "line": line, "category": category}
                for line, category in sorted(hits)]

    def identity(self, oid, value, name_field, email_field):
        match = IDENTITY.fullmatch(value)
        if not match:
            raise Rejected("unsupported-or-malformed-identity")
        findings = []
        for field, part in zip((name_field, email_field), match.groups()[:2]):
            for category in self.categories(part, metadata=True):
                findings.append({"commit": oid, "field": field, "category": category,
                                 "fingerprint": hashlib.sha256((oid + "\0" + field).encode()).hexdigest()})
        findings.extend(self.raw_header(oid, b"identity-time", match[3]))
        return findings

    def object(self, oid):
        kind = git("cat-file", "-t", oid).strip()
        if kind == b"commit":
            return self.commit(oid)
        if kind != b"tag":
            raise Rejected("unsupported-publication-object")
        if oid not in self.tags:
            target, headers, message = tag_object(oid)
            findings = []
            for key, value in headers:
                if key == b"tagger":
                    findings.extend(self.identity(oid, value, "TAGGER_NAME", "TAGGER_EMAIL"))
                else:
                    findings.extend(self.raw_header(oid, key, value))
            findings.extend({"commit": oid, "field": "TAG_MESSAGE", "line": line, "category": category}
                            for line, category in self.content(message))
            self.tags[oid] = findings
        return self.tags[oid]

    def commit(self, oid):
        if oid in self.commits:
            return self.commits[oid]
        findings = []
        headers, message = structured_object(oid, "commit")
        counts = collections.Counter(key for key, value in headers)
        if any(counts[key] != 1 for key in (b"tree", b"author", b"committer")):
            raise Rejected("missing-or-duplicate-commit-header")
        for key, value in headers:
            if key in (b"author", b"committer"):
                prefix = "AUTHOR" if key == b"author" else "COMMITTER"
                findings.extend(self.identity(oid, value, prefix + "_NAME", prefix + "_EMAIL"))
            else:
                if key in (b"tree", b"parent") and not OID.fullmatch(value.decode("ascii")):
                    raise Rejected("malformed-structural-commit-header")
                findings.extend(self.raw_header(oid, key, value))
        for line, kind in self.content(message):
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
    tags, roots = set(), []
    for ref in refs:
        oid = git("rev-parse", "--verify", ref).decode().strip()
        chain = set()
        while git("cat-file", "-t", oid).strip() == b"tag":
            if oid in chain or len(chain) >= MAX_TAG_DEPTH:
                raise Rejected("tag-cycle-or-depth-limit")
            chain.add(oid)
            tags.add(oid)
            oid, headers, message = tag_object(oid)
        if git("cat-file", "-t", oid).strip() != b"commit":
            raise Rejected("unsupported-publication-object")
        roots.append(oid)
    commits = git("rev-list", "--stdin", input=("\n".join(roots) + "\n").encode()).decode().splitlines()
    return set(commits) | tags


def verify_merge(oid, base, head, tree):
    if not all(OID.fullmatch(value) for value in (oid, base, head, tree)):
        raise Rejected("merge-approval-requires-exact-object-ids")
    headers, _ = structured_object(oid, "commit")
    parents = [value.decode("ascii") for key, value in headers if key == b"parent"]
    trees = [value.decode("ascii") for key, value in headers if key == b"tree"]
    if parents != [base, head] or trees != [tree] or base == head:
        raise Rejected("merge-parents-or-tree-differ-from-approval")
    # Compute the result independently of the candidate's recorded tree.
    computed = git("merge-tree", "--write-tree", base, head).splitlines()[0].decode("ascii")
    if computed != tree:
        raise Rejected("merge-result-tree-differs-from-computation")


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
        updates = []
        for line in sys.stdin:
            parts = line.split()
            if len(parts) != 4:
                raise Rejected("malformed-pre-push-input")
            source, oid, dest, old = parts
            updates.append(parts)
            if source.startswith("refs/orca/") or dest.startswith("refs/orca/"):
                raise Rejected("orca-ref-publication-forbidden")
            if not OID.fullmatch(oid) or not OID.fullmatch(old):
                raise Rejected("invalid-push-object")
            if set(oid) != {"0"}:
                additional.append(oid)
        approval = os.environ.get("TCS_REVIEWED_MERGE", "")
        if approval:
            merge = json.loads(approval, object_pairs_hook=unique_object)
            if (set(merge) != {"oid", "base", "head", "tree", "dest"}
                    or len(updates) != 1
                    or updates[0] != [merge["oid"], merge["oid"], merge["dest"], merge["base"]]):
                raise Rejected("actual-push-differs-from-approved-merge")
            verify_merge(merge["oid"], merge["base"], merge["head"], merge["tree"])
        elif any(dest == "refs/heads/main" and set(old) != {"0"}
                 for source, oid, dest, old in updates):
            raise Rejected("existing-main-requires-exact-merge-approval")
    published = reachable(publish_refs + additional)
    host = reachable([ref for ref in refs if ref.startswith("refs/orca/")]) - published
    scanner = Scanner(baseline)
    scanner.verify_inherited(reachable([ref for ref in refs if ref.startswith("refs/remotes/")]))
    current = scanner.current()
    for finding in current:
        emit(**finding, disposition="blocking")
    blocking, inherited, acknowledged, host_findings = len(current), 0, 0, 0
    for scope, commits in (("publish", published), ("host-only", host)):
        for oid in sorted(commits):
            for finding in scanner.object(oid):
                accepted = (finding.get("field") in FIELDS and finding["category"] == "blocklist"
                            and (oid, finding.get("field")) in baseline)
                if scope == "host-only":
                    host_findings += 1
                    disposition = "unresolved-host-only"
                elif accepted:
                    inherited += 1
                    disposition = "approved-inherited-metadata"
                elif owner_acknowledged(finding):
                    acknowledged += 1
                    disposition = "owner-acknowledged-unresolved-metadata"
                else:
                    blocking += 1
                    disposition = "blocking"
                emit(**finding, scope=scope, disposition=disposition)
    unresolved = blocking + inherited + acknowledged + host_findings
    emit(result="blocked" if blocking or (mode == "audit" and unresolved) else "publish-gate-passed",
         blocking=blocking, inherited_metadata=inherited, host_only_findings=host_findings,
         owner_acknowledged_findings=acknowledged,
         all_history="unresolved" if unresolved else "no-findings",
         published_commits=len(published - scanner.tags.keys()), published_tags=len(published & scanner.tags.keys()),
         host_only_commits=len(host - scanner.tags.keys()), host_only_tags=len(host & scanner.tags.keys()), mode=mode)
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
