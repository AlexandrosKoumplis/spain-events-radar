"""Daily ingestion and SQLite catalogue. Python 3.11+, standard library only."""
import argparse, datetime as dt, hashlib, json, math, os, pathlib, re, sqlite3, time, unicodedata, urllib.request, urllib.parse, html
ROOT=pathlib.Path(__file__).resolve().parents[1]; DB=ROOT/'backend/radar.sqlite3'; OUT=ROOT/'site/data/events.json'
START='2027-03-01'; END='2027-07-31'
CAT='https://analisi.transparenciacatalunya.cat/resource/rhpv-yr4f.json'
MAD='https://datos.madrid.es/dataset/300107-0-agenda-actividades-eventos/resource/300107-5-agenda-actividades-eventos-json/download/300107-5-agenda-actividades-eventos-json.json'
BCN='https://opendata-ajuntament.barcelona.cat/data/api/3/action/package_show?id=agenda-diaria'
BASQUE='https://opendata.euskadi.eus/contenidos/ds_eventos/agenda_cultura_euskadi/es_kultura/adjuntos/kulturklik-padding.geojson'
def now(): return dt.datetime.now(dt.timezone.utc).isoformat(timespec='seconds')
def norm(s): return re.sub(r'[^a-z0-9]+','',unicodedata.normalize('NFKD',str(s or '')).encode('ascii','ignore').decode().lower())
def clean(x): return html.unescape(re.sub(r'<[^>]+>',' ',str(x or ''))).strip()
def date(x):
 s=str(x or '')[:10]
 try: return dt.date.fromisoformat(s).isoformat()
 except ValueError: return None
def num(x):
 try:
  v=float(x); return v if math.isfinite(v) else None
 except (ValueError,TypeError): return None
def url(x):
 if isinstance(x,str) and urllib.parse.urlparse(x).scheme in ('https','http'): return x
 return None
def get(url_, params=None):
 if params: url_+= ('&' if '?' in url_ else '?')+urllib.parse.urlencode(params)
 req=urllib.request.Request(url_,headers={'User-Agent':'SpainEventsRadar/1.0 (personal open-data reader)','Accept':'application/json'})
 try:
  with urllib.request.urlopen(req,timeout=35) as r: return json.load(r)
 except Exception as e: raise RuntimeError(f'{type(e).__name__}: request failed for {urllib.parse.urlparse(url_).netloc}') from None
def category(x):
 s=norm(x)
 for cat,words in [('Technology',['tecnolog','robot','engineering','hackathon','science']),('Nightlife',['techno','electronic','club']),('Music',['music','concert','musica','jazz']),('Tradition',['festa','fiesta','tradicio','popular','folklor','cultura popular']),('Food',['gastrono','food','wine','vino']),('Sports',['esport','sport','deport','maraton']),('Adventure',['excurs','sender','outdoor','natura']),('Social',['meetup','erasmus','social'])]:
  if any(norm(w) in s for w in words): return cat
 return 'Art'
def pick(r,*keys):
 for k in keys:
  if r.get(k) not in (None,'',[],{}): return r[k]
def item(source,eid,title,city,region,country,start,end=None,**kw):
 if eid is None or not title or not city or not date(start): return None
 return dict(source=source,external_id=str(eid),title=clean(title),city=clean(city),region=region,country=country,category=category(kw.pop('kind','')),start=date(start),end=date(end),status=kw.pop('status','Confirmed'),verified=now()[:10],**kw)
def ticketmaster_row(r,country):
 v=(r.get('_embedded',{}).get('venues') or [{}])[0]; d=r.get('dates',{}); s=d.get('start',{}); end=d.get('end',{}); loc=v.get('location',{}); prices=[p for p in r.get('priceRanges',[]) if p.get('currency')=='EUR']; p=min((num(p.get('min')) for p in prices if num(p.get('min')) is not None),default=None); code=d.get('status',{}).get('code',''); status={'cancelled':'Cancelled','postponed':'Postponed','rescheduled':'Date changed'}.get(code,'Confirmed'); im=sorted(r.get('images',[]),key=lambda x:x.get('width',0),reverse=True); cl=(r.get('classifications') or [{}])[0]; sales=r.get('sales',{}); presales=sales.get('presales',[])
 if s.get('dateTBD') or s.get('dateTBA'): return None
 return item('Ticketmaster '+country,r.get('id'),r.get('name'),v.get('city',{}).get('name'),v.get('state',{}).get('name') or 'Unknown',country,s.get('localDate'),end.get('localDate'),kind=' '.join(cl.get(k,{}).get('name','') for k in ('segment','genre')),status=status,venue=v.get('name'),lat=num(loc.get('latitude')),lon=num(loc.get('longitude')),location_precision='venue',url=url(r.get('url')),ticket_url=url(r.get('url')),image=url(im[0].get('url')) if im else None,price=p,free=(p==0) if p is not None else None,description=clean(r.get('info')),description_language='source',time=s.get('localTime'),ticket_status=code,presale=presales[0].get('startDateTime') if presales else None,sale_start=sales.get('public',{}).get('startDateTime'))
