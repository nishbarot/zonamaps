"""Marks the lots the Borough's parcel layer lists as residential: sets "home": 1 in app/data/parcels.json.
Only the parcel number and the land-use type are requested, never owners or sale data. Run: python3 tools/get_homes.py"""
import json, os, urllib.parse, urllib.request

URL = ('https://services8.arcgis.com/5EsWsFkU1FzqtfTb/arcgis/rest/services/'
       'Borough_Parcels_(view)/FeatureServer/46/query')
HOME = 'Residential (Under 10 Acres)'  # apartments, vacant land and fraternities have types of their own
OUT = os.path.join(os.path.dirname(__file__), '..', 'app', 'data', 'parcels.json')

homes, off, more = set(), 0, True
while more:
    q = dict(where='1=1', outFields='TAXIDNUM,TypeDesc', returnGeometry='false', f='json',
             orderByFields='OBJECTID', resultOffset=off)
    r = json.load(urllib.request.urlopen(URL + '?' + urllib.parse.urlencode(q)))
    homes |= {f['attributes']['TAXIDNUM'] for f in r['features'] if f['attributes']['TypeDesc'] == HOME}
    off += len(r['features'])
    more = bool(r.get('exceededTransferLimit') and r['features'])
assert homes, 'no homes found: has the layer changed?'

data = json.load(open(OUT, encoding='utf-8'))
for f in data['features']:
    p = f['properties']
    p.pop('home', None)
    if p['id'] in homes:
        p['home'] = 1
json.dump(data, open(OUT, 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
print(sum('home' in f['properties'] for f in data['features']), 'of', len(data['features']), 'lots listed as homes')
