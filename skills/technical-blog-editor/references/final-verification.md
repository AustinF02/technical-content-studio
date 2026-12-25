# Verify the exact final artifact

Shared by both skills for full articles; narrow tasks keep their requested scope.
Run checks on the final copy-ready body after all editorial, formatting and metadata
changes. Compare an existing article against the supplied original; for new work
compare the completed pre-edit draft with the final revision. Do not validate an
earlier draft and label a later artifact PASS. Recheck affected checks after edits.

1. Complete the Studio technical review, editor protections and platform checks.
   For substantial writing, compare the final text with the factual intent/evidence
   brief. Review voice, uncertainty, limitations, quotations and experience manually.
2. For supported Markdown with Python available, read [quality-gate.md](quality-gate.md)
   and call `scripts/validate_revision.py` with original/revised strings via its
   stdin envelope, or already-authorized accessible inputs. No file creation is
   required. Pass only supported config fields: explicit metadata, scoped phrases,
   approved exceptions and the legacy code-inclusive visible-length default.
   Configure the shared Delivery's five tags when that full metadata is requested;
   do not impose tags on body-only or narrow tasks. Do not disable a required check
   merely to obtain PASS. Respect explicit protected reference requirements.
3. Keep the existing textlint workflow in the editor unchanged. Run it when its
   prerequisites and an authorized article path are available; do not create files
   or install dependencies just for lint. Distinguish disabled from unavailable.
   An enabled textlint check in the Python quality gate is UNVERIFIED, even if a
   separate textlint run succeeds. Record that separate outcome accurately.
4. For HTML or unsupported Markdown, report unavailable parser checks explicitly;
   perform supported manual checks without claiming Python validation of HTML.
   Without Python, manually compare ordered code, links, visible length, tags and
   configured expressions. Label manual observations as manual; uncompleted checks
   and semantic properties without adequate evidence remain UNVERIFIED, never PASS.
5. Run [publication hygiene](../../aws-technical-content-studio/references/publication-hygiene.md)
   on the exact body, metadata and other requested outputs. Deterministic PASS
   does not certify confidentiality, factuality, intent, genuine voice or readiness.
   Deliver the requested scope using the original platform order and approval rules.

Use the quality gate's PASS/WARN/FAIL/UNVERIFIED envelope and exits 0/1/2/3 exactly
as documented. Do not retry unchanged deterministic failures. Apply at most two
targeted correction attempts within the Studio review limits; unresolved issues
need a truthful report rather than broad rewriting. Retrieval retries are limited
to two; report unavailable essential evidence. No source mutation, external API,
automatic publication, hooks, telemetry or mandatory persistence is introduced.
