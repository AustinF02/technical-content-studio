# Publication hygiene

Load before delivering copy-ready publication content or an exported publication artifact.

Inspect visible text and controllable fields, including comments, captions, alt text, footers, document properties and editorial metadata. Remove accidental prompt fragments, tool names, revision chatter, internal IDs and artificial invisible identification characters. Do not add AI watermarks, signatures, logos, or "AI-generated"/"edited by AI"/"as an AI" boilerplate.

Preserve meaningful references, author information, technically necessary identifiers, legitimate text/code characters, and attribution or disclosure required by the user or publication. Keep feedback outside the article. Apply these checks to exported files with available tools. Do not promise detector evasion or removal of platform-controlled provenance.

## Final confidentiality checklist

Before delivery, inspect the article and all accessible images and screenshots for:

- AWS account IDs, access keys and session tokens.
- Internal resource names, customer information and internal architecture.
- Email addresses, private repository URLs and internal draft URLs.
- Non-public information in browser tabs and bookmarks.

Treat exposed credentials or confidential information as P0 (defined in AWS Technical Content Studio's "Three-subagent article workflow") and block publication until resolved. Do not reproduce sensitive values in feedback.

For AWS account IDs, ask the user whether publication is permitted. Do not mask, remove or alter them without authorization.

Only if the article includes or references images or screenshots, report each uninspected visual item or area as 「未確認」 outside the article, including missing, inaccessible or unreadable images. Otherwise omit image feedback, and always inspect readable article text directly without marking it 「未確認」.
Never claim verification without actual inspection.
