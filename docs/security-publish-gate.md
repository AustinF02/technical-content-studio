# Scoped publication security prerequisite

The reviewed account-number classification distinguishes interior decimal runs
in exact 64-hex SHA256 values. Only explicitly
typed `sha256`/`*_sha256` values and whole-line scalar digests qualify, with at
least one hexadecimal letter. Near-length, untyped and ambiguous values retain
the original account rule. Only numeric runs fully inside the recognized value
are classified as digest bytes; every other account run and all credential and
blocklist patterns still scan the original line. No path/content exception or
baseline change is introduced. This is lexical classification, not proof that
arbitrary bytes labelled SHA256 are authentic; concealed data remains a review
risk. The reviewed policy anchor is
`6ec7c3e7b6a2f5f5531e5aadabcfac8584170a1d`.

The merge metadata delta below is pending independent review and explicit owner
final authorization. Its local checks and disposable publication tests grant no
production publication authority. Real main publication and PRs 6 through 9 stay
on HOLD. A new externally selected full policy commit is required before using
the delta for publication; neither the candidate nor its environment selects it.

Owner item 78 approved ten mandatory conditions for this repository only. The
exception accepts an independently classified set of nine already-public commits
for inherited author/committer blocklist matches. It accepts no message, source,
generated cache, credential, private key, account identifier, or sensitive-content
exception. It does not declare the historical exposure resolved.

## Original and replacement behavior

Previously `scripts/check.sh` scanned working/index files for the existing
patterns and blocklist, then all-ref history and commit metadata/messages for the
blocklist. All refs were combined; 16 redacted historical records blocked this
task's baseline check (exit 1).

Now working/index checks remain mandatory. Every commit and blob reachable from
every ref except `refs/orca/*`, plus HEAD and actual pre-push object IDs, is
checked. This includes remote-tracking refs and unusual namespaces, all parents,
deleted historical files, and checkpoints merged into ordinary branches. Pattern
checks also cover history and messages. Generic email patterns apply to content
and messages; ordinary Git identity email is not itself a finding, matching the
previous metadata policy. Metadata still receives blocklist, credential, private
key, access-key and account checks. Only the approved blocklist metadata fields
are excepted. Binary blobs are scanned without executing them.

Annotated tag objects are scanned before peeling, including nested tags, tagger
names/emails, tag headers and complete messages/signatures. Tagger identity uses
the same metadata pattern categories, with no tagger baseline. Every published
ref and actual pre-push object ID retains its tag chain; a raw object refspec
cannot hide a tag message. Non-tag/commit roots, target type mismatches, duplicate
tag headers, malformed identities, cycles, more than 64 tag levels, and structured
commit/tag objects larger than 8 MiB fail closed. Parse errors never fall back to
a peeled commit-only scan.

Commit identities are parsed from raw headers rather than formatted Git log
output. Only the four exact approved identity fields can be excepted. Every
other raw header, including structural headers, encoding, custom fields,
signature headers and embedded mergetags, is scanned. Continuations are scanned
both as lines and in unfolded forms. Unknown well-formed headers get no exception;
malformed headers, duplicate/missing required fields and unsupported identities
fail closed. These checks also apply when verifying the nine inherited commits.

Host-only commits reachable exclusively through `refs/orca/*` are scanned and all
their findings are emitted separately. Findings shared with published history
are emitted in publish scope and remain blocking unless they are exact approved
metadata. Tree/blob-only refs, shallow history, grafts, gitlinks and unmerged
indexes fail closed. Replacement-object interpretation is disabled for reads;
no refs are changed. Ignored/untracked files remain outside the original tracked
working/index contract; stage intended publication content before checking.

`bash scripts/check.sh` is the publish decision. `bash scripts/check.sh audit`
also returns failure for unresolved inherited or host-only findings. Both emit
deterministic JSON lines, with object IDs, field names, path hashes and line
numbers, never match values, original paths, identities or blocklist terms.
Do not describe a publish pass as a clean full-history audit.

