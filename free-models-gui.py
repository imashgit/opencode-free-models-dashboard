#!/usr/bin/env python3
import html, json, os, subprocess, sys, threading, webbrowser, pathlib
from http.server import BaseHTTPRequestHandler, HTTPServer

HOME = pathlib.Path.home()
REFRESH = str(HOME / '.config/opencode/refresh-free-models.sh')
STATUS = str(HOME / '.config/opencode/free-models-status.sh')
CHEATSHEET = HOME / '.config/opencode/free-models.md'
CFG = HOME / '.config/opencode/opencode.json'
PORT = int(os.environ.get('FREE_MODELS_GUI_PORT', '18767'))

def run_cmd(cmd, timeout=120):
    try:
        r = subprocess.run(cmd, capture_output=True, text=True, timeout=timeout)
        return (r.stdout + ("\n" + r.stderr if r.stderr else "")).strip()
    except Exception as e:
        return f"Error: {e}"

def get_status(probe=True, pull=False):
    args = [REFRESH]
    if not probe: args.append('--no-probe')
    if not pull: args.append('--no-pull')
    return run_cmd(args, timeout=120)

def load_rows():
    rows = []
    cfg_models = {}
    if CFG.exists():
        try:
            cfg = json.loads(CFG.read_text())
            for pid, p in (cfg.get('providers') or {}).items():
                cfg_models[pid] = list((p.get('models') or {}).keys())
        except Exception:
            pass
    txt = CHEATSHEET.read_text(errors='ignore') if CHEATSHEET.exists() else ''
    for line in txt.splitlines():
        if line.startswith('| `') and 'Provider' not in line:
            cols = [c.strip() for c in line.strip('|').split('|')]
            # new format: Provider | Key | Live | 1h req/tok | 24h req/tok | 7d req/tok | 推定利用率 | 公開制限
            if len(cols) >= 8:
                rows.append({
                    'provider': cols[0].strip('` '),
                    'key': cols[1],
                    'live': cols[2],
                    'h1': cols[3],
                    'h24': cols[4],
                    'd7': cols[5],
                    'util': cols[6],
                    'limit': cols[7],
                    'models': cfg_models.get(cols[0].strip('` '), []),
                })
            elif len(cols) >= 5:
                rows.append({
                    'provider': cols[0].strip('` '),
                    'key': cols[1],
                    'live': cols[2],
                    'h1': '-', 'h24': '-', 'd7': '-',
                    'util': '-',
                    'limit': cols[3],
                    'models': cfg_models.get(cols[0].strip('` '), []),
                })
    return rows, txt

def recommended():
    return [
        ('S','blockrun-free/nvidia/nemotron-3.5-lightning','キー不要・1M ctx・即利用','公開上限なし'),
        ('S','groq-free/openai/gpt-oss-120b','高速・高品質','~30RPM/1K req-day(目安)'),
        ('A','groq-free/qwen/qwen3.8-27b','高速・コーディング向き','Groq無料枠(モデル別)'),
        ('A','openrouter-free/qwen/qwen3.8-27b:free','品質良・切替先','20 RPM / 50 req-day'),
        ('A','nvidia-nim-free/deepseek-ai/deepseek-v4.1-flash','長文・高性能','~40 RPM(非公開)'),
        ('B','ovh-free/gpt-oss-120b','EUホスト','2 RPM/IP/model'),
        ('B','kilo-free/nvidia/nemotron-3.5-lightning:free','1M ctx','200 req/hour/IP'),
    ]

def util_pct(util_str):
    # extract leading number like "12%" or "12% (req/day)"
    import re
    m = re.search(r'(\d+(?:\.\d+)?)\s*%', util_str or '')
    if m: return float(m.group(1))
    return None