def ticketmaster(country):
 key=os.environ.get('TICKETMASTER_API_KEY');
 if not key: raise Skip('API key not configured')
 rows=[]
 for month in range(3,8):
  a=dt.date(2027,month,1); b=dt.date(2027,month+1,1)-dt.timedelta(days=1)
  for p in range(5): # API deep paging limit; report truncation instead of hiding it
   x=get('https://app.ticketmaster.com/discovery/v2/events.json',{'apikey':key,'countryCode':country,'startDateTime':f'{a}T00:00:00Z','endDateTime':f'{b}T23:59:59Z','size':200,'page':p}); rows.extend(ticketmaster_row(r,country) for r in x.get('_embedded',{}).get('events',[])); total=x.get('page',{}).get('totalPages',0)
   if p+1>=total: break
   time.sleep(.55)
  if total>5: raise RuntimeError('Ticketmaster result cap exceeded; split search by province before publishing')
 return rows

def cat_row(r):
 title=pick(r,'denominaci','denominacio','titol','nom','title'); start=pick(r,'data_inici','data_d_inici','datainici','start_date','data_inici_activitat'); city=pick(r,'municipi','municipi_nom','nom_municipi','poblacio'); loc=r.get('geocodificacio') or r.get('ubicacio') or {}; loc=loc if isinstance(loc,dict) else {}; coords=loc.get('coordinates') or [None,None]; eid=pick(r,'codi','id','codi_activitat','identificador','id_activitat') or (norm(title)+norm(city)+str(start)); venue=pick(r,'espai','equipament','lloc'); eid=str(eid)+':'+norm(city)+':'+norm(venue)
 return item('Catalunya open data',eid,title,city,'Catalunya','ES',start,pick(r,'data_fi','data_final','datafi','end_date'),kind=pick(r,'tags_categor_es','categoria','categories','tags_ambits') or '',url=url(pick(r,'enlla_os','enlla','url','enllac','web','link')),description=clean(pick(r,'descripcio','descripci','subtitol')),description_language='source',venue=venue,lat=num(pick(r,'latitud','latitude') or loc.get('latitude') or coords[1]),lon=num(pick(r,'longitud','longitude') or loc.get('longitude') or coords[0]),location_precision='source',image=url(pick(r,'imatge','imatges','image')))
def catalunya():
 rows=[]; offset=0
 while True:
  batch=get(CAT,{'$limit':1000,'$offset':offset,'$order':':id'}); 
  if not isinstance(batch,list): raise ValueError('Unexpected Catalunya schema')
  rows+=batch
  if len(batch)<1000: break
  offset+=1000
  if offset>=50000: raise ValueError('Catalunya pagination cap')
 return validated(rows,cat_row)
def madrid_row(r):
 loc=r.get('location') or {}; free=r.get('free'); org=r.get('organization') or {}
 return item('Madrid open data',r.get('id') or r.get('@id'),r.get('title'),'Madrid','Comunidad de Madrid','ES',r.get('dtstart'),r.get('dtend'),kind=r.get('@type',''),description=clean(r.get('description')),description_language='source',venue=r.get('event-location') or org.get('organization-name'),lat=num(loc.get('latitude')),lon=num(loc.get('longitude')),location_precision='source',url=url(r.get('link') or r.get('@id')),free=bool(int(free)) if str(free) in ('0','1') else None,time=r.get('time'))
def validated(rows,fn):
 if not isinstance(rows,list): raise ValueError('Expected list')
 result=[fn(r) for r in rows]; good=[r for r in result if r]
 if rows and len(good)<len(rows)*.5: raise ValueError(f'Schema mismatch: parsed {len(good)} of {len(rows)}')
 return good
def madrid(): return validated(get(MAD)['@graph'],madrid_row)
def bcn_row(r):
 # BCN JSON distributions vary; no invented default dates or IDs.
 def val(*ks):
  x=pick(r,*ks)
  if isinstance(x,dict): return pick(x,'name','value','label','date')
  return x
 dates=r.get('date') or r.get('dates') or {}; dates=dates if isinstance(dates,dict) else {}; addr=r.get('address') or {}; addr=addr if isinstance(addr,dict) else {}; loc=r.get('geo_epgs_4326') or r.get('location') or {}; loc=loc if isinstance(loc,dict) else {}
 return item('Barcelona open data',val('register_id','id','ID','identifier'),val('name','title','nom','NOM'),'Barcelona','Catalunya','ES',val('start_date','data_inici','start','DATA_INICI') or pick(dates,'start','start_date','from'),val('end_date','data_fi','end','DATA_FI') or pick(dates,'end','end_date','to'),kind=val('category','classification','type') or '',venue=val('venue','address_name') or addr.get('street_name'),lat=num(pick(loc,'lat','latitude')),lon=num(pick(loc,'lon','lng','longitude')),location_precision='source',url=url(val('url','web','link')),description=clean(val('description','descripcio')),description_language='source')
