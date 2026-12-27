#!/usr/bin/env python3
import json, os, re, subprocess, sys, urllib.request, urllib.error, pathlib, datetime, sqlite3

HOME = pathlib.Path.home()
CFG = HOME / '.config/opencode/opencode.json'
REPO = pathlib.Path('/tmp/opencode/awesome-free-ai-apis')
CHEATSHEET = HOME / '.config/opencode/free-models.md'
DB = HOME / '.local/share/opencode/opencode.db'

# config_id -> (repo_slug, env_var, base_url, needs_key)
PROVIDERS = [
    ("blockrun-free", "blockrun", "BLOCKRUN_API_KEY", "https://blockrun.ai/api/v1", False),
    ("groq-free", "groq", "GROQ_API_KEY", "https://api.groq.com/openai/v1", True),
    ("openrouter-free", "openrouter", "OPENROUTER_API_KEY", "https://openrouter.ai/api/v1", True),
    ("nvidia-nim-free", "nvidia-nim", "NVIDIA_NIM_API_KEY", "https://integrate.api.nvidia.com/v1", True),
    ("ovh-free", "ovh-ai-endpoints", "OVH_AI_ENDPOINTS_API_KEY", "https://oai.endpoints.kepler.ai.cloud.ovh.net/v1", True),
    ("kilo-free", "kilo-ai-gateway", "KILO_API_KEY", "https://ai-gateway.kilo.ai/api/v1", False),
]

def sh(cmd, cwd=None, timeout=20):
    try:
        r = subprocess.run(cmd, cwd=cwd, capture_output=True, text=True, timeout=timeout)
        return r.returncode, r.stdout.strip(), r.stderr.strip()
    except Exception as e:
        return 1, '', str(e)

def update_repo():
    if not REPO.exists():
        code,_,err = sh(['git','clone','--depth','1','https://github.com/RitOnchain/awesome-free-ai-apis.git', str(REPO)], timeout=60)
        return ('cloned' if code==0 else f'clone failed: {err}')
    code, out, err = sh(['git','-C',str(REPO),'pull','--ff-only'], timeout=30)
    if code == 0:
        return out or 'up to date'
    return f'pull skipped: {err or out}'

def parse_provider_md(slug):
    p = REPO / 'providers' / f'{slug}.md'
    if not p.exists():
        return {}
    txt = p.read_text(errors='ignore')
    def grab(label):
        m = re.search(rf'^\| {re.escape(label)} \| (.+?) \|', txt, re.MULTILINE)
        return m.group(1).strip() if m else ''
    info = {
        'rate': grab('Rate limit'),
        'daily': grab('Daily / monthly limit'),
        'verified': grab('Last verified'),
        'whats_free': grab("What's free"),
        'base_url': grab('OpenAI-compatible base URL').strip('`'),
    }
    models = []
    in_table = False
    for line in txt.splitlines():
        if line.startswith('| Model | Model ID'):
            in_table = True
            continue
        if in_table:
            if not line.startswith('|'):
                break
            cols = [c.strip() for c in line.strip('|').split('|')]
            if len(cols) >= 2 and cols[0] not in ('---',''):
                models.append({'name': cols[0], 'id': cols[1].strip('`'), 'type': cols[2] if len(cols)>2 else '', 'ctx': cols[3] if len(cols)>3 else ''})
    info['models'] = models
    return info

def probe_models(base_url, key):
    url = base_url.rstrip('/') + '/models'
    req = urllib.request.Request(url, headers={'Accept':'application/json'})
    if key:
        req.add_header('Authorization', f'Bearer {key}')
    try:
        with urllib.request.urlopen(req, timeout=10) as r:
            data = json.loads(r.read().decode('utf-8', errors='ignore'))
        items = data.get('data') or data.get('models') or []
        ids = []
        for it in items:
            if isinstance(it, dict):
                ids.append(it.get('id') or it.get('name') or '')
            elif isinstance(it, str):
                ids.append(it)
        return True, [i for i in ids if i][:300]
    except urllib.error.HTTPError as e:
        return False, [f'HTTP {e.code}']
    except Exception as e:
        return False, [str(e)[:80]]

