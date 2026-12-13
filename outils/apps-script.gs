// Réception des réponses du site du mariage de Marine et Pierre.
// À coller dans le Google Sheet « Réponses des invités » : Extensions > Apps Script.

const REPONDRE_A = 'marine.pierrenl@gmail.com';
// Qui reçoit un e-mail à chaque nouvelle réponse (plusieurs adresses : séparez-les par des virgules).
const NOTIFIER = 'marine.pierrenl@gmail.com';

function doPost(e) {
  const verrou = LockService.getScriptLock();
  verrou.waitLock(20000);
  try {
    const d = JSON.parse(e.postData.contents);
    const classeur = SpreadsheetApp.getActiveSpreadsheet();
    const maintenant = new Date();
    const email = texte(d.email).toLowerCase();

    if (d.type === 'presence') {
      const vient = d.venue === 'oui';
      remplacer(classeur.getSheetByName('Présence'), email, [[
        maintenant, texte(d.nom), email, vient ? 'Oui' : 'Non',
        vient ? ouiNon(d.ceremonie) : '', vient ? ouiNon(d.vin) : '', vient ? ouiNon(d.diner) : '',
        vient ? Number(d.personnes) || 1 : 0, texte(d.mot)
      ]]);
      envoyerCopie(d, email, vient);
    } else if (d.type === 'repas') {
      const lignes = (d.convives || []).map(function (c) {
        return [maintenant, texte(d.nom), email, texte(c.nom), texte(c.allergies)];
      });
      remplacer(classeur.getSheetByName('Repas'), email, lignes);
      notifier(classeur, d, email);
    } else if (d.type === 'vendredi') {
      const libelles = { oui: 'Oui, dès vendredi', non: 'Non, samedi seulement', peut: 'Pas encore sûr' };
      const choix = d.choix || {};
      remplacer(classeur.getSheetByName('Vendredi'), email, [[
        maintenant, texte(d.nom), email, libelles[d.present] || texte(d.present),
        ouiNon(choix.venta), ouiNon(choix.plage), ouiNon(choix.repos), Number(d.nb) || 1
      ]]);
    } else {
      throw new Error('Type de réponse inconnu');
    }
    return json({ ok: true });
  } catch (err) {
    return json({ ok: false, erreur: String(err) });
  } finally {
    verrou.releaseLock();
  }
}

// Une réponse modifiée remplace les lignes déjà envoyées avec la même adresse e-mail.
function remplacer(feuille, email, lignes) {
  if (email) {
    const derniere = feuille.getLastRow();
    if (derniere > 1) {
      const adresses = feuille.getRange(2, 3, derniere - 1, 1).getValues();
      for (let i = adresses.length - 1; i >= 0; i--) {
        if (String(adresses[i][0]).toLowerCase() === email) feuille.deleteRow(i + 2);
      }
    }
  }
  if (lignes.length) {
    feuille.getRange(feuille.getLastRow() + 1, 1, lignes.length, lignes[0].length).setValues(lignes);
  }
}

function envoyerCopie(d, email, vient) {
  if (!email) return;
  const moments = [];
  if (d.ceremonie) moments.push('la cérémonie à Guéthary');
  if (d.vin) moments.push('le vin d’honneur');
  if (d.diner) moments.push('le dîner et le bal');
  const corps = vient
    ? 'Bonjour ' + texte(d.nom) + ',\n\nNous avons bien reçu votre réponse : vous serez ' + (Number(d.personnes) || 1)
      + ' le 12 juin 2027' + (moments.length ? ', pour ' + moments.join(', ') : '') + '.\n\n'
      + (d.mot ? 'Votre mot : « ' + texte(d.mot) + ' »\n\n' : '')
      + 'Pour changer quelque chose, renvoyez simplement le formulaire du site avec la même adresse e-mail.\n\nÀ très vite,\nMarine et Pierre'
    : 'Bonjour ' + texte(d.nom) + ',\n\nNous avons bien reçu votre réponse. Vous allez nous manquer, nous penserons à vous le 12 juin.\n\n'
      + (d.mot ? 'Votre mot : « ' + texte(d.mot) + ' »\n\n' : '')
      + 'Marine et Pierre';
  MailApp.sendEmail({ to: email, subject: 'Votre réponse pour le mariage de Marine et Pierre', body: corps, name: 'Marine et Pierre', replyTo: REPONDRE_A });
}

// Prévient les mariés. Envoyé avec la partie « repas », qui arrive après la présence pour chaque réponse.
function notifier(classeur, d, email) {
  if (!NOTIFIER) return;
  let presence = null;
  const feuille = classeur.getSheetByName('Présence');
  const derniere = feuille.getLastRow();
  if (email && derniere > 1) {
    const lignes = feuille.getRange(2, 1, derniere - 1, 9).getValues();
    for (let i = lignes.length - 1; i >= 0; i--) {
      if (String(lignes[i][2]).toLowerCase() === email) { presence = lignes[i]; break; }
    }
  }
  const nom = texte(d.nom) || email;
  const vient = presence ? presence[3] === 'Oui' : (d.convives || []).length > 0;
  const nb = presence ? presence[7] : (d.convives || []).length;
  const corps = [];
  corps.push(nom + ' (' + email + ')');
  if (vient) {
    const moments = [];
    if (presence && presence[4] === 'Oui') moments.push('cérémonie');
    if (presence && presence[5] === 'Oui') moments.push('vin d’honneur');
    if (presence && presence[6] === 'Oui') moments.push('dîner et bal');
    corps.push('Vient : oui, ' + nb + (nb > 1 ? ' personnes' : ' personne') + (moments.length ? ' (' + moments.join(', ') + ')' : ''));
    corps.push('');
    corps.push('Convives :');
    (d.convives || []).forEach(function (c) {
      corps.push('- ' + texte(c.nom) + (texte(c.allergies) ? ' : allergie ' + texte(c.allergies) : ''));
    });
  } else {
    corps.push('Vient : non');
  }
  if (presence && presence[8]) { corps.push(''); corps.push('Son mot : « ' + presence[8] + ' »'); }
  corps.push('');
  corps.push('Toutes les réponses : ' + classeur.getUrl());
  const sujet = 'Nouvelle réponse : ' + nom + (vient ? ' vient (' + nb + ')' : ' ne vient pas');
  MailApp.sendEmail({ to: NOTIFIER, subject: sujet, body: corps.join('\n'), name: 'Site du mariage' });
}

// Empêche qu'un texte saisi sur le site soit lu comme une formule.
function texte(v) {
  const s = String(v == null ? '' : v).trim().slice(0, 2000);
  return /^[=+\-@]/.test(s) ? "'" + s : s;
}

function ouiNon(v) { return v ? 'Oui' : 'Non'; }

function json(o) {
  return ContentService.createTextOutput(JSON.stringify(o)).setMimeType(ContentService.MimeType.JSON);
}
