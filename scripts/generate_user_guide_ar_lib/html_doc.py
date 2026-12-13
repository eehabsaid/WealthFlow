def build(toc_html: str, body_html: str, today: str) -> str:
    return f"""<!DOCTYPE html>
<html lang="ar" dir="rtl">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>دليل مستخدم ويث فلو</title>
<meta name="description" content="دليل المستخدم الكامل لمنصة ويث فلو المالية الشخصية.">
<style>
/* ── Reset & tokens ─────────────────────────────────────────────────────── */
*,*::before,*::after{{box-sizing:border-box;margin:0;padding:0}}
:root{{
  --bg:#f8f9fa;--bg-card:#fff;--text:#212529;--text-muted:#6c757d;
  --accent:#0d6efd;--accent-light:#cfe2ff;--border:#dee2e6;
  --sidebar-w:280px;--radius:8px;
  --sysadmin-bg:#fff3cd;--sysadmin-border:#ffc107;--sysadmin-text:#664d03;
}}
@media(prefers-color-scheme:dark){{
  :root{{
    --bg:#121212;--bg-card:#1e1e1e;--text:#e0e0e0;--text-muted:#9e9e9e;
    --accent:#4dabf7;--accent-light:#1a3a5c;--border:#333;
    --sysadmin-bg:#332b00;--sysadmin-border:#665200;--sysadmin-text:#ffc107;
  }}
}}
html{{scroll-behavior:smooth;scroll-padding-top:1rem}}
body{{font-family:"Segoe UI",Tahoma,"Noto Kufi Arabic","Noto Sans Arabic",system-ui,sans-serif;
  background:var(--bg);color:var(--text);line-height:1.8;font-size:15px}}

/* ── Skip link ──────────────────────────────────────────────────────────── */
.skip-link{{position:absolute;top:-100%;right:0;background:var(--accent);color:#fff;
  padding:.5rem 1rem;z-index:9999;border-radius:0 0 var(--radius) 0;
  text-decoration:none;font-weight:600}}
.skip-link:focus{{top:0}}

/* ── Layout ─────────────────────────────────────────────────────────────── */
.layout{{display:flex;min-height:100vh}}
.toc-rail{{
  position:sticky;top:0;width:var(--sidebar-w);height:100vh;overflow-y:auto;
  background:var(--bg-card);border-left:1px solid var(--border);
  padding:1rem .75rem;flex-shrink:0;
}}
.toc-rail h2{{font-size:.85rem;text-transform:uppercase;letter-spacing:.05em;
  color:var(--text-muted);margin-bottom:.75rem}}
.toc-rail ul{{list-style:none}}
.toc-rail li{{margin:.15rem 0}}
.toc-rail a{{
  display:block;padding:.3rem .5rem;border-radius:var(--radius);
  color:var(--text);text-decoration:none;font-size:.85rem;
  transition:background .15s,color .15s;
}}
.toc-rail a:hover,.toc-rail a:focus{{background:var(--accent-light);color:var(--accent);outline:none}}
.toc-rail a.active{{background:var(--accent);color:#fff;font-weight:600}}
.toc-l2 a{{padding-right:1.25rem;font-size:.82rem}}
.toc-l3 a{{padding-right:2rem;font-size:.8rem}}
.sysadmin-badge{{font-size:.75rem;margin-right:.25rem}}

main{{flex:1;padding:2rem 2.5rem;max-width:860px;min-width:0}}

/* ── Mobile TOC toggle ──────────────────────────────────────────────────── */
.toc-toggle{{
  display:none;position:fixed;top:.75rem;right:.75rem;z-index:1000;
  background:var(--accent);color:#fff;border:none;border-radius:var(--radius);
  padding:.5rem .75rem;font-size:1rem;cursor:pointer;
}}
@media(max-width:768px){{
  .toc-toggle{{display:block}}
  .toc-rail{{
    position:fixed;right:0;top:0;transform:translateX(100%);
    transition:transform .25s ease;z-index:999;width:260px;
    box-shadow:-2px 0 12px rgba(0,0,0,.15);
  }}
  .toc-rail.open{{transform:translateX(0)}}
  main{{padding:4rem 1rem 2rem}}
}}

/* ── Sections ───────────────────────────────────────────────────────────── */
.guide-section{{margin-bottom:2.5rem;padding-bottom:1.5rem;border-bottom:1px solid var(--border)}}
.guide-section:last-child{{border-bottom:none}}
.section-heading{{margin-bottom:.75rem;line-height:1.4}}
h1.section-heading{{font-size:1.6rem}}
h2.section-heading{{font-size:1.3rem}}
h3.section-heading{{font-size:1.1rem}}
.sec-num{{
  display:inline-block;min-width:2rem;text-align:center;
  background:var(--accent-light);color:var(--accent);
  border-radius:var(--radius);padding:.1rem .4rem;
  font-size:.85em;margin-left:.5rem;font-weight:700;
}}
.purpose{{color:var(--text);margin-bottom:.75rem}}
.steps{{padding-right:1.75rem;margin:.5rem 0;list-style:decimal}}
.steps li{{margin:.35rem 0}}
.notes{{padding-right:1.75rem;margin:.5rem 0;list-style:disc}}
.notes li{{margin:.35rem 0;color:var(--text-muted)}}
.sysadmin-warning{{
  background:var(--sysadmin-bg);border:1px solid var(--sysadmin-border);
  color:var(--sysadmin-text);padding:.5rem .75rem;border-radius:var(--radius);
  margin-bottom:.75rem;font-size:.9rem;
}}

/* ── Print ──────────────────────────────────────────────────────────────── */
@media print{{
  .toc-rail,.toc-toggle,.skip-link{{display:none!important}}
  main{{max-width:100%;padding:0}}
  .guide-section{{break-inside:avoid;page-break-inside:avoid}}
  body{{background:#fff;color:#000;font-size:12pt}}
}}
</style>
</head>
<body>
<a href="#main-content" class="skip-link">تخطَّ إلى المحتوى الرئيسي</a>
<button class="toc-toggle" id="tocToggle" aria-label="تبديل فهرس المحتويات" aria-expanded="false">☰</button>
<div class="layout">
<nav class="toc-rail" id="tocRail" aria-label="فهرس المحتويات">
  <h2>المحتويات</h2>
  <ul>
{toc_html}
  </ul>
</nav>
<main id="main-content" role="main">
<header>
  <h1>دليل مستخدم ويث فلو</h1>
  <p style="color:var(--text-muted);margin-bottom:1.5rem">أُنشئ في {today} · منصة مالية شخصية مملوكة لمستخدم واحد</p>
</header>
{body_html}
</main>
</div>
<script>
// ── Mobile TOC toggle ──────────────────────────────────────────────────────
(function(){{
  var btn=document.getElementById("tocToggle"),rail=document.getElementById("tocRail");
  btn.addEventListener("click",function(){{
    var open=rail.classList.toggle("open");
    btn.setAttribute("aria-expanded",open?"true":"false");
  }});
  rail.querySelectorAll("a").forEach(function(a){{
    a.addEventListener("click",function(){{
      if(window.innerWidth<=768){{rail.classList.remove("open");btn.setAttribute("aria-expanded","false");}}
    }});
  }});
}})();

// ── Active-section highlighting (IntersectionObserver) ─────────────────────
(function(){{
  var links=document.querySelectorAll(".toc-rail a[data-target]");
  var map={{}};
  links.forEach(function(a){{map[a.getAttribute("data-target")]=a;}});
  var sections=document.querySelectorAll(".guide-section");
  if(!("IntersectionObserver" in window))return;
  var visible=new Map();
  var obs=new IntersectionObserver(function(entries){{
    entries.forEach(function(e){{
      if(e.isIntersecting)visible.set(e.target.id,e.target);
      else visible.delete(e.target.id);
    }});
    var top=null;
    visible.forEach(function(sec){{
      if(!top||sec.getBoundingClientRect().top<top.getBoundingClientRect().top)top=sec;
    }});
    links.forEach(function(a){{a.classList.remove("active");}});
    if(top&&map[top.id]){{
      map[top.id].classList.add("active");
      map[top.id].scrollIntoView({{block:"nearest"}});
    }}
  }},{{rootMargin:"0px 0px -60% 0px",threshold:0}});
  sections.forEach(function(s){{obs.observe(s);}});
}})();
</script>
</body>
</html>"""
