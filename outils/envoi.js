/* Envoi des formulaires « Répondre » vers le Google Sheet des réponses,
   via le script Google Apps Script déployé en application web. */
(function () {
  var URL_SCRIPT = 'https://script.google.com/macros/s/AKfycbxTbJt9gqrxDuhiuYdIhIBVgUASu1hTcNWsZmd5R31S3z2w4uigK9162pqYqcH0Jp_vmQ/exec';
  window.MP_ENVOI = function (donnees) {
    if (!URL_SCRIPT) return Promise.reject(new Error('Adresse du script non configurée'));
    return fetch(URL_SCRIPT, {
      method: 'POST',
      headers: { 'Content-Type': 'text/plain;charset=utf-8' },
      body: JSON.stringify(donnees),
      redirect: 'follow'
    }).then(function (r) { return r.json(); }).then(function (j) {
      if (!j || !j.ok) throw new Error((j && j.erreur) || 'Envoi refusé');
      return j;
    });
  };
})();
