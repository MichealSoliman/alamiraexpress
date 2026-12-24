# -*- coding: utf-8 -*-
"""تحسين ترتيب صفحات الأحياء (ديسمبر 2026، من بيانات Search Console).
يطبق على كل صفحات areas/*/ (المولّدة والمكتوبة يدوياً) — آمن للتكرار:
  1) العنوان بصيغة البحث نفسها: «نقل عفش حي X بجدة – ... | الأميرة إكسبريس».
  2) فقرة «الأحياء القريبة» تصبح روابط بنص «نقل عفش حي X».
  3) روابط من الصفحات التي تنافس حياً آخر إلى صفحة ذلك الحي.
  4) حذف الأسماء المكررة (نص بلا رابط) من قوائم الأحياء في الرئيسية.
التشغيل بعد gen.py و expand.py:  python _seo/areas_seo.py"""
import glob, html, json, os, re, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.chdir(ROOT)
BRAND = " | الأميرة إكسبريس"
ARROW = '<span aria-hidden="true" class="text-slate-400">←</span>'
# الصفحة التي يُظهرها جوجل خطأً ← الحي الذي يجب أن تحيل إليه
CONFUSED = {
    "al-zahra": ["al-hamra"], "al-sharafiyah": ["mushrifah"], "al-rawdah": ["al-ruwais"],
    "obhur-al-shamaliyah": ["obhur-al-janubiyah"], "al-naseem": ["al-naeem"], "al-naeem": ["al-naseem"],
    "al-aziziyah": ["al-sharafiyah"], "al-faisaliyah": ["al-asalah"], "al-samer": ["umm-al-salam"],
    "al-jamiah": ["prince-fawaz"],
}


def rd(f): return open(f, encoding="utf-8", newline="").read()
def wr(f, s): open(f, "w", encoding="utf-8", newline="").write(s)
def norm(t): return re.sub("[أإآ]", "ا", t).replace("ة", "ه").replace("ى", "ي")


pages = {}
for f in sorted(glob.glob("areas/*/index.html")):
    slug = f.replace(os.sep, "/").split("/")[1]
    s = rd(f)
    h1 = re.sub(r"<[^>]+>", "", re.search(r"<h1[^>]*>(.*?)</h1>", s, re.S).group(1)).strip()
    m = re.match(r"نقل عفش (?:حي )?(.+?) بجدة$", h1)
    if m:
        pages[slug] = m.group(1)
by_name = {norm(n): slug for slug, n in pages.items()}


def link(slug):
    return f'<a href="/areas/{slug}/">نقل عفش حي {pages[slug]}</a>'


changed = 0
for slug, name in pages.items():
    f = f"areas/{slug}/index.html"
    s = o = rd(f)
    # 1) العنوان
    t = html.unescape(re.search(r"<title>(.*?)</title>", s).group(1))
    tail = t.replace(BRAND, "").split("–", 1)[1].strip() if "–" in t else ""
    head = f"نقل عفش حي {name} بجدة"
    new_t = f"{head} – {tail}{BRAND}" if tail and len(f"{head} – {tail}{BRAND}") <= 64 else f"{head}{BRAND}"
    s = s.replace(f"<title>{t}</title>", f"<title>{new_t}</title>")
    s = re.sub(r'(<meta property="og:title" content=")[^"]*(")', lambda m: m.group(1) + new_t + m.group(2), s, count=1)
    s = re.sub(r'("@type": "Service",\s*"name": ")نقل عفش (?:حي )?' + re.escape(name) + r' (?:ب)?جدة(")',
               lambda m: m.group(1) + head + m.group(2), s, count=1)
    # 2) فقرة الأحياء القريبة
    def near(m):
        items = [x.strip(" .،") for x in re.split(r"،\s*(?:و)?", re.sub(r"^و", "", m.group(2)))]
        items = [re.sub(r"^و(?=ال)", "", x) for x in items if x]
        out = [link(by_name[norm(x)]) if norm(x) in by_name and by_name[norm(x)] != slug else x for x in items]
        return f"{m.group(1)}{'، و'.join(out)}.</p>"
    s = re.sub(r"(<p>ونخدم كذلك الأحياء القريبة من [^،<]+،? (?:في [^،<]+، )?مثل )([^<]*?)\.?</p>", near, s, count=1)
    # 3) روابط الأحياء التي تنافسها هذه الصفحة
    for target in CONFUSED.get(slug, []):
        if target in pages and f'href="/areas/{target}/" class="route-card' not in s:
            m = re.search(r'<aside[^>]*>\s*<div[^>]*>\s*<h2[^>]*>[^<]*</h2>\s*<ul class="grid gap-3[^"]*">', s)
            if m:
                s = s[:m.end()] + f'\n          <li><a href="/areas/{target}/" class="route-card min-h-[52px] text-[15px]">نقل عفش حي {pages[target]}{ARROW}</a></li>' + s[m.end():]
    if s != o:
        wr(f, s); changed += 1

# 3b) رابط «نقل شقق بجدة» في آخر قائمة خدمات كل حي
for slug in pages:
    f = f"areas/{slug}/index.html"; s = rd(f)
    if "/services/apartment-moving/" in s:
        continue
    h = s.find("<h2>خدمات نقل العفش والأثاث في حي")
    if h == -1:
        continue
    e = s.find("</ul>", h)
    nl = "\r\n" if "\r\n" in s else "\n"
    line_start = s.rfind("\n", h, e) + 1
    ind = s[line_start:e]
    li = '  <li><a href="/services/apartment-moving/">نقل شقق بجدة</a> من الاستوديو إلى الشقة العائلية.</li>' + nl + ind
    s = s[:e] + li + s[e:]
    wr(f, s); changed += 1

# 4) الرئيسية: حذف الأسماء المكررة بلا رابط داخل قوائم الأحياء
f = "index.html"
s = o = rd(f)
linked = {norm(n) for n in re.findall(r'<li><a href="/areas/[^"]+/">([^<]+)</a></li>', s)}
def dedupe(m):
    seen = set()
    def li(mm):
        txt = norm(mm.group(1))
        if txt in linked or txt in seen:
            return ""
        seen.add(txt); return mm.group(0)
    return re.sub(r"\s*<li>([^<]+)</li>", li, m.group(0))
s = re.sub(r'<ul class="area-list">.*?</ul>', dedupe, s, flags=re.S)
if s != o:
    wr(f, s); changed += 1
print("area pages:", len(pages), "| files changed:", changed)
