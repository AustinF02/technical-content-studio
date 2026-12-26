# Editorial Quality Gate (Markdown, contract v1)

This read-only Python 3 validator compares supplied revisions without network,
external AI, shell execution, automatic installs or article writes. It complements
the editor's existing **Length guard** and **Code protection**; their governing
rules remain in [the editor](../SKILL.md). Deterministic PASS covers only enabled,
supported checks. Factual support, technical semantics, author intent, genuine
voice, confidentiality and publication readiness still require editorial review.
It is not an AI-text or human-authorship detector.

## CLI and chat-only input

From the repository root:

```sh
python3 skills/technical-blog-editor/scripts/validate_revision.py \
  --original original.md --revised revised.md --config validation.json --format json
python3 -m unittest discover -s tests/quality_unit
```

All paths identify caller-supplied UTF-8 files. `--format text` provides a readable
summary. The JSON default also applies to input errors; no source excerpts,
destinations, filenames, host paths or exception text are printed. File suffixes
do not select a parser. `input_format` supports only `markdown`; HTML is rejected
with exit 2. Never run the existing textlint command automatically through config.

When filesystem access is unavailable, use `--stdin --format json` and send one
JSON object to standard input (no article files required):

```json
{"original":"# Test\nBody.","revised":"# Test\nBody.","config":{"schema_version":1}}
```

Do not combine `--stdin` with path options. In hosts without Python execution,
manually compare block sequence/content, reference destinations, visible length,
configured metadata and expressions. Report those checks as manual or unverified;
do not fabricate a validator PASS. Do not create files merely to enable validation.

## Configuration

The authoritative complete key/type contract is
[revision-config.schema.json](../schemas/revision-config.schema.json). Unknown
keys, duplicate JSON keys, nonfinite numbers and malformed values are rejected.
No user regex, scripts, arbitrary commands, imports or tool paths are accepted.
Each check accepts `enabled` and `required`. `required` determines whether
unavailable verification causes exit 3; it does not downgrade a real violation.
Explicitly disabled checks are separate from the `checks` array.

Minimal config is `{"schema_version":1}`. It enables required `code`, `links`
and `length` checks. No platform or universal tag count is inferred. An example
of explicitly supplied platform metadata and scoped expressions:

```json
{
  "schema_version": 1,
  "tags": {"values": "compute storage", "count": 2, "separator": " "},
  "phrases": {
    "rules": [
      {"text": "limitations", "kind": "required", "scope": "body", "match": "word"},
      {"text": "guaranteed", "kind": "excluded", "severity": "warning"}
    ]
  },
  "patterns": {
    "enabled": true,
    "sentence_endings": true,
    "repeated_headings": true,
    "threshold": 3,
    "expressions": [
      {"text": "本記事では", "scope": "article_start", "threshold": 1},
      {"text": "In addition", "scope": "sentence_start", "threshold": 3},
      {"text": "することが可能です", "threshold": 3}
    ]
  }
}
```

Tags are external metadata in `tags.values`, either an array or a string split
on the configured separator (`" "`, `","`, or `", "`; default ASCII space).
Only a supplied `count` constrains count. Values must be nonempty, trimmed,
case-insensitively unique, and contain no whitespace, commas or hashes within a
tag. Repeated/trailing separators create empty values and fail. This validates
the supplied metadata, not a platform API or metadata embedded in the article.

Expressions use case-sensitive literal matching by default; `match: "word"`
uses Unicode word boundaries to avoid matching `I` inside `IAM`. `scope` is
`all`, `headings` or `body`. Code, destinations, final references, blockquotes,
and paired Japanese corner or double quotation marks are excluded, including
balanced multiline and nested spans. Backslash-escaped delimiters remain literal
prose; they do not begin/end an excluded span. Unbalanced quote delimiters make
enabled phrase/repetition checks UNVERIFIED, preserving code/link/length checks.
Single apostrophes are not interpreted as quote syntax. No automatic replacements occur.
Set `severity` to `warning` or `error` (default error).

Repetition diagnostics are opt-in warnings: literal phrases/filler expressions,
sentence-start transitions, article body openings (excluding headings), identical headings and a bounded
set of Japanese sentence endings. Configure expression thresholds individually
or use the check's threshold (default 3). These are review candidates, not proof
of poor writing or authorship. Sentence splitting is a simple punctuation/newline
heuristic; it is not linguistic analysis. No implicit banned phrase list is used.

## Protected code and references