def page(message=''):
    rows, md = load_rows()
    rec = recommended()
    def esc(s): return html.escape(str(s))
    tr = []
    for r in rows:
        key = r['key']; live = r['live']
        kcls = 'ok' if key in ('OK','NOT NEEDED') else 'bad'
        lcls = 'ok' if live.startswith('OK') else ('warn' if live.startswith('SKIP') or live=='not checked' else 'bad')
        pct = util_pct(r.get('util','-'))
        if pct is None:
            bar = "<div class='barwrap'><div class='barfill' style='width:0%'></div></div><div class='muted'>n/a</div>"
            ucls='muted'
        else:
            color = '#22c55e' if pct < 50 else ('#f59e0b' if pct < 80 else '#ef4444')
            bar = f"<div class='barwrap'><div class='barfill' style='width:{min(pct,100):.1f}%;background:{color}'></div></div><div class='{ 'ok' if pct<50 else ('warn' if pct<80 else 'bad') }'>{esc(r['util'])}</div>"
        models = ''.join(
            f"<div class='model'><code>{esc(r['provider']+'/'+m)}</code>"
            f"<button onclick=\"copyText('{esc(r['provider']+'/'+m)}')\">Copy</button></div>"
            for m in r['models']
        ) or '<span class="muted">(no explicit models)</span>'
        tr.append(f"<tr>"
                  f"<td><b>{esc(r['provider'])}</b><div class='muted'>{models}</div></td>"
                  f"<td class='{kcls}'>{esc(key)}</td>"
                  f"<td class='{lcls}'>{esc(live)}</td>"
                  f"<td>{esc(r.get('h1','-'))}</td>"
                  f"<td>{esc(r.get('h24','-'))}</td>"
                  f"<td>{esc(r.get('d7','-'))}</td>"
                  f"<td>{bar}</td>"
                  f"<td>{esc(r['limit'])}</td></tr>")
    rec_rows = []
    for rank, model, why, lim in rec:
        rec_rows.append(f"<tr><td><span class='rank {esc(rank)}'>{esc(rank)}</span></td>"
                        f"<td><code>{esc(model)}</code> <button onclick=\"copyText('{esc(model)}')\">Copy</button></td>"
                        f"<td>{esc(why)}</td><td>{esc(lim)}</td></tr>")
    msg_html = f"<div class='msg'>{esc(message)}</div>" if message else ''
    return f"""<!doctype html>
<html><head><meta charset='utf-8'><meta name='viewport' content='width=device-width,initial-scale=1'>
<title>OpenCode Free Models Dashboard</title>
<style>
body{{font-family:system-ui,-apple-system,sans-serif;margin:20px;background:#f6f7f9;color:#222}}
h1{{margin:0 0 6px 0;font-size:22px}} .muted{{color:#666;font-size:12px}}
.bar{{display:flex;gap:8px;flex-wrap:wrap;margin:14px 0}}
button,a.btn{{padding:9px 14px;border:1px solid #bbb;background:#fff;border-radius:8px;cursor:pointer;text-decoration:none;color:#222;font-size:14px}}
button.primary{{background:#1f6feb;color:#fff;border-color:#1f6feb}}
table{{border-collapse:collapse;width:100%;background:#fff;border-radius:10px;overflow:hidden;box-shadow:0 1px 2px rgba(0,0,0,.06)}}
th,td{{padding:10px 10px;border-bottom:1px solid #eee;vertical-align:top;text-align:left;font-size:13px}}
th{{background:#fafafa}} code{{background:#f2f2f2;padding:2px 5px;border-radius:4px;font-size:12px}}
.ok{{color:#137333;font-weight:600}} .bad{{color:#b3261e;font-weight:600}} .warn{{color:#9a6700;font-weight:600}}
.rank{{display:inline-block;padding:2px 8px;border-radius:999px;font-weight:700;font-size:12px}}
.rank.S{{background:#fde68a}} .rank.A{{background:#dbeafe}} .rank.B{{background:#e5e7eb}}
.model{{margin:4px 0}} .model button{{padding:2px 8px;font-size:11px;margin-left:6px}}
.msg{{white-space:pre-wrap;background:#111;color:#eee;padding:12px;border-radius:8px;margin:10px 0;font-size:12px;max-height:260px;overflow:auto}}
.card{{margin:16px 0}} .note{{background:#fff8e1;border:1px solid #f0e0a0;padding:10px;border-radius:8px;font-size:13px}}
.barwrap{{width:140px;height:10px;background:#e5e7eb;border-radius:999px;overflow:hidden;display:inline-block;vertical-align:middle;margin-right:8px}}
.barfill{{height:100%;background:#22c55e}}
</style></head><body>
<h1>OpenCode Free Models Dashboard</h1>
<div class='muted'>ローカルGUI（127.0.0.1:{PORT}）/ 利用率は「ローカルopencode DBの使用量 ÷ 公開制限」の概算（他端末・共有IP・モデル別実制限は未反映）。</div>
<div class='bar'>
  <form method='post' action='/refresh' style='display:inline'><button class='primary' type='submit'>更新（Live確認あり）</button></form>
  <form method='post' action='/refresh-fast' style='display:inline'><button type='submit'>更新（高速 / probeなし）</button></form>
  <form method='post' action='/refresh-pull' style='display:inline'><button type='submit'>repo更新 + Live確認</button></form>
  <a class='btn' href='/cheatsheet'>早見表(md)を見る</a>
  <a class='btn' href='/status'>キー状態だけ</a>
</div>
{msg_html}
<div class='card note'><b>見方:</b> <b>利用率(推定)</b>は公開制限に対するこのマシンのopencode使用量の概算。<b>Live</b>は今APIが応答するか。<b>429</b>が出たら実際の上限到達。迷ったら <code>blockrun-free/nvidia/nemotron-3.5-lightning</code>。</div>
<div class='card'><h2>おすすめ（性能ランク目安）</h2>
<table><tr><th>Rank</th><th>Model (opencode)</th><th>理由</th><th>制限目安</th></tr>{''.join(rec_rows)}</table></div>
<div class='card'><h2>プロバイダ状態 / 利用率</h2>
<table><tr><th>Provider / Models</th><th>Key</th><th>Live</th><th>1h req/tok</th><th>24h req/tok</th><th>7d req/tok</th><th>推定利用率</th><th>公開制限</th></tr>{''.join(tr) if tr else "<tr><td colspan='8'>まだデータがありません。「更新」を押してください。</td></tr>"}</table></div>
<div class='card muted'>更新コマンド: <code>{esc(REFRESH)}</code> / DB: <code>{esc(str(HOME/'.local/share/opencode/opencode.db'))}</code>（読取のみ）</div>
<script>
async function copyText(t){{ try{{ await navigator.clipboard.writeText(t); alert('Copied: '+t); }}catch(e){{ prompt('Copy:',t); }} }}
</script>
</body></html>"""

