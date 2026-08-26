# -*- coding: utf-8 -*-
"""
score.py — implementação de referência do score de triangulação.

Cinco eixos, tetos somando 108, normalizado para 0–100. Escrito para o
repositório público a partir da especificação em METODO.md. Sem dependência
externa: só a biblioteca padrão.

Por que 108 e não 100: forçar os tetos a fechar em 100 obriga a distorcer o
peso relativo dos eixos, e cadeia de reporte precisa valer mais que
senioridade. Normalizar no fim é mais honesto que torcer os pesos na frente.

    from score import pontuar
    resultado = pontuar(pessoa, alvo)
    resultado.total   -> 79.9
    resultado.faixa   -> "A"
    resultado.eixos   -> {"cadeia": 38, "convivio": 21.3, ...}
"""
from dataclasses import dataclass, field
import re
import unicodedata

TETO = {"cadeia": 38, "convivio": 27, "senioridade": 15, "flow": 20, "acesso": 8}
TETO_TOTAL = sum(TETO.values())          # 108
ANO_CORRENTE = 2026                      # passe explicitamente em produção


# ─────────────────────────── utilidades de texto ───────────────────────────

def normalizar(texto):
    """minúsculas sem acento — o dado vem de campo livre, com e sem acento."""
    if not texto:
        return ""
    sem = unicodedata.normalize("NFKD", texto)
    sem = "".join(c for c in sem if not unicodedata.combining(c))
    return sem.lower()


def contem(texto, termos):
    """casa termo como palavra, para 'lead' não casar dentro de 'leadership'."""
    alvo = normalizar(texto)
    for t in termos:
        if re.search(r"(?<![a-z0-9])" + re.escape(normalizar(t)) + r"(?![a-z0-9])", alvo):
            return True
    return False


# ─────────────────────────── vocabulários ───────────────────────────

# Funções corporativas: testadas ANTES da cadeia de negócio, de propósito.
# Sem isso, "VP HR Business Partner Commercial" cai como liderança comercial
# por causa da palavra "commercial".
CORPORATIVO = [
    "rh", "hrbp", "people", "talent", "payroll", "gente", "gestao",
    "finance", "financeiro", "controladoria", "fp&a", "fpa", "tesouraria",
    "tributario", "auditoria", "juridico", "legal", "compliance", "seguros",
    "ti", "it", "sap", "salesforce", "risco", "risk", "credito", "m&a",
    "procurement", "suprimentos", "sustentabilidade", "esg", "qualidade",
    "seguranca", "marketing", "comunicacao", "pmo", "manutencao",
    "engenharia", "data science", "inovacao", "cio", "cto", "estrategia",
]

# Cadeia do negócio: o que de fato passa pelo P&L do alvo.
NEGOCIO = [
    "trading", "trader", "originacao", "merchandising", "comercio exterior",
    "comex", "freight", "chartering", "crush", "oleos", "moinho", "graos",
    "milho", "soja", "trigo", "farelo", "barter", "pricing", "key account",
    "contas estrategicas", "logistica", "porto", "portos", "armazenagem",
    "silo", "terminal", "terminais", "supply chain", "planta", "industrial",
    "agricola", "territorial", "regional", "vendas", "comercial",
    "planejamento integrado", "planejamento comercial",
]

CONSELHO = ["board", "conselho", "conselheiro", "conselheira"]

ESCOPO_GLOBAL = ["global", "emea", "value chain", "americas", "south america",
                 "latam", "svp"]

# "Global Title: Director" e "Global Markets" precisam sair do título ANTES de
# qualquer análise, e não só do teste de escopo. O LinkedIn brasileiro usa o
# primeiro para declarar nível interno — o cargo de verdade é o que vem antes —
# e o segundo é jargão de headline. Duas coisas quebram se não limpar:
#   · "Senior Trading Manager | Global Title: Director" vira linha global (24)
#     em vez de N-2 (31), porque casa "global";
#   · e vira senioridade 12 em vez de 9, porque casa "director".
# O segundo erro é mais traiçoeiro: infla a cadeia para 38 e joga a pessoa para
# o topo da fila. Por isso a limpeza é compartilhada, não local ao eixo.
_LIXO_TITULO = [
    re.compile(r"global\s+title\s*:?\s*[a-zA-Z.]+", re.I),
    re.compile(r"global\s+markets", re.I),
]


def titulo_analise(titulo):
    """Título sem as anotações que o LinkedIn usa para nível interno."""
    t = titulo or ""
    for rx in _LIXO_TITULO:
        t = rx.sub(" ", t)
    return t

FORA_DO_PAIS = ["holanda", "suica", "genebra", "rotterdam", "amsterda",
                "madri", "missouri", "singapura", "londres", "argentina",
                "buenos aires", "paraguai", "uruguai", "chile", "eua",
                "estados unidos"]

