# Writer/editor handoff

Use this task-scoped handoff for substantial writing and editing in paired or
sequential mode. It supplements [shared personalization](author-personalization.md)
and [intent preservation](intent-preservation.md); it is not a second resolver,
profile schema, persistent record or requirement to create a file.

## Resolution trace

Before drafting, run the shared normal-invocation bootstrap when supported and
pass the same private result (resolved values plus sources) to both writer and
editor. Establish what is actually available. Record profile state as
supplied-and-valid, absent, inaccessible, invalid or manual/session-only; record
approved context and samples separately as available, absent or inaccessible.
A resolver PASS means valid resolution, not that a saved profile was found or
that samples were retrieved. An empty profile can resolve successfully. A sample
reference is not evidence that its content was accessed or analyzed. Use the bounded canonical bootstrap for normal invocation; never search other
private state. Retain its actual profile_state and resolved output.

Use the single foundation resolver. Its actual output is `resolved`, leaf-path
`sources`, `warnings` and `status`; it does not output a presence or sample-use
trace. Derive presence from actual authorized input/access, not the status. For
each applied field, retain its exact leaf name and returned source layer:
`skill_default`, `global`, `language`, `platform`, `project`, `document`, `current`.
For example, `first_person — language` is a field/layer trace, not a field value.
Use actual selectors internally when needed for resolution; redact private
project names, paths and source locations in diagnostics. A layer alone does not
identify whether a preference came from profile or approved memory; retain that
distinction only when the supplied input establishes it, otherwise mark unknown.
Do not manufacture field names, scopes or provenance to fill an empty result.

The writer passes the editor the same resolved preference context through the
authorized task context, not public logs. Keep private values out of trace,
reports and repository fixtures. Trace only field names, source layers, presence
states and task-local evidence IDs that do not encode private source details.
The editor confirms those fields/scopes before editing; do not silently restart
from skill defaults. If context was lost, resolve again from the same authorized
inputs or report handoff unavailable. A new explicit instruction requires fresh
resolution; apply its scoped override without saving it as a future preference.
Never infer missing preferences from the draft or claim an absent profile loaded.

## Supplied intent through revision

### Narrative preferences within the existing contract

Use already supplied current instructions and approved scoped preferences; do not
introduce a questionnaire. The following are semantic dimensions, NOT accepted
profile keys or six independently persisted fields:

| Dimension | Existing freeform preference field | Editorial application |
| --- | --- | --- |
| narrative_structure | `structure` | Let the supplied inquiry determine the next topic across the body. |
| sentence_rhythm | `tone` | Vary sentence and paragraph length naturally, retaining technical precision. |
| introduction_style | `structure` | Balance motivation, question and necessary setup without a long opening inventory. |
| transitions | `structure` | Connect the preceding finding or open question to the reason for the next topic. |
| reflection_style | `tone` | Preserve supplied reflection or a clearly framed conceptual inference and its uncertainty. |
| visual_emphasis | `editing_intensity` | Describe selective, sparse prose emphasis, subject to platform and code protections. |

These fields accept descriptive strings. Combine relevant guidance into one value
per field at the intended scope; do not encode these dimension names as extra
JSON properties. Resolve current field values above approved profile values using
the existing resolver. Resolution replaces a field's string, not individual
dimensions inside it: retain still-applicable guidance explicitly when composing
a current value, and never claim a per-dimension merge occurred. Do not add
motivation or experiences to preferences; keep article content in the existing
brief. No storage write or schema expansion is needed for session guidance.

Report actual saved-profile application separately from supplied current context.
The pure resolve API does not discover a profile automatically: an empty input
can PASS with no preferences. Normal invocation instead uses the authorized
canonical bootstrap, which can load a trusted approved profile and derive
applicable selectors without asking the user for a path or scope selector.
Only claim saved-profile application from actual bootstrap profile_state=loaded
and its resolved values and leaf sources, or from actual authorized explicit-API
inputs and selectors. A pure resolve PASS is not bootstrap proof. Otherwise report
session context only or profile application unverified, without searching private state.

### Minimal current-article context

For an experience-driven article, check the supplied current-task material before
drafting. A tone preference is not an article motivation, investigation question
or author perspective. If those are missing and matter to the requested story,
ask one short question, for example: 「今回、何が気になって調べ始めましたか？」
Reuse an already pending clarification; do not ask again or invent its answer.
While awaiting it, keep only confirmed material in the session brief and mark the
missing context outside the schema. Do not generate a personal introduction in
the meantime. If the author skips or requests a neutral explanation, use that
explicit session fallback, disclose the limited scope and leave motivation
unknown; never certify it as experience-driven voice. No questionnaire, saved
profile change or sample retrieval is required.

For a missing article-specific question with meaningful alternatives, offer
exactly three distinct, relevant suggestions plus free text and combinations.
Use suggestions to reduce answer effort, not to constrain the author's account.
For example, a synthetic comparison article could ask what prompted the inquiry:

- A — 既存構成との違いを理解したい。
- B — 運用や保守の負担を見直したい。
- C — 関連する形式やサービスの関係を整理したい。

