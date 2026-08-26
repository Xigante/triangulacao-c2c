# -*- coding: utf-8 -*-
"""Gera demo.html — página única, autocontida, com o resultado do motor."""
import html, json
import score as S
from gerar_dados import ALVO, P

fila = S.ordenar(P, ALVO)
e = html.escape

INICIAIS = lambda n: "".join(w[0] for w in n.split()[:2]).upper()
FAIXA_ORD = ["A+", "A", "B", "C", "D"]
cont = {f: sum(1 for x in fila if x["_r"].faixa == f) for f in FAIXA_ORD}

CSS = """
:root{
  --gold:#F5A800; --goldT:#8A5B00; --wash:#FFF8E7; --paper:#FFFFFF;
  --soft:#F7F8F9; --page:#F2F3F5; --line:#E3E5E9; --lineS:#CFD3D9;
  --tx:#1B1F24; --tx2:#454B53; --tx3:#5C636D; --danger:#B02020; --rad:12px;
}
*{margin:0;padding:0;box-sizing:border-box}
html{scroll-behavior:smooth;-webkit-text-size-adjust:100%}
body{background:var(--page);color:var(--tx);font-size:15px;line-height:1.6;
  font-family:ui-sans-serif,system-ui,"Segoe UI",Roboto,Helvetica,Arial,sans-serif;
  font-feature-settings:"kern" 1}
.w{max-width:1060px;margin:0 auto;padding:0 20px 72px}
a{color:#0B5FA5}
:focus-visible{outline:2.5px solid var(--goldT);outline-offset:2px;border-radius:4px}

/* ── faixa de aviso: primeiro elemento da página, de propósito ── */
.fake{background:#3A2E12;color:#FFE9B0;font-size:13.5px;padding:11px 20px;
  text-align:center;line-height:1.5}
.fake b{color:#FFF}
.fake a{color:#FFD976}

header.top{background:var(--paper);border-bottom:1px solid var(--line);padding:34px 20px 20px}
header .in{max-width:1060px;margin:0 auto}
.eb{font-size:10.5px;letter-spacing:2.4px;text-transform:uppercase;color:var(--tx3);
  margin-bottom:9px;font-weight:600}
h1{font-size:clamp(22px,4.2vw,31px);line-height:1.18;letter-spacing:-.5px;margin-bottom:7px}
.dek{color:var(--tx2);font-size:14px;max-width:74ch}
.kpis{display:flex;gap:26px;flex-wrap:wrap;margin-top:16px;padding-top:15px;
  border-top:1px solid var(--line)}
.kpi b{display:block;font-size:20px;line-height:1.15;font-variant-numeric:tabular-nums}
.kpi span{font-size:10.5px;text-transform:uppercase;letter-spacing:1px;color:var(--tx3)}

/* ── cartão do alvo ── */
.alvo{background:var(--paper);border:1px solid var(--line);border-left:4px solid var(--gold);
  border-radius:var(--rad);padding:20px 22px;margin:26px 0 20px}
.alvo h2{font-size:21px;letter-spacing:-.3px;margin-bottom:2px}
.alvo .role{color:var(--tx2);font-size:14px;margin-bottom:12px}
.alvo .fonte{font-size:12.5px;color:var(--tx3);margin-bottom:10px}
.tl{list-style:none;border-left:2px solid var(--line);padding-left:15px;margin-top:4px}
.tl li{font-size:13.5px;color:var(--tx2);padding:3px 0}
.tl b{color:var(--tx);font-weight:600}
.tl span{color:var(--tx3);font-variant-numeric:tabular-nums}

/* ── melhor canal ── */
.best{display:flex;align-items:baseline;gap:11px;flex-wrap:wrap;background:var(--wash);
  border:1px solid #EBD8A8;border-left:4px solid var(--gold);border-radius:10px;
  padding:13px 16px;margin:0 0 18px}
.best .rot{font-size:10px;font-weight:800;text-transform:uppercase;letter-spacing:1.2px;
  color:var(--goldT);white-space:nowrap}
.best b{font-size:17px;letter-spacing:-.2px}
.best .det{font-size:13px;color:var(--tx2)}

/* ── barra de filtro ── */
.bar{display:flex;gap:8px;flex-wrap:wrap;align-items:center;background:var(--paper);
  border:1px solid var(--line);border-radius:10px;padding:10px 13px;margin:0 0 18px;
  position:sticky;top:0;z-index:5}
.bar .lbl{font-size:10.5px;text-transform:uppercase;letter-spacing:1.1px;color:var(--tx3);
  font-weight:700}
.pill{background:var(--paper);border:1px solid var(--lineS);border-radius:7px;
  padding:6px 11px;font:inherit;font-size:12.5px;font-weight:700;color:var(--tx2);cursor:pointer}
.pill em{font-style:normal;font-weight:400;color:var(--tx3);margin-left:5px}
.pill[aria-pressed="true"]{background:var(--tx);border-color:var(--tx);color:#fff}
.pill[aria-pressed="true"] em{color:#CDD1D6}
.bar .cnt{margin-left:auto;font-size:12.5px;color:var(--tx3);font-variant-numeric:tabular-nums}

/* ── cartão de pessoa ── */
.ch{display:grid;grid-template-columns:112px 1fr;background:var(--paper);
  border:1px solid var(--line);border-left:4px solid #DDE0E4;border-radius:var(--rad);
  margin-bottom:14px;box-shadow:0 1px 2px rgba(16,24,40,.05);overflow:hidden}
.ch[data-f="A+"]{border-left-color:var(--gold)}
.ch[data-f="A"]{border-left-color:#C9A227}
.ch[data-f="B"]{border-left-color:#B9BDC4}
.ch[data-f="C"]{border-left-color:#D6D9DD}
.ch[data-f="D"]{border-left-color:#E7E9EC}
.ch.hide{display:none}
.idcol{background:var(--soft);border-right:1px solid var(--line);padding:15px 9px;
  text-align:center;display:flex;flex-direction:column;gap:9px;align-items:center}
.av{position:relative;width:52px;height:52px;border-radius:50%;background:var(--wash);
  border:1px solid var(--line);display:flex;align-items:center;justify-content:center;
  font-weight:700;font-size:17px;color:var(--goldT);flex:0 0 auto}
.pos{font-size:19px;font-weight:700;line-height:1;font-variant-numeric:tabular-nums}
.pos em{display:block;font-style:normal;font-size:9.5px;color:var(--tx3);
  letter-spacing:.5px;margin-top:3px;text-transform:uppercase}
.bd{border:1.6px solid var(--lineS);color:var(--tx2);border-radius:7px;padding:3px 0;
  width:100%;font-weight:700;font-size:13px;line-height:1.25}
.ch[data-f="A+"] .bd{border-color:var(--goldT);color:var(--goldT)}
.ch[data-f="A"] .bd{border-color:#8A6D1F;color:#8A6D1F}
.bd em{display:block;font-style:normal;font-size:11.5px;font-weight:600;opacity:.85;
  font-variant-numeric:tabular-nums}
.meter{display:block;height:3px;background:#EDEEF0;border-radius:2px;margin:5px 4px 0;width:100%}
.meter i{display:block;height:100%;background:#C2C6CC;border-radius:2px}
.ch[data-f="A+"] .meter i,.ch[data-f="A"] .meter i{background:var(--gold)}
.body{padding:15px 21px}
.body h3{font-size:18px;letter-spacing:-.2px;line-height:1.3}
.body .role{font-size:13.5px;color:var(--tx2);margin-bottom:7px}
.chain{font-size:13px;color:var(--tx2);background:var(--soft);border:1px solid var(--line);
  border-radius:7px;padding:8px 12px;margin-bottom:14px}
.chain b{color:var(--goldT)}
.rt{display:grid;grid-template-columns:74px 1fr;gap:14px;align-items:baseline;
  padding:8px 0;border-bottom:1px solid #F0F1F3}
.rt:last-of-type{border-bottom:0}
.rt .lbl{font-size:10.5px;text-transform:uppercase;letter-spacing:1.1px;color:#6B737C;
  font-weight:700;padding-top:3px}
.rt .v{font-size:14.5px}
.rt.flow .v{color:var(--tx2)}
.rt.ress .lbl{color:var(--danger)}
.rt.ress .v{color:#7C2222}
.mais{margin-top:13px;border-top:1px solid var(--line);padding-top:9px}
.mais summary{cursor:pointer;font-size:10.5px;text-transform:uppercase;letter-spacing:1px;
  color:var(--tx3);font-weight:700;list-style:none;display:inline-block;padding:5px 10px;
  border:1px solid var(--line);border-radius:6px}
.mais summary::-webkit-details-marker{display:none}
.mais summary:hover{background:var(--soft);color:var(--tx2)}
.mais .in{font-size:13.5px;color:var(--tx2);margin-top:10px}
.mais .in p{margin:6px 0}
.mais b{color:var(--tx)}
.pts{display:flex;gap:7px;flex-wrap:wrap;margin-top:9px}
.pt{background:var(--soft);border:1px solid var(--line);border-radius:6px;
  padding:4px 9px;font-size:12px;color:var(--tx2);font-variant-numeric:tabular-nums}
.pt b{color:var(--tx)}
.pt.tot{background:var(--wash);border-color:#EBD8A8;color:var(--goldT)}

/* ── metodologia ── */
.notes{background:var(--paper);border:1px solid var(--line);border-radius:var(--rad);
  padding:22px;font-size:14px;color:var(--tx2);margin-top:34px}
.notes h2{font-size:19px;color:var(--tx);margin-bottom:4px;letter-spacing:-.2px}
.notes h3{font-size:14.5px;color:var(--tx);margin:18px 0 5px}
.notes p{margin:8px 0;max-width:78ch}
.notes li{margin:6px 0 6px 20px}
.notes b{color:var(--tx)}
.notes code{background:var(--soft);border:1px solid var(--line);border-radius:4px;
  padding:1px 5px;font-size:12.5px}
.eixos{display:grid;gap:9px;margin:12px 0}
.ex{display:grid;grid-template-columns:56px 1fr;gap:13px;align-items:baseline;
  background:var(--soft);border:1px solid var(--line);border-radius:8px;padding:9px 12px}
.ex .n{font-size:15px;font-weight:700;color:var(--goldT);font-variant-numeric:tabular-nums}
.ex .d{font-size:13.5px}
.ex .d b{display:block;font-size:13.5px}
footer{margin-top:32px;font-size:12.5px;color:var(--tx3);text-align:center;line-height:1.75}

@media(max-width:700px){
  .ch{grid-template-columns:1fr}
  .idcol{flex-direction:row;border-right:0;border-bottom:1px solid var(--line);
    padding:9px 15px;gap:14px;text-align:left}
  .av{width:40px;height:40px;font-size:14px}
  .pos{font-size:16px;display:flex;align-items:baseline;gap:6px}
  .pos em{display:inline;margin:0}
  .bd{width:auto;padding:3px 11px}.bd em{display:inline;margin-left:6px}
  .meter{display:none}
  .body{padding:15px}
  .rt{grid-template-columns:1fr;gap:2px}
  .bar{position:static}
}
@media(pointer:coarse){.pill{min-height:44px}.mais summary{min-height:44px;line-height:34px}}
@media(prefers-reduced-motion:reduce){html{scroll-behavior:auto}}
@media print{
  body{background:#fff}.bar,.fake{display:none}
  .ch{break-inside:avoid;box-shadow:none}
  .mais summary{display:none}.mais .in{display:block!important}
  details{open:true}
}
"""

