def browser_evidence(file=None, images=None, expected_sha=None):
    supplied = (file is not None, images is not None, expected_sha is not None)
    if any(supplied) and not all(supplied):
        raise ValueError('Provide file, images and expected_sha together')
    if not any(supplied):
        file = APP/'editorial/reviews/bench-mechanics-fluids-035-browser.json'
        images = APP/'editorial/assets/reviews/bench-mechanics-fluids-035'
    raw = file.read_bytes()
    report_sha = sha(raw)
    if expected_sha is not None and report_sha != expected_sha:
        raise ValueError('Bench UI report digest mismatch')
    r = json.loads(raw)
    instrument = APP/'tools/corpus_engineering/browser_benches_035.mjs'
    if r.get('instrumentSha256') != sha(instrument.read_bytes()) or r.get('runtimeFingerprint') != runtime_fingerprint(APP):
        raise ValueError('Bench UI evidence instrument/runtime stale')
    if r.get('database') != 'disposable_sqlite' or r.get('humanApproval') != 'NOT_RUN' or type(r.get('newPublications')) is not int or r['newPublications'] != 0:
        raise ValueError('Bench UI evidence safety requirements not met')
    expected = {(key, mode) for key in READ_SOURCE_SHA256 for mode in ['3D WebGL', '2D fallback']}
    if len(r['records']) != 10 or {(c['id'], c['mode']) for c in r['records']} != expected or r['pageErrors']:
        raise ValueError('Incomplete bench UI paths')
    answers = {'LAB3D-01': [8, 3], 'LAB3D-02': [1, 3.6, 1, 4], 'LAB3D-03': [5, 2], 'LAB3D-04': [2, 10, 12, 6], 'LAB3D-05': [180, 150, 80, 45]}
    for c in r['records']:
        if c['independentlySolvedAssessments'] != answers[c['id']] or c['wrongRejected'] != len(answers[c['id']]) or c['correctAccepted'] != len(answers[c['id']]) or not c['figureCaptured']:
            raise ValueError('Bench UI mathematics/integration incomplete')
    names = {key+'-'+mode+'.png' for key in READ_SOURCE_SHA256 for mode in ['3d', '2d']}
    if set(r['imageSha256ByName']) != names:
        raise ValueError('Missing inspected bench views')
    for name, value in r['imageSha256ByName'].items():
        if sha((images/name).read_bytes()) != value:
            raise ValueError('Inspected bench figure changed')
    return dict(
        browserReportSha256=report_sha,
        browserInstrumentSha256=r['instrumentSha256'],
        browserRuntimeFingerprint=r['runtimeFingerprint']['sha256'] if 'sha256' in r['runtimeFingerprint'] else digest(r['runtimeFingerprint']),
        actualBrowserCases=10)
