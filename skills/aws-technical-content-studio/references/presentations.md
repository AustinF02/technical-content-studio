# Presentation and LT conversion

Select this workflow only on request. Convert the supplied article or notes; do not create a new full blog as a prerequisite. Use the source's substantiated claims and actual experience. Refresh time-sensitive AWS facts where material. Ask for the source if "this" has no accessible referent. If audience or duration is absent, assume a general internal audience and label a concise three-minute draft; prefer an explicit audience/time if supplied.

## Slide outline

Return a concise Markdown table with slide number, title, one key message, up to three supporting points, suggested visual, and seconds. Add speaker notes only if requested. For a three-minute internal presentation, use roughly four to five slides: purpose/context, architecture or activity overview, decisive detail or result, takeaways/internal application. Avoid a separate agenda slide when it consumes disproportionate time. Allocate seconds that sum to the requested duration, including opening and close. Reuse or describe source visuals; never imply a placeholder image or an outline is a generated PPTX. If a native deck file is requested, use the relevant available presentation-authoring workflow and save the completed artifact.

## Spoken script

For a Japanese three-minute script, target 750–950 characters in the spoken body, excluding headings, labels, stage directions and speaker notes. Count non-whitespace Unicode characters including punctuation and Latin characters. At roughly 250–320 characters per minute, this is an estimate; adjust for technical names, pauses and QR-code scanning, and recommend rehearsal only when useful. For other Japanese durations, scale the range by minutes/3 unless the user specifies a character limit. For English, use approximately 120–150 words/minute instead of Japanese character counts. Never promise exact runtime.

Use natural professional spoken Japanese for an internal audience and concise spoken English when asked. Explain acronyms once, limit new concepts, and end with a concrete learning or requested action. Include the user's requested QR-code prompt, acknowledgements, or actual participation plans if supplied. Do not invent future attendance, company funding, results, event dates, or event benefits. Keep stage directions outside the spoken body.

Write the script to a temporary UTF-8 file containing only spoken text and run:

`python scripts/check_content.py script.txt --kind script --minutes 3`

Revise if it falls outside 750–950 characters. Report the measured character count and estimated duration after the script. A script count does not verify speaking time or technical accuracy. Do not add blog tags or a meta description to a presentation conversion unless requested.