「自由記述や A+C のような組み合わせでも回答できます」と添える。
These are proposed possibilities, never facts about the author before selection
or confirmation. Accept custom wording and combined answers faithfully, retaining
qualifications; do not add an unselected suggestion to the brief. If the author
already supplied the relevant motivation/question, skip clarification entirely.
For genuinely binary questions or those without three meaningful alternatives,
do not force three choices or pad them with near-duplicates. Free text and
combinations remain allowed wherever applicable. Apply answers only to this
session's current article; do not write saved memory or profile defaults.
An explicit current-article pronoun preference applies in its stated scope;
it neither requires first person everywhere nor establishes firsthand outcomes.

Reuse `central_question`, `motivation`, `main_argument`, `firsthand_observations`,
`limitations` and `protected_passages` in the existing article brief where supplied.
Omit unknown optional fields rather than supplying fictional content. A question,
opinion or reflection can be genuine supplied context without proving a measured
outcome. Keep the supplied wording/evidence pointer and distinguish it from
`firsthand_observations`; do not upgrade it to a TESTED execution claim. Apply
Studio's Claim evidence for technical claims, with no new schema or evidence labels.

### Semantic content preservation map

Pass the brief with the draft and a compact task-scoped map: existing brief field
or protected-passage ID → supplied evidence pointer → relevant draft location(s)
→ final location(s) → preserved, changed with reason, missing or not applicable.
This is an editorial working aid, not another serialized schema or public dump.
Use sanitized IDs/states in reports; keep approved content in authorized context.
The editor checks the actual source and passage meaning, not just the map's labels.

Let the actual supplied question/motivation ground the introduction, the supplied
perspective guide relevant explanation and trade-offs, and the ending return to
what was answered or remains uncertain. Use these locations only where relevant;
do not force story headings, repeated pronouns, a fixed narrative arc or first
person throughout. Natural Japanese should connect the author's reason for caring
to the technical explanation, rather than add cosmetic 「私は」 to documentation.
Retain technical qualifications and distinguish official facts from interpretation.
During technical review and shortening, recheck the map so genuine uncertainty,
questions and reflections are neither erased nor converted into confident results.
If a necessary factual correction conflicts with supplied perspective, explain
the conflict instead of silently preserving an inaccurate claim or deleting intent.

Across body sections, extend the existing preservation map only where useful:
which supplied question is this passage answering, what evidence answers it, and
what remaining question makes the next topic necessary? Read the actual sequence,
not just the introduction and conclusion. Remove generic repeated transitions;
use short genuine questions or a direct connection when supported, without
requiring a question in every section. Prefer natural, varied sentences over a
uniform documentation template decorated with pronouns. Keep emphasis sparse and
purposeful, respecting supplied wording and platform restrictions.

Practical hypothetical situations may clarify a conceptual trade-off; explicitly
label them illustrative and keep their premises conditional. They are not the
author's deployment, adoption decision, feelings or measured result. A reflection
may express supplied thinking or a supported conceptual inference, clearly framed
as such; never invent a personal opinion or experiment. Do not force first person.
Consolidate duplicate global disclaimers when their meaning is unchanged, while
retaining precise qualifications next to each affected claim. Technical review
and shortening must preserve protected facts, uncertainty and code/reference
protections, rather than flatten the inquiry into a service feature inventory.

Carry the compact brief and task-local evidence pointers with the draft. Identify
the supplied motivation, perspective/decision rationale, genuine questions,
uncertainty and reflections, plus protected passages. Mark each relevant item
supplied, missing or not applicable; these are content provenance states, not
new claim-evidence labels. Approved samples guide style only within their scope;
they do not establish a new experience or factual outcome for this article.

Before and after each edit, including length recovery, compare these items with
the source and final text. Preserve their meaning and qualifications; do not
replace them with generic service benefits to save characters. Shorten repetition
and unsupported promotion first. Do not force first person, anecdotes, motivation
or questions where none were supplied. Missing context stays missing. Apply the
existing [Author voice](editorial-preferences.md#author-voice), new-versus-supplied
opening policy and [Length guard and Code protection](../../technical-blog-editor/SKILL.md)
unchanged. A necessary conflict is reported under the existing review limits.

## Two separate outcomes

Record deterministic protection results separately from manual semantic voice
assessment. Phrase preservation can show that a configured string survived; it
cannot show that the author's perspective survived in context. A Quality Gate
PASS cannot certify voice, intent, factuality or publication readiness. Report
semantic assessment as manually reviewed with evidence pointers and remaining
concerns, or unverified with a reason. Without approved samples, sample-based
voice matching remains unverified even if supplied intent was manually preserved.
Do not turn missing samples into a fabricated voice score or publication blocker
by itself; essential factual/intent gaps follow existing review rules.

For fresh model UAT, test an actual writer-to-editor pass and shortening on
synthetic approved context, then compare meaning against the brief. Instruction
link checks, resolver unit tests and curated before/after fixtures are useful
regressions; none is evidence that a model followed the handoff on an actual run.

A public-brief comparison without current author context or an authorized profile
cannot certify author voice or isolate a cause of generic writing. Report that
methodological gap. Synthetic context and instruction regressions do not establish
that this patch fixes an actual author's storytelling; fresh model UAT and the
author's assessment remain separate and necessary for that acceptance claim.
