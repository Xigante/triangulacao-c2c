# Triangulação de contato

**[Demonstração ao vivo →](https://xigante.github.io/triangulacao-c2c/demo.html)**

Dado um executivo-alvo, o sistema responde uma pergunta só: **quem, dentro de uma base de
pessoas que passaram pela mesma empresa, é o melhor canal para chegar nele** — na ordem, e
com o que falar.

A saída não é uma lista de nomes. É uma fila estritamente ordenada em que cada pessoa vem
com quatro frases prontas para dizer em voz alta numa reunião:

| | |
|---|---|
| **Por que** | a função dela em relação ao negócio do alvo |
| **Canal** | o que passava entre os dois — a relação de reporte |
| **Juntos** | quanto tempo, e em qual fase da carreira do alvo |
| **Origem** | de onde a pessoa veio no funil: projeto e etapa alcançada |

A ordem sai de cinco eixos de pontuação, especificados em **[METODO.md](METODO.md)**.

## Todos os dados públicos aqui são inventados

O sistema real roda sobre base de candidatos de uma consultoria de executive search, com
pessoas físicas identificadas, carteira de clientes e etapa de funil de cada candidato.
**Nada disso está neste repositório.**

O que está aqui é o motor e uma base sintética construída para exercitá-lo: 22 pessoas
fictícias desenhadas para acionar cada caminho da árvore de decisão — N-1 até N-4, par de
comitê, linha global, assento de conselho, ex-colaborador, ex-JV, vínculo a confirmar e
cadastro errado. Se um caminho não estivesse coberto, o demo não provaria o motor.

## O que tem no repositório

```
demo.html         a demonstração — página única, autocontida, sem dependência
score.py          o motor: cinco eixos, normalização, desempates
testes.py         38 testes, sem framework — python3 testes.py
gerar_dados.py    a base sintética e o porquê de cada pessoa nela
build_demo.py     monta o demo.html a partir do motor
METODO.md         a especificação completa do score
dados-demo.json   a base em JSON, para quem quiser rodar outro motor por cima
```

Sem build, sem `node_modules`, sem instalação. `python3 testes.py` e `python3 build_demo.py`
rodam com a biblioteca padrão.

Antes de cada publicação, um script de barreira varre todos os arquivos acima contra a lista
de nomes de pessoa, empresas e seriais de projeto extraídos dos materiais reais, e falha com
código de saída 1 se encontrar qualquer um. Esse script fica fora do repositório — ele
carrega justamente a lista que não pode ser publicada. Ele já pegou uma coisa: um nome de
cliente real que eu havia usado como exemplo neste README.

## O sistema em produção

Este repositório é a parte publicável de um pipeline de cinco fases que roda na consultoria
onde eu trabalho:

1. **Levantamento** — consulta numa view de data warehouse que cruza onde o candidato está
   hoje com em que projeto ele está. Filtro por `LIKE` case-insensitive, nunca igualdade: o
   campo de empresa é texto livre preenchido a partir da experiência declarada, então o mesmo
   grupo aparece como três strings diferentes — a holding, a razão social do braço brasileiro
   e a joint venture. E uma dessas três costuma ter deixado de ser a empresa-alvo depois de
   uma venda de participação, o que muda o recorte. Quem decide o recorte é quem pediu, não
   o pipeline: o achado é reportado, não resolvido no silêncio.
2. **Validação** — confere cargo e vínculo de cada pessoa contra o perfil público. É a fase
   que revela as duas coisas que mais estragam a fila: gente que saiu da empresa há um ano
   com o cargo ainda bonito no CRM, e cadastro apontando passagem que o histórico não
   confirma.
3. **Triangulação** — o que está neste repositório.
4. **Registro** — upsert no CRM com busca de duplicata em três camadas antes de escrever, e
   o contexto indo numa nota em vez de campo novo: nota não dispara workflow e não suja o
   schema.
5. **Entregáveis** — a planilha filtrável e o briefing HTML da reunião.

Escala de uma rodada real: **54 canais validados em 11 empresas** num levantamento, e **24
canais de faixa A+ e A para um único alvo** em outro.

## Três decisões que custaram retrabalho

**A checagem de função corporativa vem antes da cadeia de negócio.** Sem isso, um título
como "VP HR Business Partner Commercial" cai como liderança comercial por causa da palavra
`commercial`, pontua 38 no eixo de cadeia e vai para o topo da fila. A ordem das regras é o
que faz a árvore funcionar, não a lista de termos.

**"Global Title: Director" sai do título antes de qualquer análise.** O LinkedIn brasileiro
usa a expressão para declarar nível interno, não escopo geográfico. Sem limpar, um Senior
Trading Manager em São Paulo casa `global` e vira linha global — e, pior, casa `director` e
infla a senioridade de 9 para 12, o que empurra a cadeia de 31 para 38. Esse segundo erro é
o traiçoeiro: não parece errado na tela, só reordena a fila. Foi um teste que pegou, não uma
leitura de código.

**Cadastro errado zera os quatro eixos que dependem da passagem pela empresa.** Se o
histórico público não registra a passagem, não existe convívio a medir e o canal não existe.
Devolver zero e dizer o motivo é mais útil que devolver um número pequeno que alguém vai
tratar como canal ruim em vez de canal inexistente.

## O que o sistema não afirma

Organograma abaixo de diretoria raramente é público. A posição na cadeia é **inferência
marcada como inferência** — "reporte direto provável", nunca "reporta a". Afirmar linha de
reporte como fato é o erro mais fácil de cometer aqui e o mais caro numa reunião, porque
quem lê vai repetir em voz alta na frente do cliente.

Convívio sem histórico coletado recebe pontuação fixa e sai com a ressalva "sobreposição
estimada, não medida". Dado meio-validado apresentado como validado é pior que dado cru.

## Licença

Código sob MIT. O método de pontuação foi desenvolvido no meu trabalho na FLOW Executive
Finders e está documentado aqui com o conhecimento da casa.

---

Pedro Albertasse · [portfólio](https://xigante.github.io/) ·
[LinkedIn](https://www.linkedin.com/in/pedro-albertasse) · albertasse.dev@gmail.com