# escada de senioridade — primeira regra que casa vence
SENIORIDADE = [
    (15, ["board", "conselho", "vp", "vice president", "svp", "cfo", "ceo",
          "coo", "cio", "cto", "chief", "global head", "sr. director",
          "diretor-presidente", "diretora executiva", "diretor executivo",
          "presidente", "superintendente corporativo"]),
    (12, ["diretor", "diretora", "director", "superintendente"]),
    (9,  ["gerente executivo", "gerente executiva", "gerente sr",
          "gerente senior", "gerente sênior", "senior manager", "head", "lead"]),
    # trader antes de gerente/manager: "Trading Manager" é mais sênior que
    # "gerente" e casaria em 6 se a escada testasse manager primeiro.
    (9,  ["trader", "trading manager"]),
    (6,  ["gerente", "manager", "gestor", "gestora"]),
    (3,  ["coordenador", "coordenadora", "especialista", "supervisor",
          "supervisora", "consultor", "consultora", "lider", "líder"]),
]

ETAPA_FLOW = {"placement": 20, "shortlist": 16, "entrevista": 11,
              "previa": 6, "prévia": 6, "mapeamento": 3, "on hold": 3}

ACESSO = {
    "na_empresa":       (8, "Na empresa, confirmado no perfil"),
    "ex_colaborador":   (6, "Ex-colaborador em outra empresa — fala com mais liberdade"),
    "ex_jv":            (5, "Ex-JV / empresa que saiu do grupo"),
    "sem_empregador":   (4, "Perfil sem empregador visível"),
    "nao_verificada":   (3, "Situação não verificada"),
    "url_quebrada":     (2, "URL do CRM quebrada"),
    "nunca_trabalhou":  (0, "Nunca trabalhou lá (cadastro errado)"),
}


# ─────────────────────────── resultado ───────────────────────────

@dataclass
class Resultado:
    total: float
    faixa: str
    eixos: dict
    cadeia_rotulo: str
    notas: list = field(default_factory=list)


def faixa_de(total):
    if total >= 80: return "A+"
    if total >= 70: return "A"
    if total >= 55: return "B"
    if total >= 40: return "C"
    return "D"


# ─────────────────────────── eixo 1 · cadeia (0–38) ───────────────────────────

def eixo_cadeia(p):
    """Árvore de decisão. Primeira regra que casa vence — a ordem é o que faz
    funcionar. Devolve (pontos, rótulo legível)."""
    titulo, local = titulo_analise(p["titulo"]), p.get("local", "")

    # 1. conselho — acima do alvo
    if contem(titulo, CONSELHO) or p.get("funcao") == "conselho":
        return 14, "Conselho — acima do alvo"

    global_ = (contem(titulo, ESCOPO_GLOBAL) or p.get("escopo") == "global"
               or contem(local, FORA_DO_PAIS))
    sen = eixo_senioridade(p)[0]

    # 2. função corporativa — ANTES da cadeia de negócio
    if contem(titulo, CORPORATIVO) or p.get("funcao") == "corporativo":
        if sen >= 12 and not global_:
            return 26, "Par (N0) — diretoria de função corporativa, comitê local"
        if sen >= 12:
            return 12, "Função corporativa com escopo global — fora do P&L do país"
        return 10, "Função corporativa abaixo de diretoria"

    # 3. cadeia do negócio
    if contem(titulo, NEGOCIO) or p.get("funcao") == "negocio":
        if global_:
            return 24, "Linha global da mesma cadeia — conhece o mundo dele, fora do time"
        if sen >= 12: return 38, "N-1 — diretoria de linha dentro do P&L do país"
        if sen >= 9:  return 31, "N-2 — gerência sênior/head dentro da cadeia"
        if sen >= 6:  return 22, "N-3 — gerência dentro da cadeia"
        return 13, "N-4 — coordenação/análise dentro da cadeia"

    # 4. sobra
    if sen >= 12 and not global_:
        return 26, "Diretoria no país, fora da cadeia comercial"
    return 8, "Sem relação funcional com o negócio do alvo"


# ─────────────────────────── eixo 2 · convívio (0–27) ───────────────────────────

def eixo_convivio(p, alvo, ano=ANO_CORRENTE):
    """min(24, anos × 2) + 3 se dividiu a fase de mesa. Sem histórico: 5 fixos."""
    if p.get("sem_hist") or not p.get("historico"):
        return 5, "sobreposição estimada, não medida", None

    ini = max(p["inicio"], alvo["entrada"])
    fim = min(p["fim"] or ano, ano)
    anos = max(0, fim - ini)
    pts = min(24, anos * 2)

    detalhe = f"{anos} anos na empresa junto com ele"
    mesa = False
    if p.get("mesa"):
        m0, m1 = alvo["fase_mesa"]
        # duas condições ao mesmo tempo: natureza do cargo E janela que cruza
        if ini < m1 and fim > m0:
            pts, mesa = min(27, pts + 3), True
            detalhe += f" — dividiram a fase de mesa, de {m0} a {m1}"

    v0, v1 = alvo["fase_vp"]
    if ini < v1 and fim > v0:          # não pontua, entra na frase
        detalhe += f"; estava lá quando ele era VP, de {v0} a {v1}"

    return pts, detalhe, {"anos": anos, "mesa": mesa}


