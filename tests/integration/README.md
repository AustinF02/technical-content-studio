# Integration preservation and review checklist

Base: `cec9bd2872dcb572e52942f1eb47a98382627ff1` (fetched origin/main).
No commit, merge, publication or release is authorized by passing these tests.
Source snapshots are staged artifacts, not commits; `source-provenance.json`
records each owned source worktree, file, SHA-256 and index/worktree agreement.
Only those 32 artifacts were copied; no private blocklist, real profile or cache.
Recheck source drift before handoff. Never edit the source worktrees.

## Old rule to new rule inventory

`original-rules.json` inventories all 41 original SKILL rule paragraphs by source
heading and normalized SHA-256. Integration tests require every paragraph to exist
in the new entrypoint/reference set; only whitespace and parenthesized relative destination directory
normalization are ignored. This is a preservation assertion, not semantic evidence.

| Original rule group | Destination | Treatment |
|---|---|---|
| Studio introduction, supplied author context, no fabrication | Studio SKILL | Preserved |
| Studio Routing and output, scope, defaults, evidence-before-edit, Delivery | Studio references/article-workflow.md | Moved intact; relative links adjusted |
| Three-subagent workflow, sequential fallback, P0–P3, two cycles | Studio SKILL | Preserved; no second severity definition |
| Research and accuracy, Claim evidence, source scopes, actual results | Studio SKILL | Preserved; single evidence definition |
| Writing and checks, platform syntax, figures, preview/script counts | Studio references/article-workflow.md | Moved intact |
| Presentation routing, Japanese 750–950 characters, timing caveat | Studio SKILL | Preserved |
| Editor introduction and author voice | Editor SKILL | Preserved |
| Editor Output modes, Edit and verify, technical review first | Editor references/editorial-workflow.md | Moved intact; relative links adjusted |
| Automated language checks, no installs/--fix, disclosure scope | Editor SKILL and existing lint files | Preserved |
| Length guard ±10%, visible prose AND code, exclusions, exception approval | Editor SKILL | Unchanged |
| Code protection, typo disclosure, separate semantic fix request | Editor SKILL | Unchanged |
| Standalone delivery, factual correction citations, counts, metadata | Editor references/editorial-workflow.md | Moved intact |
| Paired studio workflow, final review, internal notes | Editor references/editorial-workflow.md | Moved intact |
| Editorial priorities, JP/EN style, voice/openings, punctuation, emoji | Existing editorial-preferences.md | Byte-for-byte unchanged |
| Hatena scoped CSS, wrapper, greeting, code folding and figures | Existing platforms.md and assets/hatena-style.html | Byte-for-byte unchanged |
| Qiita notes/cards/emphasis/code, Medium outline/preview | Existing platforms.md | Byte-for-byte unchanged |
| Chat-first/export approval, body/review/tags/title order, description | Existing platforms.md | Byte-for-byte unchanged |
| Citation placement, primary sources, hybrid list, deduplication | Existing references-policy.md | Byte-for-byte unchanged |
| Confidentiality, identifiers, account/credential checks | Existing publication-hygiene.md | Byte-for-byte unchanged |
| Slides, evidence, layouts, typography, render review and timed script | Existing presentations.md | Preserved except explicit palette changes below |
| Existing check_content and all textlint scripts/config/dictionaries | Existing paths | Byte-for-byte unchanged |

## Every material change

- Primary entrypoints now route to a shared private profile resolver, progressive
  onboarding, approved memory and sample/intent references. These are additions;
  explicit task instructions override saved settings and trivial tasks skip setup.
- Full workflows move to references to avoid loading them for narrow requests.
  Relative Markdown links change to their new locations. References to “below”,
  “step 2” and original script paths in the moved text refer to the named original
  Studio/Editor workflow or skill root, not the reference directory.
- The two old JA/EN free-form palette question examples become catalog P1's
  exactly-three suggestions plus free text. The palette wait, specified template,
  same-deck reuse and all layout rules remain. An explicit scoped reuse default
  can answer future palette questions; a saved color alone cannot.
- The existing spoken-script file command remains for authorized file workflows.
  Chat-only counting may use the exact final string in memory with the same
  non-whitespace Unicode measure and scaled bounds; report that method honestly.
  This explicitly relaxes mandatory temporary-file creation, not timing/count rules.