def load_cfg_models():
    if not CFG.exists():
        return {}
    cfg = json.loads(CFG.read_text())
    provs = cfg.get('providers') or {}
    out = {}
    for pid, p in provs.items():
        out[pid] = list((p.get('models') or {}).keys())
    return out

def get_local_usage():
    """Return dict keyed by (providerID, modelID) with request/token counts in windows."""
    out = {}
    if not DB.exists():
        return out
    try:
        con = sqlite3.connect(f'file:{DB}?mode=ro', uri=True)
        cur = con.cursor()
        now_ms = int(datetime.datetime.now().timestamp() * 1000)
        windows = {'1h': 60*60*1000, '24h': 24*60*60*1000, '7d': 7*24*60*60*1000}
        # Use assistant messages with token info
        cur.execute("select time_created, data from session_message where type='assistant' and time_created > ?", (now_ms - windows['7d'],))
        for ts, data in cur.fetchall():
            try:
                d = json.loads(data)
            except Exception:
                continue
            model = d.get('model') or {}
            pid = model.get('providerID') or ''
            mid = model.get('id') or model.get('modelID') or ''
            if not pid or not mid:
                continue
            tokens = d.get('tokens') or {}
            inp = int(tokens.get('input') or 0)
            outp = int(tokens.get('output') or 0)
            reasoning = int(tokens.get('reasoning') or 0)
            cache_read = int(((tokens.get('cache') or {}).get('read')) or 0)
            cache_write = int(((tokens.get('cache') or {}).get('write')) or 0)
            total = inp + outp + reasoning
            key = (pid, mid)
            rec = out.setdefault(key, {w:{'req':0,'tokens':0,'input':0,'output':0} for w in windows})
            for wname, wms in windows.items():
                if ts >= now_ms - wms:
                    rec[wname]['req'] += 1
                    rec[wname]['tokens'] += total
                    rec[wname]['input'] += inp
                    rec[wname]['output'] += outp
        con.close()
    except Exception:
        return out
    return out

def parse_limits(rate_text, daily_text):
    """Parse limit strings into structured limits."""
    limits = []
    text = ' | '.join([t for t in [rate_text, daily_text] if t])
    if not text:
        return limits
    # requests per minute/hour/day
    for m in re.finditer(r'(\d[\d,]*)\s*(?:requests?|reqs?|RPM|RPH|RPD)\s*(?:/|per)\s*(minute|min|hour|day|month)', text, re.I):
        n = int(m.group(1).replace(',',''))
        unit = m.group(2).lower()
        unit = {'min':'minute','minute':'minute','hour':'hour','day':'day','month':'month'}[unit]
        limits.append({'kind':'requests','n':n,'window':unit})
    # RPM shorthand
    for m in re.finditer(r'(\d[\d,]*)\s*RPM\b', text):
        n = int(m.group(1).replace(',',''))
        if not any(l['kind']=='requests' and l['window']=='minute' and l['n']==n for l in limits):
            limits.append({'kind':'requests','n':n,'window':'minute'})
    # RPD shorthand
    for m in re.finditer(r'(\d[\d,]*)\s*RPD\b', text):
        n = int(m.group(1).replace(',',''))
        limits.append({'kind':'requests','n':n,'window':'day'})
    # tokens per minute/hour/day
    for m in re.finditer(r'(\d[\d,]*(?:\.\d+)?)\s*([KMB])?\s*(?:tokens?|tok)\s*(?:/|per)\s*(minute|min|hour|day|month)', text, re.I):
        n = float(m.group(1).replace(',',''))
        mult = {'K':1_000,'M':1_000_000,'B':1_000_000_000}.get((m.group(2) or '').upper(),1)
        n = int(n*mult)
        unit = m.group(2+0)  # placeholder
    for m in re.finditer(r'(\d[\d,]*(?:\.\d+)?)\s*([KMB])?\s*tokens?\s*(?:/|per)\s*(min(?:ute)?|hour|day|month)', text, re.I):
        n = float(m.group(1).replace(',',''))
        mult = {'K':1_000,'M':1_000_000,'B':1_000_000_000}.get((m.group(2) or '').upper(),1)
        n = int(n*mult)
        unit = m.group(3).lower()
        unit = 'minute' if unit.startswith('min') else unit
        limits.append({'kind':'tokens','n':n,'window':unit})
    # TPM shorthand
    for m in re.finditer(r'(\d[\d,]*(?:\.\d+)?)\s*([KMB])?\s*TPM\b', text, re.I):
        n = float(m.group(1).replace(',',''))
        mult = {'K':1_000,'M':1_000_000,'B':1_000_000_000}.get((m.group(2) or '').upper(),1)
        limits.append({'kind':'tokens','n':int(n*mult),'window':'minute'})
    # requests per day like "1000 requests/day"
    for m in re.finditer(r'(\d[\d,]*)\s*(?:requests?|reqs?)\s*/\s*(day|hour|minute|month)', text, re.I):
        n = int(m.group(1).replace(',',''))
        unit = m.group(2).lower()
        if not any(l['kind']=='requests' and l['window']==unit and l['n']==n for l in limits):
            limits.append({'kind':'requests','n':n,'window':unit})
    # dedupe
    seen=set(); out=[]
    for l in limits:
        k=(l['kind'],l['n'],l['window'])
        if k not in seen: seen.add(k); out.append(l)
    return out

