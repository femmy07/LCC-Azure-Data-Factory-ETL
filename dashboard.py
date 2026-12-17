"""No network dependencies. Only aggregate rows are embedded."""
import json
from html import escape

def render(folder,result,annual):
    html=(__import__('pathlib').Path(__file__).with_name('dashboard.html')).read_text(encoding='utf-8')
    payload=json.dumps(dict(**result,annual=annual)).replace('<','\\u003c')
    (folder/'Dashboard.html').write_text(html.replace('/*PAYLOAD*/',payload),encoding='utf-8')