## Frozen exception and trust

The baseline contains exactly nine immutable commit IDs and these exact field
sets, with no original values. A finding fingerprint is SHA256 of UTF-8
`commit-ID`, one NUL byte, then the uppercase field name. The commit object hash
is verified, so a changed metadata value changes the commit fingerprint. There
are 14 field matches: AUTHOR_NAME 7, AUTHOR_EMAIL 2, COMMITTER_NAME 3,
COMMITTER_EMAIL 2. The nine redacted entries are in
`scripts/security/metadata-baseline.json`; this file is the original inherited
exception set, not a template to regenerate from findings. Its bytes stay unchanged.

| Commit prefix (full ID in baseline) | Approved fields |
| --- | --- |
| `1618e117658b` | AUTHOR_EMAIL, COMMITTER_EMAIL |
| `93e61299e6e4` | AUTHOR_EMAIL, COMMITTER_EMAIL |
| `9b2c37bbcc3e` | AUTHOR_NAME |
| `9be24de29ea6` | AUTHOR_NAME, COMMITTER_NAME |
| `c3aeeff0294f` | AUTHOR_NAME, COMMITTER_NAME |
| `cec9bd2872dc` | AUTHOR_NAME |
| `d6bf11f50e14` | AUTHOR_NAME |
| `ebc86101c405` | AUTHOR_NAME, COMMITTER_NAME |
| `f41e93dfb87c` | AUTHOR_NAME |

The independently verified bootstrap raw-byte AND semantic digest is:

```text
67355aea54f957eda64ef81d7ab25041f940ba8e4a20d600ffa6597cea42fdf8
```

Canonical encoding is UTF-8 JSON, sorted keys, compact comma/colon separators,
no trailing newline, commit-sorted entries and sorted unique fields. Duplicate
JSON keys, extra keys, non-string IDs/fields, unknown fields, wrong counts,
missing/deleted/changed/extra entries and staged/working mismatches fail. Both raw
bytes and canonical semantics must match the external digest: even a whitespace
or trailing-newline edit fails, including staged edits with a restored worktree.
Each baseline commit must still be remote-ref reachable and reclassify as exactly
the approved metadata fields, with zero blocked message/content/pattern findings.
Remote reachability is a local consistency check, not fresh proof of server state.

### Separate owner-acknowledged merge metadata finding

`scripts/security/merge-metadata-exception.json` is a separate immutable control.
It accepts only commit `9fe3555febe7efd4f292dbd595c5a76d34b1f907`, field
`AUTHOR_NAME`, category `blocklist`, fingerprint
`582c40e051e2748fa60b5f35a13a6ec5ab38ec290fc524ed70d2a3b8b77d1976`.
Its exact raw SHA256 is
`08dac3132855b75f0a3a5513ae2cdecc3f7f4e60cbac3ed5635666d7ed7e633a`.
The scanner pins these bytes and includes the control in working/index/trusted
policy equality checks. Missing, reformatted, extended or changed controls fail;
there is no exception-digest environment input. The externally reviewed policy
must pin the scanner, guard, hook, check, original baseline and this new control.
Running candidate code with its own chosen policy SHA does not establish trust.

Every real commit read still verifies raw Git object hashes. The predicate needs
all four values together: another commit, field, category or reused fingerprint
is blocking. Credentials and every other finding in the approved field remain
blocking. Tests of this exact predicate use finding dictionaries, never fabricated
Git objects bearing the approved ID or new exceptions for synthetic commits.
The finding is emitted as `owner-acknowledged-unresolved-metadata`, counted
separately from `blocking` and `inherited_metadata`. Full history remains explicitly
UNRESOLVED; `audit` still fails. No raw identity or blocklist value is stored here.

Initial bootstrap sequence, authorized by item 78:

1. Verify the supplied private approval artifact bytes against the external
   digest before parsing, and copy only the approved commit/field manifest.
2. Stage this policy and tests. Supply the independently approved digest from
   the coordinator's trusted invocation, never from candidate configuration:

   ```sh
   TCS_BOOTSTRAP_BASELINE_SHA256=67355aea54f957eda64ef81d7ab25041f940ba8e4a20d600ffa6597cea42fdf8 bash scripts/check.sh
   ```

3. Run the offline regressions. Commit only after the staged gate passes, using
   the existing effective per-worktree blog identity. No bypass or history rewrite.
4. Freeze that exact policy commit for independent security review. The reviewer
   validates code, baseline and approval evidence, then the coordinator selects
   its exact immutable SHA. Merge additionally requires explicit owner approval.
5. Only then may the trusted invocation supply `TCS_TRUSTED_POLICY` for guarded
   publication or subsequent feature checks. Bootstrap digest mode cannot push.

`TCS_TRUSTED_POLICY` must be an externally selected full commit ID, never a
movable branch/tag. The policy checks working and index copies of check, scanner,
guard, hook and baseline against that pinned commit. Both trust modes together
are rejected. A changed candidate baseline AND changed verifier cannot establish
authority: run the independently reviewed verifier/guard from trusted bytes.
Self-checks in arbitrary candidate code are only accidental-tamper detection.
The trusted caller/CI must source executable policy from its pinned trusted base,
retain its external SHA, provide the approved runtime blocklist, fetch complete
candidate history, and check candidate working/index files. No candidate-provided
environment/configuration can select a new authority. Intentional policy updates
require another explicit approval and independent review; there is no automatic
baseline-update command or fallback to whatever nine findings happen to exist.

## Explicit local publication enforcement

After review, use the reviewed local guard with the externally supplied pinned
`TCS_TRUSTED_POLICY` and only fully qualified head/tag refspecs:

```sh
python3 scripts/guarded_push.py origin refs/heads/fix/scoped-publish-security-gate:refs/heads/fix/scoped-publish-security-gate
```

The trusted launcher must verify/load the reviewed guard and scanner before this
command; executing arbitrary candidate Python first would defeat this boundary.
The guard validates pinned policy equality, rejects mirror configuration/options,
wildcards, options, deletion/force/implicit/SHA-source refspecs and all Orca source
or destination refs. It freezes allowed source objects, scans, then invokes Git
with a command-scoped hooksPath and follow-tags disabled. A temporary private
directory holds the pinned hook/scanner; no persistent hook is installed. Git's
actual update list is rechecked in pre-push, including source/destination Orca
refs and every actual source object's full reachable history. The hook also
rejects mirror/explicit updates trying to publish Orca refs. Network/server
messages are suppressed to avoid leaking remote URLs or private diagnostics.

Updating existing `refs/heads/main` additionally requires the bounded merge form:

```sh
python3 scripts/guarded_push.py --merge "$APPROVED_BASE" "$APPROVED_FEATURE_HEAD" "$APPROVED_RESULT_TREE" origin refs/heads/local-merge:refs/heads/main
```

These are full object IDs selected by the trusted caller after independent review
and owner final authorization. Before invoking the guard, that caller must verify
the exact feature head/base against the approval and require all applicable checks
and hosted CI gates to pass for that exact head; missing or pending evidence means
HOLD. The guard does not query hosted CI or confer owner authorization. Local
synthetic checks do not demonstrate hosted CI status.

The guard verifies the hash of the merge object, exactly two ordered parents
`[approved base, approved feature head]`, its recorded tree, and the independently
computed `git merge-tree --write-tree` result. Conflicts fail closed. It preserves
the existing explicit main refspec support, freezes the candidate OID, runs the
publication scanner, then rechecks the advertised remote main head against the
approved base. Pinned runtime scanner/guard bytes and working/index policy controls
must agree; these checks detect tampering, not a malicious replacement launcher.
The private temporary hook receives only the frozen object IDs and rechecks the
actual pre-push OID, destination, advertised old OID, parents and computed tree.
The transport remains a normal non-force push. A concurrent remote update is
rejected; a concurrent actor's update is preserved rather than rolled back.
No persistent hook, configuration, remote or workflow is installed.