class H(BaseHTTPRequestHandler):
    def _send(self, code, body, ctype='text/html; charset=utf-8'):
        b = body.encode('utf-8') if isinstance(body, str) else body
        self.send_response(code)
        self.send_header('Content-Type', ctype)
        self.send_header('Content-Length', str(len(b)))
        self.end_headers()
        self.wfile.write(b)
    def do_GET(self):
        if self.path == '/' or self.path.startswith('/?'):
            self._send(200, page())
        elif self.path == '/cheatsheet':
            txt = CHEATSHEET.read_text(errors='ignore') if CHEATSHEET.exists() else '(no cheatsheet yet)'
            self._send(200, f"<html><body><pre style='white-space:pre-wrap'>{html.escape(txt)}</pre><p><a href='/'>Back</a></p></body></html>")
        elif self.path == '/status':
            out = run_cmd([STATUS], timeout=30)
            self._send(200, f"<html><body><pre>{html.escape(out)}</pre><p><a href='/'>Back</a></p></body></html>")
        else:
            self._send(404, 'not found', 'text/plain')
    def do_POST(self):
        length = int(self.headers.get('Content-Length', 0))
        if length: self.rfile.read(length)
        if self.path == '/refresh':
            msg = get_status(probe=True, pull=False)
        elif self.path == '/refresh-fast':
            msg = get_status(probe=False, pull=False)
        elif self.path == '/refresh-pull':
            msg = get_status(probe=True, pull=True)
        else:
            self._send(404, 'not found', 'text/plain'); return
        self._send(200, page(msg))
    def log_message(self, *a):
        pass

def main():
    if '--once' in sys.argv:
        print(get_status(probe='--no-probe' not in sys.argv, pull='--pull' in sys.argv))
        return
    server = HTTPServer(('127.0.0.1', PORT), H)
    url = f'http://127.0.0.1:{PORT}/'
    print(f'Free Models GUI: {url}')
    if '--no-open' not in sys.argv:
        threading.Timer(0.5, lambda: webbrowser.open(url)).start()
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass

if __name__ == '__main__':
    main()
