# Platform output rules

Read and enforce [references-policy.md](references-policy.md). The reference section is the last section inside each article, after the conclusion. Feedback, tags and descriptions are separate deliverables outside it.

Keep publication artifacts portable: use ordinary HTML anchors or Markdown links with real URLs. Do not place chat-only citation markers, tool reference IDs, or internal analysis in copy-ready HTML/Markdown. If the environment requires tool-backed citations in the chat response, put them in a brief verification note outside the publication artifact or copy-ready block.

## Hatena Blog

For **every Hatena Blog article**, return a copy-ready HTML fragment with the complete default `<style>` block from `assets/hatena-style.html` at the top. This is the required house style for Hatena output and should be used consistently across new articles, full rewrites, and edited drafts unless the user explicitly asks to use a different CSS for that specific article. Do not silently redesign, replace, modernize, or omit this CSS. If an existing Hatena draft contains another generated/default style, normalize it to `assets/hatena-style.html` unless the user explicitly asks to preserve the existing style.

Wrap the article body in `<div class="entry-content">...</div>` so the required `.entry-content h2`, `.entry-content h3`, `.entry-content p`, and `.entry-content li` rules apply. Use one `<h1 class="aws-title">` for the title in a standalone fragment unless the Hatena theme/template renders the title separately, in which case provide the title separately and avoid a duplicate H1. Use semantic paragraphs and lists. Use `.aws-box` for prominent summary/context, `.aws-point` for key takeaways or important notes, `.aws-quote` for short quoted/thought-style callouts, `.aws-table` for tables, `.aws-code` for code/examples, `.aws-summary` for conclusions or compact summaries, and `.aws-note` for caveats/source notes.

Do not emit a full document shell, JavaScript, external stylesheets, or Markdown inside the fragment. Do not add extra default CSS classes or a second style system unless the user explicitly requests them. If a narrow Hatena edit does not require returning the whole article, preserve the article's existing required house-style block and only return the requested passage when appropriate.

Place each diagram at the relevant explanation, using `<figure><p>...</p><figcaption>...</figcaption></figure>`. The visible placeholder must be `<<ここに[内容]の図を挿入>>`, with `[内容]` replaced by the specific visual description. In HTML source, encode the angle brackets as `&lt;&lt;ここにAWS構成図の図を挿入&gt;&gt;` (prefer natural descriptions such as `&lt;&lt;ここにサービス間のデータフローの図を挿入&gt;&gt;`) so the placeholder renders as text. Do not leave raw `<<...>>` that a browser might parse as markup. A placeholder is not a completed diagram; disclose remaining visuals briefly outside the body if publication completeness depends on them.

For short code or configuration examples, use `<div class="aws-code"><code>...</code></div>` when it reads naturally with this style. For longer code, use `<pre class="aws-code"><code class="language-python">...</code></pre>` or the actual code language, and escape `&`, `<`, and `>` as appropriate. If a long function is folded with `<details>`, keep the main explanation visible and do not add a competing CSS theme unless the user explicitly requests additional styling for the fold control.

Use normal HTML hyperlinks for sourced assertions and a reference list. Put verification dates next to volatile claims where relevant. When the workflow calls for metadata, provide five keywords and a 120–150-character Japanese description outside the article, after its final reference section. Keep an editorial caveat outside the copy-ready HTML if facts remain unverified.

## Qiita

Return copy-ready Markdown in the requested language, Japanese by default when unspecified. Provide the title separately for Qiita's title field and begin the body with level-two headings. Use ordinary Markdown paragraphs, lists, tables, images, inline code and fenced code blocks with accurate language labels. Omit the Hatena CSS, entry-content wrapper and decorative HTML components.

### Japanese emphasis

The user reported that patterns such as `**「用語」**` do not render reliably. Treat this as a formatting preference and compatibility precaution, not a claim that Qiita always rejects every such sequence.

- Do not put Japanese corner quotes inside a bold span. Prefer `**用語**` when quotation marks are decorative.
- Preserve quotation marks when they convey quotation or exact wording, using plain `「用語」`. Do not alter quotations or code to remove punctuation.
- Give bold spans half-width spaces or line breaks on both sides, as the Qiita cheat sheet advises. For example, use `今回は **AWS Lambda** を使います。` Avoid punctuation-adjacent or tightly joined emphasis. If spacing makes the sentence awkward, use plain text.
- Do not use HTML strong tags or invisible characters as a workaround. Scan prose for corner quotes inside bold spans before delivery, leaving literal examples inside code blocks unchanged.

Keep inline source links at the first source-dependent claim and finish the article with the deduplicated 「参考資料」 or "References" section. Follow references-policy.md. Preserve article-only output in the paired workflow. Provide tags and metadata separately only when requested or required by the applicable standalone workflow.

For diagrams, place a plain placeholder near the explanation, such as `[ここに障害調査フローの図を挿入]`, without inventing an image URL. Disclose pending visuals outside the article. When converting Hatena content, preserve facts and experience while replacing HTML styling with Markdown.

Qiita syntax reference: [Markdown記法 チートシート](https://qiita.com/Qiita/items/c686397e4a0f4f11683d), Qiita.

## Medium

Return clean Markdown without custom HTML/CSS, HTML tables, or `<details>`. Use this default structure, adapting it to the actual material:

# Descriptive, SEO-Friendly Technical Title

> One-sentence summary hook

## Introduction & Why This Matters
Motivation, target scenario, and what the reader will understand/build.

## Architecture Overview
Service interactions, request/data flow, and boundaries.

[Insert Diagram: Specific description of this architecture]

## Core Implementation Details
Key configurations, minimal code, IAM/API/data-model decisions.

## Gotchas & Real-World Pitfalls
Only relevant edge cases, quotas, compatibility, and failure modes.

## Lessons Learned & Key Takeaways
Evidence-based evaluation, limitations, and practical next steps.

## References
Official AWS links used for this article.

When the workflow calls for metadata, provide five Medium tags and a 120–150-character story preview outside the article, after its final References section. Use `[Insert Diagram: Description of visual here]` at the relevant point. Use fenced code with `python`, `json`, `yaml`, `bash`, or another actual language; use `aws` only for an AWS-specific unlabeled snippet explicitly requested that way. Avoid large tables; use short lists when suitable. Do not claim Markdown is a supported direct Medium import format unless verified; supply Markdown as the requested authoring artifact.

## Localizing or editing

For a Hatena → Medium conversion, preserve technical meaning, real observations, and source links; replace HTML components with headings, blockquotes, lists and code fences. For Medium → Hatena, use the required Hatena house style from `assets/hatena-style.html`, wrap the body in `.entry-content`, and escape code. Refresh material volatile claims rather than transporting stale information. For multiple requested platforms, create independent deliverables in the requested languages and apply each platform's format and applicable metadata checks.
