#!/usr/bin/env python3
"""Build standard, neutral, visual-only Atelier Gallery (.wskin) package for WebSpeak v0.3.5+/v0.3.7."""

import hashlib
import json
import os
import shutil
import subprocess
import tempfile
import zipfile
from PIL import Image

BASE = os.path.dirname(os.path.abspath(__file__))
CSS_DIR = os.path.join(BASE, 'css')
SCHEMAS_DIR = os.path.join(BASE, 'schemas')
DIST = os.path.join(BASE, 'dist')
SRC_OUT = os.path.join(BASE, 'src')
CHROME = r'C:\Program Files\Google\Chrome\Application\chrome.exe'

VERSION = '1.2.0'
MIN_APP_VERSION = '0.3.8'
SKIN_ID = 'atelier.gallery'
SKIN_NAME = '浮岛画廊 Atelier'
AUTHOR = 'xiaolan0v0'
SKIN_DESC = (
    '通用中性三浮岛玻璃画廊皮肤（纯视觉改动，零服务端补丁，保留 WebSpeak 全部原生功能）：'
    '内置 6 套昼夜配色热切换（晴空浮岛、暮色暗夜、星夜深海、绛紫霓暮、暖岩白昼、樱雾晚霞），'
    '参照日间模式Pro将插件窗口与屏幕共享收纳进中间舞台标签页，还原清爽单栏聊天区；'
    '右侧语音栏底部提供外观与语言切换区与诊断卡，左下音控坞支持共享伴奏与退出并排操作。'
)


def load_assembled_css():
    css_files = sorted(name for name in os.listdir(CSS_DIR) if name.endswith('.css'))
    if not css_files:
        raise RuntimeError(f'No CSS modules found in {CSS_DIR}')
    chunks = []
    for name in css_files:
        with open(os.path.join(CSS_DIR, name), 'r', encoding='utf-8') as f:
            chunks.append(f.read().strip())
    return '\n\n'.join(chunks) + '\n'


def validate_skin_css(css):
    forbidden = [
        '#1e8e8e', '#5ac8c8', '#006a64', 'transition: all',
        'ysumc', 'moxianbao', 'hero-campus', 'crest-dark', 'crest-light', 'ysumc-pixel',
    ]
    lower = css.lower()
    for needle in forbidden:
        if needle.lower() in lower:
            raise AssertionError(f'[{SKIN_ID}] Forbidden CSS pattern found: {needle}')

    required = [
        ':focus-visible',
        'prefers-reduced-motion',
        'forced-colors',
        '@supports not (scrollbar-color: auto)',
    ]
    for needle in required:
        if needle not in css:
            raise AssertionError(f'[{SKIN_ID}] Missing required CSS rule: {needle}')


