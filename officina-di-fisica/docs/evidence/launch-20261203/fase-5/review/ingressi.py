"""Confronta l'adattatore MCP canonico e gli ingressi della CLI editoriale via stdio."""
import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile


app = Path(sys.argv[1]).resolve()
out = Path(sys.argv[2]).resolve()
origin = 'http://127.0.0.1:8127'
uri = 'ui://cric/lettore-v1.html'
mime = 'text/html;profile=mcp-app'
canonical = '''
import sys, json
from server.adapters.editorial_mcp import MCP
from server.store import ROOT, catalog_seed
from server.editorial.service import EditorialWorkspace
from server.adapters.editorial_sandbox import confine_stdio
w = EditorialWorkspace(catalog_seed(), {'C2'}, json.loads((ROOT/'examples/authoring/concepts.json').read_text()), ['search','read'])
assert 'tools.editorial_reader' not in sys.modules
confine_stdio()
MCP(w).serve(sys.stdin.buffer,sys.stdout)
assert 'tools.editorial_reader' not in sys.modules
'''


def request(index, method, params):
    return {'jsonrpc':'2.0','id':index,'method':method,'params':params}


def stdio(env, command, visual):
    supported = {'extensions':{'io.modelcontextprotocol/ui':{'mimeTypes':[mime]}}} if visual else {}
    messages = [
        request(1,'initialize',{'protocolVersion':'2025-11-25','capabilities':supported,
                                 'clientInfo':{'name':'revisore-ingressi','version':'1'}}),
        {'jsonrpc':'2.0','method':'notifications/initialized'},
        request(2,'tools/list',{}),
        request(3,'resources/list',{}),
        request(4,'resources/read',{'uri':uri}),
        request(5,'tools/call',{'name':'read','arguments':{'id':'C2-L004'}}),
        request(6,'tools/call',{'name':'read','arguments':{'id':'C3-L001'}}),
    ]
    raw = '\n'.join(json.dumps(message) for message in messages)+'\n'
    result = subprocess.run([sys.executable,*command],cwd=app,env=env,input=raw,
                            capture_output=True,text=True,timeout=20,check=True)
    return {msg['id']:msg for msg in map(json.loads,result.stdout.splitlines())}


def verify(transcript, *, extension, widget, granted):
    caps = transcript[1]['result']['capabilities']
    should_widget = extension and granted and widget
    assert ('resources' in caps) == should_widget
    tools = transcript[2]['result']['tools']
    assert [t['name'] for t in tools] == (['search','read'] if granted else ['search'])
    assert bool(next((t for t in tools if t.get('_meta',{}).get('ui')),None)) == should_widget
    if should_widget:
        assert transcript[3]['result']['resources'][0]['uri'] == uri
        resource = transcript[4]['result']['contents'][0]
        assert resource['uri'] == uri and resource['mimeType'] == mime
        assert resource['_meta']['ui']['csp'] == {'connectDomains':[],'resourceDomains':[]}
        assert 'ui/open-link' in resource['text']
    else:
        assert all(transcript[i]['error']['code'] == -32601 for i in [3,4])
    if granted:
        content = transcript[5]['result']
        record = json.loads(content['content'][0]['text'])
        assert record['id'] == 'C2-L004' and record['version'] == 1
        if extension:
            assert record == content['structuredContent']
            assert record['reader']['collectionsUrl'] == origin+'/#raccolte'
            assert len(content['content']) == 2
        else:
            assert 'reader' not in record and 'structuredContent' not in content
            assert len(content['content']) == 1
        denied = transcript[6]['result']
        assert denied['isError'] and 'structuredContent' not in denied
    else:
        assert all(transcript[i]['error']['code'] == -32602 for i in [5,6])
    return {'strumenti':[t['name'] for t in tools],'risorsaUi':should_widget,
            'raccordoGenericoAlLettore':bool(extension and granted),'letturaC2':granted,
            'letturaFuoriC2':False,'firmaRisposta':hashlib.sha256(json.dumps(
                transcript,sort_keys=True,ensure_ascii=False).encode()).hexdigest()}


cli = ['-m','tools.assistente_editoriale','mcp','--course','C2','--allow','search']
options = [
    ('Adattatore canonico, capacità widget', ['-c',canonical],False,True,True),
    ('CLI senza reader-origin, capacità widget',cli+['--allow','read'],False,True,True),
    ('CLI editoriale con reader-origin, widget',cli+['--allow','read','--reader-origin',origin],True,True,True),
    ('CLI editoriale con reader-origin, testo',cli+['--allow','read','--reader-origin',origin],True,False,True),
    ('CLI editoriale con reader-origin, solo ricerca',cli+['--reader-origin',origin],True,True,False),
]
entries = []
with tempfile.TemporaryDirectory(prefix='cric-revisore-ingressi-') as archive:
    env = {**os.environ,'ASTRA_DATA':archive,'PYTHONDONTWRITEBYTECODE':'1','ASTRA_HOSTED':'0'}
    for label, command, extension, visual, granted in options:
        row = stdio(env, command, visual)
        entries.append({'ingresso':label,**verify(row,extension=extension,widget=visual,granted=granted)})
assert entries[0]['firmaRisposta'] == entries[1]['firmaRisposta']
sha = subprocess.check_output(['git','rev-parse','HEAD'],cwd=app,text=True).strip()
tree = subprocess.check_output(['git','rev-parse','HEAD^{tree}'],cwd=app,text=True).strip()
report={'sha':sha,'tree':tree,'ingressi':entries,'transcriptCanonicoECLIOrdinariaIdentici':True,
        'provenienza':'Adattatore canonico istanziato con biblioteca inclusa e confinamento stdio. Negli altri quattro processi si esegue il comando del prodotto.',
        'esito':'PASS'}
out.mkdir(parents=True,exist_ok=True)
(out/'ingressi-mcp.json').write_text(json.dumps(report,indent=2,ensure_ascii=False)+'\n')
print(sha,len(entries),'ingressi PASS')
