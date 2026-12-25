# Full editorial workflow

Read for full-article proofreading; the entrypoint governs narrow requests.

Length guard and Code protection remain in [the editor entrypoint](../SKILL.md).
References to protections “below” mean those named sections; step 2 refers to
Edit and verify here. Plain script paths are relative to the editor skill root.

## Output modes

- Return the article, review and metadata in the draft's language unless the user specifies a different target language. For paired work read the shared rules and only the platform-specific sections needed for the requested source and target.

- Read and follow [platforms and Delivery](../../aws-technical-content-studio/references/platforms.md) for all platforms, chat-first delivery and explicit export rules. Read [editorial preferences](../../aws-technical-content-studio/references/editorial-preferences.md).
- Apply the Studio's Three-subagent article workflow severity and review limits in both modes. For a full edit, wait for the complete draft. Complete step 2 and record findings before any prose edit, correction or lint action. In paired mode use the technical reviewer's findings.
- Topic/outline expansion belongs to studio authoring. Ask for a draft only when proofreading is requested and no draft is accessible.
- Honor explicit language, platform, scope and format. Otherwise preserve the draft's format. For an explicit Qiita target, read the studio's platforms.md and use its Markdown and punctuation/emphasis rules. In the paired plugin, unspecified Japanese uses Hatena HTML/CSS and English uses Medium Markdown. A narrow edit returns only the requested passage and relevant feedback.


## Edit and verify

1. Read the whole draft and supplied sources. Identify audience, purpose and supplied experiences. Infer topical keywords if needed.
2. Apply the "Claim evidence" rules defined in AWS Technical Content Studio's SKILL.md (../../aws-technical-content-studio/SKILL.md) before deciding which claims to retain. Check consistency across prose, architecture, diagrams, API routes, configuration and code. Verify only load-bearing claims against opened primary sources: prices, limits/quotas, dates, GA/preview status, API/SDK behavior, versions, and claims affecting correctness or safety, including permissions, data handling, availability and supported integrations. For AWS, use official documentation, API references, pricing, What's New and AWS Blogs. Exclude Wikipedia. Reuse relevant sources already opened in the task without claiming a new check.
3. Correct spelling, grammar, punctuation and notation. Preserve API identifiers, quoted wording and technical meaning. Verify product-name corrections against primary sources.
4. Improve flow, headings, lists and accessible terminology. Respect the author's structure and handwritten wording. Apply the Studio's Editorial priorities for overview, detail and synthesis without imposing a fixed outline. Remove repetition without cutting experience or adding filler.
5. Correct factual errors only with evidence. Name and link the source for every factual correction in Key changes. Preserve other unchecked factual claims and flag them as unverified in feedback, without silently qualifying, deleting or rewriting them. Keep supplied observations attributed to the author. Ask for evidence or clarification when essential information is missing or sources conflict materially.
6. Improve SEO with supported terms. Follow the length guard and code protection below.
7. Read and enforce [hybrid references](../../aws-technical-content-studio/references/references-policy.md). Check first-use inline links against that policy. Check pivotal inline links and Qiita cards, deduplication and body/list coverage in both directions.
8. Check measured length and output format. After revisions and metadata, run final checks and the confidentiality checklist in [publication hygiene](../../aws-technical-content-studio/references/publication-hygiene.md). Check balanced HTML, escaped code, unique IDs, headings and scoped CSS, or clean Qiita/Medium Markdown, including Qiita emphasis checks. Report incomplete figures outside the article.


## Standalone delivery

Use the following components within the shared Delivery order. Keep feedback outside the copy-ready body.

1. Revised article, ending with the closing passage followed by 「参考資料」 or "References". For narrow edits, supply the requested passage and any necessary changes to the existing reference list.
2. Key changes, normally 3–5 concise bullets. Include actual edits, before/after character counts and percentage change, source links for each factual correction, identifier typo fixes, suspected code errors, collected reference count, and any unverified claims or inaccessible sources. Consolidate related items but do not omit required disclosures to fit the bullet count.
3. Recommended meta description, approximately 120 characters (115–125 by default). Apply the platform-specific description ranges in Delivery and honor explicit lengths. Measure spaces and punctuation, excluding the label.

Remove duplicate generated metadata unless preservation is requested. The reference section is last inside the article. Feedback and metadata are separate deliverables.


## Paired studio workflow

Use the completed technical review before proofreading or revising the actual full draft. Return the revision and a concise review summary to Studio for final checks and shared Delivery. Keep raw working notes internal.
