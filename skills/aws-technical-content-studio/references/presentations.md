# Presentation and LT conversion

Select this workflow only on request. Convert the supplied article or notes; do not create a new full blog as a prerequisite. Use the source's substantiated claims and actual experience. Refresh time-sensitive AWS facts where material. Ask for the source if "this" has no accessible referent. If audience or duration is absent, assume a general internal audience and label a concise three-minute draft; prefer an explicit audience/time if supplied.

## Slide outline

Return a concise Markdown table with slide number, title, one key message, up to three supporting points, suggested visual, and seconds. Add speaker notes only if requested. For a three-minute internal presentation, use roughly four to five slides: purpose/context, architecture or activity overview, decisive detail or result, takeaways/internal application. Avoid a separate agenda slide when it consumes disproportionate time. Allocate seconds that sum to the requested duration, including opening and close. Reuse or describe source visuals; never imply a placeholder image or an outline is a generated PPTX. If a native deck file is requested, use the relevant available presentation-authoring workflow and save the completed artifact.

## PowerPoint design

Use the following workflow for requested decks and slide redesigns, including technical talks and internal AWS presentations. Follow explicit design requests or a supplied template first. An outline or script request alone does not trigger deck creation. For a deck request, produce the editable presentation through the host's authoring tools. These defaults work without a separate design plugin.

### Argument and evidence

- Identify the audience, question and supported answer. Give each content slide one complete sentence as a takeaway title. Read the titles in sequence to check that the argument makes sense without the body.
- Use one exhibit per finding. Choose a number for magnitude, a table for exact matches, a chart for comparisons or trends, or an architecture diagram for service interactions. Explain the implication on the same slide. Respect the requested slide count. A two-slide sample can go straight from finding to worked example without extra cover or reference slides.
- Apply Studio's Claim evidence rules. Put a concise source at the lower left for borrowed facts, data and visuals. Distinguish reported figures, derived estimates and fictional examples. Put full citations in the available notes or a references slide before the conclusion when space permits. End on the supported conclusion or next step.

### Runtime palette check and layout

Before designing a new deck or redesigning slides, confirm the color scheme for this request. There is no fixed palette. If the user explicitly chose colors, requested a template or asked to keep the existing theme, honor that choice without asking again. Otherwise ask once in the user's language and wait for an answer before styling or generating slides. Do not infer consent from silence or carry over another user's palette.

- Use P1 in [onboarding-questions.json](../examples/onboarding-questions.json): exactly three suggestions (corporate blue, muted/Morandi-inspired, topic-based automatic choice), plus a separate free-text invitation for HEX colors, brand guidelines or a supplied template. Use the question's Japanese or English wording. Do not add a fourth option.
- The default remains confirmation for each new deck. An explicit authorized preference to reuse a palette answers that question for its intended scope; do not infer reuse from an unrelated saved color or silence. See [onboarding](onboarding.md#presentations--プレゼンテーション) for P2–P4 and supported persistence.
- If the user delegates the choice, select a readable palette suited to the audience. If a requested brand guide or template is missing, ask for it or the relevant colors. Reuse the confirmed choice for revisions to this deck unless the user changes it.
- Skip the color question for outlines, scripts, reviews and content-only edits that preserve the design.

Use a 16:9 canvas unless the template or request specifies another format. At 1280 × 720, start the title and exhibit at x=72, place the title near y=65 and reserve the bottom source line near y=625. Scale proportionally. Keep margins at least 0.5 inch. Use whitespace instead of decorative images, gradients, title rules or dashboard cards.

Map the chosen colors to the background, primary text, secondary details and accent. Use a readable text color for small labels. Check contrast on the actual background and reinforce emphasis with position, labels or weight. Use one sans serif throughout, Arial for English or a Japanese-capable family such as Noto Sans JP for Japanese. Left-align title and prose. Set action titles in 24–28 pt bold, subheads in 20–22 pt bold, body in 20 pt or larger, exhibit labels in 16–18 pt and sources in 12–14 pt. Keep body text near 40 English words or a similarly concise Japanese passage. Cut excess copy before reducing type.

### Two sample layouts

1. **Key finding.** Put the dominant metric on the left in about 90–104 pt bold with a short units or comparison caption below. Use the chosen accent on the decisive symbol and the primary text color on the number. In the right column, give a short heading and a plain explanation of the cause or implication. Leave a clear gutter. State the denominator and mark rounded ratios as approximate.
2. **Worked example.** Place a native editable table on the left under a descriptive label. Use high-contrast column headers, lightly shaded row labels, uncluttered data cells and thin secondary borders from the selected theme. Center short pair labels and right-align comparable numbers. On the right, show the equation at about 45 pt, highlight its result with the selected accent and add a brief interpretation followed by a bold practical action. For example, two rows matching three rows on one key produce six pairs. Use only the current source material for real claims.

Adapt the layout to the evidence. Do not force a numeric claim or table onto a conceptual slide. Keep titles, text, tables and charts editable where supported. Use source visuals only when relevant and never present a placeholder as a completed diagram.

### Final deck review

Verify every displayed value, unit, denominator, equation and citation. Recheck reading order, title sequence, technical consistency and timing. Run publication-hygiene.md on the slides, notes and screenshots. Render every slide where supported, inspect at presentation size, correct clipping, overlap, awkward line breaks, contrast and alignment, then render the affected slides again. Verify the saved slide count and editable elements. Disclose unavailable checks and distinguish an editable online deck from an exported PPTX.

## Spoken script

For a Japanese three-minute script, target 750–950 characters in the spoken body, excluding headings, labels, stage directions and speaker notes. Count non-whitespace Unicode characters including punctuation and Latin characters. At roughly 250–320 characters per minute, this is an estimate; adjust for technical names, pauses and QR-code scanning, and recommend rehearsal only when useful. For other Japanese durations, scale the range by minutes/3 unless the user specifies a character limit. For English, use approximately 120–150 words/minute instead of Japanese character counts. Never promise exact runtime.

Use natural professional spoken Japanese for an internal audience and concise spoken English when asked. Explain acronyms once, limit new concepts, and end with a concrete learning or requested action. Include the user's requested QR-code prompt, acknowledgements, or actual participation plans if supplied. Do not invent future attendance, company funding, results, event dates, or event benefits. Keep stage directions outside the spoken body.

Write the script to a temporary UTF-8 file containing only spoken text and run:

For chat-only delivery, do not create a file merely to count text. With available
execution, count the exact final spoken string in memory using the same
non-whitespace Unicode count and scaled bounds specified above. Report the count
and method without claiming `check_content.py` ran. Without execution, disclose
that automated counting is unverified; never invent a measured result. The file
command below applies only when an authorized file workflow is already in use.

`python scripts/check_content.py script.txt --kind script --minutes 3`

Revise if it falls outside 750–950 characters. Report the measured character count and estimated duration after the script. A script count does not verify speaking time or technical accuracy. Do not add blog tags or a meta description to a presentation conversion unless requested.
