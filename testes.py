# -*- coding: utf-8 -*-
"""Testes do motor de score. `python3 testes.py` — sem framework, sem dependência."""
import score as S

ALVO = {"entrada": 2004, "fase_mesa": [2011, 2017], "fase_vp": [2017, 2024]}
def pessoa(**kw):
    base = dict(titulo="", local="São Paulo, SP", funcao=None, escopo="pais",
                inicio=2010, fim=None, mesa=False, etapa="Mapeamento",
                socio=False, situacao="na_empresa", historico=[("x","jan/2010","hoje")])
    base.update(kw); return base

falhas = []
def eq(rotulo, obtido, esperado):
    if obtido != esperado:
        falhas.append(f"{rotulo}: esperado {esperado!r}, obtido {obtido!r}")

# ── eixo cadeia: a ordem da árvore é o que faz funcionar ──
eq("conselho", S.eixo_cadeia(pessoa(titulo="Membro do Conselho"))[0], 14)
# a checagem corporativa vem ANTES da cadeia de negócio: sem isso o "commercial"
# do título faria essa pessoa cair como liderança comercial (38)
eq("corporativo antes de negocio",
   S.eixo_cadeia(pessoa(titulo="VP HR Business Partner Commercial"))[0], 26)
eq("corporativo global", S.eixo_cadeia(pessoa(titulo="Global CIO Value Chain"))[0], 12)
eq("corporativo abaixo de diretoria",
   S.eixo_cadeia(pessoa(titulo="Coordenador de Compliance"))[0], 10)
eq("N-1", S.eixo_cadeia(pessoa(titulo="Diretor de Logística"))[0], 38)
eq("N-2", S.eixo_cadeia(pessoa(titulo="Head de Originação"))[0], 31)
eq("N-3", S.eixo_cadeia(pessoa(titulo="Gerente Comercial"))[0], 22)
eq("N-4", S.eixo_cadeia(pessoa(titulo="Analista de Originação"))[0], 13)
eq("linha global", S.eixo_cadeia(pessoa(titulo="Global Head of Crush"))[0], 24)
eq("fora do pais e' linha global",
   S.eixo_cadeia(pessoa(titulo="Diretor Comercial", local="Buenos Aires, Argentina"))[0], 24)
eq("sobra diretor", S.eixo_cadeia(pessoa(titulo="Diretor de Marketing", funcao="outro"))[0], 26)
eq("sobra", S.eixo_cadeia(pessoa(titulo="Recepcionista", funcao="outro"))[0], 8)

# a exceção que existe por causa do LinkedIn brasileiro: "Global Title" indica
# nível interno, não escopo. Sem descartar, o cargo viraria linha global (24).
eq("'global title' nao e' escopo global",
   S.eixo_cadeia(pessoa(titulo="Senior Trading Manager — Global Title: Director"))[0], 31)
eq("'global markets' nao e' escopo global",
   S.eixo_cadeia(pessoa(titulo="Diretor de Trading | Global Markets"))[0], 38)
# perfil sem local declarado conta como no país (a base é local)
eq("sem local = no pais", S.eixo_cadeia(pessoa(titulo="Diretor de Grãos", local=""))[0], 38)

# ── eixo senioridade ──
eq("trader antes de manager", S.eixo_senioridade(pessoa(titulo="Trading Manager"))[0], 9)
eq("head vale 9, nao 12",
   S.eixo_senioridade(pessoa(titulo="Gerente de Comex | Head de Conformidade"))[0], 9)
eq("diretor", S.eixo_senioridade(pessoa(titulo="Diretora Industrial"))[0], 12)
eq("vp", S.eixo_senioridade(pessoa(titulo="VP de Originação"))[0], 15)
eq("resto", S.eixo_senioridade(pessoa(titulo="Assistente"))[0], 1)
# 'lead' não pode casar dentro de 'leadership'
eq("palavra inteira", S.eixo_senioridade(pessoa(titulo="Leadership Program Trainee"))[0], 1)

# ── eixo convívio ──
eq("teto em 12 anos", S.eixo_convivio(pessoa(inicio=2000), ALVO, 2026)[0], 24)
eq("parcial", S.eixo_convivio(pessoa(inicio=2020), ALVO, 2026)[0], 12)
eq("entrada do alvo limita", S.eixo_convivio(pessoa(inicio=1990), ALVO, 2026)[0], 24)
eq("mesa soma 3", S.eixo_convivio(pessoa(inicio=2014, fim=2016, mesa=True), ALVO, 2026)[0], 7)
# as duas condições ao mesmo tempo: natureza do cargo E janela que cruza
eq("mesa fora da janela nao soma",
   S.eixo_convivio(pessoa(inicio=2018, fim=2020, mesa=True), ALVO, 2026)[0], 4)
eq("sem historico = 5 fixos", S.eixo_convivio(pessoa(sem_hist=True), ALVO, 2026)[0], 5)
eq("teto do eixo", S.eixo_convivio(pessoa(inicio=2004, mesa=True), ALVO, 2026)[0], 27)

# ── eixo Flow ──
eq("placement", S.eixo_flow(pessoa(etapa="Placement"))[0], 20)
eq("socio soma 1", S.eixo_flow(pessoa(etapa="Shortlist", socio=True))[0], 17)
eq("teto nao estoura", S.eixo_flow(pessoa(etapa="Placement", socio=True))[0], 20)
eq("previa com acento", S.eixo_flow(pessoa(etapa="Prévia"))[0], 6)

# ── eixo acesso ──
eq("na empresa", S.eixo_acesso(pessoa(situacao="na_empresa"))[0], 8)
eq("ex-colaborador > ex-JV", S.eixo_acesso(pessoa(situacao="ex_colaborador"))[0] >
                             S.eixo_acesso(pessoa(situacao="ex_jv"))[0], True)

# ── composição ──
r, _ = S.pontuar(pessoa(titulo="Diretor de Logística", inicio=2004,
                        etapa="Placement", socio=True), ALVO, 2026)
eq("normalizacao 108->100", r.total, round((38+24+12+20+8)/108*100, 1))
eq("faixa A+", r.faixa, "A+")

# cadastro errado zera os quatro eixos que dependem da passagem pela empresa
z, _ = S.pontuar(pessoa(titulo="Diretor de Grãos", situacao="nunca_trabalhou"), ALVO, 2026)
eq("cadastro errado zera", z.total, 0.0)

# ordem estável entre rodadas
import gerar_dados as g
a = [x["nome"] for x in S.ordenar(g.P, g.ALVO)]
b = [x["nome"] for x in S.ordenar(list(reversed(g.P)), g.ALVO)]
eq("ordem estavel", a, b)

if falhas:
    print(f"✗ {len(falhas)} falha(s):")
    for f in falhas: print("  -", f)
    raise SystemExit(1)
print("✓ 38 testes passaram")
