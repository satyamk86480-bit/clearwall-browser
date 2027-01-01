"""Native Chromium extension test on isolated HTTPS fixtures. No live YouTube or external ad requests."""
import asyncio, json, os, threading, tempfile, subprocess, ssl, itertools
from pathlib import Path
from http.server import ThreadingHTTPServer,BaseHTTPRequestHandler
from playwright.async_api import async_playwright
ROOT=Path(__file__).resolve().parents[1]
RULES=json.loads((ROOT/'rules/domains.json').read_text())
OLD=RULES[0]['condition']['urlFilter'][2:-1]
NEW=RULES[-1]['condition']['requestDomains'][-1]
SITE='cw-test.invalid'
RECEIVED=set()
RECEIVED_LOCK=threading.Lock()
HTML=b'''<!doctype html><html><head><title>ClearWall synthetic fixture</title></head><body><h1>Ordinary content</h1><div id="normal">Keep me</div><ins class="adsbygoogle" style="display:block;width:100px;height:40px">Ad</ins><ytd-ad-slot-renderer style="display:block">Sponsored</ytd-ad-slot-renderer><div id="movie_player" class="ad-showing"><button disabled class="ytp-skip-ad-button">Skip</button></div><script>window.skips=0;document.querySelector('button').onclick=()=>{window.skips++};</script></body></html>'''
class Fixture(BaseHTTPRequestHandler):
 def do_GET(self):
  with RECEIVED_LOCK: RECEIVED.add((self.headers.get('Host','').split(':')[0],self.path))
  self.send_response(200);self.send_header('Access-Control-Allow-Origin','*');self.send_header('Cache-Control','no-store')
  self.send_header('Content-Type','text/html' if self.path.startswith('/page') else 'text/plain');self.end_headers()
  self.wfile.write(HTML if self.path.startswith('/page') else b'OK')
 def log_message(self,*a):pass
