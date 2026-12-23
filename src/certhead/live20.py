"""Read-only, loopback-only dashboard for a local CertHead renewal authority."""
import argparse
from hmac import compare_digest
from http.server import BaseHTTPRequestHandler, HTTPServer
import json
from pathlib import Path
import re
from secrets import token_hex

from .ledger import PrivacyLedger
from .renewal191 import Renewal

_NAMES = (
    ('risk', 'Squared risk'), ('excess', 'Excess risk'),
    ('central', 'Record privacy'), ('local', 'Input privacy'),
    ('recall', 'Recall'), ('false_alarm', 'False alarm rate'),
    ('improvement', 'Risk reduction'), ('cost_saving', 'Operating savings'),
    ('capacity', 'Review capacity'),
)


def snapshot(track):
    """Return an allowlisted view only when history and current authority agree."""
    closed = dict(state='UNAVAILABLE', active=False, deployable=False, periods=[])
    try:
        before = track.status()
        if before['state'] == 'CHECKING':
            return dict(closed, state='CHECKING')
        history = track.history()
        after = track.status()
        now = after['high_water']
        events = history['events']
        same = all(before[k] == after[k] for k in ('batch','tip','issued','expires'))
        if (not same or after['tip'] != history['tip'] or
                after['batch'] != len(events) or after['plan'] != track.plan_id or
                after['deployable'] is not False or history['deployable'] is not False):
            return closed
        state = after['state']
        reason = after['expiry_reason'] if state == 'EXPIRED' else None
        if not events:
            expected = 'STOPPED' if history['complete'] else 'PENDING'
            if state != expected or after['issued'] or after['expires']:
                return closed
        else:
            latest = events[-1]
            if (after['issued'] + history['plan']['ttl_seconds'] != after['expires']
                    or latest['event_id'] != after['tip']):
                return closed
            if state == 'ACTIVE':
                if (after['expiry_reason'] is not None or latest['state'] != 'ACTIVE'
                        or not after['issued'] <= now < after['expires']):
                    return closed
            elif state == 'EXPIRED':
                if latest['state'] != 'ACTIVE' or reason not in ('TTL', 'ROLLBACK', 'UNTRACKED'):
                    return closed
            elif state != 'SUSPENDED' or latest['state'] != 'SUSPENDED':
                return closed
        periods = []
        for e in events:
            selected = e['focus']
            checks = []
            if selected is not None:
                certs = e['reports'][selected]['certificates']
                checks = [dict(name=label, status=certs[key]['status']) for key, label in _NAMES]
            passed = sum(c['status'] == 'CERTIFIED' for c in checks)
            if passed != e['passed'] or (e['state'] == 'ACTIVE') != (passed == 9):
                return closed
            periods.append(dict(name=e['name'], head=selected, action=e['action'],
                                passed=passed, checks=checks))
        # Expiry belongs to the last active decision. An inactive decision has
        # no current grant, regardless of the authority's stored clock fields.
        had_grant = state in ('ACTIVE', 'EXPIRED')
        return dict(state=state, active=state == 'ACTIVE', deployable=False, checked=now,
                    expiry_reason=reason,
                    title=history['plan']['design']['name'], periods=periods,
                    planned=len(history['plan']['periods']), complete=history['complete'],
                    issued=after['issued'] if had_grant else None,
                    expires=after['expires'] if had_grant else None)
    except Exception:
        # Errors can contain local identifiers, file paths or authority details.
        return closed