Fenced blocks use backticks or tildes, at most three leading spaces, at least
three marker characters, and a closing fence of the same character at least as
long as its opener. Shorter and opposite fences inside a longer block are literal
code. CRLF and CR normalize to LF in both inputs; all other code whitespace and
content, including trailing content newlines, is significant. Fence spelling and
length may vary without changing code. Language/info strings are protected.
Block indexes are one-based; changed, added, removed and reordered blocks fail.

Explicit authorized edits remove only the listed original/revised blocks from
the ordered comparison. Other blocks remain protected:

```json
{"schema_version":1,"code":{"authorized_changes":[{"original_index":1,"revised_index":1}]}}
```

Use `revised_index: null` for authorized removal or `original_index: null` for
authorized insertion. Indexes must exist, be unique on each side, and not both
be null. Authorization records the caller's instruction; the validator cannot
prove permission or technical correctness. A separate length authorization may
also be needed when a block edit changes article length.

Inline links/images, same-line reference definitions and explicit/collapsed/
shortcut reference links, plus HTTP(S) angle autolinks, are supported. Code is
excluded. URL queries and fragments are compared exactly, with Markdown entities
decoded; no destination is fetched. Unused definitions remain protected. By
default every distinct original destination must remain present (counts and link
order are not checked). `links.required_urls` explicitly selects the protected
set instead. Authorized replacements are objects with `from` and `to` strings in
`links.replacements`. Diagnostics identify only configured reference indexes,
never destination content, credentials or query strings. Presence is not evidence
that a URL supports a factual claim. Unadorned bare URLs are outside this check.

## Length measurement

Default `visible_codepoints` applies the editor's existing method: Unicode
codepoints excluding whitespace, including visible title, headings, prose,
lists, pipe-table cells, captions, punctuation and displayed code. Markdown
markers, destinations, reference definitions and the final section headed
exactly `References` or `参考資料` are excluded; entities in prose are decoded.
Inline/fenced code is counted literally as displayed. Keep feedback and metadata
outside the supplied article inputs. The inclusive default bounds remain ±10%.

English articles use the same codepoint default for backward compatibility;
English word count is not silently substituted for Japanese character count.
An explicit instruction can choose `prose_codepoints` (excludes inline/fenced
code) or `english_words` (ASCII letter/digit runs, with internal apostrophes or
hyphens, excluding code). These are alternate measurements, not global changes
to the existing guard. Set `length.authorized: true` for any alternate measure,
nondefault tolerance or explicit `min_ratio`/`max_ratio` transformation. Example
authorized shortening:

```json
{"schema_version":1,"length":{"authorized":true,"min_ratio":0.5,"max_ratio":1.1}}
```

Metrics report measure, original/revised counts and percentage change (rounded
to six decimals). Comparisons use unrounded ratios. Zero original measured length
is UNVERIFIED, because percentage change is undefined; it is not a false PASS.

## Bounded targeted recovery

When length fails, first inspect the actual counts rather than treating a nonzero
exit as a runtime failure. The optional read-only planner uses the existing
validator API and never writes or rewrites an article:

```sh
python3 skills/technical-blog-editor/scripts/plan_revision_recovery.py --stdin
```

Send one JSON object with `original`, `revised`, `config` (the same validator
configuration), and `corrections` (an initially empty array). For authorized
existing files, the equivalent options are `--original`, `--revised`, `--config`
and zero to two `--correction` paths. No article files are required for stdin.
The planner reports `attempts`, each containing the untouched validator result,
`validator_exit`, and `length_recovery` when applicable. It never echoes input
strings or paths. Its top-level `status` describes the last supplied candidate,
and `corrections_used` counts supplied edits. `voice_status` stays UNVERIFIED:
deterministic checks cannot certify the author's actual voice or factual intent.

Recovery gives exact integer `minimum`/`maximum`, `direction`, `required_change`,
and a modest in-range `safety_target` with `change_to_target`. The margin is half
a percent of baseline, rounded up and clamped within the permitted interval.
For 2350 → 2589, the maximum remains 2585: reduce by at least 4; a suggested
target is 2573 (16 fewer), not a changed tolerance. The planner mirrors the raw
validator's existing inclusive comparison and epsilon; it does not change it.

`minor` means the violation is no more than 1% of baseline, rounded up (minimum
one measured unit); this selects guidance, never acceptance. For minor cases,
review redundant sentence wording and make only faithful micro-edits. Preserve
code, URLs, facts, references, supplied concise wording and voice. Never regenerate
the whole article, impose first person, pad content, or apply automatic linguistic
rewrites. A suggested target is optional: do not cut meaningful content merely
to hit it. Larger conflicts or faithful corrections that cannot fit require
editorial review and explicit instruction under the existing Length guard.

