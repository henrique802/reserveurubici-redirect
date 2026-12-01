/* Rastreamento Dicas Urubici (GA4). Preencha GA_ID com o ID de medição (G-XXXXXXXXXX). */
(function(){
function start(){
var GA_ID="G-NLRZGBZS6L";
var w=window,d=document;w.dataLayer=w.dataLayer||[];
function gtag(){w.dataLayer.push(arguments)}w.gtag=gtag;
if(GA_ID){var s=d.createElement("script");s.async=1;s.src="https://www.googletagmanager.com/gtag/js?id="+GA_ID;d.head.appendChild(s)}
gtag("js",new Date());gtag("config",GA_ID||"G-PENDENTE",{send_page_view:true});
var AFF=/(meli\.la|mercadolivre\.com|mercadolibre|booking\.com|awin|cj\.com|jdoqocy|tkqlhce|anrdoezrs|kqzyfj|dpbolvw)/i;
function sec(el){var s=el.closest("section[id],[id]");return s&&s.id?s.id:"(sem seção)"}
function ev(n,p){p=p||{};p.page_path=location.pathname+location.hash;if(w.console&&w.TRACK_DEBUG)console.log("track",n,p);gtag("event",n,p)}
w.track=ev;
d.addEventListener("click",function(e){
 var a=e.target.closest&&e.target.closest("a,button,[data-track],.btn,.at,.card");if(!a)return;
 var txt=(a.getAttribute("data-track")||a.textContent||"").replace(/\s+/g," ").trim().slice(0,80);
 var link=e.target.closest("a[href]");
 if(link){
  var h=link.href,u;try{u=new URL(h)}catch(_){return}
  if(u.protocol==="mailto:"||u.protocol==="tel:"){ev("contato_click",{link_text:txt,link_url:h.slice(0,100),secao:sec(link)});return}
  if(/wa\.me|whatsapp/i.test(u.hostname)){ev("whatsapp_click",{link_text:txt,link_domain:u.hostname,secao:sec(link)});return}
  if(u.hostname!==location.hostname){
   var af=AFF.test(u.hostname)||/sponsored/.test(link.rel||"");
   ev(af?"afiliado_click":"saida_click",{link_text:txt,link_domain:u.hostname,link_url:(u.origin+u.pathname).slice(0,150),secao:sec(link),pagina:location.pathname});return}
  ev("navegacao_click",{link_text:txt,destino:u.pathname+u.hash,secao:sec(link)});return}
 var b=e.target.closest("button,.btn,[data-track]");
 if(b)ev("botao_click",{label:(b.getAttribute("data-track")||b.textContent||"").replace(/\s+/g," ").trim().slice(0,80),secao:sec(b)});
},true);
var seen={};
if("IntersectionObserver" in w){
 var io=new IntersectionObserver(function(es){es.forEach(function(x){if(x.isIntersecting&&!seen[x.target.id]){seen[x.target.id]=1;ev("secao_vista",{secao:x.target.id})}})},{threshold:.4});
 function obs(){d.querySelectorAll("section[id]").forEach(function(s){io.observe(s)})}
 if(d.readyState!=="loading")obs();else d.addEventListener("DOMContentLoaded",obs);
}
var mx=0;w.addEventListener("scroll",function(){var p=Math.round(100*(w.scrollY+w.innerHeight)/Math.max(d.documentElement.scrollHeight,1));[25,50,75,90].forEach(function(t){if(p>=t&&mx<t){mx=t;ev("scroll_profundidade",{percentual:t})}})},{passive:true});
}
var c=null;try{c=localStorage.getItem("dc_ok")}catch(e){}
if(c==="1")start();else document.addEventListener("dc-consent",start,{once:true});
})();
/* Formulario de inscricao do Hostinger Reach antes do rodape (site e guia) */
(function(){var d=document,ID="3e65eb47-bada-44fc-bdc3-f04737695570";
function go(){if(d.querySelector("[data-reach-form]"))return;var f=d.querySelector("footer");if(!f)return;
var s=d.createElement("section");s.className="reach-news";s.style.cssText="max-width:560px;margin:32px auto;padding:0 16px";
var div=d.createElement("div");div.setAttribute("data-reach-form",ID);s.appendChild(div);f.parentNode.insertBefore(s,f);
var j=d.createElement("script");j.src="https://cdn-reach.hostinger.com/js/embed.js";j.async=true;d.body.appendChild(j)}
if(d.readyState==="loading")d.addEventListener("DOMContentLoaded",go);else go()})();
