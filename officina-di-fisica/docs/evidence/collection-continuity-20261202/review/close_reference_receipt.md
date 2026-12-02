# Independent review receipt: optional close button

## Scope and provenance

Read-only repository review of the uncommitted `fix/cric-collection-continuity-20261202` implementation in `/workspace/scratch/4b0b9a73354c/ardesia-cric`. This receipt records a targeted Chromium experiment performed before the parent removed the optional **Chiudi riferimento** button. It does not certify a commit, a final tree, scientific content, or the full browser suite.

The executable was `/tmp/chromium`. The script launched its own Python HTTP server and used a fresh `/tmp/cric-review-context-*` database directory. It did not use the parent's browser-suite output. The browser and server were stopped and the temporary database was removed in `finally`.

I did **not** capture runtime-file SHA256 hashes before the parent removed the button. No historical runtime hashes are asserted or reconstructed here. The initial test ran from a stdin heredoc; `close_reference_reproduction.mjs` preserves that executed program, with only explanatory comments added at its beginning. Its historical output is copied below from the observed tool result, not from a rerun against later code.

## Command

Working directory: `/workspace/scratch/4b0b9a73354c/ardesia-cric/officina-di-fisica`

```sh
node --input-type=module < /workspace/scratch/4b0b9a73354c/review/reviewer/close_reference_reproduction.mjs
```

## Scenarios and actual result

1. Open the real C2-Q071 question through a contextual material URL, start native practice, and type `12345` without submitting.
2. Open the related LAB3D-04 native bank and return. Control result: the draft remains `12345`.
3. Type the same draft, activate **Chiudi riferimento**, then make the same bank detour. Actual result: the draft becomes empty.
4. At the moment of closing, the URL and bank origin no longer contain the context query, but `.question-shell.dataset.route` still does. Consequently the native app's equality condition does not capture `returnDraft`.

Observed stdout (process exit 0):

```json
{"before":"12345","control":"12345","metadata":{"urlHasContext":false,"datasetHasContext":true,"bankOriginHasContext":false},"afterClose":"","controlPreserved":true,"closePreserved":false}
```

## Finding and disposition

The bug was in the optional close control's in-place route rewrite, not in normal contextual navigation. `clearStudyContext()` changed URL/link identity without updating native `displayedRoute` / `.question-shell.dataset.route`; `static/js/app.js` therefore skipped native bank return caching. The parent elected to remove this non-required control rather than introduce a new native cache integration. The current-runtime targeted check is recorded separately with runtime hashes before/after execution.

## Limits

This experiment proves one native practice draft regression and its normal-navigation control. It did not submit an answer or prove every native reading-position behavior. The predicted analogous lesson-position loss was source analysis, not an independently measured browser result. No private user data was used. No exact execution timestamp or pre-removal file hash was captured.
