# -*- coding: utf-8 -*-
"""
Dataset sintético para o demo público de triangulação.

Tudo aqui é inventado. As empresas não existem, as pessoas não existem, os
projetos não existem. O objetivo é exercitar TODOS os caminhos da árvore de
decisão do score, para que o demo prove o motor e não só desenhe cartões.

Checklist de cobertura (cada linha precisa aparecer no resultado):
  cadeia    : 38 N-1 · 31 N-2 · 22 N-3 · 13 N-4 · 26 par de comitê ·
              24 linha global · 14 conselho · 26 sobra diretor · 8 sobra
  convívio  : teto batido (>=12a) · parcial · fase de mesa · sem histórico (5 fixos)
  senior.   : 15 · 12 · 9 · 6 · 9 trader · 3 · 1
  Flow      : Placement · Shortlist · Entrevista · Prévia · Mapeamento · On hold · +1 sócio
  acesso    : 8 · 6 · 5 · 4 · 3 · 2 · 0
"""
import json

# ── o alvo ────────────────────────────────────────────────────────────────
# Diretor-presidente de uma trading de grãos fictícia. Carreira desenhada para
# ter uma "fase de mesa" (trader/trading manager) e uma fase de VP, que é o que
# o eixo de convívio precisa para pontuar sobreposição de fase.
ALVO = {
    "nome": "Otávio Bittencourt Rasmussen",
    "cargo": "CEO / Diretor-Presidente",
    "empresa": "Ventania Agroindustrial",
    "entrada": 2004,
    "fonte": "perfil público (dados fictícios)",
    "fase_mesa": [2011, 2017],
    "fase_vp": [2017, 2024],
    "historico": [
        ("CEO / Diretor-Presidente",                  "mar/2024", "o momento"),
        ("VP de Agronegócio — América do Sul",        "jan/2017", "mar/2024"),
        ("Trading Manager — Grãos",                   "fev/2014", "jan/2017"),
        ("Trader de Soja e Milho",                    "ago/2011", "fev/2014"),
        ("Coordenador de Planejamento Comercial",     "abr/2007", "ago/2011"),
        ("Analista de Originação",                    "set/2004", "abr/2007"),
    ],
}

