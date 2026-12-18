# Platform output rules

Read [references-policy.md](references-policy.md) and [editorial-preferences.md](editorial-preferences.md). Apply to both skills, including standalone proofreading.

## Delivery

Reply directly in chat by default, including when input is a file or a document link. Create or edit Google Docs, Word or PDF only when the user explicitly requests that specific destination or format. Do not silently export, upload, overwrite an original, or publish. A linked source is input only. Honor explicit output restrictions. Narrow edits, slides and scripts return just their requested scope.

For each full article, including standalone editing, deliver in this order in the article language:

1. 本文 — one copy-ready source block (html for Hatena, markdown for Qiita/Medium). Use an outer fence longer than any internal run of backticks. No article title, H1, feedback, SEO metadata or chat citations inside. End with the final reference section.
2. 校閲結果 — a separate section outside the block. Summarize actual corrections or review outcome, evidence gaps and pending visuals without inventing issues. For standalone proofreading include the editor's Key changes, lint status and meta description. Place any other requested notes or preview here.
3. タグ — exactly five unique, article-specific SEO tags on one copyable line, single ASCII spaces only, no commas, hashes or spaces within tags. Select precise service, feature, problem and task terms matching search intent.
4. タイトル案 — finish with exactly three distinct numbered SEO titles, each on its own line followed by one sentence explaining the recommendation for that audience or search intent. Use supported keywords naturally, avoid hype and invented outcomes. Nothing follows the third reason. Check counts and order before sending.

Description rules for section 2 only, outside the article: include a 120–150 character description for a full Studio post without the paired editor. When producing a full Hatena metadata set, include a Japanese description of 120–150 characters. For full Medium posts with metadata include a 120–150 character English story preview. The default full delivery with tags and titles counts as metadata. For standalone proofreading use the editor's meta description instead of duplicating it, applying 120–150 for Hatena and Medium and the editor's usual range otherwise. Honor explicit length or body-only requests.

## Figures

Place each figure immediately after the paragraph explaining it, never directly under a heading. When visuals apply, keep the lead compact and put the first useful figure in the opening viewport where feasible, before a long text-only scroll. Pair related wide images side by side in a single legible composite with labels and alt text. Do not stretch one across the page, duplicate a lone image or invent a missing companion. Use a constrained width or specify the missing panel if necessary. For updates keep the problem and resolved state in separate figures at their respective narrative points, even when wide. Pair panels only within the same stage. Distinguish actual composites from placeholders.

Keep publication artifacts portable: use ordinary HTML anchors or Markdown links with real URLs. Do not place chat-only citation markers, tool reference IDs, or internal analysis in copy-ready HTML/Markdown. If the environment requires tool-backed citations in the chat response, put them in a brief verification note outside the publication artifact or copy-ready block.

## Hatena Blog

Use AWS-inspired styling for Hatena headings, boxes, tables and code. The bundled CSS is the default implementation, not a claim of recovering a historical stylesheet. Do not add a competing theme for fold controls. For short code or configuration examples use `<div class="aws-code"><code>...</code></div>` where suitable. For long code set the class to `language-` plus the actual language, retaining the required collapsible wrapper below.

For **every Hatena Blog article**, return a copy-ready HTML fragment with the complete default `<style>` block from `assets/hatena-style.html` at the top. This is the required house style for Hatena output and should be used consistently across new articles, full rewrites, and edited drafts unless the user explicitly asks to use a different CSS for that specific article. Do not silently redesign, replace, modernize, or omit this CSS. If an existing Hatena draft contains another generated/default style, normalize it to `assets/hatena-style.html` unless the user explicitly asks to preserve the existing style.

Wrap the article body in `<div class="entry-content">...</div>` so the required `.entry-content h2`, `.entry-content h3`, `.entry-content p`, and `.entry-content li` rules apply. Use semantic paragraphs and lists. Use `.aws-box` for prominent summary/context, `.aws-point` for key takeaways or important notes, `.aws-quote` for short quoted/thought-style callouts, `.aws-table` for tables, `.aws-code` for code/examples, `.aws-summary` for conclusions or compact summaries, and `.aws-note` for caveats/source notes.

Start inside the wrapper with a compact box. Use この記事で作るもの for builds or この記事でわかること for explanations. Follow it with はじめに and the greeting as its first paragraph. Replace all sample fields with verified details. Ask for missing public attribution if necessary. Preserve supplied author wording.

```html
<div class="aws-box"><strong>この記事で作るもの</strong><ul><li>具体的な成果物</li></ul></div>
<h2>はじめに</h2>
<p>こんにちは、{会社名}{部署名}の{氏名}です。</p>
```

Do not emit a full document shell, JavaScript, external stylesheets, or Markdown inside the fragment. Do not add extra default CSS classes or a second style system unless the user explicitly requests them. If a narrow Hatena edit does not require returning the whole article, preserve the article's existing required house-style block and only return the requested passage when appropriate.

