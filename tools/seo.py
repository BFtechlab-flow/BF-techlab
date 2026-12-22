"""Applies SEO tags to index.html and regenerates the Italian page it/index.html.
Run from the repo root after editing index.html: python3 tools/seo.py"""
import json, re, pathlib

SITE = "https://bftechlab.com/"
META = {
 "en": dict(url=SITE, loc="en_US", alt="it_IT",
   t="AI Automation & Web Design Studio | BF Tech Lab",
   d="BF Tech Lab builds AI agents, workflow automation and websites for small businesses in Italy and the United States. Independent, project-based studio."),
 "it": dict(url=SITE + "it/", loc="it_IT", alt="en_US",
   t="Automazioni AI e siti web a Bergamo | BF Tech Lab",
   d="Siti web, automazioni e agenti AI su misura per PMI. BF Tech Lab è uno studio indipendente di Bergamo che lavora a progetto in Italia e negli USA."),
}

def head_block(lang):
    m = META[lang]
    ld = {"@context": "https://schema.org", "@type": "ProfessionalService", "@id": SITE + "#studio",
          "name": "BF Tech Lab", "url": m["url"], "email": "info@bftechlab.com", "telephone": "+393756207447", "description": m["d"],
          "image": SITE + "og-image.png",
          "address": {"@type": "PostalAddress", "addressLocality": "Bergamo", "addressCountry": "IT"},
          "areaServed": [{"@type": "Country", "name": "Italy"}, {"@type": "Country", "name": "United States"}],
          "knowsLanguage": ["it", "en"],
          "knowsAbout": ["AI agents", "Workflow automation", "Web design", "Web development"]}
    return ("<!--seo-->"
      f'<meta name="description" content="{m["d"].replace("&", "&amp;")}"/>'
      f'<link rel="alternate" hreflang="en" href="{SITE}"/>'
      f'<link rel="alternate" hreflang="it" href="{SITE}it/"/>'
      f'<link rel="alternate" hreflang="x-default" href="{SITE}"/>'
      f'<script type="application/ld+json">{json.dumps(ld, ensure_ascii=False)}</script>'
      "<!--/seo-->")

def apply_head(s, lang):
    m = META[lang]; t = m["t"].replace("&", "&amp;"); d = m["d"].replace("&", "&amp;")
    s = re.sub(r"<!--seo-->.*?<!--/seo-->", "", s, flags=re.S)
    # drop the older, duplicate tags outside the SEO block
    s = re.sub(r'<script type="application/ld\+json">.*?</script>', "", s, flags=re.S)
    s = re.sub(r'<meta content="[^"]*" name="description"/>', "", s)
    s = re.sub(r"<title>.*?</title>", lambda _: f"<title>{t}</title>" + head_block(lang), s, count=1, flags=re.S)
    s = re.sub(r'<link rel="canonical" href="[^"]*"/>', f'<link rel="canonical" href="{m["url"]}"/>', s, count=1)
    for prop, val in (("og:title", t), ("og:description", d), ("og:url", m["url"]),
                      ("og:locale", m["loc"]), ("og:locale:alternate", m["alt"])):
        s = re.sub(rf'(<meta property="{prop}" content=")[^"]*(")', lambda x: x[1] + val + x[2], s, count=1)
    return re.sub(r'<html lang="\w+"', f'<html lang="{lang}"', s, count=1)

def italian_body(s):
    head, body = s.split("<body", 1)
    body = re.sub(r'(<(\w+)\b[^<>]*\bdata-it="([^"]*)"[^<>]*>)([^<]*)(</\2>)',
                  lambda m: m[1] + m[3] + m[5], body)
    body = re.sub(r'(data-placeholder-it="([^"]*)"[^<>]*? placeholder=")[^"]*(")',
                  lambda m: m[1] + m[2] + m[3], body)
    return head + "<body" + body

root = pathlib.Path(__file__).resolve().parent.parent
src = (root / "index.html").read_text(encoding="utf-8")

# Language order: ?lang= in the URL, then the /it/ path, then the saved choice, then the browser.
if "/it/ path" not in src:
    src, n = re.subn(r"(if\(q==='it'\|\|q==='en'\)return q\}catch\(_\)\{\})",
      lambda m: m[1] + "\n  if(/\\/it\\/(index\\.html)?$/.test(location.pathname))return 'it'; // /it/ path", src, count=1)
    assert n == 1
# Titles and descriptions used by the language switch must match the static ones.
for lang, m in META.items():
    src, n = re.subn(rf" {lang}:\{{t:'[^']*',d:'[^']*'",
                     lambda _: f" {lang}:{{t:{json.dumps(m['t'])},d:{json.dumps(m['d'], ensure_ascii=False)}", src, count=1)
    if n == 0:
        src = re.sub(rf' {lang}:\{{t:"[^"]*",d:"[^"]*"',
                     lambda _: f" {lang}:{{t:{json.dumps(m['t'])},d:{json.dumps(m['d'], ensure_ascii=False)}", src, count=1)
src = src.replace('data-en="AI ENGINEERING / AUTOMATION SYSTEMS" data-it="INGEGNERIA AI / SISTEMI AUTOMATIZZATI">AI ENGINEERING / AUTOMATION SYSTEMS<',
                  'data-en="AI AUTOMATION &amp; WEB DEVELOPMENT" data-it="AUTOMAZIONI AI E SITI WEB">AI AUTOMATION &amp; WEB DEVELOPMENT<')
src = apply_head(src, "en")
(root / "index.html").write_text(src, encoding="utf-8")
(root / "it").mkdir(exist_ok=True)
(root / "it" / "index.html").write_text(italian_body(apply_head(src, "it")), encoding="utf-8")

alts = "".join(f'<xhtml:link rel="alternate" hreflang="{h}" href="{u}"/>'
               for h, u in (("en", SITE), ("it", SITE + "it/"), ("x-default", SITE)))
(root / "sitemap.xml").write_text('<?xml version="1.0" encoding="UTF-8"?>\n'
  '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" xmlns:xhtml="http://www.w3.org/1999/xhtml">'
  + "".join(f"<url><loc>{u}</loc>{alts}</url>" for u in (SITE, SITE + "it/")) + "</urlset>\n", encoding="utf-8")