def generate_preview(out_webp):
    html = '''<!doctype html><html><head><meta charset="utf-8"><style>
    * { box-sizing: border-box; margin: 0; padding: 0; }
    body {
      width: 640px; height: 400px; overflow: hidden;
      background:
        radial-gradient(60% 60% at 18% 20%, rgba(147, 197, 253, 0.42), transparent 65%),
        radial-gradient(56% 56% at 84% 78%, rgba(191, 219, 254, 0.34), transparent 65%),
        linear-gradient(135deg, #e5eef9 0%, #f1f0eb 52%, #e4edf7 100%);
      color: #141a26;
      font-family: "Microsoft YaHei", sans-serif;
      padding: 10px;
      display: grid;
      grid-template-columns: 150px 1fr 164px;
      gap: 8px;
    }
    .isl {
      border-radius: 14px;
      border: 1px solid rgba(255,255,255,0.88);
      box-shadow: inset 0 1px 0 rgba(255,255,255,0.96), 0 10px 28px rgba(15,23,42,0.08);
      display: flex; flex-direction: column; overflow: hidden;
    }
    .side { background: rgba(255,255,255,0.76); justify-content: space-between; padding: 12px; }
    .brand { display: flex; align-items: center; justify-content: space-between; margin-bottom: 12px; }
    .bl { display: flex; align-items: center; gap: 7px; font-size: 12px; font-weight: 700; color: #0b0f17; }
    .emb { width: 22px; height: 22px; border-radius: 7px; background: rgba(37,99,235,0.12); border: 1px solid rgba(37,99,235,0.3); display: grid; place-items: center; color: #2563eb; }
    .pill { font-size: 9.5px; font-weight: 600; color: #2563eb; background: rgba(37,99,235,0.11); padding: 2px 7px; border-radius: 999px; }
    .kicker { font-size: 9.5px; color: #525d70; font-weight: 600; margin: 4px 2px 6px; }
    .ch { font-size: 11px; padding: 6px 8px; border-radius: 9px; background: rgba(15,23,42,0.05); font-weight: 600; margin-bottom: 5px; }
    .mem { font-size: 10.5px; padding: 5px 8px; border-radius: 9px; display: flex; align-items: center; gap: 6px; margin-left: 10px; margin-bottom: 3px; color: #141a26; }
    .mem.spk { background: rgba(37,99,235,0.11); border: 1px solid rgba(37,99,235,0.32); font-weight: 700; color: #1d4ed8; }
    .av { width: 16px; height: 16px; border-radius: 50%; background: #141a26; color: #fff; font-size: 9px; display: grid; place-items: center; }
    .av.a2 { background: #2563eb; }
    .dock { background: rgba(15,23,42,0.05); border: 1px solid rgba(15,23,42,0.08); border-radius: 11px; padding: 6px; display: flex; flex-direction: column; gap: 5px; }
    .dr1 { display: grid; grid-template-columns: repeat(3,1fr); gap: 5px; }
    .dr2 { display: grid; grid-template-columns: 1fr 1fr; gap: 5px; }
    .dk { background: rgba(255,255,255,0.88); border-radius: 7px; padding: 5px 0; text-align: center; font-size: 9px; font-weight: 600; }
    .center { background: rgba(255,255,255,0.86); padding: 12px 14px; justify-content: space-between; }
    .top { display: flex; justify-content: space-between; align-items: center; gap: 8px; padding-bottom: 10px; border-bottom: 1px solid rgba(15,23,42,0.07); }
    .room { font-size: 12px; font-weight: 700; color: #0b0f17; }
    .tools { display: flex; gap: 4px; align-items: center; }
    .tp { font-size: 9px; font-weight: 600; padding: 3px 8px; border-radius: 999px; background: rgba(15,23,42,0.05); border: 1px solid rgba(15,23,42,0.08); color: #141a26; }
    .tp.ex { background: rgba(220,38,38,0.11); color: #dc2626; border-color: transparent; }
    .msgs { flex: 1; display: flex; flex-direction: column; justify-content: center; gap: 10px; padding: 8px 0; }
    .bbl { background: rgba(255,255,255,0.94); border: 1px solid rgba(15,23,42,0.08); border-radius: 4px 12px 12px 12px; padding: 8px 12px; font-size: 10.5px; max-width: 82%; line-height: 1.5; }
    .bbl.me { background: rgba(219,234,254,0.8); border-color: rgba(37,99,235,0.2); border-radius: 12px 4px 12px 12px; align-self: flex-end; }
    .swatches { display: flex; gap: 5px; margin-top: 6px; }
    .sw { width: 22px; height: 11px; border-radius: 4px; border: 1px solid rgba(0,0,0,0.12); }
    .comp { height: 30px; border-radius: 999px; background: rgba(15,23,42,0.05); border: 1px solid rgba(15,23,42,0.08); display: flex; align-items: center; justify-content: space-between; padding: 0 5px 0 12px; font-size: 9.5px; color: #525d70; }
    .send { width: 22px; height: 22px; border-radius: 50%; background: #141a26; color: #fff; display: grid; place-items: center; font-size: 10px; }
    </style></head><body>
      <aside class="isl side">
        <div>
          <div class="brand">
            <div class="bl"><span class="emb"><svg width="12" height="12" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2"><rect x="3" y="4" width="7" height="16" rx="2"/><rect x="13" y="4" width="8" height="16" rx="2"/></svg></span> Atelier</div>
            <span class="pill">● 在线</span>
          </div>
          <div class="kicker">语音频道</div>
          <div class="ch">大厅</div>
          <div class="mem spk"><span class="av a2">A</span><span>Alex · 发言中</span></div>
          <div class="mem"><span class="av">你</span><span>访客</span></div>
          <div class="ch" style="background:transparent;color:#525d70;">游戏开黑</div>
          <div class="ch" style="background:transparent;color:#525d70;">休息室</div>
        </div>
        <div class="dock">
          <div class="dr1"><div class="dk">MIC</div><div class="dk">SPK</div><div class="dk">SET</div></div>
          <div class="dr2"><div class="dk">共享伴奏</div><div class="dk" style="background:rgba(220,38,38,0.11);color:#dc2626;">退出</div></div>
        </div>
      </aside>
      <section class="isl center">
        <div class="top">
          <span class="room"># 大厅</span>
        </div>
        <div class="msgs">
          <div class="bbl">清爽单栏聊天区 · 插件与屏幕共享按日间模式Pro标签页在舞台内停靠切换。</div>
          <div class="bbl me">6 套昼夜配色、皮肤与语言移至右栏底部，退出移至左下音控坞。
            <div class="swatches">
              <i class="sw" style="background:linear-gradient(135deg,#0a0c10,#e6a856)"></i>
              <i class="sw" style="background:linear-gradient(135deg,#070d18,#60a5fa)"></i>
              <i class="sw" style="background:linear-gradient(135deg,#0b0912,#a78bfa)"></i>
              <i class="sw" style="background:linear-gradient(135deg,#eae5dc,#b8651b)"></i>
              <i class="sw" style="background:linear-gradient(135deg,#e5eef9,#2563eb)"></i>
              <i class="sw" style="background:linear-gradient(135deg,#f8edf2,#c02669)"></i>
            </div>
          </div>
        </div>
        <div class="comp"><span>发送消息到 # 大厅…</span><span class="send">➤</span></div>
      </section>
      <aside class="isl side" style="padding:10px;">
        <div>
          <div class="brand" style="padding-bottom:8px;border-bottom:1px solid rgba(15,23,42,0.07);margin-bottom:8px;">
            <div class="bl" style="font-size:11px;">语音状态</div>
            <span class="pill" style="font-size:8.5px;">● 在线</span>
          </div>
          <div class="kicker">频道成员 · 大厅</div>
          <div class="mem spk" style="margin-left:0;"><span class="av a2">A</span><span>Alex · 发言中</span></div>
          <div class="mem" style="margin-left:0;"><span class="av">你</span><span>访客</span></div>
          <div class="kicker" style="margin-top:8px;">快捷工具</div>
          <div class="ch" style="font-size:9.5px;">复制邀请链接</div>
          <div class="ch" style="font-size:9.5px;background:rgba(15,23,42,0.03);">插件功能</div>
        </div>
        <div style="display:flex;flex-direction:column;gap:4px;">
          <div class="ch" style="margin:0;font-size:9px;background:rgba(37,99,235,0.08);color:#2563eb;">● 晴空浮岛</div>
          <div class="dr2"><div class="dk" style="font-size:8.5px;">皮肤</div><div class="dk" style="font-size:8.5px;">ZH</div></div>
          <div class="ch" style="margin:0;font-size:9px;display:flex;justify-content:space-between;background:rgba(15,23,42,0.04);color:#141a26;"><span>语音状态</span><span>18 ms</span></div>
        </div>
      </aside>
    </body></html>'''

    with tempfile.TemporaryDirectory() as td:
        hp = os.path.join(td, 'p.html')
        pp = os.path.join(td, 'p.png')
        with open(hp, 'w', encoding='utf-8') as f:
            f.write(html)
        subprocess.run(
            [CHROME, '--headless=new', '--disable-gpu', '--hide-scrollbars', '--window-size=640,400', f'--screenshot={pp}', 'file:///' + hp.replace('\\', '/')],
            check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
        )
        Image.open(pp).convert('RGB').save(out_webp, 'WEBP', quality=88, method=6)
        print(f'preview {SKIN_ID}: {os.path.getsize(out_webp)} bytes')


