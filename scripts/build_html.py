# -*- coding: utf-8 -*-
"""生成自包含的签诗图解读 HTML（图片本地相对路径引用）。"""
import json, os, html

BASE = os.path.dirname(os.path.abspath(__file__))
ASSETS = os.path.join(os.path.dirname(BASE), "assets")
records = json.load(open(os.path.join(ASSETS, "data.json"), encoding="utf-8"))
signs = json.load(open(os.path.join(ASSETS, "signs.json"), encoding="utf-8"))

def level_class(level):
    if not level: return "lv-none"
    if "上上" in level or "大吉" in level or "化吉" in level: return "lv-good"
    if "下下" in level: return "lv-bad"
    if "中平" in level or "平安" in level: return "lv-mid"
    return "lv-low"  # 以下之卦

# 生成签谱侧边索引
sign_index = []
for s in signs:
    sign_index.append(
        f'<button class="jump-btn {level_class(s["level"])}" data-sign="{html.escape(s["no"])}">'
        f'<span class="jno">{html.escape(s["no"])}</span>'
        f'<span class="jstory">{html.escape(s["story"])}</span></button>'
    )

# 生成图卡
cards = []
for r in records:
    img = r["img"]
    tp = r["type"]
    lc = level_class(r.get("level"))
    type_label = {"guide":"流程讲解","banner":"引导横幅","签文总解":"签文总解页","分类占断":"分类占断页",
                  "单页(合并)":"分类占断页","tail":"结尾引导图"}.get(tp, tp)
    meta = []
    if r.get("sign_no"): meta.append(f'<span class="tag">{html.escape(r["sign_no"])}</span>')
    if r.get("story"): meta.append(f'<span class="tag story">{html.escape(r["story"])}</span>')
    if r.get("level"): meta.append(f'<span class="tag level {lc}">{html.escape(r["level"])}</span>')
    meta.append(f'<span class="tag type">{html.escape(type_label)}</span>')
    sign_attr = html.escape(r.get("sign_no") or "")
    cards.append(f'''
    <article class="card" data-sign="{sign_attr}" data-type="{html.escape(tp)}">
      <div class="card-head">
        <div class="imgno">图 {img:03d}</div>
        <div class="tags">{''.join(meta)}</div>
      </div>
      <div class="card-body">
        <figure class="thumb" data-src="images/{html.escape(r['file'])}" data-full="images/{html.escape(r['file'])}">
          <img loading="eager" src="images/{html.escape(r['file'])}" alt="图 {img:03d} {html.escape(r.get('story') or type_label)}">
          <figcaption>点击放大查看</figcaption>
        </figure>
        <div class="reading">
          <div class="reading-title">图片解读</div>
          <p>{html.escape(r['reading'])}</p>
        </div>
      </div>
    </article>''')

