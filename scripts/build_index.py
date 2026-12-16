#!/usr/bin/env python3
"""Build animation-knowledge/index.html.

Two modes:
- default (local single-file): media embedded as base64 data URIs so the
  file works detached from the directory (file:// / attachment).
- --hosted (GitHub Pages): media referenced by relative path; with
  --out-dir DIR, index.html is written there and category media copied
  alongside, ready for actions/upload-pages-artifact.

Usage: build_index.py [ROOT] [--hosted] [--out-dir DIR]
"""
import argparse
import base64
import html
import shutil
import json
import re
import sys
from pathlib import Path

_ap = argparse.ArgumentParser()
_ap.add_argument("root", nargs="?", default=str(Path.home() / "workspace/animation-knowledge"))
_ap.add_argument("--hosted", action="store_true", help="relative media paths (server hosting)")
_ap.add_argument("--out-dir", default=None, help="output directory (default: glossary root)")
_args = _ap.parse_args()
ROOT = Path(_args.root).expanduser()
HOSTED = _args.hosted
OUT_DIR = Path(_args.out_dir).expanduser() if _args.out_dir else ROOT
CATEGORIES = ["01-风格", "02-转场", "03-运镜", "04-表演", "05-构图", "06-声音", "07-流程"]
MAX_EMBED_BYTES = 4 * 1024 * 1024  # per-media embed budget; larger -> link fallback
MIME = {".gif": "image/gif", ".png": "image/png", ".jpg": "image/jpeg",
        ".jpeg": "image/jpeg", ".webp": "image/webp", ".mp4": "video/mp4",
        ".webm": "video/webm"}
_embed_cache = {}


def data_uri(cat_dir, rel):
    """Return (src, embedded). Hosted mode: relative path. Local mode:
    base64 data URI if within budget, else relative path."""
    if HOSTED:
        return f"{cat_dir}/{rel}", True
    path = ROOT / cat_dir / rel
    if path not in _embed_cache:
        mime = MIME.get(path.suffix.lower())
        if mime and path.is_file() and path.stat().st_size <= MAX_EMBED_BYTES:
            b64 = base64.b64encode(path.read_bytes()).decode()
            _embed_cache[path] = (f"data:{mime};base64,{b64}", True)
        else:
            _embed_cache[path] = (f"{cat_dir}/{rel}", False)
    return _embed_cache[path]


def parse_frontmatter(text):
    meta = {}
    if text.startswith("---\n"):
        end = text.find("\n---", 4)
        if end != -1:
            for line in text[4:end].splitlines():
                if ":" in line:
                    k, v = line.split(":", 1)
                    v = v.strip()
                    if v.startswith("[") and v.endswith("]"):
                        v = [x.strip() for x in v[1:-1].split(",") if x.strip()]
                    meta[k.strip()] = v
            text = text[end + 4:].lstrip("\n")
    return meta, text


def fallback_meta(meta, body, cat_dir):
    m = re.search(r"^#\s+(.+?)(?:（(.+?)）)?\s*$", body, re.M)
    meta.setdefault("title_zh", m.group(1).strip() if m else "未命名")
    meta.setdefault("title_en", (m.group(2) or "").strip() if m else "")
    meta.setdefault("category", cat_dir.split("-", 1)[-1])
    meta.setdefault("status", "正式")
    meta.setdefault("keywords", [])
    if "summary" not in meta:
        sec = re.search(r"##\s*名词解释\s*\n+(.+)", body)
        meta["summary"] = sec.group(1).strip() if sec else ""
    return meta


def inline(s, cat_dir, slug_map):
    s = html.escape(s)
    s = re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", s)
    s = re.sub(r"`([^`]+)`", r"<code>\1</code>", s)

    def img(m):
        alt, src = m.group(1), m.group(2)
        uri, embedded = data_uri(cat_dir, src)
        note = "" if embedded else '<div class="srcfile">（媒体过大未内嵌，需在术语库目录内打开）</div>'
        return f'<img src="{uri}" alt="{alt}" loading="lazy">{note}'

    s = re.sub(r"!\[([^\]]*)\]\(([^)]+)\)", img, s)

    def link(m):
        label, href = m.group(1), m.group(2)
        if href.endswith((".mp4", ".webm")):
            uri, embedded = data_uri(cat_dir, href)
            note = "源文件" if embedded else "媒体过大未内嵌，需在术语库目录内打开；源文件"
            return (f'<video controls preload="metadata" src="{uri}"></video>'
                    f'<div class="srcfile">{note}：{label}</div>')
        if href.endswith(".md"):
            slug = Path(href).stem
            if slug in slug_map:
                return f'<a href="#{slug}" data-open="{slug}">{label}</a>'
            return label
        return f'<a href="{href}">{label}</a>'

    s = re.sub(r"\[([^\]]+)\]\(([^)]+)\)", link, s)
    return s


