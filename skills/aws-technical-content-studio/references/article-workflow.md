# Full article workflow

Read for substantial articles or full proofreading; use the entrypoint for narrow tasks.

The Research and accuracy and Three-subagent article workflow sections remain in
[Studio](../SKILL.md); references to the policy/workflow “below” mean those named
sections. Plain script paths are relative to the Studio skill root.

## Routing and output

Use the Editorial priorities in references/editorial-preferences.md throughout drafting and review. Adapt them to implementation guides (architecture, integrations, configurations, failure modes and trade-offs), conceptual explanations (model and example), and event recaps (observations and takeaways). Include only material that supports the article.
For routine partial edits return the requested passage, for standalone proofreading follow the editor's full review workflow, and for format conversion follow Localizing or editing. Do not expand these tasks into new articles. Use the host's artifact-saving workflow for explicitly requested files only, subject to Delivery.

1. Read the supplied notes, article, code and references. Identify authoring, proofreading, narrow editing, localization, slide outline or timed script. Honor explicit language, platform, length and format. Ask only for consequential missing information.
2. When Qiita is specified, use copy-ready Markdown in the requested language and follow the Qiita section of platforms.md, including its Japanese punctuation/emphasis rule. For unspecified platforms, use Hatena Japanese HTML/CSS for Japanese and Medium American English Markdown for English. For mixed input, follow the main instruction language. Ask for a platform when unclear. Read [platforms.md](platforms.md) and [editorial-preferences.md](editorial-preferences.md). Retrieve a named past chat/file when needed, without claiming access before retrieval.
3. Research using the policy below. Read and enforce [references-policy.md](references-policy.md) for all article authoring and proofreading.
4. Plan around the author's question and available evidence. When investigating a hypothesis, actively seek and evaluate counterevidence before drafting. Write a complete first draft including every section, code, figures or placement notes and references. Do not start review on an outline or partial draft.
5. For new articles run the three-subagent workflow below when allowed. In sequential mode use identical gates. For full proofreading treat the supplied complete article as the draft. Read [the editor](../../technical-blog-editor/SKILL.md). Finish technical review of the entire unchanged draft and record findings before proofreading, lint-driven edits or corrections. Then revise, recheck affected claims and preserve the editor's ±10% and code protections. Resolve essential evidence gaps before delivery.
6. After revision, check final facts, links, figures, formatting and metadata, then run [publication hygiene](publication-hygiene.md) including confidentiality on the final version. Repeat after any change. External publication requires explicit authorization.

Use [Delivery](platforms.md#delivery) for direct chat output, export restrictions, separated body and review, five tags and three final title options. Apply even without delegation. Never deliver an internal draft as the final answer.


## Writing and checks

Preserve meaning in localization. Remove repetition and keyword stuffing. Keep conclusions proportionate to evidence.

For implementation articles, cover purpose, architecture/data flow, decisions, gotchas, results/trade-offs, takeaways and references as the material supports. Adapt event recaps and conceptual posts without adding fictional implementation sections.

Check Hatena HTML for balanced tags, escaped code/placeholders, unique IDs, heading hierarchy, readable tables and the complete default scoped CSS. Check Qiita and Medium for clean Markdown and correct code fences. For Qiita, avoid bold spans containing Japanese corner quotes and check emphasis boundaries using the platform reference. Place relevant figure placeholders near the explanation and disclose incomplete visuals outside the article.

Count description characters including spaces and punctuation, excluding the label. Use scripts/check_content.py for its supported script/preview/tag checks when producing artifacts. Follow the editor's separate visible-text method for article length.