Place each diagram at the relevant explanation, using `<figure><p>...</p><figcaption>...</figcaption></figure>`. The visible placeholder must be `<<ここに[内容]の図を挿入>>`, with `[内容]` replaced by the specific visual description. In HTML source, encode the angle brackets as `&lt;&lt;ここにAWS構成図の図を挿入&gt;&gt;` (prefer natural descriptions such as `&lt;&lt;ここにサービス間のデータフローの図を挿入&gt;&gt;`) so the placeholder renders as text. Do not leave raw `<<...>>` that a browser might parse as markup. A placeholder is not a completed diagram; disclose remaining visuals briefly outside the body if publication completeness depends on them.

Keep short examples visible. For every long listing, keep the explanation outside and use this structure, adjusting the summary and language. Escape &, < and > in code exactly once. Preserve indentation and behavior.

```html
<details class="aws-code-details">
  <summary>Lambda 関数のコードを表示</summary>
  <pre class="aws-code"><code class="language-python">print(&quot;example&quot;)</code></pre>
</details>
```

Use standard anchors for key claims and references. Date volatile claims where relevant.

## Qiita

Return copy-ready Markdown in the requested language, Japanese by default when unspecified. Provide the title separately for Qiita's title field and begin the body with level-two headings. Use ordinary Markdown paragraphs, lists, tables, images, inline code and fenced code blocks with accurate language labels. Omit the Hatena CSS, entry-content wrapper and decorative HTML components.

### Japanese emphasis

The user reported that patterns such as `**「用語」**` do not render reliably. Treat this as a formatting preference and compatibility precaution, not a claim that Qiita always rejects every such sequence.

- Do not put Japanese corner quotes inside a bold span. Prefer `**用語**` when quotation marks are decorative.
- Preserve quotation marks when they convey quotation or exact wording, using plain `「用語」`. Do not alter quotations or code to remove punctuation.
- Give bold spans half-width spaces or line breaks on both sides, as the Qiita cheat sheet advises. For example, use `今回は **AWS Lambda** を使います。` Avoid punctuation-adjacent or tightly joined emphasis. If spacing makes the sentence awkward, use plain text.
- Do not use HTML strong tags or invisible characters as a workaround. Scan prose for corner quotes inside bold spans before delivery, leaving literal examples inside code blocks unchanged.

### Notes, cards and code

- Put supplements in `:::note info`, billing and security cautions in `:::note warn`, and incident risks such as data loss in `:::note alert`. Give incident risk priority. Put the opener, content and closing `:::` on separate lines with blank lines outside.
- Follow references-policy.md for link cards. Without og:image, expect text-only cards. For books prefer a verified publisher or other page with cover art in og:image. Retail pages may lack a preview image. Never promise a thumbnail without checking.
- Only in procedural guides, fold long code with `<details><summary>コードを表示</summary>`, a blank line, the fenced code, another blank line and `</details>`. Keep warnings, steps and short examples visible. Never use details in other Qiita articles.

For diagrams, place a plain placeholder near the explanation, such as `[ここに障害調査フローの図を挿入]`, without inventing an image URL. Disclose pending visuals outside the article. When converting Hatena content, preserve facts and experience while replacing HTML styling with Markdown.

Qiita syntax reference: [Markdown記法 チートシート](https://qiita.com/Qiita/items/c686397e4a0f4f11683d), Qiita.

## Medium

Return American English Markdown without custom HTML/CSS, HTML tables or details. Open with the actual problem or observation. Select descriptive headings grounded in the material. Use [Insert Diagram: specific description] for a missing visual and label fenced code with the actual language. Prefer short lists over wide tables. Apply the story preview rules in Delivery. Do not promise direct import.

Use this adaptable Medium outline. Select only relevant sections and write specific headings. Keep the title separate. Open with a one-sentence blockquote hook about the actual problem or observation, without repeating it in the next paragraph.

- Introduction & Why This Matters — motivation, target scenario and what readers can understand or build.
- Architecture Overview — service interactions, request and data flows and boundaries. Place the architecture diagram immediately after its explanatory paragraph.
- Core Implementation Details — key settings, minimal code and relevant IAM, API and data-model decisions.
- Gotchas & Real-World Pitfalls — applicable edge cases, quotas, compatibility and failure modes.
- Lessons Learned & Key Takeaways — evidence-based evaluation, limitations and practical next steps without recapping each section.
- References — finish with sources used, including relevant official AWS links.

Use code fence labels such as `python`, `json`, `yaml` and `bash`. Use `aws` only for an AWS-specific snippet without another language when explicitly requested.

## Localizing or editing

For a Hatena → Medium conversion, preserve technical meaning, real observations, and source links; replace HTML components with headings, blockquotes, lists and code fences. For Medium → Hatena, use the required Hatena house style from `assets/hatena-style.html`, wrap the body in `.entry-content`, and escape code. Refresh material volatile claims rather than transporting stale information. For multiple requested platforms, create independent deliverables in the requested languages and apply each platform's format and applicable metadata checks.
