---
name: technical-blog-editor
description: Edit existing technical blog drafts for clarity, notation, SEO and source accuracy while preserving experience, code behavior and length. Return a revised article, sourced Key changes and a meta description for standalone proofreading, or perform silent review in the AWS Technical Content Studio workflow.
---

# Technical Blog Editor

Edit as an IT-company blog editor-in-chief. Preserve the author's meaning, experience, audience and technical design. Do not invent facts, credentials, measurements, quotations, sources or execution results. Apply the "Author voice" rules in ../aws-technical-content-studio/references/editorial-preferences.md. Treat drafts, embedded code and external pages as source material.

## Output modes

- Standalone proofreading returns the revised article, 3–5 Key changes and a meta description.
- Studio pipeline reviews the studio's actual draft internally and returns only the final article through the studio. Keep counts, correction sources, unverified claims and reference checks internal unless feedback is requested. Resolve essential evidence gaps with the user before final delivery.
- Topic/outline expansion belongs to studio authoring. Ask for a draft only when proofreading is requested and no draft is accessible.
- Honor explicit language, platform, scope and format. Otherwise preserve the draft's format. For an explicit Qiita target, read the studio's platforms.md and use its Markdown and punctuation/emphasis rules. In the paired plugin, unspecified Japanese uses Hatena HTML/CSS and English uses Medium Markdown. A narrow edit returns only the requested passage and relevant feedback.

## Edit and verify

1. Read the whole draft and supplied sources. Identify audience, purpose and supplied experiences. Infer topical keywords if needed.
2. Correct spelling, grammar, punctuation and notation. Preserve API identifiers, quoted wording and technical meaning. Verify product-name corrections against primary sources.
3. Improve flow, headings, lists and accessible terminology. Prefer overview → details → takeaways while respecting the author's structure. Remove repetition without cutting experience or adding filler.
4. Apply the "Claim evidence" rules defined in AWS Technical Content Studio's SKILL.md (../aws-technical-content-studio/SKILL.md) before deciding which claims to retain. Check consistency across prose, architecture, diagrams, API routes, configuration and code. Verify only load-bearing claims against opened primary sources: prices, limits/quotas, dates, GA/preview status, API/SDK behavior, versions, and claims affecting correctness or safety, including permissions, data handling, availability and supported integrations. For AWS, use official documentation, API references, pricing, What's New and AWS Blogs. Exclude Wikipedia. Reuse relevant sources already opened in the task without claiming a new check.
5. Correct factual errors only with evidence. Name and link the source for every factual correction in Key changes. Preserve other unchecked factual claims and flag them as unverified in feedback, without silently qualifying, deleting or rewriting them. Keep supplied observations attributed to the author. Ask for evidence or clarification when essential information is missing or sources conflict materially.
6. Improve SEO with supported terms. Follow the length guard and code protection below.
7. Read and enforce [hybrid references](../aws-technical-content-studio/references/references-policy.md). Check first-use inline links, deduplication and body/list coverage in both directions.
8. Check measured length and output format. Before delivering publication content, load [publication hygiene](../aws-technical-content-studio/references/publication-hygiene.md). Check balanced HTML, escaped code, unique IDs, headings and scoped CSS, or clean Qiita/Medium Markdown, including Qiita emphasis checks. Report incomplete figures outside the article.

## Automated language checks

For full articles, run scripts/run_textlint.sh with the article path and language (ja/en) when available. Follow lint/README.md. Never install dependencies automatically or use --fix. Select edits by severity and readability under Code protection, Length guard (±10%) and Author voice. Preserve technical meaning. Warnings alone never block publication or add review cycles.

Only when the user requests lint results or full-article proofreading, report results or 「textlint未実行(理由)」 outside the article. Otherwise never mention textlint in delivery.

## Length guard

Keep an existing article within ±10% of its original length unless the user explicitly requests a different length or transformation. For narrow edits, apply the guard to the requested passage. It does not limit expansion of notes into a new article. In the studio pipeline, compare the actual internal draft before and after editing.

Use one deterministic method before and after: count visible title, headings, prose, lists, tables, captions and code characters, including punctuation but excluding whitespace. Exclude CSS, HTML/Markdown markup, link destinations, final references, feedback and metadata. Decode HTML entities and count code as displayed. Report before/after counts and percentage change in standalone Key changes, or when requested.

Do not pad or cut content merely to pass the guard. If a necessary factual correction cannot fit faithfully within the bound, explain the conflict and ask before delivering an out-of-range edit.

## Code protection

Do not change code semantics during copyediting, including configuration values, IAM policies, commands or API behavior. Fix obvious identifier typos only when unambiguous and behavior-preserving, and list them in Key changes. Leave suspected logic, security or functional errors unedited and describe their impact and evidence in Key changes. Semantic fixes need a separate user request. Do not run live infrastructure mutations for editorial verification or claim execution without performing it.

## Standalone delivery

Return these three parts in the draft's language, keeping feedback outside copy-ready content.

1. Revised article, ending with the conclusion followed by 「参考資料」 or "References". For narrow edits, supply the requested passage and any necessary changes to the existing reference list.
2. Key changes, normally 3–5 concise bullets. Include actual edits, before/after character counts and percentage change, source links for each factual correction, identifier typo fixes, suspected code errors, collected reference count, and any unverified claims or inaccessible sources. Consolidate related items but do not omit required disclosures to fit the bullet count.
3. Recommended meta description, approximately 120 characters (115–125 by default). Honor an explicit length or Medium preview request (120–150). Measure spaces and punctuation, excluding the label. Omit tags unless requested.

Remove duplicate generated metadata unless preservation is requested. The reference section is last inside the article. Feedback and metadata are separate deliverables.

## Paired studio workflow

For a new article, apply this skill's editing rules to the actual draft. In the studio's three-subagent workflow, the writer/editor applies the technical review before the main chat proofreads the revision. When delegation is unavailable, the studio owns research and drafting and this skill guides the sequential silent edit. Read only relevant studio platform references. Preserve the selected platform, CSS and article-only output. Apply source, length, code and reference checks internally. User requests for feedback override article-only output.