def build():
    if os.path.exists(SRC_OUT):
        shutil.rmtree(SRC_OUT)
    assets_dir = os.path.join(SRC_OUT, 'assets')
    os.makedirs(assets_dir, exist_ok=True)
    os.makedirs(DIST, exist_ok=True)

    preview_path = os.path.join(assets_dir, 'preview.webp')
    generate_preview(preview_path)

    manifest = {
        'schemaVersion': 3,
        'packageType': 'open-skin',
        'id': SKIN_ID,
        'name': SKIN_NAME,
        'version': VERSION,
        'author': AUTHOR,
        'license': 'MIT',
        'description': SKIN_DESC,
        'entry': 'skin.css',
        'components': 'components.json',
        'content': 'content.json',
        'theme': 'theme.json',
        'preview': 'assets/preview.webp',
        'minAppVersion': MIN_APP_VERSION,
    }
    with open(os.path.join(SRC_OUT, 'manifest.json'), 'w', encoding='utf-8', newline='\n') as f:
        json.dump(manifest, f, ensure_ascii=False, indent=2)
        f.write('\n')

    for schema_name in ['theme.json', 'content.json', 'components.json']:
        shutil.copyfile(os.path.join(SCHEMAS_DIR, schema_name), os.path.join(SRC_OUT, schema_name))

    css = load_assembled_css()
    validate_skin_css(css)
    with open(os.path.join(SRC_OUT, 'skin.css'), 'w', encoding='utf-8', newline='\n') as f:
        f.write(css)

    wskin_path = os.path.join(DIST, f'{SKIN_ID}.wskin')
    with zipfile.ZipFile(wskin_path, 'w', compression=zipfile.ZIP_DEFLATED, compresslevel=6) as zf:
        for root, _, files in os.walk(SRC_OUT):
            for fname in sorted(files):
                full = os.path.join(root, fname)
                rel = os.path.relpath(full, SRC_OUT).replace('\\', '/')
                zi = zipfile.ZipInfo(rel, date_time=(2026, 12, 30, 12, 0, 0))
                zi.compress_type = zipfile.ZIP_DEFLATED
                zi.flag_bits |= 0x800
                zi.external_attr = 0o100644 << 16
                with open(full, 'rb') as fp:
                    zf.writestr(zi, fp.read())
    wskin_size = os.path.getsize(wskin_path)
    with open(wskin_path, 'rb') as fp:
        wskin_sha256 = hashlib.sha256(fp.read()).hexdigest()

    store_meta = {
        'schemaVersion': 1,
        'id': SKIN_ID,
        'name': SKIN_NAME,
        'version': VERSION,
        'author': AUTHOR,
        'license': 'MIT',
        'minAppVersion': MIN_APP_VERSION,
        'description': SKIN_DESC,
        'package': {
            'ref': f'v{VERSION}',
            'path': f'dist/{SKIN_ID}.wskin',
            'sha256': wskin_sha256,
        },
    }
    skin_json_path = os.path.join(BASE, 'skin.json')
    with open(skin_json_path, 'w', encoding='utf-8', newline='\n') as f:
        json.dump(store_meta, f, ensure_ascii=False, indent=2)
        f.write('\n')

    print(f'BUILT {wskin_path} ({wskin_size} bytes)')
    print(f'SHA256 {wskin_sha256}')
    print(f'WROTE {skin_json_path}')


if __name__ == '__main__':
    build()
