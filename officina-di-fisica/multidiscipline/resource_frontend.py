"""Opt-in resource view composed from the existing, versioned physics bench.

The physics entry point and its scientific files are unchanged. These hooks are
checked exactly once; a new bench runtime must pass the composition and browser
tests before the resource view can be served. No physical model is duplicated.
"""

from functools import lru_cache
from pathlib import Path
import posixpath
import re



# Tutor live use: preserve the verified model and exact composition anchors.
# Future renderer/host extensions must not copy physics or weaken hook checks.
# See docs/START-HERE-20261202.md and docs/RECOVERY-MAP-20261202.md;
# rerun composition and browser-resources on the actual resulting tree.
_BENCH = Path(__file__).resolve().parent.parent / "static/js/banchi/banco.js"
_IMPORT = re.compile(r"""(\bfrom\s+|\bimport\(\s*)(['"])(\.\.?/[^'"]+)(\2)""")
_HOOKS = (
    ('<label class="bench-param" data-row="${a.key}">',
     '<label class="bench-param" for="bp-${a.key}" data-row="${a.key}">'),
    ('<select name="${a.key}">', '<select id="bp-${a.key}" name="${a.key}">'),
    ('export async function benchPage(id, origin, topicIndex) {',
     'export async function benchPage(id, origin, topicIndex, options = {}) {'),
    ("  let model = activity?.model || (await import('./modelli/' + r.model + '.js'));",
     "  let model = activity?.model || (await import('./modelli/' + r.model + '.js'));\n"
     "  if (id === 'SIM-C2-L004-03')\n"
     "    model = (await import('/multidiscipline/js/galleggiamento.js')).withBlockVolume(model);"),
    ("  const leaveFocus = concentrazione(get('.bench-instrument'));",
     "  const leaveFocus = concentrazione(get(options.explore ? '.bench-work' : '.bench-instrument'));"),
    ('    answered = false;', '    answered = !!options.explore;'),
    ('    t = 0,', '    t = options.initialCase?.time ?? 0,'),
    ("    desiredView = 'orbit',", "    desiredView = options.initialCase?.view ?? 'orbit',"),
    ('  function goStep(next) {',
     '  function goStep(next) {\n    if (options.explore && next < 0) next = 0;'),
    ("      get('[data-count]').textContent = momenti[stage + 1] + ' · ' + (stage + 2) + '/5';",
     "      get('[data-count]').textContent = options.explore ? 'Uso libero · ' + momenti[stage + 1] : momenti[stage + 1] + ' · ' + (stage + 2) + '/5';"),
    ('    disposed = true;', '    disposed = true;\n    options.onDispose?.();'),
    ("      get('[data-math-art]').innerHTML = disegnoPasso(pilot, mathStep, p, s, t, instant(), explanation[0], model);\n    }",
     "      get('[data-math-art]').innerHTML = disegnoPasso(pilot, mathStep, p, s, t, instant(), explanation[0], model);\n    }\n"
     "    // Labelled SVG groups need an explicit naming-compatible role. Apply\n"
     "    // after each drawing refresh, preserving the shared scientific renderer.\n"
     "    if (options.explore && (view === 'diagram' || explanation)) {\n"
     "      for (const group of root.querySelectorAll('svg g[aria-label]:not([role])'))\n"
     "        group.setAttribute('role', 'group');\n"
     "    }"),
    ('    segnaMomento(root, stage + 1, !answered);',
     "    segnaMomento(root, stage + 1, !answered);\n"
     "    if (options.explore) {\n"
     "      get('[data-predict]').hidden = true;\n"
     "      get('.initial-choice').hidden = true;\n"
     "    }"),
    ('  initialize3D();\n  return dispose;',
     "  if (options.explore) {\n"
     "    root.classList.add('resource-bench');\n"
     "    get('.lab-path').hidden = true;\n"
     "    get('[data-assess]').hidden = true;\n"
     "    goStep(1);\n"
     "  }\n"
     "  initialize3D();\n"
     "  if (options.initialCase?.view === 'diagram') chooseView('diagram');\n"
     "  options.onReady?.({\n"
     "    getState() { stop(); return { parameters: { ...p }, time: t, view }; },\n"
     "    getReadings() { return model.readings(p, s, t); },\n"
     "    dispose,\n"
     "  });\n"
     "  return dispose;"),
)


def compose_resource_bench(source=None):
    """Accept source in tests to verify hooks against the exact scientific head."""
    source = _BENCH.read_text(encoding="utf-8") if source is None else source
    # Before the book integration the native bench initialized directly from
    # model defaults. Both exact sources are used by the scientific replay.
    parameter_anchors = ("defaults(model.params)", "{ ...initialParameters }")
    initializers = [expression for expression in parameter_anchors
                    if f"  let p = {expression}," in source]
    if len(initializers) != 1:
        raise ValueError("Resource bench hook needs review: parameter initializer")
    fallback = initializers[0]
    parameter_hook = (f"  let p = {fallback},",
                      f"  let p = options.initialCase ? {{ ...options.initialCase.parameters }} : {fallback},")
    for anchor, replacement in (*_HOOKS, parameter_hook):
        if source.count(anchor) != 1:
            raise ValueError(f"Resource bench hook needs review: {anchor[:80]!r}")
        source = source.replace(anchor, replacement, 1)

    def absolute(match):
        prefix, quote, relative, _ = match.groups()
        trailing = "/" if relative.endswith("/") else ""
        path = posixpath.normpath("/js/banchi/" + relative) + trailing
        return prefix + quote + path + quote

    return _IMPORT.sub(absolute, source).encode("utf-8")


@lru_cache(maxsize=1)
def resource_bench_asset():
    return compose_resource_bench()
