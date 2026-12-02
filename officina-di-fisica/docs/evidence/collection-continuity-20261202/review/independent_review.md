# Independent review of Cric resource study continuity

## Reviewed state

- Repository: `/workspace/scratch/4b0b9a73354c/ardesia-cric`.
- Branch: `fix/cric-collection-continuity-20261202`, uncommitted runtime changes during review.
- Base commit: `0b1011119cc3816cc65e249e58b78227140046ca`.
- Current targeted browser check: 2026-12-02 00:27:18–00:27:24 UTC, Chromium `158.0.8127.0` from `/tmp/chromium`.
- Runtime fingerprints before/after the check were identical. Full SHA256 values are in `current_context_review_report.json`.
- The reviewer did not edit repository files. Scripts and receipts were written only in the authorized reviewer scratch directory; temporary application databases were removed.

## Findings and disposition

### P1: optional close control discarded native practice drafts on bank return — resolved

The original optional **Chiudi riferimento** control rewrote the current URL and bank origins through `clearStudyContext()` without updating the native page identities used by `static/js/app.js:333–358`. The question's `.dataset.route` still contained the old query, so the native bank-detour equality check did not capture `returnDraft`.

The isolated browser reproduction measured the same `12345` draft surviving the normal detour and becoming empty after the close control. The exact observed output, reproduction program, and provenance limitations are preserved in `close_reference_receipt.md` and `close_reference_reproduction.mjs`. Pre-removal file SHA256 values were not captured and are not claimed.

The parent removed the non-required close control. The current targeted check confirms the control is absent and the native draft survives a contextual bank detour. Session changes still call `clearStudyContext()` and trigger the expected native reauthorization/reload behavior.

### P2: live case links were stale for middle-click and context-menu actions — resolved

The first reviewed implementation initialized outgoing lesson/course/guided-activity hrefs from the entry snapshot and refreshed them only on `click`. Middle-click and context-menu copying do not require a left-click event, so the source-level trace showed they could use the old snapshot after parameter edits.

The current implementation listens to `pointerdown`, `contextmenu`, and `click` (`multidiscipline/static/js/risorse.js:111–114`). The independent current browser check changes radius from 2.2 to 2.4, opens the associated lesson by middle-click, then returns to the case in the new tab. It reopens radius 2.4. The parent's updated browser-resources test also contains a context-menu href assertion; that full suite was not independently rerun by this reviewer.

## Independent current checks: PASS

1. Real native C2-Q071 practice: draft `12345` remains `12345` after the contextual LAB3D-04 detour and explicit return. The exact private-collection return route remains available.
2. Logout from another browser tab while a contextual protected lesson is open: the current reference, reader content, and context query disappear; the private collection endpoint returns 401.
3. Logout while inside a native bank detour: both the outer context query and the context embedded in the encoded native origin disappear. Returning to the lesson rechecks access and shows the existing access gate.
4. Middle-click from a live modified tool: the returned case has radius 2.4 rather than the entry radius 2.2.
5. No browser page errors were observed. Runtime files remained stable for the complete targeted check.

The test uses its own server and temporary database, with synthetic existing demo accounts. It does not share output directories with the parent's running suite. See `current_context_review.mjs` for the complete executable program and `current_context_review_report.json` for measured results and fingerprints.

## Source review conclusions

No additional concrete blocker was found in the reviewed runtime after the two corrections above.

- `resolveStudyNavigation()` distinguishes an explicit malformed context from an absent one, and a remembered `context:null` from a new native route eligible for inheritance.
- Native parsing receives the query-free path while full contextual route identity remains available for the native bank return cache.
- Context is outside the case schema and run payloads; the adapter only updates URL/history/DOM. Public copy-case behavior remains origin-free. Existing case validation, published-edition checks, collection revocation, and resource/course authorization remain server responsibilities.
- Generic return-link labels contain no notebook titles or notes. Context serializes the existing public model fields and an allowlisted collection route; it does not serialize the saved case's personal note.
- The composed practice import is redirected without creating a second `ui.js` instance. The exact-ref composition fixture now includes the new composed practice source.
- The return nav remains outside `main`, and a child-list observer decorates late native links without relying only on the initial practice render.
- The scoped ledger assertions distinguish passive resource/navigation operations from the deliberately submitted native practice attempt. The reviewer did not independently rerun the complete ledger/browser suite, which remained the parent's responsibility.

## Specific remaining coverage suggestion

The new composed formative checkpoint branch is specific to native `C1-Q027` version 2 after a wrong practice answer. The main C2 continuity journey does not execute it. A focused regression can open C1-Q027 with context, answer incorrectly, verify that `replaceStudyRoute()` preserves the query while adding the question index, then reload and reopen the formative variant with the same reference. This is a coverage suggestion for modified code, not an observed defect or a reason to weaken existing gates.

## Limits

This is a technical source review and a four-scenario isolated consumer check against the recorded runtime fingerprints. It is not human approval, scientific validation, a full accessibility audit, post-merge CI evidence, or proof of the parent's complete browser-suite result. No deployment, repository push, GitHub comment, merge, or private-content publication was performed by this reviewer.