def md_to_html(body, cat_dir, slug_map):
    out, in_list, in_ol = [], False, False

    def close_lists():
        nonlocal in_list, in_ol
        if in_list:
            out.append("</ul>"); in_list = False
        if in_ol:
            out.append("</ol>"); in_ol = False

    for raw in body.splitlines():
        line = raw.rstrip()
        if not line.strip():
            close_lists(); continue
        m = re.match(r"^(#{1,4})\s+(.*)", line)
        if m:
            close_lists()
            lvl = min(len(m.group(1)) + 1, 5)  # demote: page provides h1/h2
            out.append(f"<h{lvl}>{inline(m.group(2), cat_dir, slug_map)}</h{lvl}>")
            continue
        m = re.match(r"^[-*]\s+(.*)", line)
        if m:
            if in_ol:
                out.append("</ol>"); in_ol = False
            if not in_list:
                out.append("<ul>"); in_list = True
            out.append(f"<li>{inline(m.group(1), cat_dir, slug_map)}</li>")
            continue
        m = re.match(r"^\d+[.、]\s+(.*)", line)
        if m:
            if in_list:
                out.append("</ul>"); in_list = False
            if not in_ol:
                out.append("<ol>"); in_ol = True
            out.append(f"<li>{inline(m.group(1), cat_dir, slug_map)}</li>")
            continue
        close_lists()
        out.append(f"<p>{inline(line, cat_dir, slug_map)}</p>")
    close_lists()
    return "\n".join(out)


def main():
    entries = []
    raw = []
    for cat in CATEGORIES:
        d = ROOT / cat
        if not d.is_dir():
            continue
        for p in sorted(d.glob("*.md")):
            meta, body = parse_frontmatter(p.read_text(encoding="utf-8"))
            meta = fallback_meta(meta, body, cat)
            raw.append((cat, p.stem, meta, body))
    slug_map = {slug: True for _, slug, _, _ in raw}
    for cat, slug, meta, body in raw:
        # drop the leading H1 and meta bullet lines; card header shows them
        body = re.sub(r"^#\s+.*\n", "", body, count=1)
        body = re.sub(r"^-\s+(类别|状态|来源)：.*\n", "", body, flags=re.M)
        entries.append({
            "slug": slug, "cat": cat,
            "catName": meta.get("category") or cat.split("-", 1)[-1],
            "zh": meta["title_zh"], "en": meta.get("title_en", ""),
            "status": meta.get("status", ""), "keywords": meta.get("keywords", []),
            "summary": meta.get("summary", ""),
            "html": md_to_html(body.strip(), cat, slug_map),
        })
    groups = [{"dir": c, "name": c.split("-", 1)[-1],
               "count": sum(1 for e in entries if e["cat"] == c)} for c in CATEGORIES]
    data = json.dumps({"groups": groups, "entries": entries}, ensure_ascii=False)
    page = TEMPLATE.replace("/*__DATA__*/", data)
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    if HOSTED and OUT_DIR.resolve() != ROOT.resolve():
        for cat in CATEGORIES:
            src = ROOT / cat / "examples"
            if src.is_dir():
                shutil.copytree(src, OUT_DIR / cat / "examples", dirs_exist_ok=True)
    out = OUT_DIR / "index.html"
    out.write_text(page, encoding="utf-8")
    print(f"built {out} entries={len(entries)} bytes={out.stat().st_size}")


