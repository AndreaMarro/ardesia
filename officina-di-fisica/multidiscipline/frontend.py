"""Compose the Cric entry points without copying or editing the signed physics client."""

from functools import lru_cache
from pathlib import Path
import re
from .resource_frontend import resource_bench_asset


_STATIC = Path(__file__).resolve().parent.parent / "static"
_EXTENSION = "/multidiscipline/js/"
_SHARED_IMPORT = re.compile(r"""(\bfrom\s+|\bimport\(\s*)(['"])\./([^'"]+)(\2)""")

_INDEX = (
    ("I sei percorsi di Fisica per Medicina di Andrea Marro. Lezioni, problemi guidati, laboratori e simulazioni del semestre aperto.",
     "Cric, l’officina di studio di Andrea Marro. Percorsi universitari, lezioni, problemi svolti e laboratori."),
    ("<title>Officina di Fisica ·", "<title>Cric ·"),
    ('    <script defer src="/vendor/katex.min.js">',
     '    <link rel="stylesheet" href="/multidiscipline/discipline.css" />\n'
     '    <link rel="stylesheet" href="/multidiscipline/risorse.css" />\n    <script defer src="/vendor/katex.min.js">'),
    ('type="module" src="/js/app.js"', 'type="module" src="/multidiscipline/js/app.js"'),
    ("<strong>Officina di Fisica</strong>", "<strong>Cric</strong>"),
    ('<a class="mast-search" href="#percorsi/cerca">Cerca</a>',
     '<div class="mast-tools"><a class="mast-search" href="#percorsi/cerca" title="Cerca nei percorsi di Fisica">Cerca</a></div>'),
    ('<a href="#percorsi">Percorsi</a><a href="#sprint">Esame rapido</a><a href="#laboratori">Simulazioni 3D</a\n          ><a href="#studio">Il mio studio</a>',
     '<a href="#studio">Il mio studio</a><a href="#discipline">Percorsi</a><a href="#risorse">Risorse</a>'),
    ("<span>Officina di Fisica <i>/", "<span>Cric <i>/"),
)
_COURSE_OFFER = (
    "link(state.mode === 'verifica' ? 'Accesso e ordine di verifica' : 'Acquista il percorso', 'acquisto/' + id, true)",
    "(data.offers.length ? link(data.mode === 'verifica' ? 'Accesso e ordine di verifica' : 'Acquista il percorso', "
    "'acquisto/' + id, true) : '<span class=\"helper\">Iscrizioni chiuse</span>')",
)
# Both served readers use the same lesson ID, including examples reused by C6.
# Keep the signed scientific client reproducible; validate both hooks on composition.
_READER_LABS = (
    ("""  const lab = data.items.find((l) => l.kind === 'lab' && l.course === r.course);
  const simulations = r.kind === 'lesson' && r.experiments?.length
    ? '<div class="actions">' + link('Simulazioni 3D della lezione (' + r.experiments.length + ')',
      'laboratori/' + course + '/' + r.id) + '</div>' : '';""", """  // C6 can reuse a lesson from another course. The skill identifies it within the current catalog.
  const lessonId = r.kind === 'lesson' ? r.id : r.skill;
  const lessonItems = data.items.filter((item) => item.skill && item.skill === lessonId);
  const labLinks = lessonItems.filter((item) => item.kind === 'lab')
    .map((item) => listLine(item.title, 'lab/' + item.id + '/' + course, 'Laboratorio')).join('');
  const experimentCount = lessonItems.filter((item) => item.kind === 'experiment').length;
  const floatCase = ['C2-E007', 'C2-E008'].includes(r.id) && r.version === 1 && data.owned &&
    lessonItems.some(item => item.id === 'SIM-C2-L004-03')
    ? link('Apri il banco di galleggiamento', 'strumento/SIM-C2-L004-03//' + encodeURIComponent('materiale/' + r.id + '/' + course)) : '';
  const simulations = ['lesson', 'example'].includes(r.kind) && experimentCount
    ? '<div class="actions">' + link('Simulazioni 3D della lezione (' + experimentCount + ')',
      'laboratori/' + course + '/' + lessonId) + floatCase + '</div>' : '';"""),
    ("${lab ? listLine(lab.title, 'lab/' + lab.id + '/' + course, 'Laboratorio') : ''}", "${labLinks}"),
)
_READER_BRIEF = (
    ("async function material(id, course) {", "async function material(id, course, view) {\n  const readingSession = state.draftSession;"),
    ("    await api('/read', { id });",
     "    await api('/read', { id, version: r.version }, {'X-Officina-Session': readingSession || ''});\n"
     "    if (!reading.isConnected || state.draftSession !== readingSession) return;"),
    ("    toast('Lettura salvata nel tuo quaderno.');",
     "    toast('Lettura di ' + r.id + ' v' + r.version + ' salvata nel quaderno.');"),
    ("  if (r.kind === 'lesson') lessonBenches(reading, r);",
     "  if (presentExample(reading, r, data, view)) return;\n  if (r.kind === 'lesson') lessonBenches(reading, r);"),
    ("const authorPage = async (parts)",
     "import { presentExample } from '/multidiscipline/js/lettura-breve.js';\nconst authorPage = async (parts)"),
)
_FLOAT_BENCH = (
    ("else if (page === 'banco') closePage = await (await import('./banchi/banco.js')).benchPage(...parts);",
     """else if (page === 'banco') {
      if (parts[0] === 'SIM-C2-L004-03')
        closePage = await (await import('/multidiscipline/js/risorse.js')).guidedFloatBench(...parts);
      else closePage = await (await import('/js/banchi/banco.js')).benchPage(...parts);
    }"""),
)
_LOGIN_RETURN = (
    ("  } catch (e) {\n    main.innerHTML =\n      crumb([['Inizio', 'home'], ['Accesso']])",
     "  } catch (e) {\n    const resumeRoute = !state.user && /^(?:materiale|lab|banco)\\//.test(here) ? here : '';\n    main.innerHTML =\n      crumb([['Inizio', 'home'], ['Accesso']])"),
    ("${link('Il mio studio', 'studio', true)}${link('Esplora i percorsi', 'percorsi')}",
     "${resumeRoute ? link('Accedi e torna al materiale', 'accedi/entra/' + resumeRoute, true) : link('Il mio studio', 'studio', true)}${link('Esplora i percorsi', 'percorsi')}"),
)

