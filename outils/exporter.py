"""Exporte les pages du canevas (.dc.html) en site statique autonome.

Usage : python3 -I exporter.py <dossier project/> <newids.txt> <dossier contenant assets/> <morphdom.min.js> <sortie>
"""
import os, re, shutil, sys
import hashlib as _h
def _v(n):
    return _h.sha1(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), n), 'rb').read()).hexdigest()[:8]
VERSION_RUNTIME = _v("dc-runtime.js")
VERSION_ENVOI = _v("envoi.js")

project, newids, base, morphdom, sortie = sys.argv[1:6]
ici = os.path.dirname(os.path.abspath(__file__))

PAGES = {
    "Main": "index.html", "Programme": "programme.html", "Acces": "acces.html",
    "Hebergements": "hebergements.html", "Liste": "liste.html",
    "Contact": "contact.html", "Repondre": "repondre.html",
}

blobs = {}
for ligne in open(newids, encoding="utf-8"):
    if ligne.strip():
        chemin, ident = ligne.split()
        blobs[ident] = chemin

utilises = set()

def reecrire(t):
    def blob(m):
        chemin = blobs[m.group(1)]
        utilises.add(chemin)
        return chemin
    t = re.sub(r"/_blob/([0-9a-f]{32})", blob, t)
    t = re.sub(r'href="(\w+)\.dc\.html', lambda m: 'href="' + PAGES.get(m.group(1), "index.html"), t)
    return t

if os.path.exists(sortie):
    shutil.rmtree(sortie)
os.makedirs(sortie)

for stem, cible in PAGES.items():
    src = open(os.path.join(project, stem + ".dc.html"), encoding="utf-8").read()
    tete = re.search(r"<head>(.*?)</head>", src, re.S).group(1)
    tete = tete.replace('<script src="./support.js"></script>\n', "").replace('<script src="./support.js"></script>', "")
    corps = re.search(r"<x-dc>(.*)</x-dc>", src, re.S).group(1)
    helmet = re.search(r"<helmet>(.*?)</helmet>", corps, re.S)
    corps = corps[:helmet.start()] + corps[helmet.end():]
    logique = re.search(r'<script type="text/x-dc" data-dc-script[^>]*>(.*?)</script>', src, re.S).group(1)
    html = (
        '<!doctype html>\n<html lang="fr">\n<head>' + tete + helmet.group(1)
        + '<link rel="icon" href="assets/monogramme.webp">\n'
        + '</head>\n<body>\n<div id="dc-root"></div>\n<template id="dc-tpl">' + corps + '</template>\n'
        + '<script src="morphdom.min.js"></script>\n<script src="dc-runtime.js?v=' + VERSION_RUNTIME + '"></script>\n<script src="envoi.js?v=' + VERSION_ENVOI + '"></script>\n'
        + "<script>" + logique + "DC.demarrer(Component);\n</script>\n</body>\n</html>\n"
    )
    open(os.path.join(sortie, cible), "w", encoding="utf-8").write(reecrire(html))

css = open(os.path.join(project, "site.css"), encoding="utf-8").read()
open(os.path.join(sortie, "site.css"), "w", encoding="utf-8").write(reecrire(css))

for chemin in sorted(utilises | {"assets/monogramme.webp"}):
    dest = os.path.join(sortie, chemin)
    os.makedirs(os.path.dirname(dest), exist_ok=True)
    shutil.copyfile(os.path.join(base, chemin), dest)
shutil.copyfile(os.path.join(ici, "dc-runtime.js"), os.path.join(sortie, "dc-runtime.js"))
shutil.copyfile(morphdom, os.path.join(sortie, "morphdom.min.js"))
shutil.copyfile(os.path.join(ici, "envoi.js"), os.path.join(sortie, "envoi.js"))
open(os.path.join(sortie, "robots.txt"), "w").write("User-agent: *\nDisallow: /\n")
open(os.path.join(sortie, ".nojekyll"), "w").write("")
print(len(PAGES), "pages,", len(utilises), "images")