def cartao(x):
    r, rot = x["_r"], x["_rot"]
    ex = r.eixos
    largura = min(100, round(r.total))
    hist = "".join(
        f"<li><b>{e(c)}</b> <span>({e(i)} – {e(f)})</span></li>"
        for c, i, f in x.get("historico", [])
    ) or "<li><span>Histórico não coletado nesta rodada.</span></li>"

    linhas = [
        ("Por que", x["porque"]),
        ("Canal", rot["canal"]),
        ("Juntos", rot["convivio"]),
        ("Flow", rot["flow"]),
    ]
    corpo = "".join(
        f'<div class="rt{" flow" if l=="Flow" else ""}">'
        f'<span class="lbl">{e(l)}</span><span class="v">{e(v)}</span></div>'
        for l, v in linhas
    )
    if x.get("ressalva"):
        corpo += ('<div class="rt ress"><span class="lbl">Ressalva</span>'
                  f'<span class="v">{e(x["ressalva"])}</span></div>')

    pts = "".join(
        f'<span class="pt">{e(k)} <b>{v}</b></span>' for k, v in [
            ("cadeia", ex["cadeia"]), ("convívio", ex["convivio"]),
            ("senioridade", ex["senioridade"]), ("Flow", ex["flow"]),
            ("acesso", ex["acesso"]),
        ]
    ) + f'<span class="pt tot">de 108 <b>{sum(ex.values()):.1f}</b> → <b>{r.total}</b></span>'

    return f"""<article class="ch" data-f="{e(r.faixa)}">
 <div class="idcol">
  <span class="av" aria-hidden="true">{e(INICIAIS(x["nome"]))}</span>
  <span class="pos">{x["_pos"]}<em>na fila</em></span>
  <span class="bd">{e(r.faixa)}<em>{r.total}</em></span>
  <span class="meter" aria-hidden="true"><i style="width:{largura}%"></i></span>
 </div>
 <div class="body">
  <h3>{e(x["nome"])}</h3>
  <p class="role">{e(x["titulo"])} · {e(x.get("local","—"))}</p>
  <p class="chain"><b>{e(r.cadeia_rotulo.split("—")[0].strip())}</b> {e("— " + r.cadeia_rotulo.split("—",1)[1].strip() if "—" in r.cadeia_rotulo else "")}</p>
  {corpo}
  <details class="mais">
   <summary>Histórico e pontuação</summary>
   <div class="in">
    <p><b>Cargos na empresa-alvo</b></p>
    <ul class="tl">{hist}</ul>
    <p><b>Acessibilidade hoje:</b> {e(rot["acesso"])}</p>
    {"".join(f"<p><b>Nota:</b> {e(n)}</p>" for n in r.notas)}
    <div class="pts">{pts}</div>
   </div>
  </details>
 </div>
</article>"""