_PHYSICS_HOST = (
    *_LOGIN_RETURN,
    _COURSE_OFFER,
    *_READER_LABS,
    *_READER_BRIEF,
    *_FLOAT_BENCH,
    ("  const originRoute = main.querySelector",
     "  if (['acquisto', 'strumento', 'caso', 'raccolte', 'raccolta', 'condivisione', 'assegnazione'].includes(page) || (page === 'studio' && !parts.length && state.mode === 'reale')) {\n"
     "    location.replace('/' + location.hash);\n    return;\n  }\n  const originRoute = main.querySelector"),
)
_APP = (
    *_LOGIN_RETURN,
    _COURSE_OFFER,
    *_READER_LABS,
    *_READER_BRIEF,
    *_FLOAT_BENCH,
    ("  const originRoute = main.querySelector",
     "  const returningToQuestion = await beginRecoveryNavigation();\n"
     "  if (here !== location.hash.slice(1)) return;\n  const originRoute = main.querySelector"),
    ("      href: source?.getAttribute('href'), user: state.user?.id};",
     "      href: source?.getAttribute('href'), user: state.user?.id, session: state.draftSession};"),
    ("here === returnPage.route && state.user?.id === returnPage.user;",
     "here === returnPage.route && state.user?.id === returnPage.user && state.draftSession === returnPage.session;"),
    ("    else if (page === 'materiale') await material(...parts);",
     "    else if (page === 'materiale') { await material(...parts); renderRecoveryReturn(); }"),
    ("    else if (page === 'lab') await labPage(...parts);",
     "    else if (page === 'lab') { await labPage(...parts); renderRecoveryReturn(); }"),
    ("      focusOnArrival = run.focus;",
     "      focusOnArrival = run.focus || (returningToQuestion && main.querySelector('.pager [aria-current=step]'));"),
    ("  return /^(?:materiale", "  return isRecoveryBench() || /^(?:materiale"),
    ("  const reading = main.querySelector('.lettura-contenuto');",
     "  closePage = installReaderIndex(main);\n  const reading = main.querySelector('.lettura-contenuto');"),
    ("      main.replaceChildren(prior.fragment);",
     "      main.replaceChildren(prior.fragment);\n      closePage = installReaderIndex(main);\n      renderRecoveryReturn();"),
    ("  const [page = 'home', ...parts] = (location.hash.slice(1) || 'home').split('/').map(decodeURIComponent);",
     "  const [page = 'home', ...parts] = beginStudyNavigation().split('/').map(decodeURIComponent);"),
    ("  // Un collegamento già visibile può essere attivato durante il caricamento del lettore.",
     "  decorateStudyLinks();\n  // Un collegamento già visibile può essere attivato durante il caricamento del lettore."),
    ("function changedSession() {", "function changedSession() {\n  const onRecoveryBench = isRecoveryBench();"
     "\n  clearRecoveryReturn();\n  clearStudyContext();"),
    ("!leavingSession && (privateActivity(location.hash)",
     "!leavingSession && (onRecoveryBench || privateActivity(location.hash)"),
    ("  if (event.persisted && privateActivity(location.hash)) location.reload();",
     "  if (event.persisted && privateActivity(location.hash)) {\n"
     "    main.replaceChildren();\n    location.reload();\n  }"),
    ("    corso: 'percorsi', materiale: 'percorsi', acquisto: 'percorsi', allenamento: 'percorsi',",
     "    percorsi: 'discipline', corso: 'discipline', materiale: 'discipline', acquisto: 'discipline', allenamento: 'discipline', laboratori: 'risorse',"),
    ("    prova: 'studio', lab: 'laboratori', banco: 'laboratori',", "    disciplina: 'discipline', strumento: 'risorse', caso: 'risorse', raccolte: 'risorse', raccolta: 'risorse', condivisione: 'risorse', assegnazione: 'risorse', prova: 'studio', lab: 'risorse', banco: 'risorse',"),
    ("  for (const a of document.querySelectorAll('.mast nav a')) {",
     "  updateSearch(page, parts[0]);\n  for (const a of document.querySelectorAll('.mast nav a, .mast-tools a')) {"),
    ("    if (page === 'home') home();", """    if (page === 'home') {
      home();
      await updateCover();
    } else if (page === 'discipline') await (await import('/multidiscipline/js/discipline.js')).directoryPage();
    else if (page === 'disciplina') focusOnArrival = await (await import('/multidiscipline/js/discipline.js')).disciplinePage(...parts);
    else if (['risorse', 'strumento', 'caso', 'raccolte', 'raccolta', 'condivisione', 'assegnazione'].includes(page)) {
      closePage = await (await import('/multidiscipline/js/risorse.js')).resourcePage(page, ...parts);
    }"""),
    (r"^(?:materiale\/|prova\/|studio\/diario(?:\/|$))",
     r"^(?:disciplina\/|discipline$|acquisto\/|materiale\/|prova\/|studio(?:\/|$)|caso\/|raccolte$|raccolta\/|strumento\/|condivisione\/|assegnazione\/)"),
)
_PRACTICE = (
    ('diagnosis = `<div class="callout">', 'diagnosis = `<div class="callout" data-recovery-diagnosis>'),
    ("Rileggi la spiegazione', target)", "Rileggi la spiegazione', target + '/' + run.course)"),
    ("'materiale/' + q.prerequisites.find((k) => k !== q.skill))",
     "'materiale/' + q.prerequisites.find((k) => k !== q.skill) + '/' + run.course)"),
    ("    if (editable) main.querySelector('#response')",
     "    let solutionReader;\n    if (!run.sealed) bindRecoveryLinks(id, idx, q, () => solutionReader);\n"
     "    if (editable) main.querySelector('#response')"),
    ("      await reader(main.querySelector('.feedback'), { kind: 'worked', blocks: q.solution });",
     "      solutionReader = await reader(main.querySelector('.feedback'), { kind: 'worked', blocks: q.solution });\n"
     "      if (!closed && !run.sealed) restoreRecoverySolution(id, idx, q, solutionReader);"),
    ("    if (q.formative && location.hash === '#prova/' + id)",
     "    if (q.formative && studyPath(location.hash) === 'prova/' + id)"),
    ("      history.replaceState(history.state, '', '#prova/' + encodeURIComponent(id) + '/' + idx);",
     "      replaceStudyRoute('prova/' + encodeURIComponent(id) + '/' + idx);"),
)
_ACCOUNT = (
    ("const studioCrumb = ()", "import { savedReading } from '/multidiscipline/js/lettura-breve.js';\nconst studioCrumb = ()"),
    ("""              listLine(
                index.get(r.id)?.title || r.id,
                'materiale/' + r.id,
                'v' + r.v + ' · ' + date(r.stamp),
              ),""", "              savedReading(r, index.get(r.id), complete),"),
    ("export async function checkout(id) {", "export async function checkout(id) {\n  const checkoutSession = state.draftSession;"),
    ("const mock = state.mode === 'verifica'", "const mock = data.mode === 'verifica'"),
    ("{ course: id, offer: f.get('offer'), accepted: f.has('accepted') }",
     "{ course: id, offer: f.get('offer'), accepted: f.has('accepted'), "
     "reviewedOffer: reviewedOffer(data, f.get('offer'), mock) }, {'X-Officina-Session': checkoutSession || ''}"),
    ('<p class="small">Ordine ${esc(o.id)} · ${date(o.stamp)}</p>',
     '<p class="small">Ordine ${esc(o.id)} · ${date(o.stamp)}</p>${orderSnapshot(s)}'),
    ('''${contents ? '<p class="small">' + contents + '</p>' : ''}''',
     '${digitalOfferContents(c, state.courses, contents)}'),
    ('<h3>Dall’ordine all’accesso</h3>', '<h3>Dall’ordine alla conferma</h3>'),
    ("</li></ol>${data.owned ? link('Apri il percorso'",
     "</li></ol>${state.user && state.user.role !== 'lettore' ? link('Consulta i tuoi ordini', 'studio') : ''}"
     "${data.owned ? link('Apri il percorso'"),
    ('<li>I materiali acquistati compaiono nel tuo studio.</li>',
     '<li data-order-benefit>Il riepilogo indica gli incontri e i materiali compresi nell’offerta scelta.</li>'),
    ('    const show = () => {',
     '    const show = () => {\n      updateOfferPromise(main, selector.value, mock);'),
    ("  const recent = s.lastRuns.filter((r) => !r.finished);",
     "  const recent = s.lastRuns.filter((r) => !r.finished);\n"
     "  const additional = await (await import('/multidiscipline/js/discipline.js')).disciplineNotebookLinks().catch(() => '');"),
    ("${link('Diario degli errori', 'studio/diario')}",
     "${link('Quaderno delle materie', 'discipline')}${link('Diario degli errori', 'studio/diario')}"),
    ("${owned.length ? owned.map(", "${owned.length || additional ? additional + owned.map("),
    ("crumb([['Percorsi', 'percorsi'], [c.title, 'corso/' + id], ['Accesso']])",
     "crumb([c.disciplineRoute ? ['Materie', 'discipline'] : ['Percorsi', 'percorsi'], "
     "[c.title, c.disciplineRoute || 'corso/' + id], ['Accesso']])"),
    ("data.owned ? link('Apri il percorso', 'corso/' + id)",
     "data.owned ? link('Apri il percorso', c.disciplineRoute || 'corso/' + id)"),
    ("</p>${state.courses\n      .map(\n        (course) =>",
     "</p>${state.courses.concat(a.disciplineCourses || [])\n      .map(\n        (course) =>"),
)
_CHANGES = {"index.html": _INDEX, "js/app.js": _APP, "js/account.js": _ACCOUNT, "js/practice.js": _PRACTICE}
_SHARED = {
    "js/ui.js": (
        ("export const main = document.querySelector('main');",
         "import { installFormulaKeyboardFocus } from '/multidiscipline/js/formule-focus.js';\n\n"
         "export const main = document.querySelector('main');\n"
         "if (main) installFormulaKeyboardFocus(main);"),
        ('''      if (b.type === 'figure')
        return `<figure class="figure"><img loading="lazy" src="${esc(assetPath(b.src))}" alt="${text}"><figcaption>${text}</figcaption></figure>`;''',
         '''      if (b.type === 'figure') {
        const src = esc(assetPath(b.src));
        const image = `<img loading="lazy" src="${src}" alt="${text}">`;
        const drawing = src === '/figures/C1-aree.svg'
          ? `<picture><source media="(max-width: 700px)" srcset="${src}?lettura=grande">${image}</picture>`
          : image;
        return `<figure class="figure">${drawing}<figcaption>${text}</figcaption></figure>`;
      }'''),
    ),
    "style.css": (
        (".math .katex-display { margin: .52em 0; }",
         ".math .katex-display { margin: .52em 0; }\n"
         ".math:focus-visible { outline: 3px solid var(--violet); outline-offset: -3px; }"),
    ),
    "js/lettura.js": (
        ("  return { setMode };", """  return {
    setMode,
    readingPosition: () => ({ mode: bar.hidden ? 'continuous' : 'steps', index: current }),
    restoreReadingPosition({ mode, index }) {
      if (mode !== 'continuous' && mode !== 'steps') return;
      setMode(mode);
      if (mode === 'steps' && Number.isInteger(index) && index >= 0 && index < spans.length && index !== current)
        show(index);
    },
  };"""),
        ("export function installaPassaggi(container, record, onChange = () => {})",
         "export function installaPassaggi(container, record, onChange = () => {}, onStep = () => {})"),
        ("    show(current - 1);", "    show(current - 1);\n    onStep(current);"),
        ("    show(current + 1);", "    show(current + 1);\n    onStep(current);"),
        ("    if ((mode === 'steps') === !bar.hidden) return;",
         "    if ((mode === 'steps') === !bar.hidden) return;\n    focus ||= tools.contains(document.activeElement);"),
        ("export async function lettorePersonale(container, record) {",
         "import { prepareReading } from '/multidiscipline/js/ritmo-lettura.js';\n\n"
         "export async function lettorePersonale(container, record) {\n"
         "  if (!container?.isConnected) return;\n"
         "  const reading = prepareReading(container, record, installaPassaggi);"),
        ("    installaPassaggi(container, record);",
         "    const controls = reading ? reading.controls : installaPassaggi(container, record);"),
        ("    container.prepend(notice);\n    return;", "    container.prepend(notice);\n    return controls;"),
        ("  if (container?.isConnected) reader.installReader(container, record);",
         "  if (container?.isConnected) return reader.installReader(container, record, reading);"),
    ),
    "js/preferenze-lettura.js": (
        ("let writes = Promise.resolve();\n", ""),
        ("installReader(container, record)", "installReader(container, record, reading)"),
        ("  let serial = 0;\n", ""),
        ("  const controls = installaPassaggi(", "  const controls = reading ? reading.controls : installaPassaggi("),
        ("    if (controls) controls.setMode(next.pace);", "    if (controls && !reading) controls.setMode(next.pace);"),
        ("    const version = ++serial;\n", ""),
        ("    suspended = false;\n    apply(profile());", "    suspended = false;\n    if (!reading) apply(profile());"),
        ("""    if (!reset) apply({...selected, ...changes});
    message.textContent = 'Salvataggio in corso…';
    // Serialize this browser’s gestures. The server merges only changed fields across devices.
    writes = writes.then(async () => {
      const next = await api('/v1/me/reading-preferences', changes, {'X-Officina-Session':scope});
      if (state.draftSession !== scope) return;
      state.readingPreferences = next;
      if (version === serial && active()) {
        apply(next);
        message.textContent = reset ? 'Preferenze ripristinate.' : 'Preferenza salvata nel quaderno.';
      }
    }).catch(error => {
      if (version === serial && active()) {
        apply(profile());
        message.textContent = 'Preferenza non salvata. ' + error.message;
      }
    });""", "    reading.save(changes);"),
        ("  apply(selected);\n  writes.then(() => { if (scope && !serial && active()) apply(profile()); });",
         """  if (reading) {
    panel.after(message);
    reading.bind((value, note) => {
      apply(value);
      if (note !== undefined) message.textContent = note;
    });
    return reading.controls && reading;
  }
  apply(selected);
  return controls;"""),
    ),
}
SHARED_ASSETS = tuple(_SHARED)
# Both bench entry points load the experiment module at its original nested URL.
# Preserve relative imports and the signed model. Only the displayed difference uses points.
_HOST_MODULES = {
    "js/app.js": _PHYSICS_HOST,
    "js/recupero/campo.js": (
        ("export function montaRecupero(", "import { revealDrawing } from '/multidiscipline/js/figure-lettura.js';\n\nexport function montaRecupero("),
        ("get('#campo-titolo-pista').focus();", "revealDrawing(get('#campo-titolo-pista'), get('.campo-quadro'));"),
        ("button.onclick = () => choose(button.dataset.vista);", """button.onclick = () => {
      choose(button.dataset.vista);
      if (button.dataset.vista === 'pista') revealDrawing(button, get('.campo-quadro'));
    };"""),
    ),
    "js/banchi/voci/esperimento.js": (
        ("          stabile(s.y - y0),\n          m.unit === '1' ? '' : m.unit,",
         "          stabile(s.y - y0),\n          m.unit === '%' ? 'punti percentuali' : (m.unit === '1' ? '' : m.unit),"),
    ),
}
PHYSICS_HOST_ASSETS = (*SHARED_ASSETS, *_HOST_MODULES)


