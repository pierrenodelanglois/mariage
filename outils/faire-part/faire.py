# Génère le faire-part en deux versions à partir d'un seul gabarit :
#   - FairePart.dc.html pour le canevas Claude Design (images en /_blob/…)
#   - impression.html pour le PDF imprimeur (images locales)
import sys, os
ici = os.path.dirname(os.path.abspath(__file__))
projet, assets = sys.argv[1], sys.argv[2]

IMAGES = {
    'fougere': ('b93af4bd277fd0fe39db378c05cb2688', 'vignettes/fougere-droite.webp'),
    'maison': ('b1caf97db8566d5413440906c3dfbcec', 'venue-peinture-papier-2.webp'),
    'rhune': ('562caa573f0e1ffae892d0d0b7695f3e', 'illu-rhune.webp'),
    'monogramme': ('011744be6704867ef711321ba621fd94', 'monogramme.webp'),
}
QR = open(os.path.join(ici, '..', 'qr.svg')).read()

STYLE = '''
.fp { --carte: #FFFEFA; --vert: #2F4A39; --encre: #22302A; --doux: #4B5A51; color: var(--encre); }
.fp * { box-sizing: border-box; }
.planche { display: flex; width: 280mm; height: 140mm; background: var(--carte); position: relative; }
.volet { position: relative; width: 140mm; height: 140mm; overflow: hidden; }
.fp img { display: block; mix-blend-mode: multiply; }

/* couverture */
.couv-noms { position: absolute; top: 25mm; left: 0; right: 0; margin: 0; text-align: center; font: 400 26pt/1 "Gloock", Georgia, serif; color: var(--vert); letter-spacing: .005em; }
.couv-fougere { position: absolute; left: 50%; top: 45mm; width: 36mm; height: auto; transform: translateX(-50%) rotate(-12deg); }
.couv-date { position: absolute; bottom: 24mm; left: 0; right: 0; margin: 0; text-align: center; font: 400 13pt/1 "Alegreya Sans", sans-serif; letter-spacing: .03em; }

/* dos */
.dos-rhune { position: absolute; right: 8mm; bottom: 6mm; width: 112mm; height: auto; opacity: .22;
  -webkit-mask-image: radial-gradient(ellipse 58% 62% at 50% 55%, #000 55%, transparent 100%);
          mask-image: radial-gradient(ellipse 58% 62% at 50% 55%, #000 55%, transparent 100%); }
.dos-adresse { position: absolute; left: 13mm; top: 70mm; margin: 0; transform-origin: 0 0; transform: rotate(-90deg) translate(-50%, -100%); white-space: nowrap; text-align: center; font: 400 8.5pt/1.4 "Alegreya Sans", sans-serif; color: var(--doux); }
.dos-adresse strong { display: block; font: 400 11pt/1.3 "Gloock", Georgia, serif; color: var(--vert); }

/* intérieur gauche */
.int-maison { position: absolute; left: 50%; top: 50%; width: 76mm; height: auto; transform: translate(-50%, -50%);
  -webkit-mask-image: radial-gradient(ellipse 62% 60% at 50% 50%, #000 62%, transparent 100%);
          mask-image: radial-gradient(ellipse 62% 60% at 50% 50%, #000 62%, transparent 100%); }

/* intérieur droit */
.texte { position: absolute; inset: 15mm 11mm 13mm; display: flex; flex-direction: column; text-align: center; font: 400 9.4pt/1.55 "Alegreya Sans", sans-serif; }
.texte p { margin: 0; }
.parents { display: flex; justify-content: space-between; gap: 6mm; font-size: 8.8pt; }
.parents p { flex: 1; }
.parents p:first-child { text-align: left; } .parents p:last-child { text-align: right; }
.texte .milieu { margin: auto 0; }
.texte .int-noms { margin: 6mm 0 6mm; font: 400 21pt/1 "Gloock", Georgia, serif; color: var(--vert); }
.adresses { margin-top: auto; display: flex; justify-content: space-between; gap: 6mm; font-size: 7.8pt; line-height: 1.4; color: var(--doux); }
.adresses p:first-child { text-align: left; } .adresses p:last-child { text-align: right; }

/* carton */
.carton { position: relative; width: 130mm; height: 90mm; background: var(--carte); display: flex; flex-direction: column; align-items: center; text-align: center; padding: 9mm 12mm 8mm; font: 400 9.4pt/1.5 "Alegreya Sans", sans-serif; }
.carton p { margin: 0; }
.carton-mono { width: 15mm; height: auto; }
.carton-noms { margin: 3mm 0 2.5mm !important; font: 400 15pt/1 "Gloock", Georgia, serif; color: var(--vert); }
.carton-pied { margin-top: auto !important; display: flex; align-items: center; gap: 4mm; text-align: left; font-size: 8pt; line-height: 1.4; color: var(--doux); }
.carton-pied .qr { width: 15mm; height: 15mm; color: var(--encre); flex: none; }
'''

