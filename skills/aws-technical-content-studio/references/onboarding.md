# Progressive author onboarding / 段階的な初期設定

Shared by Studio and [Technical Blog Editor](../../technical-blog-editor/SKILL.md).
Load this reference only for explicit setup or consequential missing preferences.
Cloning or installing the repository does not run setup. These are host-executed
instructions, not an installed interaction engine or a background service.

## Routing / 質問を出す条件

1. Read the request and accessible, explicitly authorized preferences using
   [author-personalization.md](author-personalization.md). Current instructions
   already answering a question are sufficient; never require setup to execute
   a sufficiently specified request.
2. For tags, minor title/HTML corrections, narrow proofreading, straightforward
   translation with sufficient instructions, or explaining skill behavior, execute
   the requested scope without onboarding or a full article workflow.
3. For a first substantial draft or rewrite, choose only consequential unanswered
   Q1–Q5, at most three initially. Prefer tone, audience and editing intensity when
   those affect the work. Do not ask an irrelevant question to fill a quota.
4. Ask unanswered Q6–Q9 only when structure, formatting or platform selection is
   needed. Preserve existing platform/default delivery behavior when sufficient.
   Ask Q10 only when persistent correction handling becomes relevant.
5. Explicit setup can cover the entire catalog in small groups; allow partial
   answers, skip and later resume. Returning users receive only consequential
   missing questions for this task, never the complete questionnaire again.

日本語でも同じ判断を使う。初回の本格的な執筆・書き直しでは Q1〜Q5 のうち
結果に影響する未回答項目だけを、最初は最大3問聞く。Q6〜Q9 は必要なとき、
Q10 は保存が関係するときに聞く。十分な指示があればそのまま実行する。
タグ、軽微なタイトル・HTML修正、狭い範囲の校正、指示が十分な翻訳、機能の説明には
初期設定を挟まない。初期設定を省略しても利用できる。

## Questions and answers / 質問と回答

The canonical bilingual wording is in
[onboarding-questions.json](../examples/onboarding-questions.json). Load only the
selected entries. Every onboarding or confirmation question must present exactly
three suggestions, labeled A/B/C, plus a separate invitation to type a custom
answer. Free text is an input channel, never a fourth selectable option.
Use native controls only when they can meet this contract; otherwise show text.
For missing essential information outside the catalog, formulate three relevant
suggestions and allow free text using the same interaction contract.

Use stable catalog IDs in grouped answers: `Q1B Q4B Q5A`, or number only the
displayed questions as `1B 2A 3C` and retain that display-to-ID mapping in session.
Do not interpret `1B` as Q1 if the displayed first question was Q4. Free text may
replace or supplement an answer; apply the user's meaning instead of forcing a
nearest option. Resolve a consequential ambiguous answer only; keep other answers.
Pronoun selection never establishes identity or gender.

どの質問・確認も A/B/C の3案と、選択肢とは別の自由記述案内を表示する。
`1B 2A` の一括回答は、実際に表示した質問番号と対応させる。
自由記述、部分回答、「今回はスキップ」「後で再開」を受け付ける。
一人称から性別・属性を推測しない。

`skip setup` / 「初期設定をスキップ」 uses existing safe defaults for this session.
Do not reoffer skipped questions within the same task unless newly essential or
requested. `resume setup` / 「初期設定を再開」 continues relevant unanswered items.
Session answers and skip state disappear when the host loses session context;
do not claim cross-session resume without accessible authorized storage. A partial
profile has no invented completed/skip metadata: inspect applicable resolved
values and current instructions. Existing skill defaults are usable fallback,
not evidence that the user answered a question.

## Presentations / プレゼンテーション

For deck creation/redesign, apply the existing
[runtime palette check](presentations.md#runtime-palette-check-and-layout).
P1 replaces the question wording only at integration; it does not remove the wait
for a palette answer. Until the user explicitly changes reuse behavior, confirm
the palette per new presentation. A supplied palette/template or instruction to
keep the theme answers the question. Reuse confirmed colors for the same deck's
revisions. P2/P3 are optional consequential design questions, not a mandatory
interview. P4 is relevant only when reuse is discussed. Outlines, articles,
speaking scripts, reviews and content-only edits preserving design skip P1–P4.
Selecting P4B authorizes a future default only in the supported authorized scope;
session-only hosts explain that it was not saved. Never infer consent from silence.

配色・テンプレートが指定済みなら聞き直さない。同じ資料の修正では確定済み配色を使う。
新しい資料の配色確認が既定。再利用の明示指示がある場合だけ扱いを変える。
アウトライン・記事・台本だけの依頼にはデザイン面談をしない。

## Example interactions / 対話例

English, first substantial rewrite with tone known:

> Two preferences would affect this rewrite. 1. Primary audience: A. Beginners.
> B. Practicing engineers. C. Experienced professionals and architects.
> 2. Editing intensity: A. Light proofreading. B. Balanced editing.
> C. Comprehensive restructuring. You can type a custom answer for either,
> reply together such as `1B 2A`, or skip setup.

日本語、文体が指定済みの本格的な書き直し:

> 今回の書き直しに関係する2点だけ確認します。
> 1. 主な読者は？ A. 初学者。B. 実務に携わるエンジニア。
> C. 経験豊富な専門家・アーキテクト。
> 2. 編集の強さは？ A. 軽い校正。B. バランスの取れた編集。C. 構成からの全面的な編集。
> それぞれ自由記述もできます。`1B 2A` の一括回答や、初期設定のスキップも可能です。

For complete profiles or instructions: perform the work with no setup prompt.
For unavailable storage: explain once that answers apply to this session only;
do not interrupt every task with the same warning. See
[manual host evaluation](../../../tests/onboarding_unit/README.md).

Normal invocations use the [canonical bootstrap](author-personalization.md#normal-invocation-bootstrap-bounded-read-consent-only-save).
Use its actual resolved values to skip answered questions, not a manually empty
profile. First-session answers need explicit save consent; a fresh later session
can discover that trusted approved profile with a topic-only request.
