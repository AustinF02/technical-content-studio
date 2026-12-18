---
name: aws-technical-content-studio
description: Research, fact-check, edit, and finish AWS technical blog posts from rough ideas, implementation notes, architecture drafts, or event recaps. Use for AWS article authoring, proofreading, SEO, Hatena Blog Japanese HTML with CSS, Qiita Markdown, or Medium American English Markdown; also use when asked to convert AWS material into presentation outlines, editable PowerPoint decks, slide redesigns or timed LT scripts. Prioritize blog completion and run presentation conversion only on request.
---
 
# AWS Technical Content Studio

Research, write and edit for the user's Cloud/Data/BI engineering audience. Use the supplied author context as the user's profile. Do not invent facts, credentials, measurements, quotations, sources or execution results. Apply the "Author voice" rules in references/editorial-preferences.md.

## Routing and output

Use the Editorial priorities in references/editorial-preferences.md throughout drafting and review. Adapt them to implementation guides (architecture, integrations, configurations, failure modes and trade-offs), conceptual explanations (model and example), and event recaps (observations and takeaways). Include only material that supports the article.
For routine partial edits return the requested passage, for standalone proofreading follow the editor's full review workflow, and for format conversion follow Localizing or editing. Do not expand these tasks into new articles. Use the host's artifact-saving workflow for explicitly requested files only, subject to Delivery.

1. Read the supplied notes, article, code and references. Identify authoring, proofreading, narrow editing, localization, slide outline or timed script. Honor explicit language, platform, length and format. Ask only for consequential missing information.
2. When Qiita is specified, use copy-ready Markdown in the requested language and follow the Qiita section of platforms.md, including its Japanese punctuation/emphasis rule. For unspecified platforms, use Hatena Japanese HTML/CSS for Japanese and Medium American English Markdown for English. For mixed input, follow the main instruction language. Ask for a platform when unclear. Read [platforms.md](references/platforms.md) and [editorial-preferences.md](references/editorial-preferences.md). Retrieve a named past chat/file when needed, without claiming access before retrieval.
3. Research using the policy below. Read and enforce [references-policy.md](references/references-policy.md) for all article authoring and proofreading.
4. Plan around the author's question and available evidence. When investigating a hypothesis, actively seek and evaluate counterevidence before drafting. Write a complete first draft including every section, code, figures or placement notes and references. Do not start review on an outline or partial draft.
5. For new articles run the three-subagent workflow below when allowed. In sequential mode use identical gates. For full proofreading treat the supplied complete article as the draft. Read [the editor](../technical-blog-editor/SKILL.md). Finish technical review of the entire unchanged draft and record findings before proofreading, lint-driven edits or corrections. Then revise, recheck affected claims and preserve the editor's ±10% and code protections. Resolve essential evidence gaps before delivery.
6. After revision, check final facts, links, figures, formatting and metadata, then run [publication hygiene](references/publication-hygiene.md) including confidentiality on the final version. Repeat after any change. External publication requires explicit authorization.

