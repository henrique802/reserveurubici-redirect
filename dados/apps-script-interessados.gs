// Dicas Urubici: recebe o formulario de interessados e grava na planilha.
var PLANILHA_ID = "1v69BMVU_-OPN0OVRUt7WFj8zvrMsipol9s-TP4BUnn8";
function doPost(e) {
  var out = ContentService.createTextOutput();
  out.setMimeType(ContentService.MimeType.JSON);
  try {
    var d = JSON.parse(e.postData.contents);
    if (d.site) { return out.setContent('{"ok":true}'); } // isca anti-spam
    var email = String(d.email || "").trim().slice(0, 120);
    if (!/^[^@\s]+@[^@\s]+\.[^@\s]+$/.test(email)) { return out.setContent('{"ok":false}'); }
    var ss = SpreadsheetApp.openById(PLANILHA_ID);
    var sh = ss.getSheetByName("Interessados") || ss.insertSheet("Interessados");
    if (sh.getLastRow() === 0) {
      sh.appendRow(["Data", "Nome", "E-mail", "WhatsApp", "Quando visita", "Interesse", "Pagina"]);
    }
    // texto que comeca com = + - @ viraria formula na planilha: o apostrofo forca texto
    var t = function (v) { var s = String(v || "").slice(0, 200); return /^[=+\-@\t\r]/.test(s) ? "'" + s : s; };
    sh.appendRow([new Date(), t(d.nome), t(email), t(d.whatsapp), t(d.quando), t(d.interesse), t(d.origem)]);
    return out.setContent('{"ok":true}');
  } catch (err) {
    return out.setContent('{"ok":false}');
  }
}
function autorizar() { SpreadsheetApp.openById(PLANILHA_ID).getName(); }