melhor = fila[0]
pills = "".join(
    f'<button class="pill" type="button" data-f="{f}" aria-pressed="false">'
    f'{f}<em>{cont[f]}</em></button>' for f in FAIXA_ORD if cont[f]
)
alvo_tl = "".join(
    f"<li><b>{e(c)}</b> <span>({e(i)} – {e(f)})</span></li>"
    for c, i, f in ALVO["historico"]
)

JS = r"""<script>
(function () {
  'use strict';
  var cards = [].slice.call(document.querySelectorAll('.ch'));
  var pills = [].slice.call(document.querySelectorAll('.pill'));
  var cnt = document.getElementById('cnt');
  var total = cards.length;
  pills.forEach(function (b) {
    b.addEventListener('click', function () {
      var f = b.dataset.f, n = 0;
      pills.forEach(function (x) { x.setAttribute('aria-pressed', x === b ? 'true' : 'false'); });
      cards.forEach(function (c) {
        var on = (f === 'todos' || c.dataset.f === f);
        c.classList.toggle('hide', !on);
        if (on) n++;
      });
      cnt.textContent = n + ' de ' + total;
    });
  });
})();
</script>"""

HTML = f"""<!DOCTYPE html>
<html lang="pt-BR">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>Triangulação de contato — demonstração com dados fictícios</title>
<meta name="description" content="Demonstração pública do motor de triangulação de contato: dado um executivo-alvo, ordena quem é o melhor canal para chegar nele. Cinco eixos de pontuação. Todos os dados desta página são inventados.">
<meta name="robots" content="index,follow">
<style>{CSS}</style>
</head>
<body>

<p class="fake"><b>Todos os dados desta página são inventados.</b> As empresas, as pessoas,
 os cargos e os projetos não existem. O que é real é o motor de pontuação — a mesma
 especificação descrita em <a href="METODO.md">METODO.md</a>.</p>

<header class="top"><div class="in">
 <p class="eb">Demonstração · motor de triangulação de contato</p>
 <h1>Quem é o melhor canal para chegar neste executivo</h1>
 <p class="dek">Dado um alvo e uma base de pessoas que passaram pela mesma empresa, o
  sistema devolve uma fila estritamente ordenada — do melhor canal ao pior — e, para cada
  pessoa, quatro frases prontas para falar em voz alta numa reunião. A ordem sai de cinco
  eixos de pontuação, não de opinião.</p>
 <div class="kpis">
  <span class="kpi"><b>{len(fila)}</b><span>canais avaliados</span></span>
  <span class="kpi"><b>{cont["A+"]}</b><span>faixa A+</span></span>
  <span class="kpi"><b>{cont["A"]}</b><span>faixa A</span></span>
  <span class="kpi"><b>5</b><span>eixos de score</span></span>
  <span class="kpi"><b>108→100</b><span>normalização</span></span>
 </div>
</div></header>

<main class="w">

<section class="alvo" aria-labelledby="alvo-h">
 <p class="eb">Alvo · cargo mais alto encontrado</p>
 <h2 id="alvo-h">{e(ALVO["nome"])}</h2>
 <p class="role">{e(ALVO["cargo"])} · {e(ALVO["empresa"])}</p>
 <p class="fonte">Histórico datado a partir de: {e(ALVO["fonte"])}</p>
 <ul class="tl">{alvo_tl}</ul>
</section>

<p class="best">
 <span class="rot">Ligar primeiro</span>
 <b>{e(melhor["nome"])}</b>
 <span class="det">{e(melhor["titulo"])} · faixa {e(melhor["_r"].faixa)}, {melhor["_r"].total} pontos</span>
</p>

<div class="bar">
 <span class="lbl" id="flbl">Mostrar</span>
 <button class="pill" type="button" data-f="todos" aria-pressed="true">Todos<em>{len(fila)}</em></button>
 {pills}
 <span class="cnt" id="cnt" aria-live="polite">{len(fila)} de {len(fila)}</span>
</div>

<div id="fila">
{chr(10).join(cartao(x) for x in fila)}
</div>

<section class="notes" aria-labelledby="met-h">
 <h2 id="met-h">Como o score funciona</h2>
 <p>Cinco eixos. Os tetos somam <b>108</b> e o resultado é normalizado para 0–100. Os tetos
  não fecham em 100 de propósito: forçar isso obriga a distorcer o peso relativo, e cadeia
  de reporte precisa valer mais que senioridade. Normalizar no fim é mais honesto que torcer
  os pesos na frente.</p>

 <div class="eixos">
  <div class="ex"><span class="n">0–38</span><span class="d"><b>Cadeia de reporte</b>
   Onde a pessoa está em relação ao alvo: N-1, N-2, par de comitê, linha global, conselho.
   Árvore de decisão em que a primeira regra que casa vence — a ordem é o que faz funcionar.</span></div>
  <div class="ex"><span class="n">0–27</span><span class="d"><b>Convívio</b>
   <code>min(24, anos × 2) + 3</code> se a pessoa dividiu a fase de mesa do alvo. Anos medidos
   cargo a cargo, não estimados. Sem histórico coletado: 5 pontos fixos e a ressalva na saída.</span></div>
  <div class="ex"><span class="n">0–15</span><span class="d"><b>Senioridade</b>
   Escada de cargo. <code>head</code> vale 9 e não 12 de propósito — "Gerente de Comex |
   Head de Conformidade" não é diretoria.</span></div>
  <div class="ex"><span class="n">0–20</span><span class="d"><b>Relação com a consultoria</b>
   A etapa mais avançada alcançada no funil, em qualquer projeto. Os saltos não são lineares.
   Mais 1 ponto se algum projeto foi originado por sócio: já existe dono da conversa.</span></div>
  <div class="ex"><span class="n">0–8</span><span class="d"><b>Acessibilidade hoje</b>
   Está na empresa, saiu, está numa ex-JV, ou o vínculo é a confirmar. Ex-colaborador vale
   <em>mais</em> que ex-JV: quem saiu de vez fala sem amarra.</span></div>
 </div>

 <h3>Três decisões que custaram retrabalho</h3>
 <ul>
  <li><b>A checagem de função corporativa vem antes da cadeia de negócio.</b> Sem isso,
   "VP HR Business Partner Commercial" cai como liderança comercial por causa da palavra
   <code>commercial</code> e vai para o topo da fila.</li>
  <li><b>"Global Title: Director" é descartado do título antes de qualquer análise.</b>
   O LinkedIn brasileiro usa a expressão para declarar nível interno, não escopo. Sem limpar,
   um Senior Trading Manager em São Paulo casa <code>global</code> e vira linha global — e pior,
   casa <code>director</code> e infla a senioridade de 9 para 12, o que empurra a cadeia de 31
   para 38.</li>
  <li><b>Cadastro errado zera os quatro eixos que dependem da passagem pela empresa.</b>
   Se o histórico público não registra a passagem, não há convívio a medir e o canal não
   existe. Dizer isso é mais útil que devolver um número pequeno.</li>
 </ul>

 <h3>O que o sistema não afirma</h3>
 <p>Organograma abaixo de diretoria raramente é público. A posição na cadeia é <b>inferência
  marcada como inferência</b> — "reporte direto provável", não "reporta a". Afirmar linha de
  reporte como fato é o erro mais fácil de cometer aqui, e o mais caro numa reunião.</p>
 <p>Convívio sem histórico coletado recebe pontuação fixa e sai com a ressalva
  "sobreposição estimada, não medida". Dado meio-validado apresentado como validado é pior
  que dado cru.</p>
</section>

<footer>
 <p>Demonstração pública · dados fictícios · Pedro Albertasse</p>
 <p><a href="https://xigante.github.io/">Portfólio</a> ·
    <a href="https://github.com/Xigante/triangulacao-c2c">Repositório</a></p>
</footer>
</main>

{JS}
</body>
</html>
"""

open("demo.html", "w", encoding="utf-8").write(HTML)
print("demo.html", len(HTML), "bytes ·", len(fila), "cartoes")