_PAGE = """<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>CertHead · Local monitor</title>
<style nonce="__NONCE__">
*{box-sizing:border-box}body{margin:0;background:#f1f5f3;color:#193a38;font:16px/1.5 system-ui,sans-serif}
main{margin:auto;max-width:950px;padding:22px 18px 30px}
header,.row{display:flex;align-items:center;justify-content:space-between;flex-wrap:wrap;gap:10px}
header{padding:0 2px 19px;color:#275d56}header b{font-weight:800;letter-spacing:-.4px;font-size:1.18rem}
section{border:1px solid #d5e2dc;border-radius:16px;background:white;padding:clamp(15px,3vw,25px);margin-bottom:16px}
#authority{color:#fff;background:#603924;border:none}#authority.active{background:#104e46}
h1,h2,p{margin:0}h1{font-size:clamp(1.65rem,5vw,2.3rem);line-height:1.22;margin:9px 0;overflow-wrap:anywhere}
h2{font-size:1.22rem;margin:2px 0}small,footer,.sub{font-size:.86rem;color:#4b625e}
#authority .sub{color:#fff;opacity:.87}#times{margin:14px 0 0;border-top:1px solid #ffffff55;padding-top:14px}
.kicker{font-size:.78rem;font-weight:750;text-transform:uppercase;letter-spacing:1.2px}
button{padding:.45rem .85rem;border-radius:8px;border:1px solid #96b1aa;background:white;color:#16584c;font:inherit;font-size:.86rem;font-weight:700;cursor:pointer}
button:disabled{cursor:wait;opacity:.65}button:hover{background:#e0f4ee}
button:focus-visible{outline:3px solid #b37e31;outline-offset:2px}
#records{display:grid;gap:8px;margin:16px 0}#records button{display:grid;align-items:center;grid-template-columns:minmax(0,1.5fr) minmax(0,1fr) 105px 55px;gap:8px;text-align:left;border-color:#d4e0da;padding:12px}
#records button[aria-pressed=true]{border-color:#1d7a67;background:#e6f5ef}
#records span{overflow-wrap:anywhere}#records span:last-child{text-align:right}
#checks{display:grid;gap:8px;grid-template-columns:repeat(3,minmax(0,1fr));margin-top:14px}
#checks div{border-radius:9px;background:#f2f6f3;padding:12px;font-size:.88rem}
#checks b{display:block;margin-top:6px;color:#096550;font-size:.8rem}#checks .open{color:#86500e}#checks .fail{color:#a0392c}
#title,#detail{overflow-wrap:anywhere}#title{margin-top:2px}footer{padding-inline:2px}
@media(max-width:610px){#records button{grid-template-columns:minmax(0,1fr) minmax(0,1fr)}#records span:nth-child(even){text-align:right}
#checks{grid-template-columns:repeat(2,minmax(0,1fr))}#checks div{padding:10px 8px;font-size:.82rem}#checks b{font-size:.72rem}}
</style></head>
<body><main>
<header><b>CertHead &nbsp; 2.0</b><div class="row"><small>Local monitor</small><button id="refresh">Refresh</button></div></header>
<section id="authority" aria-live="polite">
<div class="kicker">Current authority · Shadow review only</div>
<h1 id="state">Unverified</h1>
<p id="why">Until a local check succeeds, treat shadow predictions as blocked.</p>
<p id="times" class="sub">This page grants no permissions.</p>
<noscript>JavaScript is needed to check the local authority.</noscript>
</section>
<section id="past" hidden>
<div class="kicker">Historical evidence</div>
<h2 id="title"></h2><p id="summary" class="sub"></p>
<div id="records"></div>
<h2 id="detail"></h2>
<p class="sub" id="hint">Select a period to inspect its nine outcomes. Prior results cannot renew an expired grant.</p>
<div id="checks"></div>
</section>
<footer>Read-only · Rechecks every 5 seconds. A separate trusted client checks each message. No automatic plant action is authorized.</footer>
</main>
<script nonce="__NONCE__">
'use strict';
const el=id=>document.getElementById(id);
const reasons={
 ACTIVE:'The authority currently permits shadow requests for the latest head.',
 PENDING:'The first labeled assessment has no decision yet.',
 CHECKING:'An assessment is in progress or was interrupted. Shadow requests are blocked.',
 STOPPED:'The initial screen stopped this study. No head has permission.',
 EXPIRED:'The last shadow authorization has expired. A new assessment is needed.',
 SUSPENDED:'The latest decision withheld authorization. Inspect the historical checks below.',
 UNAVAILABLE:'The local state could not be verified. Treat shadow requests as blocked.',
 STALE:'The last update is stale. Treat shadow requests as blocked until the next verified check.'
};
let busy=false, selected=null, guard=null, validUntil=0;
function stamp(sec){return new Date(sec*1000).toISOString().replace('T',' ').replace('.000Z',' UTC')}
function clearView(reason){
 clearTimeout(guard);
 el('authority').className='';el('state').textContent=reason;el('why').textContent=reasons[reason];
 el('times').textContent='No verified current permission.';el('past').hidden=true;
 el('records').replaceChildren();el('checks').replaceChildren();
}
function historyView(data){
 const list=data.periods;
 el('title').textContent=data.title;
 el('summary').textContent=list.length+' of '+data.planned+' periods evaluated.'+(data.complete?' Schedule closed.':'');
 if(!list.length||selected>=list.length)selected=null;
 const index=selected===null?list.length-1:selected;
 const buttons=list.map((period,i)=>{
  const b=document.createElement('button');
  b.setAttribute('aria-pressed',String(i===index));
  for(const label of [period.name,period.action,period.head===null?'No head':'Head '+period.head,period.head===null?'—':period.passed+'/9']){
    const s=document.createElement('span');s.textContent=label;b.append(s);
  }
  b.onclick=()=>{selected=i===list.length-1?null:i;historyView(data);el('records').children[i].focus()};
  return b;
 });
 const active=document.activeElement;
 const focused=Array.from(el('records').children).indexOf(active);
 el('records').replaceChildren(...buttons);
 if(focused>=0&&focused<buttons.length)buttons[focused].focus({preventScroll:true});
 const p=list[index];
 el('detail').textContent=p?p.name+' · Recorded checks':'No evaluated periods';
 el('hint').textContent=!p?'No certificate has been issued.':p.head===null?'There was no selected head for this period.':
 'Select a period to inspect its nine outcomes. Prior results cannot renew an expired grant.';
 el('checks').replaceChildren(...(p?p.checks:[]).map(c=>{
  const item=document.createElement('div'), tag=document.createElement('b');
  item.textContent=c.name;tag.textContent=c.status;
  tag.className=c.status==='CERTIFIED'?'':c.status==='REJECTED'?'fail':'open';
  item.append(tag);return item;
 }));
 el('past').hidden=false;
}
function render(data,start){
 if(!Number.isInteger(data.checked)||!Object.hasOwn(reasons,data.state)){clearView(data.state==='CHECKING'?'CHECKING':'UNAVAILABLE');return}
 let remain=10000;
 if(data.active){
   if(data.state!=='ACTIVE'||!data.expires)throw Error();
   remain=Math.min(remain,1000*(data.expires-data.checked-1));
 }
 validUntil=start+remain;
 if(performance.now()>=validUntil){clearView('STALE');return}
 historyView(data);
 el('state').textContent=data.state+(data.active?' · Head '+data.periods.at(-1).head:'');
 const note={TTL:'The time limit elapsed.',ROLLBACK:'The clock moved backwards.',UNTRACKED:'A reliable clock record was missing.'};
 el('why').textContent=reasons[data.state]+(data.expiry_reason?' '+note[data.expiry_reason]:'');
 el('times').textContent='Authority high-water time '+stamp(data.checked)+(data.expires?' · '+(data.active?'Expires ':'Scheduled expiry ')+stamp(data.expires):'');
 el('authority').className=data.active?'active':'';
 clearTimeout(guard);guard=setTimeout(()=>clearView('STALE'),Math.max(0,validUntil-performance.now()));
}
async function poll(){
 if(busy||document.hidden)return;
 busy=true;el('refresh').disabled=true;
 const start=performance.now(),controller=new AbortController(),timeout=setTimeout(()=>controller.abort(),20000);
 try{
  const r=await fetch('status',{credentials:'omit',cache:'no-store',mode:'same-origin',redirect:'error',signal:controller.signal});
  if(!r.ok)throw Error();
  const data=await r.json();
  if(!document.hidden)render(data,start);
 }catch{clearView('UNAVAILABLE')}
 finally{clearTimeout(timeout);busy=false;el('refresh').disabled=false}
}
el('refresh').onclick=poll;
document.addEventListener('visibilitychange',()=>document.hidden?clearView('STALE'):poll());
window.addEventListener('pagehide',()=>clearView('STALE'));
window.addEventListener('pageshow',poll);
setInterval(poll,5000);
</script></body></html>"""


