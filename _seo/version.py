# -*- coding: utf-8 -*-
"""يضيف رقم نسخة (?v=) لملفات CSS و JS في كل الصفحات حسب محتواها.
الملفات محفوظة سنة كاملة في متصفح الزائر، وبدون الرقم لا يرى التعديلات.
شغّله بعد أي تعديل في assets/css أو assets/js:  python _seo/version.py"""
import glob, hashlib, os, re
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.chdir(ROOT)


def ver(path):
    data = open(path, "rb").read().replace(b"\r\n", b"\n")   # نفس الرقم على ويندوز والسيرفر
    return hashlib.md5(data).hexdigest()[:8]


files = ["assets/css/style.css"] + [f.replace(os.sep, "/") for f in glob.glob("assets/js/*.js")]
V = {f: ver(f) for f in files}
n = 0
for f in glob.glob("**/*.html", recursive=True):
    s = o = open(f, encoding="utf-8").read()
    for p, v in V.items():
        o = re.sub(r'"/' + re.escape(p) + r'(\?v=[0-9a-f]+)?"', f'"/{p}?v={v}"', o)
    if o != s:
        open(f, "w", encoding="utf-8", newline="\n").write(o); n += 1
print("versioned pages:", n)