def fmt_num(n):
    if n >= 1_000_000: return f'{n/1_000_000:.1f}M'
    if n >= 1_000: return f'{n/1_000:.1f}K'
    return str(n)

def usage_estimate(usage, limits):
    """Compute best utilization estimate from local usage and parsed limits."""
    # map windows
    win_map = {'minute':'1h', 'hour':'1h', 'day':'24h', 'month':'7d'}  # approximate
    # better: for minute limit show req/hour capacity? We'll compute per-window usage vs limit*window.
    notes = []
    best = None
    for lim in limits:
        kind = lim['kind']; n = lim['n']; window = lim['window']
        if window == 'minute':
            used = usage.get('1h',{}).get('req' if kind=='requests' else 'tokens',0)
            cap = n * 60
            label = f'{kind}/min'
        elif window == 'hour':
            used = usage.get('1h',{}).get('req' if kind=='requests' else 'tokens',0)
            cap = n
            label = f'{kind}/hour'
        elif window == 'day':
            used = usage.get('24h',{}).get('req' if kind=='requests' else 'tokens',0)
            cap = n
            label = f'{kind}/day'
        elif window == 'month':
            used = usage.get('7d',{}).get('req' if kind=='requests' else 'tokens',0)
            cap = n * (7/30.0)  # rough weekly share
            label = f'{kind}/month~'
        else:
            continue
        pct = (used / cap * 100) if cap > 0 else None
        notes.append({'kind':kind,'window':window,'limit':n,'cap':cap,'used':used,'pct':pct,'label':label})
        if pct is not None:
            if best is None or pct > best['pct']:
                best = notes[-1]
    return best, notes

