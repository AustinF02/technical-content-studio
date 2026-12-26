#!/usr/bin/env python3
"""Opt-in local push guard; installs no persistent hook or Git configuration."""
import os
import json
from pathlib import Path
import re
import subprocess
import sys
import tempfile

from security_gate import OID, Rejected, emit, git, policy_trust, run, verify_merge


def main():
    try:
        os.chdir(git("rev-parse", "--show-toplevel").decode().strip())
        policy_trust(require_policy=True)
        trusted = os.environ["TCS_TRUSTED_POLICY"]
        if Path(__file__).read_bytes() != git("show", f"{trusted}:scripts/guarded_push.py"):
            raise Rejected("runtime-guard-differs-from-trusted-commit")
        args = sys.argv[1:]
        merge_args = None
        if args[:1] == ["--merge"]:
            if len(args) != 6:
                raise Rejected("exact-merge-base-head-tree-and-one-refspec-required")
            merge_args, args = args[1:4], args[4:]
        if len(args) < 2 or not re.fullmatch(r"[A-Za-z0-9_-]+", args[0]):
            raise Rejected("named-remote-and-explicit-refs-required")
        remote = args[0]
        if git("config", "--bool", "--get", f"remote.{remote}.mirror", optional=True) == b"true\n":
            raise Rejected("mirror-forbidden")
        push_urls = git("remote", "get-url", "--push", "--all", remote, optional=True)
        if not push_urls or len(push_urls.splitlines()) != 1:
            raise Rejected("unknown-remote")
        push_url = push_urls.decode().strip()
        specs = []
        merge = None
        for spec in args[1:]:
            if spec.count(":") != 1:
                raise Rejected("explicit-head-or-tag-refspec-required")
            source, dest = spec.split(":")
            if not all(ref.startswith(("refs/heads/", "refs/tags/")) for ref in (source, dest)):
                raise Rejected("head-or-tag-refspec-required")
            for ref in (source, dest):
                if git("check-ref-format", ref, optional=True) is None:
                    raise Rejected("invalid-ref")
            oid = git("rev-parse", "--verify", source).decode().strip()
            if not OID.fullmatch(oid):
                raise Rejected("invalid-source")
            if merge_args:
                base, head, tree = merge_args
                if not source.startswith("refs/heads/") or dest != "refs/heads/main":
                    raise Rejected("merge-approval-only-for-main-head-publication")
                verify_merge(oid, base, head, tree)
                merge = dict(oid=oid, base=base, head=head, tree=tree, dest=dest)
            specs.append(oid + ":" + dest)
        if run():
            return 1
        # Recheck the advertised head after scanning, immediately before push.
        if merge:
            advertised = git("ls-remote", "--refs", push_url, merge["dest"]).splitlines()
            if advertised != [(merge["base"] + "\t" + merge["dest"]).encode()]:
                raise Rejected("remote-head-differs-from-approved-base")
            policy_trust(require_policy=True)
        with tempfile.TemporaryDirectory(prefix="tcs-reviewed-push-") as directory:
            target = Path(directory)
            target.chmod(0o700)
            scanner = target / "security_gate.py"
            scanner.write_bytes(git("show", f"{trusted}:scripts/security_gate.py"))
            scanner.chmod(0o600)
            hook = target / "pre-push"
            hook.write_bytes(git("show", f"{trusted}:scripts/security-hooks/pre-push"))
            hook.chmod(0o700)
            env = {**os.environ, "TCS_REVIEWED_GATE": str(scanner), "PYTHONDONTWRITEBYTECODE": "1"}
            env.pop("TCS_REVIEWED_MERGE", None)
            if merge:
                env["TCS_REVIEWED_MERGE"] = json.dumps(merge, sort_keys=True, separators=(",", ":"))
            p = subprocess.run(["git", "-c", f"core.hooksPath={target}", "-c", "push.followTags=false",
                                "push", "--no-follow-tags", "--", push_url, *specs], env=env,
                               stdout=subprocess.PIPE, stderr=subprocess.PIPE)
            emit(result="publication-succeeded" if p.returncode == 0 else "publication-rejected")
            return 0 if p.returncode == 0 else 1
    except (Rejected, OSError, ValueError, KeyError, TypeError):
        emit(result="publication-rejected", reason="security-input-or-trust-validation-failed")
        return 1


if __name__ == "__main__":
    sys.exit(main())