# ── as pessoas ────────────────────────────────────────────────────────────
# campos:
#   titulo   : o cargo que entra na conta (headline ou último cargo na empresa)
#   local    : usado pelo eixo cadeia (fora do país => linha global)
#   funcao   : "negocio" | "corporativo" | "conselho" | "outro"
#   escopo   : "pais" | "global"
#   inicio/fim : anos na empresa-alvo (fim=None => continua lá)
#   mesa     : cargo da mesma natureza da fase inicial do alvo
#   etapa    : etapa mais avançada no funil
#   socio    : projeto originado por sócio
#   situacao : chave do eixo acessibilidade
#   sem_hist : histórico não coletado (convívio = 5 fixos)
P = [
 dict(nome="Marina Callado Feitosa", titulo="Diretora de Logística e Operações",
      local="Curitiba, PR", funcao="negocio", escopo="pais", inicio=2006, fim=None,
      mesa=False, etapa="Placement", socio=True, situacao="na_empresa",
      porque="Escoamento da originação: porto, frete e armazém — o custo que decide se o grão sai.",
      historico=[("Diretora de Logística e Operações","jul/2019","o momento"),
                 ("Gerente Executiva de Terminais","mar/2013","jul/2019"),
                 ("Coordenadora de Armazenagem","fev/2006","mar/2013")]),

 dict(nome="Reginaldo Pastore Vilanova", titulo="Diretor de Originação Nacional",
      local="Uberlândia, MG", funcao="negocio", escopo="pais", inicio=2009, fim=None,
      mesa=True, etapa="Shortlist", socio=False, situacao="na_empresa",
      porque="Originação, o insumo do P&L dele: quanto grão entra do produtor e a que prêmio.",
      historico=[("Diretor de Originação Nacional","abr/2021","o momento"),
                 ("Gerente Comercial — Triângulo","mai/2015","abr/2021"),
                 ("Gestor Territorial","out/2009","mai/2015")]),

 dict(nome="Solange Kruger Bettega", titulo="Diretora de Estratégia e M&A",
      local="São Paulo, SP", funcao="corporativo", escopo="pais", inicio=2013, fim=None,
      mesa=False, etapa="Shortlist", socio=True, situacao="na_empresa",
      porque="O número dele: fechamento, forecast e orçamento da operação que ele comanda.",
      historico=[("Diretora de Estratégia e M&A","set/2020","o momento"),
                 ("Head de Portfólio e Inteligência de Mercado","nov/2013","set/2020")]),

 dict(nome="Tarcísio Menegotto Prado", titulo="Trader Sênior de Farelo",
      local="São Paulo, SP", funcao="negocio", escopo="pais", inicio=2012, fim=2019,
      mesa=True, etapa="Placement", socio=False, situacao="ex_colaborador",
      porque="Mesa. Posição, prêmio e hedge — o mesmo assunto que ele tocou na fase de trader.",
      ressalva="Já saiu da empresa: ajuda na franqueza, atrapalha no acesso interno.",
      historico=[("Trader Sênior de Farelo","jan/2016","nov/2019"),
                 ("Trader de Óleos","mar/2012","jan/2016")]),

 dict(nome="Heloísa Bandeira Quintanilha", titulo="Head de Milho e Joint Ventures",
      local="São Paulo, SP", funcao="negocio", escopo="pais", inicio=2010, fim=None,
      mesa=True, etapa="Entrevista", socio=False, situacao="na_empresa",
      porque="Função de apoio ao negócio dele, com mesa no meio do caminho.",
      historico=[("Head de Milho e Joint Ventures","set/2019","o momento"),
                 ("Trading Manager — América do Sul","fev/2016","set/2019"),
                 ("Trader de Milho","abr/2010","fev/2016")]),

 dict(nome="Alcides Ferrarezi Bonomo", titulo="Diretor Industrial de Portos",
      local="Santos, SP", funcao="negocio", escopo="pais", inicio=2011, fim=None,
      mesa=False, etapa="Prévia", socio=False, situacao="na_empresa",
      porque="Escoamento da originação: porto, frete e armazém.",
      historico=[("Diretor Industrial de Portos","jan/2022","o momento"),
                 ("Gerente de Planta","nov/2016","jan/2022"),
                 ("Engenheiro de Processos","fev/2011","nov/2016")]),

 dict(nome="Nivaldo Serrão Espíndola", titulo="Superintendente Agrícola",
      local="Rio Verde, GO", funcao="negocio", escopo="pais", inicio=2008, fim=None,
      mesa=False, etapa="Entrevista", socio=False, situacao="ex_jv",
      porque="A ponta de campo, onde a originação de fato acontece.",
      ressalva="Hoje está numa ex-JV que saiu do grupo: vale como fonte, não como contato interno.",
      historico=[("Superintendente Agrícola (ex-JV)","out/2019","o momento"),
                 ("Gerente Corporativo de Mecanização","jun/2013","out/2019"),
                 ("Coordenador de Controle Agrícola","mar/2008","jun/2013")]),

 dict(nome="Cassiano Wollinger Deodato", titulo="Gerente Sênior de Comércio Exterior",
      local="Paranaguá, PR", funcao="negocio", escopo="pais", inicio=2014, fim=None,
      mesa=False, etapa="Shortlist", socio=False, situacao="sem_empregador",
      porque="Execução do que a mesa fecha: contrato virando navio, documento e despacho.",
      ressalva="O perfil não mostra empregador atual: confirmar o vínculo antes de ligar.",
      historico=[("Gerente Sênior de Comércio Exterior","mai/2021","o momento"),
                 ("Coordenador de Operações de Comex","mar/2017","mai/2021"),
                 ("Analista de Logística Pleno","jun/2014","mar/2017")]),

 dict(nome="Ivete Marcondes Sanhudo", titulo="Global Head of Crush — Value Chain",
      local="Rotterdam, Holanda", funcao="negocio", escopo="global", inicio=2012, fim=None,
      mesa=False, etapa="Entrevista", socio=True, situacao="na_empresa",
      porque="Linha global da mesma cadeia: conhece o mundo dele, não está no time dele.",
      historico=[("Global Head of Crush","mar/2020","o momento"),
                 ("Regional Crush Manager — EMEA","jan/2012","mar/2020")]),

 dict(nome="Benedito Aragão Chiaparini", titulo="Membro do Conselho de Administração",
      local="São Paulo, SP", funcao="conselho", escopo="pais", inicio=2016, fim=None,
      mesa=False, etapa="Placement", socio=True, situacao="na_empresa",
      porque="Está acima dele: o acesso existe, mas pedir intermediação é desconfortável.",
      ressalva="Acima do alvo no organograma — use só se os canais de linha falharem.",
      historico=[("Membro do Conselho de Administração","abr/2016","o momento")]),

 dict(nome="Djalma Ruschel Antunes", titulo="Gerente Comercial — Centro-Oeste",
      local="Rondonópolis, MT", funcao="negocio", escopo="pais", inicio=2015, fim=None,
      mesa=False, etapa="Prévia", socio=False, situacao="na_empresa",
      porque="Venda do que a originação e a planta entregam: meta, cliente e preço.",
      historico=[("Gerente Comercial — Centro-Oeste","fev/2020","o momento"),
                 ("Supervisor Comercial","ago/2015","fev/2020")]),

 dict(nome="Rosângela Tibúrcio Vasques", titulo="Diretora de Gente e Gestão",
      local="São Paulo, SP", funcao="corporativo", escopo="pais", inicio=2017, fim=None,
      mesa=False, etapa="Mapeamento", socio=False, situacao="na_empresa",
      porque="Par de comitê: senta na mesma mesa de liderança, sem relação de reporte.",
      historico=[("Diretora de Gente e Gestão","jun/2021","o momento"),
                 ("Gerente Executiva de RH","mar/2017","jun/2021")]),

 dict(nome="Ubirajara Peçanha Molinari", titulo="Coordenador de Planejamento Integrado",
      local="Campinas, SP", funcao="negocio", escopo="pais", inicio=2018, fim=None,
      mesa=False, etapa="Prévia", socio=False, situacao="nao_verificada",
      porque="Enxerga o número consolidado da cadeia antes de virar reunião de diretoria.",
      ressalva="Situação não verificada nesta rodada.",
      historico=[("Coordenador de Planejamento Integrado","jan/2022","o momento"),
                 ("Analista de Planejamento Sr.","set/2018","jan/2022")]),

 dict(nome="Lurdes Kaminski Barreto", titulo="Global CIO — Value Chain Technology",
      local="Genebra, Suíça", funcao="corporativo", escopo="global", inicio=2019, fim=None,
      mesa=False, etapa="On hold", socio=False, situacao="na_empresa",
      porque="Função corporativa com escopo global: fora do P&L do país dele.",
      historico=[("Global CIO — Value Chain Technology","mai/2019","o momento")]),

 dict(nome="Genésio Altenhofen Poletto", titulo="Diretor Jurídico e Compliance",
      local="São Paulo, SP", funcao="corporativo", escopo="pais", inicio=2020, fim=None,
      mesa=False, etapa="Mapeamento", socio=False, situacao="url_quebrada",
      porque="Par de comitê, mas fora da cadeia do negócio dele.",
      ressalva="O link do CRM está quebrado: refazer a busca antes de acionar.",
      sem_hist=True,
      historico=[]),

 dict(nome="Vanderleia Frutuoso Anhaia", titulo="Analista de Suprimentos Jr.",
      local="Londrina, PR", funcao="negocio", escopo="pais", inicio=2022, fim=None,
      mesa=False, etapa="Mapeamento", socio=False, situacao="na_empresa",
      porque="Está na cadeia, mas quatro degraus abaixo: canal fraco.",
      historico=[("Analista de Suprimentos Jr.","mar/2022","o momento")]),

 dict(nome="Oswaldo Bracht Cantarelli", titulo="Diretor de Marketing Institucional",
      local="São Paulo, SP", funcao="outro", escopo="pais", inicio=2021, fim=None,
      mesa=False, etapa="Prévia", socio=False, situacao="na_empresa",
      porque="Diretoria fora da cadeia comercial: conhece a casa, não o número dele.",
      historico=[("Diretor de Marketing Institucional","ago/2021","o momento")]),

 dict(nome="Terezinha Gonçalves Wanderley", titulo="Recepcionista Corporativa",
      local="São Paulo, SP", funcao="outro", escopo="pais", inicio=2019, fim=None,
      mesa=False, etapa="Mapeamento", socio=False, situacao="na_empresa",
      porque="Sem relação funcional com o negócio do alvo.",
      historico=[("Recepcionista Corporativa","jan/2019","o momento")]),

 dict(nome="Maurílio Tancredi Sobral", titulo="Gerente de Manutenção Industrial",
      local="Rio Grande, RS", funcao="corporativo", escopo="pais", inicio=2016, fim=2021,
      mesa=False, etapa="Entrevista", socio=False, situacao="ex_colaborador",
      porque="Função de apoio abaixo de diretoria: conhece a planta por dentro.",
      ressalva="Saiu em 2021: fala com liberdade, sem acesso interno.",
      historico=[("Gerente de Manutenção Industrial","jul/2018","nov/2021"),
                 ("Coordenador de Manutenção","fev/2016","jul/2018")]),

 dict(nome="Aparecido Nhoatto Vergueiro", titulo="Gerente de Contas Estratégicas",
      local="Goiânia, GO", funcao="negocio", escopo="pais", inicio=2003, fim=None,
      mesa=True, etapa="Shortlist", socio=True, situacao="na_empresa",
      porque="Carteira de key account: o cliente grande que sustenta o volume dele.",
      historico=[("Gerente de Contas Estratégicas","mar/2012","o momento"),
                 ("Supervisor Comercial Key Account","jun/2007","mar/2012"),
                 ("Analista Comercial","jan/2003","jun/2007")]),

 dict(nome="Célia Wruck Dallagnol", titulo="Diretora Comercial — Argentina",
      local="Buenos Aires, Argentina", funcao="negocio", escopo="pais", inicio=2014, fim=None,
      mesa=False, etapa="Prévia", socio=False, situacao="na_empresa",
      porque="Mesma cadeia, outro país: entende o negócio, não senta no comitê dele.",
      historico=[("Diretora Comercial — Argentina","out/2018","o momento"),
                 ("Gerente Regional","mai/2014","out/2018")]),

 dict(nome="Waldemar Tessaro Pignatari", titulo="Consultor Independente",
      local="Florianópolis, SC", funcao="outro", escopo="pais", inicio=2001, fim=2005,
      mesa=False, etapa="Mapeamento", socio=False, situacao="nunca_trabalhou",
      porque="Cadastro aponta passagem pela empresa que o histórico público não confirma.",
      ressalva="O histórico não registra passagem pela empresa: score zerado, não acione.",
      historico=[]),
]

if __name__ == "__main__":
    with open("dados-demo.json", "w", encoding="utf-8") as f:
        json.dump({"alvo": ALVO, "pessoas": P}, f, ensure_ascii=False, indent=1)
    print("alvo :", ALVO["nome"], "·", ALVO["empresa"])
    print("pessoas:", len(P))
