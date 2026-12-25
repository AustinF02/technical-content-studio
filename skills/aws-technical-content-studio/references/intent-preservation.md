# Intent preservation / 意図の保持

For substantial drafting/rewriting, form a compact article brief from supplied
material. It is a task summary, never private reasoning or a chain-of-thought
transcript. Use a user-visible summary or structured artifact only when useful
or requested; do not mandate file creation, outline approval or an extra review
turn. Read only the relevant references for the requested work.

## Compact brief / 簡潔な記事要約

Include relevant items, omitting unsupported details:

- Central question, motivation and main argument.
- Audience and requested language/platform/format.
- Firsthand observations, confirmed facts and technical decisions.
- Required references and important limitations.
- Must-preserve passages, explicit exclusions and claims requiring verification.

Use the foundation `article-brief.schema.json` if a structured brief is needed.
Retain supplied evidence pointers; follow Studio's **Claim evidence** definition
instead of inventing new evidence labels. An unexecuted experiment is not a
result. Unknown motivation stays unknown; ask only when missing information
materially affects factual accuracy or intended meaning. Never ask the author
to invent an experience to satisfy an outline.

本格的な執筆・書き直しでは、中心の問い、動機、主張、読者、観察・事実・技術判断、
参考資料、制約、保持する箇所、除外事項、要確認の主張、出力形式を必要な範囲で整理する。
これは作業の要約であり、非公開の思考過程ではない。毎回の構成承認やファイル生成は不要。
動機が不明なら創作せず、正確さや意図に影響する場合だけ確認する。

## After drafting / 執筆後の照合

Compare against the source and brief:

- The original motivation remains and the main question is answered.
- The author's interpretation survives; no experience, attendance, achievement
  or conversation was invented or upgraded.
- Uncertainty did not become unsupported certainty; limitations and technical
  conditions remain intact.
- Firsthand observations remain distinct from documentation.
- Quotations remain accurate and technical meaning survives localization.
- Protected passages, exclusions, required references and requested formatting
  remain intact.

Preserve identified handwritten passages unless rewriting is requested. Do not
assume all supplied text is handwritten. When provenance is unclear, preserve
distinctive original language and avoid unnecessary rewriting. Existing rules
for the opening, factual checks, [Code protection and Length guard](../../technical-blog-editor/SKILL.md)
still apply. A request for comprehensive restructuring does not waive them.

原文と照合し、動機・問い・解釈・制約・引用・技術的意味が残っているか確認する。
参加を登壇に変えたり、未確定事項を断定に変えたりしない。手書きと指定された文章は
書き直しの依頼がない限り保持し、来歴不明の特徴的な表現も過剰に直さない。

Prefer concrete motivations, actual observations, practical implications and
genuine limitations. Flag generic promotion/repetitive templates in context;
do not force personal anecdotes, rhetorical questions or a single narrative
pattern. Report unresolved concerns outside the copy-ready article, using the
existing Studio severity/review limits. This checklist is manual semantic review,
not an automated truth or voice score. See the
[evaluation cases](../../../tests/onboarding_unit/README.md).
