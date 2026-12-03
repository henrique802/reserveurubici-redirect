// Dicas Urubici: recebe o formulario de interessados e grava na planilha.
function doPost(e) {
  var out = ContentService.createTextOutput();
  out.setMimeType(ContentService.MimeType.JSON);
  try {
    var d = JSON.parse(e.postData.contents);
    if (d.site) { return out.setContent('{"ok":true}'); } // isca anti-spam
    var email = String(d.email || "").trim().slice(0, 120);
    if (!/^[^@\s]+@[^@\s]+\.[^@\s]+$/.test(email)) { return out.setContent('{"ok":false}'); }
    var ss = SpreadsheetApp.getActiveSpreadsheet();
    var sh = ss.getSheetByName("Interessados") || ss.insertSheet("Interessados");
    if (sh.getLastRow() === 0) {
      sh.appendRow(["Data", "Nome", "E-mail", "WhatsApp", "Quando visita", "Interesse", "Pagina"]);
    }
    var t = function (v) { return String(v || "").slice(0, 200); };
    sh.appendRow([new Date(), t(d.nome), email, t(d.whatsapp), t(d.quando), t(d.interesse), t(d.origem)]);
    return out.setContent('{"ok":true}');
  } catch (err) {
    return out.setContent('{"ok":false}');
  }
}