Keep one original baseline and configuration throughout: initial measurement,
then at most two targeted edits and revalidations. Submit each actual edited
candidate in `corrections`; at most two are accepted, and all are checked against
that original. Revalidate the exact final output after the last change. Do not
retry unchanged deterministic failures or reset the baseline/budget to gain more
attempts. If still outside bounds, report editorial FAIL with counts and the
unresolved conflict. No new-article exemption or new/user-supplied mode is enabled:
existing articles use the supplied original; new articles use the actual completed
internal pre-edit draft as already required by the editor.

Raw validator exits/envelope below are unchanged. The separate planner labels
invalid input, missing files and caught runtime exceptions `ERROR` with exit 2,
without an editorial verdict or exception details. Valid violations remain FAIL
(exit 1), warnings remain WARN, and unsupported verification remains UNVERIFIED.
An external execution failure or absent/malformed result is technical ERROR,
never editorial FAIL or PASS. Without execution, report UNVERIFIED. A host's
generic failed-tool badge alone does not distinguish these cases: inspect the
actual exit and valid result. Technical faults consume no editorial correction;
stop and resolve them separately without expanding the two-edit budget.

## Result and failure contract

[validation-result.schema.json](../schemas/validation-result.schema.json) defines
the envelope: `schema_version: 1`, `status`, `checks`, `disabled_checks`.
Each check has `rule_id`, `status`, `issues`; length also has `metrics`. Every issue
contains `rule_id`, `severity`, `location`, `explanation`, `recovery`. Locations use
`source: original|revised`, optional line and block index, never a filesystem path.

Order is stable: code, links, length, tags, phrases, patterns, textlint. Issues use
document/config order; input errors use the `input` rule. No timestamps or random
identifiers appear. Overall priority is FAIL, then UNVERIFIED, then WARN, then PASS.

| Exit | Meaning |
| --- | --- |
| 0 | Completed without blocking violations; warnings or optional UNVERIFIED may remain |
| 1 | At least one blocking violation, including when other verification is unavailable |
| 2 | Invalid input/config/encoding/format or execution prerequisites |
| 3 | No blocking violation found, but required verification was unavailable |

`textlint` is disabled by default. If enabled it always reports UNVERIFIED here;
this validator does not run external tools or infer a pass from installation.
Use the existing approved textlint workflow separately and record its actual
result. `required: true` turns this unavailable check into exit 3. Do not install
dependencies or weaken checks to obtain PASS.

## Supported subset, safety and follow-up

This small standard-library parser is deliberately conservative, not a complete
CommonMark implementation. Flat ATX headings, paragraphs, lists, outer-pipe
tables, blockquotes, same-line inline code and the links/fences described above
are supported. Use blank lines around container blocks. Raw HTML, indented code,
container-nested fences, lazy blockquote continuation, multiline inline code,
multiline link definitions, complex/nested/escaped link labels, ambiguous bracket
syntax, frontmatter, footnotes and math extensions need manual verification or a
future parser extension. Detected unsupported/malformed syntax makes affected
enabled checks UNVERIFIED; required checks then cause exit 3. Unmatched emphasis
markers are literal Markdown text. Unsupported extensions are not promised as
fully detectable. Article limits: 1,000,000 UTF-8 bytes each, 16,000 codepoints
per line; stdin envelope 4,000,000 bytes. Config arrays and literal expression
lengths are bounded by schema. No unrestricted custom regex is accepted.

Inputs stay local and unchanged. Reports intentionally omit every source/config
string to avoid disclosing private material. This does not scan articles for
secrets or certify content safe to publish. Do not log raw inputs in integrations.

Local measurement on Python 3.15.0: a 23,913-byte synthetic article took a median
0.0409 seconds and maximum 0.0537 seconds across five fresh CLI processes. After
the input-boundary fixes, a 28,071-byte mixed Japanese/English synthetic article
took 0.0556 seconds in a fresh process. These are local observations, not a
cross-platform performance guarantee. Unit tests are synthetic and exercise both
stdio and read-only file modes; independent broader fixture evaluation remains
separate from this implementation's tests.

Integration proposal for the implementation lead: add an opt-in pointer from the
existing Editor full-article checks, passing explicit metadata and author-approved
exceptions without altering the primary rules. Preserve textlint's own result
and the manual factuality/voice review outside deterministic PASS. This worker
does not edit SKILL.md, root README, manifests, CSS or check_content.py.

Hatena HTML remains a separate optional extension: wrapper, stylesheet/default CSS,
structural checks, protected HTML code and reference preservation require their
own parser and fixtures after Markdown review. No HTML support is claimed here.