This is an explicit local task guard, not an absolute server security boundary.
Users can bypass it with another Git executable/invocation, `--no-verify`, a
different hooksPath, altered environment, or by executing modified local code.
No persistent hooks, global Git configuration, CI rules, branch protections,
receive hooks, repository access, or remote settings were installed/changed.
Enforcing arbitrary external pushes requires separately authorized server-side
ref rejection and trusted required CI/receive checks covering all pushed objects.
Ordinary branch protection alone does not necessarily prohibit arbitrary Orca
refs. A malicious actor controlling both verifier and baseline is outside local
self-check guarantees. Review/owner merge approval and release approval remain
separate. No feature-push permission is created by bootstrap success.

## Verification and unresolved status

Run synthetic tests without caches or network:

```sh
PYTHONDONTWRITEBYTECODE=1 python3 -m unittest discover -s tests/security_gate -v
```

Tests use temporary repositories and bare remotes, synthetic identities, and
an explicit test-only approval digest. The initial 12-test RED run failed because
the implementation was absent. The first GREEN run passed all 12 tests,
including allowed guarded publication and denied mirror/Orca/checkpoint updates.
The expanded suite has 18 tests. Additional cases cover schema corruption,
staged baseline tampering, both verifier/baseline changes, missing trust,
non-commit tags, all existing pattern categories, and actual Git pre-push
invocations to offline bare remotes. Actual mirror, explicit Orca-to-ordinary
refspec, and raw checkpoint-object pushes leave the receiver without any refs.

The first independent review required corrections for unscanned annotated tags,
formatted-log omission of raw headers, and semantic-only baseline digest checks.
Targeted RED commands against that first candidate were:

```sh
PYTHONDONTWRITEBYTECODE=1 python3 -m unittest discover -s tests/security_gate -v -k tag
PYTHONDONTWRITEBYTECODE=1 python3 -m unittest discover -s tests/security_gate -v -k headers
PYTHONDONTWRITEBYTECODE=1 python3 -m unittest discover -s tests/security_gate -v -k whitespace
```

The tag reproduction observed check 0, guarded push 0 and a created receiver tag
for blocked synthetic content; crafted raw headers and a whitespace-only baseline
mutation also passed. The correction adds raw tag/header inspection and exact
baseline-byte checks. The corrected suite has 30 tests, covering those failures,
clean annotated/nested tag pushes, tagger findings, real raw tag-object pre-push
rejection, malformed/type/depth/size/cycle rejection, raw signature/custom/header
continuations, duplicate identities, and baseline-header assurance. Cycle handling
uses a mocked invalid graph; the other object/transport cases use disposable
local Git repositories and bare remotes. Receiver refs remain unchanged on rejected
tag pushes. No network publication is used for regressions. The final correction
run passed all 30 tests in 44.085 seconds. Its staged publish check exited 0;
the separate full-history audit exited 1, with 14 inherited metadata fields and
18 host-only findings at that snapshot. These remain unresolved, not clean.

The real pre-staging check reported 21 publishable commits, 14 approved metadata
fields across nine commits, zero blocking publish findings, and two unresolved
host-only content findings in one checkpoint across 14 host-only commits.
These are observations at implementation time; future refs can change counts.
All-history status remains unresolved, and audit must exit 1. Generated caches
were neither deleted nor baselined; no history rewriting/ref deletion occurred.
The frozen candidate head and final staged/committed check results are supplied
with the review handoff. Independent review is mandatory before merge and before
using the policy to unblock feature pushes.