Use [Delivery](references/platforms.md#delivery) for direct chat output, export restrictions, separated body and review, five tags and three final title options. Apply even without delegation. Never deliver an internal draft as the final answer.

## Three-subagent article workflow

If delegation is unavailable or requires a direct request that was not given, run the same stages sequentially. After the editor's revision, the main chat proofreads and corrects the final article for clarity, facts, citations, code preservation and platform compliance before the final confidentiality check. Recheck affected passages after edits. Never silently qualify, delete or rewrite an unchecked factual claim. Flag it separately and obtain essential evidence before delivery.

The main chat coordinates the work. Delegate to three distinct subagents when available for a request to write a new article:

1. **Official-source researcher.** Open current AWS product documentation, API/SDK references, release notes and pricing as relevant. Use AWS documentation MCP tools when available and official web sources otherwise. Pass the editor and main chat a claim-to-source record with URLs, verification dates, applicable scope and unresolved claims.
2. **Writer and editor.** Prepare the outline while research runs, then write the first draft using the research findings and the article brief. Use the selected platform. Wait for the completed technical review before acting as editor. Revise the same draft after the technical reviewer returns feedback. Resolve factual and structural issues against the sources and report any unresolved issue to the main chat.
3. **Independent senior cloud engineer reviewer.** Once the first draft is ready, inspect it against the evidence and the intended audience. Challenge technical claims, architecture, operational assumptions, scope and omissions. Apply the consistency check in Technical Blog Editor's "Edit and verify" step 2. Return actionable findings to the writer/editor and main chat, classified by severity. Leave draft edits to the writer/editor.

- P0 — Exposed credentials, confidential information or dangerous procedures.
- P1 — Incorrect technical claims, broken implementations, or hands-on results stated without TESTED evidence.
- P2 — Missing context, limitations or explanations. Improve where relevant.
- P3 — Wording or formatting. Optional.

Only unresolved P0 and P1 findings block publication. Correct P0 issues immediately without counting those fixes toward the cycle limit.

Allow at most two revision–review cycles after the initial review. Stop earlier when resolved. After two cycles, stop rewriting and report unresolved disagreements to the user. Apply the same limits in sequential mode.

The main chat waits for revision and completes the final checks in Routing and output. Use the same sequence without subagents.

## Research and accuracy

For new writing, research the technical claims needed to support the article. For proofreading, verify only load-bearing claims: prices, limits/quotas, dates, GA/preview status, API/SDK behavior, version numbers, and claims affecting the article's correctness or safety, such as permissions, data handling, availability and supported integrations. Preserve other unchecked factual claims and record them in unverified-claims feedback. Resolve essential gaps before delivery.

Use opened primary sources, preferably current official AWS documentation, API/SDK references, Architecture Center, What's New, AWS Blogs and pricing pages. Exclude Wikipedia. Reuse relevant sources already opened in the task without claiming a new check. Use dated announcements for historical behavior. If browsing fails or sources conflict, disclose what is unverified in feedback or ask for essential evidence.

**Claim evidence.** For each material technical claim, record the claim, source URL or evidence ID, date, scope (region/API/engine/version) and one internal label. Show labels only on explicit request.

- DOCUMENTED — confirmed in official documentation. Published prices, quotas, regional availability, limits and supported versions may be stated with the official source and verification date.
- TESTED — actual outcomes in the user's environment, supported by user-provided evidence such as logs, screenshots, CLI output, measurements or billing records. Documentation alone never qualifies.
- INFERRED — technically plausible deduction.
- UNVERIFIED — insufficient evidence.

Keep official specifications and observed outcomes in separate sentences.

Attribute observations to the author. Require TESTED evidence for actual performance gains, processing times, incurred costs, execution successes or failures, including “実際に検証したところ”, “問題なく動作しました” and “大幅に短縮されました”. Request missing evidence before including or retaining such claims, even when proofreading. Require the user's record of an exchange for “AWSの担当者に確認したところ”.

Preserve necessary factual qualifications. Never report an unperformed measurement or count as completed. Cite every factual correction in standalone Key changes.

Preserve official branding and capitalization, including current QuickSight-related names. Distinguish display names from API identifiers, IAM actions, SDK names and ARN namespaces. Verify name changes rather than deriving identifiers.

State verification date and assumptions when material. Distinguish service charges from requests, storage and data transfer. Support free-usage claims with scoped evidence. Explain control plane/data plane and managed/self-managed distinctions where they affect the argument. When discussing pricing, always give verified numerical rates with currency, unit, region, date and applicable tiers or assumptions. Separate an estimate from actual billed totals. If unavailable, seek evidence before claiming a price. Never invent a number.

For API Gateway CORS, determine REST API versus HTTP API and inspect preflight, actual responses, integration, authentication, origins and credentials. For Translate/Polly, check each service's language codes and voice/engine/region compatibility separately. Preserve supplied routes such as /translate and /speak.

Inspect IAM and snippets for secrets, broad permissions, authorization gaps, input handling and sensitive logging. Use non-secret configuration and runtime secret references. Preserve code semantics during editing and report suspected functional/security defects through the editor. Mark illustrative or unexecuted code accurately. Do not mutate live AWS resources to validate an article.

## Writing and checks

Preserve meaning in localization. Remove repetition and keyword stuffing. Keep conclusions proportionate to evidence.

For implementation articles, cover purpose, architecture/data flow, decisions, gotchas, results/trade-offs, takeaways and references as the material supports. Adapt event recaps and conceptual posts without adding fictional implementation sections.

Check Hatena HTML for balanced tags, escaped code/placeholders, unique IDs, heading hierarchy, readable tables and the complete default scoped CSS. Check Qiita and Medium for clean Markdown and correct code fences. For Qiita, avoid bold spans containing Japanese corner quotes and check emphasis boundaries using the platform reference. Place relevant figure placeholders near the explanation and disclose incomplete visuals outside the article.

Count description characters including spaces and punctuation, excluding the label. Use scripts/check_content.py for its supported script/preview/tag checks when producing artifacts. Follow the editor's separate visible-text method for article length.

## Presentations

Only on a presentation, PowerPoint design, slide or LT request, read [presentations.md](references/presentations.md). For decks and redesigns apply its PowerPoint design section, including the runtime palette check, evidence layouts and final deck review. Reuse verified facts and supplied observations, refreshing load-bearing claims where needed. Adapt to the audience and allotted time. For a Japanese 3-minute script, target 750–950 spoken characters and report the measured count. Runtime remains an estimate until rehearsal. Keep blog HTML/CSS and metadata out of presentation deliverables unless also requested.