def barcelona():
 resources=get(BCN)['result']['resources']; candidates=[r for r in resources if str(r.get('format','')).upper()=='JSON' and r.get('url')];
 if not candidates: raise ValueError('No JSON distribution; inspect catalogue')
 x=get(candidates[0]['url']); rows=x if isinstance(x,list) else pick(x,'data','records','results','@graph','items'); return validated(rows,bcn_row)
def basque_row(f):
 r=f.get('properties') or {}; loc=(f.get('geometry') or {}).get('coordinates') or [None,None]
 return item('Euskadi open data',pick(r,'id','eventId','documentName','event_id'),pick(r,'nameEs','name','title','documentName','nombre'),pick(r,'municipalityEs','municipality','municipio','town','locality'),'Euskadi','ES',pick(r,'startDate','start_date','fechaInicio','dateStart'),pick(r,'endDate','end_date','fechaFin'),kind=pick(r,'typeEs','type','category') or '',url=url(pick(r,'urlEs','url','web')),venue=pick(r,'placeEs','place','venue'),description=clean(pick(r,'descriptionEs','description')),description_language='source',lat=num(loc[1]),lon=num(loc[0]),location_precision='source')
def basque(): return validated(get(BASQUE)['features'],basque_row)
class Skip(Exception): pass

def connect(path=DB):
 c=sqlite3.connect(path); c.row_factory=sqlite3.Row; c.executescript('''CREATE TABLE IF NOT EXISTS events(id TEXT PRIMARY KEY, payload TEXT NOT NULL, created TEXT NOT NULL, updated TEXT NOT NULL); CREATE TABLE IF NOT EXISTS aliases(source TEXT, external_id TEXT, event_id TEXT NOT NULL REFERENCES events(id), PRIMARY KEY(source,external_id)); CREATE TABLE IF NOT EXISTS changes(id INTEGER PRIMARY KEY, event_id TEXT, at TEXT, type TEXT, detail TEXT); CREATE TABLE IF NOT EXISTS runs(id INTEGER PRIMARY KEY, source TEXT, at TEXT, status TEXT, count INTEGER, detail TEXT);'''); return c
def key(e): return norm(e.get('title'))+'|'+norm(e.get('city'))+'|'+str(e.get('start') or '')+'|'+norm(e.get('venue'))
def in_window(e): return (not e.get('start') and e.get('status')=='Expected') or (e['start']<=END and (e.get('end') or e['start'])>=START)
def upsert(c,e,index):
 if not e or not in_window(e) or not e.get('title') or not e.get('city') or not e.get('source') or not e.get('external_id'): return
 alias=c.execute('SELECT event_id FROM aliases WHERE source=? AND external_id=?',(e['source'],e['external_id'])).fetchone(); k=key(e); eid=alias[0] if alias else index.get(k)
 # If editorial annual event is matched to dated event, keep identity. Never merge separate confirmed dates.
 if not eid and e.get('start'): eid=index.get(norm(e['title'])+'|'+norm(e['city'])+'||')
 stamp=now()
 if not eid:
  eid=hashlib.sha256((e['source']+'|'+e['external_id']).encode()).hexdigest()[:20]; e=dict(e,id=eid,sources=[e['source']],source_urls=[e['url']] if e.get('url') else [],created=stamp,updated=stamp); c.execute('INSERT INTO events VALUES(?,?,?,?)',(eid,json.dumps(e,ensure_ascii=False),stamp,stamp)); c.execute('INSERT INTO changes(event_id,at,type,detail) VALUES(?,?,?,?)',(eid,stamp,'added',e['title'])); index[k]=eid
 else:
  old=json.loads(c.execute('SELECT payload FROM events WHERE id=?',(eid,)).fetchone()[0]); merged=dict(old); differences={}
  # Only owning source can change dates/status; other sources enrich missing values.
  owner=old['source']==e['source'] or old['source']=='Editorial seed';
  for f,v in e.items():
   if f in ('external_id','verified','source'): continue
   if v is not None and v!='' and (owner or merged.get(f) is None or merged.get(f)=='') and merged.get(f)!=v:
    if f in ('start','end','status','price','ticket_status','presale','sale_start'): differences[f]=[merged.get(f),v]
    merged[f]=v
  if owner:
   merged['verified']=e['verified']; merged['source']=e['source']; merged['external_id']=e['external_id']
   if old.get('start') and e.get('start')!=old['start'] and e.get('status')=='Confirmed': merged['status']='Date changed'
   if old.get('status')=='Date changed' and old.get('start')==e.get('start') and e.get('status')=='Confirmed': merged['status']='Date changed'; differences.pop('status',None)
  merged['sources']=sorted(set(old.get('sources',[])+[e['source']])); merged['source_urls']=sorted(set(old.get('source_urls',[])+([e['url']] if e.get('url') else []))); 
  if differences: merged['updated']=stamp; c.execute('INSERT INTO changes(event_id,at,type,detail) VALUES(?,?,?,?)',(eid,stamp,'changed',json.dumps(differences,ensure_ascii=False)))
  c.execute('UPDATE events SET payload=?,updated=? WHERE id=?',(json.dumps(merged,ensure_ascii=False),merged['updated'],eid)); index[key(merged)]=eid
 c.execute('INSERT OR IGNORE INTO aliases VALUES(?,?,?)',(e['source'],e['external_id'],eid))