# ─────────────────────────── eixo 3 · senioridade (0–15) ───────────────────────────

def eixo_senioridade(p):
    titulo = titulo_analise(p["titulo"])
    for pts, termos in SENIORIDADE:
        if contem(titulo, termos):
            return pts, f"{pts} pts na escada de cargo"
    return 1, "1 pt — fora da escada"


# ─────────────────────────── eixo 4 · Flow (0–20) ───────────────────────────

def eixo_flow(p):
    base = ETAPA_FLOW.get(normalizar(p.get("etapa", "")), 0)
    rot = f"chegou a {p.get('etapa','—')}"
    if p.get("socio"):
        base = min(20, base + 1)      # já existe dono da conversa
        rot += ", originado por sócio"
    return base, rot


# ─────────────────────────── eixo 5 · acesso (0–8) ───────────────────────────

def eixo_acesso(p):
    return ACESSO.get(p.get("situacao", "nao_verificada"), (3, "Situação não verificada"))


# ─────────────────────────── composição ───────────────────────────

def pontuar(p, alvo, ano=ANO_CORRENTE):
    cad, cad_rot = eixo_cadeia(p)
    con, con_rot, _ = eixo_convivio(p, alvo, ano)
    sen, _ = eixo_senioridade(p)
    flw, flw_rot = eixo_flow(p)
    acc, acc_rot = eixo_acesso(p)

    # Cadastro errado zera tudo: se o histórico público não registra a
    # passagem, não há convívio a medir e o canal não existe.
    if p.get("situacao") == "nunca_trabalhou":
        cad = con = sen = flw = 0

    bruto = cad + con + sen + flw + acc
    total = round(bruto / TETO_TOTAL * 100, 1)

    notas = []
    if p.get("sem_hist"):
        notas.append("Convívio estimado — histórico não coletado.")
    if p.get("ressalva"):
        notas.append(p["ressalva"])

    return Resultado(
        total=total, faixa=faixa_de(total),
        eixos={"cadeia": cad, "convivio": con, "senioridade": sen,
               "flow": flw, "acesso": acc},
        cadeia_rotulo=cad_rot,
        notas=notas,
    ), {"convivio": con_rot, "flow": flw_rot, "acesso": acc_rot,
        "canal": frase_canal(cad)}


def ordenar(pessoas, alvo, ano=ANO_CORRENTE):
    """Fila estritamente ordenada. Desempate: cadeia, depois convívio, depois
    acesso, depois nome — para a ordem ser estável entre rodadas."""
    saida = []
    for p in pessoas:
        r, rot = pontuar(p, alvo, ano)
        saida.append({**p, "_r": r, "_rot": rot})
    saida.sort(key=lambda x: (-x["_r"].total, -x["_r"].eixos["cadeia"],
                              -x["_r"].eixos["convivio"], -x["_r"].eixos["acesso"],
                              x["nome"]))
    for i, x in enumerate(saida, 1):
        x["_pos"] = i
    return saida

# ─────────────────────────── frase de canal ───────────────────────────
# O rótulo da cadeia diz ONDE a pessoa está. A frase de canal diz o que
# passava entre ela e o alvo — é isso que a pessoa vai falar em voz alta na
# reunião, e por isso é frase pronta e não jargão de score.
CANAL = {
    38: "Diretoria de linha respondendo direto a ele: demanda e cobrança na mesma mesa.",
    31: "Um degrau abaixo: reporta a um diretor que responde a ele, então aparecia nas reuniões de linha.",
    26: "Par de comitê: mesma mesa de liderança, sem relação de reporte.",
    24: "Linha global da mesma cadeia: cruzava com ele em fórum de negócio, não no time dele.",
    22: "Dois degraus abaixo: o assunto dele chegava filtrado por dois níveis.",
    14: "Assento de conselho: fala com ele de cima, o que torna o pedido desconfortável.",
    13: "Base da cadeia: produzia o número que subia, sem contato direto frequente.",
    12: "Função corporativa fora do país: mesmo grupo, outro P&L.",
    10: "Função de apoio abaixo de diretoria: conhece a operação, não a mesa dele.",
    8:  "Sem canal funcional: contato eventual de corredor, no máximo.",
    0:  "Sem canal — a passagem pela empresa não se confirma.",
}


def frase_canal(pontos_cadeia):
    return CANAL.get(pontos_cadeia, CANAL[8])