class _Monitor(HTTPServer):
    allow_reuse_address = False

    def handle_error(self, request, client_address):
        pass


def create_server(track, *, port=0):
    """Bind to IPv4 loopback. Print server.url only to a trusted local terminal."""
    if not isinstance(track, Renewal):
        raise TypeError('Use a local renewal track')
    if type(port) is not int or not 0 <= port <= 65535:
        raise ValueError('Invalid loopback port')
    prefix = '/' + token_hex(32) + '/'

    class Handler(BaseHTTPRequestHandler):
        timeout = 4

        def log_message(self, *args):
            pass

        def _reply(self, body=b'', *, code=403, mime='text/plain', nonce=''):
            self.close_connection = True
            self.send_response_only(code)
            self.send_header('Cache-Control', 'no-store')
            self.send_header('Content-Type', mime + '; charset=utf-8')
            self.send_header('Connection', 'close')
            self.send_header('X-Frame-Options', 'DENY')
            self.send_header('X-Content-Type-Options', 'nosniff')
            self.send_header('Referrer-Policy', 'no-referrer')
            self.send_header('Cross-Origin-Resource-Policy', 'same-origin')
            self.send_header('Cross-Origin-Opener-Policy', 'same-origin')
            policy = "default-src 'none'; base-uri 'none'; frame-ancestors 'none'; form-action 'none'"
            if nonce:
                policy += f"; script-src 'nonce-{nonce}'; style-src 'nonce-{nonce}'; connect-src 'self'"
            self.send_header('Content-Security-Policy', policy)
            self.send_header('Content-Length', str(len(body)))
            self.end_headers()
            if body:
                self.wfile.write(body)

        def send_error(self, *args, **kwargs):
            self._reply()

        def do_GET(self):
            h = self.headers
            host = f'127.0.0.1:{self.server.server_port}'
            if (self.client_address[0] != '127.0.0.1' or h.defects or
                h.get_all('Host') != [host] or
                h.get_all('Origin') not in (None, ['http://' + host]) or
                h.get_all('Sec-Fetch-Site') not in (None, ['none'], ['same-origin']) or
                'Transfer-Encoding' in h or 'Content-Length' in h or
                self.path not in (prefix, prefix+'status') or
                self.raw_requestline != ('GET '+self.path+' HTTP/1.1\r\n').encode('ascii')):
                return self._reply()
            if compare_digest(self.path, prefix):
                nonce = token_hex(16)
                page = _PAGE.replace('__NONCE__', nonce).encode('utf8')
                return self._reply(page, code=200, mime='text/html', nonce=nonce)
            payload = json.dumps(snapshot(track), allow_nan=False).encode('ascii')
            self._reply(payload, code=200, mime='application/json')

    server = _Monitor(('127.0.0.1', port), Handler)
    server.url = f'http://127.0.0.1:{server.server_port}' + prefix
    return server


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('track', type=Path, help='Existing, trusted renewal directory')
    parser.add_argument('--ledger', type=Path, required=True, help='Existing authority file')
    parser.add_argument('--id', required=True, help='Independently retained plan ID')
    parser.add_argument('--port', type=int, default=0, help='Loopback port, 0 for automatic selection')
    args = parser.parse_args(argv)
    if not re.fullmatch('[0-9a-f]{64}', args.id):
        parser.error('Expected a trusted 64-digit lowercase hexadecimal plan ID')
    try:
        ledger = PrivacyLedger(args.ledger, create=False)
        track = Renewal(args.track, ledger, args.id)
        with create_server(track, port=args.port) as server:
            print('Private local monitor URL • '+server.url, flush=True)
            server.serve_forever()
    except KeyboardInterrupt:
        pass
    except Exception:
        parser.exit(2, 'Local monitor unavailable. Check the track, ledger and port privately.\n')


if __name__ == '__main__':
    main()
