# Localized editorial delivery

For ordinary article delivery, put a concise editorial summary in the existing
review section outside the copy-ready body. Follow the article language (Japanese
or English) and preserve [Delivery](platforms.md#delivery), metadata order and
[standalone delivery](../../technical-blog-editor/references/editorial-workflow.md#standalone-delivery).
Consolidate related items without omitting required counts, correction sources,
lint disclosures, suspected code defects or unresolved claims.

Cover accuracy, references, code, measured length, voice, publishing metadata and
unresolved issues using actual outcomes. Use a compact set of bullets; no full
engineering checklist is needed for an ordinary editorial response unless a
higher-priority instruction requires it. These are vocabulary examples, not
pre-filled results:

- 正確性・参考資料 / Accuracy and references — what was checked or remains unverified.
- コード・文字数 / Code and length — protection outcome, before/after counts and percentage.
- 文体・意図 / Voice and intent — manual assessment and missing context/samples,
  separately from deterministic validation.
- 公開用メタデータ・未解決事項 / Publishing metadata and unresolved issues — actual
  checks, pending visuals, conflicts and necessary next action; do not imply publication.

Say 未実行 or 未確認 with a reason when appropriate; English uses not run or
unverified. Do not translate machine-readable diagnostic rule IDs or statuses.
Keep detailed diagnostics available separately in task context or on request,
with sanitized field/layer traces under the [handoff](writer-editor-handoff.md).
Never dump profile values or private samples to make a report more detailed.

For experience-driven work, briefly distinguish supplied current-article context
from missing context and the manual preservation result. A comparison without
author context or a profile cannot certify voice; do not call instruction tests
or synthetic examples proof that the author's storytelling problem was fixed.

Where relevant, report whether manual review followed the supplied inquiry across
the body, and disclose any narrative concern still unresolved. Report saved-profile
resolution separately from supplied article context; neither a chosen pronoun nor
deterministic PASS establishes naturalness. Keep this concise rather than adding
a narrative score, mandatory story headings or a second engineering checklist.

## Precedence and engineering work

The article and editorial review are different deliverables from a code-change
handoff. This repository's root AGENTS.md defines repository checks and change
boundaries; host/session instructions may additionally require engineering
completion headings such as Status, Scope & Non-Goals, Files Modified, Checks &
Verification Run, Security & Secret Verification, and Residual Risk & Next Steps.
Those headings are not a platform article template or evidence of author voice.
This reference cannot remove, ignore or override mandatory higher-priority
reporting. If such reporting applies even to an article response, include the
required report outside the article and keep its editorial portion concise and
localized where permitted. Do not promise that these skill instructions alone
can suppress host-required headings. Preserve required diagnostics and disclosures.
