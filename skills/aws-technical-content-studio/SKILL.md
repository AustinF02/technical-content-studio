---
name: aws-technical-content-studio
description: Research, fact-check, edit, and finish AWS technical blog posts from rough ideas, implementation notes, architecture drafts, or event recaps. Use for AWS article authoring, proofreading, SEO, Hatena Blog Japanese HTML with CSS, Qiita Markdown, or Medium American English Markdown; also use when asked to convert AWS material into internal presentation outlines or timed LT scripts. Prioritize blog completion and run presentation conversion only on request.
---
 
# AWS Technical Content Studio

Research, write and edit for the user's Cloud/Data/BI engineering audience. Use the supplied author context as the user's profile. Do not invent facts, credentials, measurements, quotations, sources or execution results. Apply the "Author voice" rules in references/editorial-preferences.md.

## Routing and output

1. Read the supplied notes, article, code and references. Identify authoring, proofreading, narrow editing, localization, slide outline or timed script. Honor explicit language, platform, length and format. Ask only for consequential missing information.
2. When Qiita is specified, use copy-ready Markdown in the requested language and follow the Qiita section of platforms.md, including its Japanese punctuation/emphasis rule. For unspecified platforms, use Hatena Japanese HTML/CSS for Japanese and Medium American English Markdown for English. For mixed input, follow the main instruction language. Ask for a platform when unclear. Read [platforms.md](references/platforms.md) and [editorial-preferences.md](references/editorial-preferences.md). Retrieve a named past chat/file when needed, without claiming access before retrieval.
3. Research using the policy below. Read and enforce [references-policy.md](references/references-policy.md) for all article authoring and proofreading.
4. Draft with overview → details → synthesis. Explain unfamiliar terms at first use. Adapt the structure to implementation, conceptual explanation or event recap. Use architecture, integration, configurations, failure modes and trade-offs where relevant to the actual material.
5. For new articles, use the three-subagent workflow below when the current host permits delegation. When delegation is unavailable, use the existing sequential workflow: draft → silent edit → final article. When bundled with technical-blog-editor, read [the editor](../technical-blog-editor/SKILL.md) and apply its review rules in either path. For routine edits, standalone proofreading, and format conversions, use the existing workflow. Standalone proofreading uses the editor's article, Key changes and meta-description output. Narrow edits return the requested passage.
6. Before delivering publication content, read [publication-hygiene.md](references/publication-hygiene.md). Check format and references, and use the environment's artifact-saving workflow for requested files. Publication to external platforms requires an explicit user request.

The paired new-article workflow returns only the final article, including its title, selected formatting, relevant figure placeholders and final reference section. Keep drafts, editorial feedback, counts, tags and descriptions internal unless requested. Preserve the editor's ±10% guard for the internal draft and its code-protection rules. Resolve essential evidence gaps with the user before final delivery. Do not silently qualify unchecked factual claims.

Without the paired editor, ordinary studio posts include five topical keywords/tags and a 120–150-character description/story preview as separate metadata outside the article. Explicit requests override these defaults. Do not attach full-post metadata to narrow edits, slides or scripts.

## Three-subagent article workflow

The main chat coordinates the work. Delegate to three distinct subagents when available for a request to write a new article:

1. **Official-source researcher.** Open current AWS product documentation, API/SDK references, release notes and pricing as relevant. Use AWS documentation MCP tools when available and official web sources otherwise. Pass the editor and main chat a claim-to-source record with URLs, verification dates, applicable scope and unresolved claims.
2. **Writer and editor.** Prepare the outline while research runs, then write the first draft using the research findings and the article brief. Apply the selected platform and the paired editor's instructions. Revise the same draft after the technical reviewer returns feedback. Resolve factual and structural issues against the sources and report any unresolved issue to the main chat.
3. **Independent senior cloud engineer reviewer.** Once the first draft is ready, inspect it against the evidence and the intended audience. Challenge technical claims, architecture, operational assumptions, scope and omissions. Apply the consistency check in Technical Blog Editor's "Edit and verify" step 4. Return actionable findings to the writer/editor and main chat, classified by severity. Leave draft edits to the writer/editor.

- P0 — Exposed credentials, confidential information or dangerous procedures.
- P1 — Incorrect technical claims, broken implementations, or hands-on results stated without TESTED evidence.
- P2 — Missing context, limitations or explanations. Improve where relevant.
- P3 — Wording or formatting. Optional.

Only unresolved P0 and P1 findings block publication. Correct P0 issues immediately without counting those fixes toward the cycle limit.

Allow at most two revision–review cycles after the initial review. Stop earlier when resolved. After two cycles, stop rewriting and report unresolved disagreements to the user. Apply the same limits in sequential mode.

Wait for the editor's revision, if needed, before the main chat proofreads and fixes the final article. Check clarity, factual accuracy, citations, code preservation and the selected platform format. Deliver the final article under the existing output rules. If delegation is unavailable or the host requires a direct request and none was given, finish using the sequential workflow.

## Research and accuracy

For new writing, research the technical claims needed to support the article. For proofreading, verify only load-bearing claims: prices, limits/quotas, dates, GA/preview status, API/SDK behavior, version numbers, and claims affecting the article's correctness or safety, such as permissions, data handling, availability and supported integrations. Preserve other unchecked factual claims and record them in unverified-claims feedback. In the silent pipeline, keep that record internal, resolving essential gaps before delivery.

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

State verification date and assumptions when material. Distinguish service charges from requests, storage and data transfer. Support free-usage claims with scoped evidence. Explain control plane/data plane and managed/self-managed distinctions where they affect the argument.

For API Gateway CORS, determine REST API versus HTTP API and inspect preflight, actual responses, integration, authentication, origins and credentials. For Translate/Polly, check each service's language codes and voice/engine/region compatibility separately. Preserve supplied routes such as /translate and /speak.

Inspect IAM and snippets for secrets, broad permissions, authorization gaps, input handling and sensitive logging. Use non-secret configuration and runtime secret references. Preserve code semantics during editing and report suspected functional/security defects through the editor. Mark illustrative or unexecuted code accurately. Do not mutate live AWS resources to validate an article.

## Writing and checks

Preserve meaning in localization. Remove repetition and keyword stuffing. Keep conclusions proportionate to evidence.

For implementation articles, cover purpose, architecture/data flow, decisions, gotchas, results/trade-offs, takeaways and references as the material supports. Adapt event recaps and conceptual posts without adding fictional implementation sections.

Check Hatena HTML for balanced tags, escaped code/placeholders, unique IDs, heading hierarchy, readable tables and the complete default scoped CSS. Check Qiita and Medium for clean Markdown and correct code fences. For Qiita, avoid bold spans containing Japanese corner quotes and check emphasis boundaries using the platform reference. Place relevant figure placeholders near the explanation and disclose incomplete visuals outside the article.

Count description characters including spaces and punctuation, excluding the label. Use scripts/check_content.py for its supported script/preview/tag checks when producing artifacts. Follow the editor's separate visible-text method for article length.

## Presentations

Only on a slide or LT request, read [presentations.md](references/presentations.md). Reuse verified facts and supplied observations, refreshing load-bearing claims where needed. Adapt to the audience and allotted time. For a Japanese 3-minute script, target 750–950 spoken characters and report the measured count. Runtime remains an estimate until rehearsal. Keep blog HTML/CSS and metadata out of presentation deliverables unless also requested.
