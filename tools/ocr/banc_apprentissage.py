import asyncio, json, base64, sys, time, unicodedata
from playwright.async_api import async_playwright
sys.path.insert(0, '/home/claude/hw'); import gen
S1 = json.load(open('/home/claude/hw/set/gt.json')); S2 = json.load(open('/home/claude/hw/set2/gt.json'))
n = lambda s: ''.join(c for c in unicodedata.normalize('NFD', str(s).lower()) if c.isalnum())
BLOB = "const bin=atob(b64);const u=new Uint8Array(bin.length);for(let i=0;i<bin.length;i++)u[i]=bin.charCodeAt(i);const blob=new Blob([u],{type:'image/jpeg'});"
READ = "async ([b64,tpl])=>{" + BLOB + "return await window.__t(`(async(blob,tpl)=>{const R=await ocrImage(blob);const t=templates().find(x=>x.key===tpl);const ex=await extractSmart(R,t.fields);const o={};for(const s of ex)o[s.f.id]=s.val;return o})`)(blob,tpl)}"
LEARN = "async ([b64,tpl,gt])=>{" + BLOB + "return await window.__t(`(async(blob,tpl,gt)=>{const R=await ocrImage(blob);const t=templates().find(x=>x.key===tpl);const ex=await extractSmart(R,t.fields);let ns=0;const samples=[];for(const s of ex){const v=gt[s.f.id];if(!v||!s.learn)continue;if(s.learn.cr)samples.push(...learnTargets(s.f,s.learn.mode,s.learn.cr,v));if(s.learn.mode!=='num')await confAdd(s.raw,v)}await learnAdd(samples);return samples.length})`)(blob,tpl,gt)}"
HIST = """()=>window.__t(`(async()=>{const now=nowIso();const N=%s,V=%s;let k=0;for(const nm of N){k++;const v=V[k%%V.length];
 const r={uid:uid(),enrollment:uid(),program:'wyLS271t8Id',createdAt:now,updatedAt:now,agent:'hist',parent:'',linkId:'',ou:'mST9LVyQ5ik',enrolledAt:'2026-10-01',attrs:{luaR4AtJPBC:nm,MDYb4IIopc6:N[(k+3)%%N.length],WjYvI3l1i1r:v},photos:[]};await put('records',r.uid,r);
 const m={uid:uid(),enrollment:uid(),program:'bPjiA2vJKeW',createdAt:now,updatedAt:now,agent:'hist',parent:'',linkId:'',ou:'mST9LVyQ5ik',enrolledAt:'2026-10-01',attrs:{ZrDlucWyBLL:nm},photos:[]};await put('records',m.uid,m)}await refresh();LEXC=null;return RECS.length})()`)"""
async def score(pg, S):
    tot = ok = 0; by = {}
    for m in S:
        b64 = base64.b64encode(open(('/home/claude/hw/set2/' if m['file'].startswith('g') else '/home/claude/hw/set/') + m['file'], 'rb').read()).decode()
        r = await pg.evaluate(READ, [b64, m['tpl']])
        for k, v in m['gt'].items():
            g = n(r.get(k, '')) == n(v); tot += 1; ok += g; cat = 'noms/lieux' if k in ('ZrDlucWyBLL', 'luaR4AtJPBC', 'MDYb4IIopc6', 'WjYvI3l1i1r') else 'cases' if k in ('a4OXn5u2eJy', 'doL36yFlRUG', 'a9PXWLKqQQG', 'L0lvdD4XWzk', 'HLR2jTQTUJN') else 'chiffres/dates'
            by.setdefault(cat, [0, 0]); by[cat][0] += g; by[cat][1] += 1
            if not g and cat=='noms/lieux': print('   ', m['file'], m['font'][:8], k, repr(v), '->', repr(r.get(k,'')))
    return ok, tot, by
async def main():
    mode = sys.argv[1]
    async with async_playwright() as p:
        b = await p.chromium.launch(); pg = await (await b.new_context(service_workers='block')).new_page()
        errs = []; pg.on('pageerror', lambda e: errs.append(str(e)))
        await pg.goto('http://localhost:8765/index.html'); await pg.wait_for_timeout(1500); t0 = time.time()
        if 'hist' in mode: print('historique : dossiers en base', await pg.evaluate(HIST % (json.dumps(gen.NOMS), json.dumps(gen.VILL))))
        if 'learn' in mode:
            ns = 0
            for m in S1:
                b64 = base64.b64encode(open('/home/claude/hw/set/' + m['file'], 'rb').read()).decode(); ns += await pg.evaluate(LEARN, [b64, m['tpl'], m['gt']])
            res = await pg.evaluate("()=>window.__t(`ocrTrain(true).then(r=>r&&{n:r.n,a0:r.a0,a1:r.a1,d0:r.d0,d1:r.d1,l0:r.l0,l1:r.l1,on:r.on})`)")
            print('apprentissage sur les 20 fiches validées :', ns, 'caractères ·', res)
        ok, tot, by = await score(pg, S2)
        print(f'[{mode}] lot neuf : {ok}/{tot} = {100*ok/tot:.0f} % · ' + ' · '.join(f'{k} {a}/{c}' for k, (a, c) in by.items()) + f' · {time.time()-t0:.0f}s')
        print('erreurs', errs[:3]); await b.close()
asyncio.run(main())