def corps(src):
    return f'''
<div class="fp">
  <section class="feuille" aria-label="Extérieur du livret : dos et couverture">
    <div class="planche">
      <div class="volet">
        <img class="dos-rhune" src="{src('rhune')}" alt="" width="1600" height="664">
        <p class="dos-adresse"><strong>Marine et Pierre</strong>[Adresse des mariés] · [Code postal Ville]</p>
      </div>
      <div class="volet">
        <p class="couv-noms">Marine et Pierre</p>
        <img class="couv-fougere" src="{src('fougere')}" alt="Une fougère à l’aquarelle" width="505" height="615">
        <p class="couv-date">12 juin 2027</p>
      </div>
    </div>
  </section>

  <section class="feuille" aria-label="Intérieur du livret">
    <div class="planche">
      <div class="volet">
        <img class="int-maison" src="{src('maison')}" alt="La ferme du domaine Au milieu des fougères, à l’aquarelle" width="1000" height="1500">
      </div>
      <div class="volet">
        <div class="texte">
          <div class="parents">
            <p>Monsieur et Madame [Prénom Nom]</p>
            <p>Monsieur et Madame [Prénom Nom]</p>
          </div>
          <div class="milieu">
            <p>ont la joie de vous faire part du mariage de leurs enfants</p>
            <p class="int-noms">Marine et Pierre</p>
            <p>et vous prient d’assister ou de vous unir d’intention<br>à la bénédiction nuptiale qui sera célébrée<br>le samedi 12 juin 2027 à 15&nbsp;h<br>en l’église Saint-Nicolas de Guéthary.</p>
          </div>
          <div class="adresses">
            <p>[Adresse]<br>[Code postal Ville]</p>
            <p>[Adresse]<br>[Code postal Ville]</p>
          </div>
        </div>
      </div>
    </div>
  </section>

  <section class="feuille feuille--carton" aria-label="Carton d’invitation à glisser dans le livret">
    <div class="carton">
      <img class="carton-mono" src="{src('monogramme')}" alt="" width="664" height="583">
      <p class="carton-noms">Marine et Pierre</p>
      <p>seront heureux de vous accueillir<br>pour le vin d’honneur, le dîner et le bal,<br>à partir de 17&nbsp;h&nbsp;30,<br>au domaine Au milieu des fougères, à Sare.</p>
      <div class="carton-pied">
        {QR}
        <p>Réponse souhaitée avant le 15 mars 2027<br>sur pierrenodelanglois.github.io/mariage</p>
      </div>
    </div>
  </section>
</div>'''

# --- version canevas
canevas_style = STYLE + '''
body { margin: 0; }
.fp-page { min-height: 100vh; background: #EDEBE4; padding: 64px 72px 96px; font-family: "Alegreya Sans", sans-serif; }
.fp-titre { font: 400 2.4rem/1.1 "Gloock", Georgia, serif; color: #22302A; margin: 0; }
.fp-intro { margin: 12px 0 0; max-width: 70ch; color: #4B5A51; font-size: 1.05rem; line-height: 1.5; }
.fp .feuille { margin-top: 56px; }
.fp .feuille::before { content: attr(aria-label); display: block; margin-bottom: 14px; color: #4B5A51; font-size: 1rem; }
.fp .planche, .fp .carton { box-shadow: 0 1px 2px rgba(34,48,42,.1), 0 30px 60px -36px rgba(34,48,42,.5); }
.fp .planche::after { content: ""; position: absolute; left: 140mm; top: 0; bottom: 0; border-left: 1px dashed rgba(34,48,42,.18); }
'''
dc = f'''<!doctype html>
<html lang="fr">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="robots" content="noindex">
<title>Faire-part — Marine &amp; Pierre</title>
<script src="./support.js"></script>
</head>
<body>
<x-dc>
<helmet>
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Alegreya+Sans:ital,wght@0,400;0,500;1,400&amp;family=Gloock&amp;display=swap">
<style>{canevas_style}</style>
</helmet>
<div class="fp-page">
  <h1 class="fp-titre">Faire-part</h1>
  <p class="fp-intro">Livret carré de 14 × 14 cm plié en deux, à taille réelle, et un carton d’invitation de 13 × 9 cm glissé à l’intérieur. Les crochets sont à remplacer par les noms et adresses. Le pointillé marque le pli.</p>
{corps(lambda k: '/_blob/' + IMAGES[k][0])}
</div>
</x-dc>
<script type="text/x-dc" data-dc-script data-props='{{"$preview":{{"width":1440,"height":2200}}}}'>
class Component extends DCLogic {{
  renderVals() {{ return {{}}; }}
}}
</script>
</body>
</html>
'''
open(os.path.join(projet, 'FairePart.dc.html'), 'w').write(dc)

# --- version impression
imp = f'''<!doctype html>
<html lang="fr"><head><meta charset="utf-8"><title>Faire-part Marine et Pierre</title>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Alegreya+Sans:ital,wght@0,400;0,500;1,400&amp;family=Gloock&amp;display=swap">
<style>
@page {{ size: 280mm 140mm; margin: 0; }}
@page carton {{ size: 130mm 90mm; margin: 0; }}
html, body {{ margin: 0; }}
{STYLE}
.feuille {{ break-after: page; }}
.feuille--carton {{ page: carton; break-after: auto; }}
</style></head><body>
{corps(lambda k: 'file://' + os.path.join(assets, IMAGES[k][1]))}
</body></html>'''
open(os.path.join(ici, 'impression.html'), 'w').write(imp)
print('ok')