def index_of(c): return {key(e):e['id'] for row in c.execute('SELECT payload FROM events') for e in [json.loads(row[0])]}
def export(c,path=OUT):
 events=[json.loads(r[0]) for r in c.execute('SELECT payload FROM events')]; runs=[dict(r) for r in c.execute('SELECT * FROM runs ORDER BY id DESC LIMIT 100')]; changes=[dict(r) for r in c.execute('SELECT * FROM changes ORDER BY id DESC LIMIT 300')]; last=next((r['at'] for r in runs if r['status']=='ok'),None); data=dict(events=events,runs=runs,changes=changes,last_success=last,exported_at=now()); path.parent.mkdir(parents=True,exist_ok=True); temp=path.with_suffix('.tmp'); temp.write_text(json.dumps(data,ensure_ascii=False,separators=(',',':'))); temp.replace(path); return data
def telegram(data):
 token=os.environ.get('TELEGRAM_BOT_TOKEN'); chat=os.environ.get('TELEGRAM_CHAT_ID');
 if not token or not chat: return
 recent=(dt.datetime.now(dt.timezone.utc)-dt.timedelta(hours=24)).isoformat(); changes=[r for r in data['changes'] if r['at']>=recent and r['type']!='seed']; events={e['id']:e for e in data['events']}; lines=['Spain Events Radar · Daily digest',f'{len(changes)} νέες ή τροποποιημένες καταχωρίσεις.']; lines += [f"• {events.get(r['event_id'],{}).get('title','')} — {r['type']}" for r in changes[:15]]; lines+=['Πηγές: '+', '.join(r['source']+': '+r['status'] for r in data['runs'][:6])]; body=urllib.parse.urlencode({'chat_id':chat,'text':'\n'.join(lines)}).encode()
 try:
  with urllib.request.urlopen(urllib.request.Request(f'https://api.telegram.org/bot{token}/sendMessage',data=body),timeout=15) as r: json.load(r)
 except Exception: print('Telegram delivery failed (token redacted)')
def main():
 p=argparse.ArgumentParser(); p.add_argument('--seed-only',action='store_true'); a=p.parse_args(); c=connect(); idx=index_of(c)
 if not c.execute('SELECT 1 FROM events LIMIT 1').fetchone():
  for e in json.loads((ROOT/'backend/seed.json').read_text()): upsert(c,e,idx)
  c.execute("UPDATE changes SET type='seed' WHERE type='added'"); c.commit()
 if not a.seed_only:
  for name,fn in [('Catalunya open data',catalunya),('Madrid open data',madrid),('Barcelona open data',barcelona),('Euskadi open data',basque),('Ticketmaster ES',lambda:ticketmaster('ES')),('Ticketmaster PT',lambda:ticketmaster('PT'))]:
   try:
    rows=fn(); count=0
    with c:
     for e in rows:
      if e and in_window(e): upsert(c,e,idx); count+=1
     c.execute('INSERT INTO runs(source,at,status,count,detail) VALUES(?,?,?,?,?)',(name,now(),'ok',count,'Rows in Erasmus window'))
   except Exception as e:
    idx=index_of(c); c.execute('INSERT INTO runs(source,at,status,count,detail) VALUES(?,?,?,?,?)',(name,now(),'skipped' if isinstance(e,Skip) else 'error',0,str(e)[:250])); c.commit()
  data=export(c); telegram(data)
 else: data=export(c)
 print(f"Catalogue: {len(data['events'])} events; last live success: {data['last_success']}")
if __name__=='__main__': main()
