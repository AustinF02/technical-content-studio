#!/usr/bin/env python3
"""Opt-in local push guard; installs no persistent hook or Git configuration."""
import os
from pathlib import Path
import re
import subprocess
import sys
import tempfile

from security_gate import OID, Rejected, emit, git, policy_trust, run


def main():
    try:
        os.chdir(git("rev-parse", "--show-toplevel").decode().strip())
        policy_trust(require_policy=True)
        if len(sys.argv) < 3 or not re.fullmatch(r"[A-Za-z0-9_-]+", sys.argv[1]):
            raise Rejected("named-remote-and-explicit-refs-required")
        remote = sys.argv[1]
        if git("config", "--bool", "--get", f"remote.{remote}.mirror", optional=True) == b"true\n":
            raise Rejected("mirror-forbidden")
        if not git("remote", "get-url", "--push", remote, optional=True):
            raise Rejected("unknown-remote")
        specs = []
        for spec in sys.argv[2:]:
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
            specs.append(oid + ":" + dest)
        if run():
            return 1
        trusted = os.environ["TCS_TRUSTED_POLICY"]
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
            p = subprocess.run(["git", "-c", f"core.hooksPath={target}", "-c", "push.followTags=false",
                                "push", "--no-follow-tags", "--", remote, *specs], env=env,
                               stdout=subprocess.PIPE, stderr=subprocess.PIPE)
            emit(result="publication-succeeded" if p.returncode == 0 else "publication-rejected")
            return 0 if p.returncode == 0 else 1
    except (Rejected, OSError, ValueError, KeyError, TypeError):
        emit(result="publication-rejected", reason="security-input-or-trust-validation-failed")
        return 1


if __name__ == "__main__":
    sys.exit(main())