TPL = '''<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>玄武山佛祖签诗详解 · 图片整理与逐图解读</title>
<style>
:root{
  --bg:#f5f1e8; --panel:#fffdf7; --ink:#2b2622; --sub:#6b6258; --line:#e2d9c6;
  --accent:#8c3b2e; --accent-soft:#f3e2da; --good:#b23a2e; --mid:#a9791c; --low:#6d7a52; --bad:#5a4a63;
  --shadow:0 6px 22px rgba(80,60,40,.10);
}
*{box-sizing:border-box}
body{margin:0;background:var(--bg);color:var(--ink);
  font-family:"Songti SC","STSong","SimSun","Noto Serif CJK SC",serif;line-height:1.75}
header{padding:34px 20px 26px;text-align:center;background:linear-gradient(180deg,#fffdf7,#f5f1e8);
  border-bottom:1px solid var(--line)}
header h1{margin:0 0 10px;font-size:30px;letter-spacing:2px;color:var(--accent)}
header .sub{color:var(--sub);font-size:14px;max-width:760px;margin:0 auto}
header .facts{margin-top:14px;display:flex;gap:18px;justify-content:center;flex-wrap:wrap;font-size:13px;color:var(--sub)}
header .facts b{color:var(--ink)}
.wrap{max-width:1240px;margin:0 auto;padding:22px 18px 60px;display:grid;grid-template-columns:240px 1fr;gap:22px}
aside{position:sticky;top:16px;align-self:start;max-height:calc(100vh - 32px);overflow:auto;
  background:var(--panel);border:1px solid var(--line);border-radius:14px;padding:14px;box-shadow:var(--shadow)}
aside h3{margin:2px 0 10px;font-size:15px;color:var(--accent);letter-spacing:1px}
.search{width:100%;padding:9px 10px;border:1px solid var(--line);border-radius:8px;font-size:13px;
  background:#fff;font-family:inherit;margin-bottom:10px}
.jump-grid{display:grid;grid-template-columns:1fr 1fr;gap:5px}
.jump-btn{display:flex;flex-direction:column;align-items:flex-start;gap:1px;padding:6px 8px;
  border:1px solid var(--line);border-radius:7px;background:#fff;cursor:pointer;text-align:left;
  font-family:inherit;transition:.15s}
.jump-btn:hover{background:var(--accent-soft);border-color:var(--accent)}
.jno{font-size:12px;font-weight:700}
.jstory{font-size:11px;color:var(--sub);white-space:nowrap;overflow:hidden;text-overflow:ellipsis;max-width:104px}
main{min-width:0}
.toolbar{display:flex;gap:8px;align-items:center;flex-wrap:wrap;margin-bottom:14px;
  background:var(--panel);border:1px solid var(--line);border-radius:12px;padding:10px 12px;box-shadow:var(--shadow)}
.toolbar button{padding:6px 12px;border:1px solid var(--line);background:#fff;border-radius:20px;
  cursor:pointer;font-family:inherit;font-size:13px;color:var(--sub)}
.toolbar button.active{background:var(--accent);color:#fff;border-color:var(--accent)}
.toolbar .count{margin-left:auto;font-size:12px;color:var(--sub)}
.card{background:var(--panel);border:1px solid var(--line);border-radius:14px;margin-bottom:18px;
  overflow:hidden;box-shadow:var(--shadow)}
.card-head{display:flex;align-items:center;gap:12px;padding:10px 16px;border-bottom:1px solid var(--line);
  background:linear-gradient(90deg,#fbf6ec,transparent)}
.imgno{font-size:13px;font-weight:700;color:var(--accent);white-space:nowrap}
.tags{display:flex;gap:6px;flex-wrap:wrap}
.tag{font-size:12px;padding:2px 9px;border-radius:20px;background:#efe9dc;color:var(--sub);white-space:nowrap}
.tag.story{background:#f0e6d8;color:#7a5a34}
.tag.type{background:#e8ecdf;color:#5c6b45}
.tag.level{color:#fff}
.lv-good{background:var(--good)!important}.lv-mid{background:var(--mid)!important}
.lv-low{background:var(--low)!important}.lv-bad{background:var(--bad)!important}
.card-body{display:grid;grid-template-columns:230px 1fr;gap:16px;padding:16px}
.thumb{margin:0;position:relative;border:1px solid var(--line);border-radius:8px;overflow:hidden;
  background:#eee;cursor:zoom-in}
.thumb img{width:100%;height:300px;object-fit:contain;display:block;background:#faf8f2}
.thumb figcaption{position:absolute;bottom:0;left:0;right:0;text-align:center;font-size:11px;
  color:#fff;background:rgba(0,0,0,.45);padding:3px 0;opacity:0;transition:.2s}
.thumb:hover figcaption{opacity:1}
.reading-title{font-size:13px;font-weight:700;color:var(--accent);letter-spacing:1px;margin-bottom:6px}
.reading p{margin:0;font-size:14.5px;color:#3a342e}
.lightbox{position:fixed;inset:0;background:rgba(20,16,12,.92);display:none;align-items:center;
  justify-content:center;z-index:99;padding:24px}
.lightbox.show{display:flex}
.lightbox img{max-width:94vw;max-height:92vh;object-fit:contain;border-radius:6px;box-shadow:0 10px 40px #000}
.lightbox .close{position:absolute;top:16px;right:22px;color:#fff;font-size:34px;cursor:pointer;background:none;border:0}
.note{background:#fbf3e6;border:1px dashed #d8b98a;border-radius:10px;padding:12px 16px;font-size:13px;color:#7a5a34;margin-bottom:18px}
@media(max-width:860px){
  .wrap{grid-template-columns:1fr}
  aside{position:static;max-height:none}
  .jump-grid{grid-template-columns:repeat(3,1fr)}
  .card-body{grid-template-columns:1fr}
  .thumb img{height:auto;max-height:420px}
}
</style>
</head>
<body>
<header>
  <h1>玄武山佛祖签诗详解</h1>
  <p class="sub">原题：《玄武山佛祖签诗详解，解签再也不用去翻册了》 · 来源：搜狐号「食在揭阳」（2016-02-08）<br>
  本站为原文图片的本地整理与逐图解读，供文化资料留存与研读参考。</p>
  <div class="facts"><span>图片 <b>103</b> 张</span><span>签诗 <b>51</b> 支</span>
  <span>体积 <b>20 MB</b></span><span>离线可浏览</span></div>
</header>
<div class="wrap">
  <aside>
    <h3>签谱速查</h3>
    <input id="search" class="search" placeholder="搜索签号 / 典故 / 吉凶">
    <div class="jump-grid" id="jumpGrid">__SIGN_INDEX__</div>
  </aside>
  <main>
    <div class="toolbar">
      <button class="ft active" data-filter="all">全部图片</button>
      <button class="ft" data-filter="签文总解">签文总解</button>
      <button class="ft" data-filter="分类占断">分类占断</button>
      <span class="count" id="count"></span>
    </div>
    <div class="note">说明：每张图均附独立解读。图片为竖排繁体签诗扫描件，点击图片可放大阅读原图；文字解读概括该图所属签号、典故、吉凶与版面内容，便于快速理解。</div>
    <div id="cards">__CARDS__</div>
  </main>
</div>
<div class="lightbox" id="lightbox"><button class="close" id="closeBtn">&times;</button><img id="lbimg" src="" alt="放大图"></div>
<script>
const cards=[...document.querySelectorAll('.card')];
const count=document.getElementById('count');
function upd(){const n=cards.filter(c=>c.style.display!=='none').length;count.textContent=`显示 ${n} / ${cards.length} 张`;}
document.querySelectorAll('.ft').forEach(b=>b.onclick=()=>{{
  document.querySelectorAll('.ft').forEach(x=>x.classList.remove('active'));b.classList.add('active');
  const f=b.dataset.filter;
  cards.forEach(c=>{{ if(f==='all'){{c.style.display='';}}
    else {{const t=c.dataset.type;c.style.display=((t===f)||(t==='单页(合并)'&&f==='分类占断'))?'':'none';}} }});upd();
}});
document.getElementById('search').oninput=e=>{{
  const q=e.target.value.trim();
  cards.forEach(c=>c.style.display=c.textContent.includes(q)?'':'none');upd();
}};
document.querySelectorAll('.jump-btn').forEach(b=>b.onclick=()=>{{
  const t=b.dataset.sign;
  cards.forEach(c=>c.style.display=(!t||c.dataset.sign===t)?'':'none');upd();
  document.getElementById('cards').scrollIntoView({{behavior:'smooth'}});
}});
const lb=document.getElementById('lightbox'),lbimg=document.getElementById('lbimg');
document.querySelectorAll('.thumb').forEach(f=>f.onclick=()=>{{lbimg.src=f.dataset.full;lb.classList.add('show');}});
document.getElementById('closeBtn').onclick=()=>lb.classList.remove('show');
lb.onclick=e=>{{if(e.target===lb)lb.classList.remove('show');}};
document.addEventListener('keydown',e=>{{if(e.key==='Escape')lb.classList.remove('show');}});
upd();
</script>
</body>
</html>'''

out = TPL.replace("__SIGN_INDEX__", "\n".join(sign_index)).replace("__CARDS__", "\n".join(cards))
with open(os.path.join(ASSETS, "index.html"), "w", encoding="utf-8") as f:
    f.write(out)
print("HTML generated, bytes:", len(out.encode('utf-8')))