def main():
    do_probe = '--no-probe' not in sys.argv
    do_pull = '--no-pull' not in sys.argv
    repo_status = update_repo() if do_pull else 'skipped'
    cfg_models = load_cfg_models()
    local_usage = get_local_usage()
    now = datetime.datetime.now().strftime('%Y-%m-%d %H:%M')

    rows = []
    for cfg_id, slug, envname, base_url, needs_key in PROVIDERS:
        info = parse_provider_md(slug)
        key = os.environ.get(envname, '')
        key_status = 'OK' if key else ('NOT NEEDED' if not needs_key else 'MISSING')
        usable = bool(key) or not needs_key
        live = 'not checked'
        live_ids = []
        if do_probe and usable:
            probe_key = key or ('free' if not needs_key else '')
            ok, ids = probe_models(base_url, probe_key)
            live = f'OK ({len(ids)} models)' if ok else f'ERR ({ids[0] if ids else "?"})'
            live_ids = ids if ok else []
        elif do_probe and not usable:
            live = 'SKIP (no key)'

        configured = cfg_models.get(cfg_id, [])
        visible = [m for m in configured if m in set(live_ids)] if live_ids else []
        missing = [m for m in configured if m not in set(live_ids)] if live_ids else []

        # aggregate usage across configured models for this provider
        agg = {w:{'req':0,'tokens':0,'input':0,'output':0} for w in ['1h','24h','7d']}
        for m in configured:
            u = local_usage.get((cfg_id, m))
            if not u: continue
            for w in agg:
                for k in agg[w]: agg[w][k] += u[w].get(k,0)
        # also include usage from any model under this provider id (even if not configured)
        for (pid, mid), u in local_usage.items():
            if pid == cfg_id and mid not in configured:
                for w in agg:
                    for k in agg[w]: agg[w][k] += u[w].get(k,0)

        limits = parse_limits(info.get('rate',''), info.get('daily',''))
        best, notes = usage_estimate(agg, limits)

        rows.append({
            'cfg_id': cfg_id, 'slug': slug, 'env': envname,
            'key_status': key_status, 'usable': usable,
            'rate': info.get('rate',''), 'daily': info.get('daily',''),
            'verified': info.get('verified',''), 'live': live,
            'configured': configured, 'visible': visible, 'missing': missing,
            'repo_models': info.get('models',[]),
            'usage': agg, 'limits': limits, 'best': best, 'limit_notes': notes,
        })

    # terminal
    print(f'Free model status  ({now})')
    print(f'Repo update: {repo_status}')
    print()
    print(f"{'PROVIDER':<18} {'KEY':<10} {'LIVE':<18} {'24h req':>8} {'24h tok':>10} {'EST.USE':>9} {'LIMIT':<34} VERIFIED")
    print('-'*140)
    for r in rows:
        u = r['usage']['24h']
        est = f"{r['best']['pct']:.0f}%" if r['best'] and r['best']['pct'] is not None else '-'
        lim = (r['rate'] or r['daily'] or '-')[:33]
        print(f"{r['cfg_id']:<18} {r['key_status']:<10} {r['live']:<18} {u['req']:>8} {fmt_num(u['tokens']):>10} {est:>9} {lim:<34} {r['verified']}")
    print()
    print('NOTE: EST.USE is a rough local estimate = local requests/tokens in window / published limit. Not exact (shared limits, other clients, cache, timezone).')
    for r in rows:
        if r['missing']:
            print(f"[WARN] {r['cfg_id']}: configured but not seen in /models now: {', '.join(r['missing'])}")

    # markdown
    lines = []
    lines.append('# Free Models Cheatsheet (opencode)')
    lines.append('')
    lines.append(f'> Updated: {now}  |  Repo: {repo_status}')
    lines.append('> 「利用率(推定)」は **ローカルのopencode DBから集計した使用量 / 公開制限** の概算です（他クライアント分・共有制限・キャッシュ等は含まれません）。')
    lines.append('')
    lines.append('## ステータス（今）')
    lines.append('')
    lines.append('| Provider | Key | Live | 1h req/tok | 24h req/tok | 7d req/tok | 推定利用率 | 公開制限 |')
    lines.append('|---|---|---|---:|---:|---:|---:|---|')
    for r in rows:
        u1=r['usage']['1h']; u24=r['usage']['24h']; u7=r['usage']['7d']
        est = (f"{r['best']['pct']:.0f}% ({r['best']['label']})" if r['best'] and r['best']['pct'] is not None else '-')
        lim = (r['rate'] or r['daily'] or '-').replace('|','/')
        lines.append(f"| `{r['cfg_id']}` | {r['key_status']} | {r['live']} | {u1['req']}/{fmt_num(u1['tokens'])} | {u24['req']}/{fmt_num(u24['tokens'])} | {u7['req']}/{fmt_num(u7['tokens'])} | {est} | {lim} |")
    lines.append('')
    lines.append('## 推奨（迷ったらこの順）')
    lines.append('')
    lines.append('| Rank | Model (opencode) | Why | Limit |')
    lines.append('|---|---|---|---|')
    rec = [
        ('S','blockrun-free/nvidia/nemotron-3.5-lightning','キー不要・1M ctx・即利用','公開上限なし(混雑時フォールバック)'),
        ('S','groq-free/openai/gpt-oss-120b','高速・高品質','Groq無料枠(モデル別, ~30RPM/1K req-day)'),
        ('A','groq-free/qwen/qwen3.8-27b','高速・コーディング向き','Groq無料枠(モデル別)'),
        ('A','openrouter-free/qwen/qwen3.8-27b:free','品質良・切替先に便利','20 RPM / 50 req-day'),
        ('A','nvidia-nim-free/deepseek-ai/deepseek-v4.1-flash','長文・高性能','~40 RPM (非公開)'),
        ('B','ovh-free/gpt-oss-120b','EUホスト・安定','2 RPM/IP/model (匿名)'),
        ('B','kilo-free/nvidia/nemotron-3.5-lightning:free','1M ctx・ゲートウェイ','200 req/hour/IP'),
    ]
    for rank, model, why, lim in rec:
        lines.append(f'| {rank} | `{model}` | {why} | {lim} |')
    lines.append('')
    lines.append('## 設定中のモデル（プロバイダ別）')
    lines.append('')
    for r in rows:
        lines.append(f"### {r['cfg_id']} ({r['env']})")
        lines.append('')
        lines.append(f"- Live: {r['live']} / Key: {r['key_status']}")
        if r['rate']: lines.append(f"- Rate: {r['rate']}")
        if r['daily']: lines.append(f"- Daily/Monthly: {r['daily']}")
        u24=r['usage']['24h']; u1=r['usage']['1h']
        lines.append(f"- Local usage (this machine, opencode DB): 1h={u1['req']}req/{fmt_num(u1['tokens'])}tok, 24h={u24['req']}req/{fmt_num(u24['tokens'])}tok, 7d={r['usage']['7d']['req']}req/{fmt_num(r['usage']['7d']['tokens'])}tok")
        if r['best'] and r['best']['pct'] is not None:
            lines.append(f"- Estimated utilization: **{r['best']['pct']:.0f}%** ({r['best']['label']}, rough)")
        for n in r['limit_notes'][:4]:
            if n.get('pct') is not None:
                lines.append(f"  - {n['label']}: {fmt_num(int(n['used']))}/{fmt_num(int(n['cap']))} ({n['pct']:.0f}%)")
        if r['configured']:
            for m in r['configured']:
                mark = ''
                if r['visible']: mark = ' ✅' if m in r['visible'] else ' ⚠️ not seen now'
                mu = local_usage.get((r['cfg_id'], m))
                extra = ''
                if mu: extra = f" (24h: {mu['24h']['req']}req/{fmt_num(mu['24h']['tokens'])}tok)"
                lines.append(f"  - `{r['cfg_id']}/{m}`{mark}{extra}")
        repo_models = r['repo_models'][:8]
        if repo_models:
            lines.append(f"- Repo latest models (sample): " + ', '.join([f"`{m['id']}`" for m in repo_models]))
        lines.append('')

    lines.append('## 更新方法')
    lines.append('')
    lines.append('- 手動更新: `~/.config/opencode/refresh-free-models.sh`')
    lines.append('- ネットワーク確認なし: `~/.config/opencode/refresh-free-models.sh --no-probe`')
    lines.append('- repo更新なし: `~/.config/opencode/refresh-free-models.sh --no-pull`')
    lines.append('- GUI: `free-models-gui` / opencode起動時に自動オープン')
    lines.append('')
    lines.append('## 注意')
    lines.append('')
    lines.append('- 利用率はローカルDBの集計ベースの概算。API側の実残量とは一致しません（他端末/他アプリ/共有IP/モデル別制限/トークン課金単位の違い）。')
    lines.append('- 429 が出たら実際には上限。別プロバイダへ切替。')
    lines.append('- 公開制限やモデルIDは頻繁に変わるため、repo更新+Live確認を併用。')
    CHEATSHEET.write_text('\n'.join(lines) + '\n')
    print(f'Wrote: {CHEATSHEET}')

if __name__ == '__main__':
    main()