TEMPLATE = r"""<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>动画知识术语库</title>
<style>
:root{--bg:#f7f5f0;--card:#fff;--ink:#243028;--muted:#6b7a6f;--accent:#1f5c46;--line:#e3ded2}
*{box-sizing:border-box}body{margin:0;font-family:-apple-system,"PingFang SC","Microsoft YaHei",sans-serif;background:var(--bg);color:var(--ink)}
header{position:sticky;top:0;background:var(--bg);padding:16px 20px 10px;border-bottom:1px solid var(--line);z-index:5}
header h1{margin:0 0 10px;font-size:22px}
#q{width:100%;max-width:560px;padding:10px 14px;font-size:16px;border:1px solid var(--line);border-radius:10px;background:#fff}
.layout{display:flex;gap:20px;max-width:1100px;margin:0 auto;padding:18px 20px 40px}
nav{flex:0 0 150px;position:sticky;top:120px;align-self:start}
nav button{display:block;width:100%;text-align:left;padding:8px 12px;margin-bottom:6px;border:1px solid var(--line);border-radius:8px;background:var(--card);cursor:pointer;font-size:15px}
nav button.on{background:var(--accent);color:#fff;border-color:var(--accent)}
nav .n{float:right;opacity:.65;font-size:13px}
main{flex:1;min-width:0}
.group h2{font-size:18px;margin:22px 0 10px;color:var(--accent)}
.card{background:var(--card);border:1px solid var(--line);border-radius:12px;padding:14px 18px;margin-bottom:12px}
.card-head{cursor:pointer}
.card-head h3{margin:0;font-size:18px;display:inline}
.en{color:var(--muted);font-size:14px;margin-left:8px}
.badge{float:right;font-size:12px;color:var(--accent);border:1px solid var(--accent);border-radius:20px;padding:2px 10px}
.summary{color:#3d4a40;margin:8px 0 0;line-height:1.6}
.kw{margin-top:8px}.kw span{display:inline-block;background:#eef3ee;border-radius:6px;padding:1px 8px;margin:0 6px 4px 0;font-size:12px;color:var(--muted)}
.detail{display:none;border-top:1px dashed var(--line);margin-top:12px;padding-top:6px;line-height:1.75}
.card.open .detail{display:block}
.detail img,.detail video{max-width:100%;border-radius:8px;display:block;margin:10px 0}
.detail code{background:#eef3ee;padding:1px 6px;border-radius:5px;font-size:90%}
.detail a{color:var(--accent)}
.srcfile{color:var(--muted);font-size:13px}
.empty{color:var(--muted);padding:24px 4px}
@media(max-width:700px){.layout{flex-direction:column}nav{position:static;display:flex;flex-wrap:wrap;gap:6px}nav button{width:auto}}
</style>
</head>
<body>
<header><h1>动画知识术语库</h1><input id="q" type="search" placeholder="搜索中文名 / 英文名 / 关键词…"></header>
<div class="layout"><nav id="nav"></nav><main id="main"></main></div>
<script>
const DATA = /*__DATA__*/;
let activeCat = "全部", query = "";
const nav = document.getElementById("nav"), main = document.getElementById("main");
function esc(s){return s.replace(/[&<>"]/g,c=>({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;"}[c]))}
function renderNav(){
  const cats = ["全部", ...DATA.groups.map(g=>g.dir)];
  nav.innerHTML = cats.map(c=>{
    const g = DATA.groups.find(x=>x.dir===c);
    const label = c==="全部" ? "全部" : g.name;
    const n = c==="全部" ? DATA.entries.length : g.count;
    return `<button data-cat="${c}" class="${activeCat===c?"on":""}">${label}<span class="n">${n}</span></button>`;
  }).join("");
  nav.querySelectorAll("button").forEach(b=>b.onclick=()=>{activeCat=b.dataset.cat;render();});
}
function match(e){
  if(activeCat!=="全部" && e.cat!==activeCat) return false;
  if(!query) return true;
  const hay = [e.zh,e.en,e.catName,e.summary,...e.keywords].join(" ").toLowerCase();
  return query.toLowerCase().split(/\s+/).every(w=>hay.includes(w));
}
function card(e){
  return `<article class="card" id="card-${e.slug}">
    <div class="card-head" data-slug="${e.slug}">
      <h3>${esc(e.zh)}</h3><span class="en">${esc(e.en)}</span>
      <span class="badge">${esc(e.catName)} · ${esc(e.status)}</span>
      <p class="summary">${esc(e.summary)}</p>
      <div class="kw">${e.keywords.map(k=>`<span>${esc(k)}</span>`).join("")}</div>
    </div>
    <div class="detail">${e.html}</div>
  </article>`;
}
function render(){
  renderNav();
  const list = DATA.entries.filter(match);
  if(!list.length){ main.innerHTML = '<div class="empty">没有匹配的条目。</div>'; return; }
  main.innerHTML = DATA.groups.map(g=>{
    const items = list.filter(e=>e.cat===g.dir);
    if(!items.length) return "";
    return `<section class="group"><h2>${g.dir}</h2>${items.map(card).join("")}</section>`;
  }).join("");
  main.querySelectorAll(".card-head").forEach(h=>h.onclick=()=>{
    document.getElementById("card-"+h.dataset.slug).classList.toggle("open");
  });
  main.querySelectorAll("[data-open]").forEach(a=>a.onclick=ev=>{
    ev.preventDefault(); activeCat="全部"; query=""; document.getElementById("q").value="";
    render();
    const el=document.getElementById("card-"+a.dataset.open);
    if(el){el.classList.add("open");el.scrollIntoView({behavior:"smooth"});}
  });
}
document.getElementById("q").addEventListener("input",e=>{query=e.target.value.trim();render();});
render();
if(location.hash){
  const el=document.getElementById("card-"+location.hash.slice(1));
  if(el){el.classList.add("open");el.scrollIntoView();}
}
</script>
</body>
</html>
"""

if __name__ == "__main__":
    main()