async def main():
 with tempfile.TemporaryDirectory(prefix='cw-native-') as tmp:
  p=Path(tmp)
  subprocess.run(['openssl','req','-x509','-nodes','-newkey','rsa:2048','-keyout',str(p/'key.pem'),'-out',str(p/'cert.pem'),'-days','1','-subj','/CN=clearwall-test'],check=True,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
  srv=ThreadingHTTPServer(('127.0.0.1',0),Fixture)
  tls=ssl.SSLContext(ssl.PROTOCOL_TLS_SERVER);tls.load_cert_chain(p/'cert.pem',p/'key.pem');srv.socket=tls.wrap_socket(srv.socket,server_side=True)
  threading.Thread(target=srv.serve_forever,daemon=True).start();port=srv.server_port
  try:
   async with async_playwright() as pw:
    chrome=os.environ.get('CLEARWALL_CHROME') or pw.chromium.executable_path
    args=['--no-sandbox','--disable-dev-shm-usage','--disable-gpu','--no-proxy-server',f'--disable-extensions-except={ROOT}',f'--load-extension={ROOT}',f'--host-resolver-rules=MAP {SITE} 127.0.0.1,MAP {OLD} 127.0.0.1,MAP {NEW} 127.0.0.1,MAP www.youtube.com 127.0.0.1,MAP * ~NOTFOUND','--disable-background-networking']
    ctx=await pw.chromium.launch_persistent_context(str(p/'profile'),executable_path=chrome,headless=True,args=args,ignore_default_args=['--disable-extensions'],ignore_https_errors=True,locale='en-US',timeout=30000)
    try:
     w=ctx.service_workers[0] if ctx.service_workers else await ctx.wait_for_event('serviceworker',timeout=20000)
     assert w.url.startswith('chrome-extension://');print('PASS actual unpacked extension service worker',flush=True)
     assert 'clearwall_domains' in await w.evaluate('chrome.declarativeNetRequest.getEnabledRulesets()')
     page=await ctx.new_page();await page.goto(f'https://{SITE}:{port}/page',wait_until='domcontentloaded');await page.bring_to_front()
     await page.wait_for_function("getComputedStyle(document.querySelector('ins')).display==='none'",timeout=15000)
     assert await page.locator('#normal').is_visible();print('PASS actual content script preserves ordinary content',flush=True)
     tab_id=await w.evaluate('async()=>{const tabs=await chrome.tabs.query({active:true,currentWindow:true});return tabs[0].id}')
     async def badge(n):
      for _ in range(40):
       raw=await w.evaluate('tabId=>chrome.action.getBadgeText({tabId})',tab_id)
       if raw==str(n) or (n==0 and raw==''):return
       await asyncio.sleep(.15)
      raise AssertionError(f'Expected browser badge {n}, got {raw!r}')
     seq=itertools.count()
     async def req(host):
      path=f'/test?i={next(seq)}'
      result=await page.evaluate('(url)=>fetch(url,{cache:"no-store"}).then(r=>r.text()).catch(()=> "BLOCKED")',f'https://{host}:{port}{path}')
      with RECEIVED_LOCK: received=(host,path) in RECEIVED
      assert received == (result=='OK'),f'Server receipt mismatch: {host} {result} received={received}'
      print(f'NETWORK {host}: result={result} server_received={received}',flush=True)
      return result
     async def popup_count(n):
      # Test actual extension document APIs; a normal extension tab would otherwise select itself.
      pop=await ctx.new_page()
      try:
       await pop.goto(w.url.rsplit('/',1)[0]+'/popup.html')
       await page.bring_to_front()
       await pop.reload(wait_until='domcontentloaded')
       assert await w.evaluate('async()=>{const a=await chrome.tabs.query({active:true,currentWindow:true});return a[0].id}')==tab_id
       await pop.wait_for_timeout(500)
       print('Popup diagnostic:',await pop.evaluate("async()=>({tab:(await chrome.tabs.query({active:true,currentWindow:true})).map(t=>({id:t.id,hasUrl:!!t.url})),currentSite:document.querySelector('#currentSite').textContent,count:document.querySelector('#blockedCount').textContent,detail:document.querySelector('#countDetail').textContent})"),flush=True)
       await pop.wait_for_function('(n)=>document.querySelector("#blockedCount").textContent.trim()===String(n)',arg=n,timeout=12000)
       assert SITE in await pop.locator('#currentSite').inner_text()
       print(f'PASS reopened actual extension popup document reads site tab {tab_id}: {n}',flush=True)
      finally:await pop.close()
      await page.bring_to_front()
     await badge(0);await popup_count(0);print('PASS native badge starts at zero',flush=True)
     assert await req(SITE)=='OK';await badge(0);print('PASS normal request does not increment count',flush=True)
     assert await req(OLD)=='BLOCKED';await badge(1);print('PASS network block increments count to one',flush=True)
     assert await req(NEW)=='BLOCKED';await badge(2);await popup_count(2);print('PASS new domain block increments count to two',flush=True)
     await page.reload();await badge(0);await popup_count(0);print('PASS new page resets native count',flush=True)
     await w.evaluate("chrome.declarativeNetRequest.updateEnabledRulesets({disableRulesetIds:['clearwall_domains']})")
     await w.evaluate("chrome.storage.local.set({revision:'pause'})")
     await page.wait_for_function("getComputedStyle(document.querySelector('ins')).display!=='none'")
     assert await req(OLD)=='OK' and await req(NEW)=='OK';await badge(0);print('PASS actual pause allows both hosts, no count',flush=True)
     await w.evaluate("chrome.declarativeNetRequest.updateEnabledRulesets({enableRulesetIds:['clearwall_domains']})")
     await w.evaluate("""site=>chrome.declarativeNetRequest.updateDynamicRules({addRules:[{id:100000,priority:100,action:{type:'allowAllRequests'},condition:{requestDomains:[site],resourceTypes:['main_frame']}}]})""",SITE)
     await page.reload();await page.wait_for_timeout(800)
     assert await req(OLD)=='OK' and await req(NEW)=='OK' and await page.locator('ins').is_visible();await badge(0);print('PASS actual site exception counts zero',flush=True)
     await w.evaluate("chrome.declarativeNetRequest.updateDynamicRules({removeRuleIds:[100000]})")
     await page.reload();await page.wait_for_function("getComputedStyle(document.querySelector('ins')).display==='none'")
     assert await req(OLD)=='BLOCKED';await badge(1);print('PASS remove exception restores blocking and counter',flush=True)
     # Network and native badge verification must finish independently of popup verification.
     await page.bring_to_front()
     print('Native site tab metadata:',await w.evaluate('async()=>{let [t]=await chrome.tabs.query({active:true,currentWindow:true});return {id:t.id,hasUrl:!!t.url}}'),flush=True)
     await popup_count(1)
     await ctx.route('https://www.youtube.com/**',lambda route:route.fulfill(status=200,content_type='text/html',body=HTML))
     yt=await ctx.new_page();await yt.goto('https://www.youtube.com/',wait_until='domcontentloaded');await yt.bring_to_front()
     await yt.wait_for_function("getComputedStyle(document.querySelector('ytd-ad-slot-renderer')).display==='none'",timeout=15000)
     await yt.wait_for_timeout(1000);assert await yt.evaluate('window.skips')==0;print('PASS sponsored cleanup; disabled Skip ignored',flush=True)
     await yt.locator('button').evaluate('(b)=>b.disabled=false')
     await yt.wait_for_function('window.skips===1',timeout=7000);await yt.wait_for_timeout(1000);assert await yt.evaluate('window.skips')==1;print('PASS enabled Skip clicked once in synthetic player',flush=True)
     print('NATIVE CHROMIUM QA PASS; no live YouTube ads tested',flush=True)
    finally:await ctx.close()
  finally:srv.shutdown();srv.server_close()
asyncio.run(main())