def _resolve_import(match):
    prefix, quote, name, _ = match.groups()
    # A shared module has a single browser URL and therefore a single ES module instance.
    directory = _EXTENSION if name in ("account.js", "practice.js") else "/js/"
    return prefix + quote + directory + name + quote


def _apply_hooks(name, changes):
    source = (_STATIC / name).read_text(encoding="utf-8")
    for anchor, replacement in changes:
        if source.count(anchor) != 1:
            raise ValueError(f"Frontend hook in {name} needs review: {anchor[:70]!r}")
        source = source.replace(anchor, replacement, 1)
    return source


@lru_cache(maxsize=len(PHYSICS_HOST_ASSETS))
def physics_host_asset(name):
    """Keep the original reader and practice client, with commerce handled by the composed host."""
    if name in _HOST_MODULES:
        return _apply_hooks(name, _HOST_MODULES[name]).encode("utf-8")
    return compose_asset(name)


@lru_cache(maxsize=len(_CHANGES) + len(_SHARED))
def compose_asset(name: str) -> bytes:
    """Read the current legacy sources, apply each named hook exactly once, and leave the sources intact."""
    source = _apply_hooks(name, _SHARED[name] if name in _SHARED else _CHANGES[name])
    if name == "style.css":
        source += "\n" + (Path(__file__).parent / "static" / "impaginazione-lettore.css").read_text(encoding="utf-8")
    if name.endswith(".js"):
        source = _SHARED_IMPORT.sub(_resolve_import, source)
    if name == "js/app.js":
        source = ("import { installReaderIndex } from '/multidiscipline/js/lettore-indice.js';\n"
                  "import { updateCover, updateSearch } from '/multidiscipline/js/discipline-ingresso.js';\n"
                  "import { beginRecoveryNavigation, clearRecoveryReturn, isRecoveryBench, renderRecoveryReturn } from '/multidiscipline/js/recupero-rientro.js';\n"
                  "import { beginStudyNavigation, decorateStudyLinks, clearStudyContext } from '/multidiscipline/js/risorse-contesto.js';\n" + source)
    if name == "js/practice.js":
        source = ("import { studyPath, replaceStudyRoute } from '/multidiscipline/js/risorse-contesto.js';\n"
                  "import { bindRecoveryLinks, restoreRecoverySolution } from '/multidiscipline/js/recupero-rientro.js';\n" + source)
    if name == "js/account.js":
        source = "import { orderSnapshot, digitalOfferContents, updateOfferPromise, reviewedOffer } from '/multidiscipline/js/commerce-promise.js';\n" + source
    return source.encode("utf-8")


# Only these browser assets are accessible on HTTP and included in the static hosting output.
FILES = ("discipline.css", "risorse.css", "js/discipline-ingresso.js", "js/discipline.js", "js/discipline-grafici.js",
         "js/discipline-pratica.js", "js/discipline-esame.js", "js/risorse.js", "js/risorse-stato.js", "js/risorse-contesto.js",
         "js/lettura-breve.js", "js/risorse-usabilita.js", "js/commerce-promise.js", "js/lettore-indice.js", "js/recupero-rientro.js",
         "js/formule-focus.js", "js/ritmo-lettura.js", "js/figure-lettura.js", "js/galleggiamento.js", "js/consegna-raccolta.js", "js/carta-galleggiamento.js")
PUBLIC_ASSETS = (*_CHANGES, *FILES, "js/risorse-banco.js")


def public_asset(name: str) -> bytes:
    if name == "js/risorse-banco.js":
        return resource_bench_asset()
    if name in _CHANGES:
        return compose_asset(name)
    if name in FILES:
        return (Path(__file__).resolve().parent / "static" / name).read_bytes()
    raise KeyError(name)