- Final-artifact verification adds supported read-only Markdown checks without
  changing length or code rules. Unsupported/disabled/unavailable checks stay
  distinct; textlint inside this validator remains UNVERIFIED. HTML extension is
  deferred; existing manual Hatena checks and CSS remain.
- README adds bilingual setup/resume/profile/sample/feedback/quality/recovery and
  host-evidence instructions; original prompts, language links, diagrams, examples
  and sample slides remain. Manifest descriptions advertise the scoped additions;
  version remains 0.1.17 pending Forge's decision after verification.
- Ignore rules add exact private state filenames/private-samples and Python caches.
  They do not make storing private material in this repository acceptable.
- Offline CI runs syntax, reference integrity, preserved-rule/asset checks and
  stdlib regressions. It does not create a blocklist or replace the separate
  inherited-history security gate. CI itself is not yet hosted-run evidence.

No original rule was removed. No original source-of-truth/security policy was changed.

## Reproduction and limits

Run `python3 -B scripts/verify_offline.py`. Run performance/boundary probes with
`python3 -B tests/evaluation/run_evaluation.py --post-fix-probes`.
The offline suite covers 25 foundation, 38 quality, 2 catalog unit tests and
55 article / 44 preference / 36 catalog independent assertions. Integration
checks separately validate preservation/provenance/references/manifests.
The 18 semantic prompts and 25 host cases remain distinct manual evaluations;
they are not executable assertions or real-host compatibility passes.
Any local representative self-assessment must record actual output and rubric
scores separately and cannot replace an independent installed-host assessment.
No business outcome or genuine voice-satisfaction target has been achieved here.

## Reviewable stacked sequence (proposal only)

Round-one documentation correction: README's bilingual host matrix now separates
official documented capabilities (linked sources, checked 2026-12-26), repository
installation guidance, actual local Python execution, expected fallback and
UNVERIFIED/unsupported behavior. Quick UI import and web/desktop sandbox limits,
Claude local versus Cowork/cloud, Kiro IDE/CLI versus web/mobile, and ChatGPT
surface/plan/admin constraints are explicit. This is documentation verification,
not a new real-host compatibility test. Reviewer semantic observations must be
reported from case-level evidence; no historical fixture snapshot is rewritten
as if it were a new execution result.

1. Independently reviewed inherited-history security policy, owned separately.
2. Foundation: schemas, resolver/storage/memory APIs, neutral examples, 25 tests.
3. Onboarding catalog/routing, then approved samples/intent/memory references.
4. Quality Gate CLI/config/result contracts and 38 tests.
5. Independent synthetic evaluations, both primary skill integrations, bilingual
   documentation, preservation tests and offline CI, with dependency-specific
   smaller commits as Forge chooses.
6. Optional separate Hatena HTML parser/fixtures later.

Propose version 0.2.0 consistently in both manifests after integration verification
and Forge review; do not publish or apply a release tag. Security clearance and
independent final integration review are still required before any feature commit.
No huge single PR, merge/main push, auto-install, telemetry or global config change.

## Round-one correction verification

Five approved owner files were refreshed from stable working-tree reads. Foundation
hashes are locally observed, with no externally supplied match claimed; all three
quality hashes match the coordinator-supplied values. The provenance retains prior
hashes. The evaluation runner changes only its assigned quality-source fingerprint;
the 135 fixture assertions and seven boundary expectations remain unchanged.

Executed after import: foundation25, quality38, catalog2, integration5 and independent
55 article/44 preference/36 catalog assertions passed. Seven boundary probes passed;
five fresh CLI processes for a 3,495-byte synthetic article took 35.748–39.512 ms
(mean37.723 ms), identical stdout. Source fingerprints stayed stable.

The round-one reviewer supplied all18 actual current-host semantic responses and
provisional model rubric scores (each4/4). These are model exercises, not human
ratings or completed isolated-host protocol;25 other-host cases remain UNVERIFIED.
Historical evaluation snapshots retain their original execution scope; the automated
harness does not execute semantic prompts. Round-two independent review remains
pending. PyYAML-based quick validation remains unavailable; no dependency installed.
Security candidate clearance is absent; no policy edit, commit or push is permitted.
