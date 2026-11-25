---
name: copy-montar
description: Use para escrever copy em português ou gerar ideias, ângulos e ganchos (anúncio, roteiro de vídeo, legenda, carrossel, WhatsApp, página). Vai do briefing à nota antes de entregar.
---

# Copy: montar

## Objetivo
Escrever copy que nasce de fatos e da fala do cliente, com mais de um ângulo posto no papel, e que só sai depois de passar pela régua de `copy-avaliar`.

## Quando usar
- Qualquer texto para vender ou chamar atenção: anúncio, gancho, roteiro, legenda, carrossel, mensagem de WhatsApp, página.
- Pedido de ideias, ângulos ou ganchos, mesmo sem texto final.

## Quando nao usar
- Só dar nota ou comparar copy pronta: `copy-avaliar`.
- Ótica cliente da Vostok: as skills da casa (`criativos-estaticos-otica`, `proposta-criativos-otica`, `vostok-video`) decidem formato, oferta e o que já foi validado. Esta entra como método de texto e como régua.

## Entradas esperadas
- O briefing de `briefing.md`. Com campo faltando, pergunte uma vez. O que continuar faltando sai como `[FALTA: ...]`.

## Workflow

Cada etapa tem uma saída. Sem ela, a próxima não começa.

| # | Etapa | O que fazer | Skill de apoio | Saída |
|---|-------|-------------|----------------|-------|
| 0 | Diagnóstico | A: do zero. B: já tem rascunho com voz, então restaure, não substitua. C: ajuste de uma linha, mude só ela e pule para a etapa 8. | `copywriting` | Uma linha com a letra e o motivo |
| 1 | Briefing | Preencher `briefing.md`, com a folha de provas numerada. | | Briefing preenchido |
| 2 | Língua do cliente | Juntar frases reais sem arrumar. Agrupar por dor, gatilho, desejo e objeção. | `customer-research` | Banco de frases numerado |
| 3 | Oferta | Dizer a oferta em uma frase. Ver qual alavanca ela move: resultado, confiança de que funciona, tempo até o resultado, esforço. Sem motivo real para agir agora, diga isso. Não invente urgência. | `offers` | Oferta em uma frase + a alavanca |
| 4 | Ângulos | 3 a 5 motivos diferentes para agir (dor, resultado, prova, curiosidade, comparação, identidade, contrário). Para cada um: recorte do público, frase do cliente que o origina, prova que o sustenta, o que a pessoa já sabe. Escolher 1 ou 2 e dizer por quê. | `ad-creative`, `marketing-psychology` | Tabela de ângulos com fontes |
| 5 | Ganchos | 5 ou mais por ângulo escolhido, cada um de uma jogada diferente. Em vídeo, escrever as três partes: cena, fala, texto na tela. | `ad-creative` (`references/hook-system.md`) | Matriz de ganchos |
| 6 | Texto | Escrever por unidade (gancho, corpo, prova, ação). Em cada unidade: 2 ou 3 candidatos, fica o melhor, conserta-se o pior defeito dele e não se mexe mais nela. | `copywriting` | Rascunho completo |
| 7 | Ação | Um pedido só: verbo + o que a pessoa recebe + o que acontece depois. | | Chamada final |
| 8 | Edição | As varreduras de `copy-editing`, a parte "só o olho pega" de `cara-de-ia.md` e o `checar.py` até não sobrar ERRO. | `copy-editing` | Saída do script sem ERRO |
| 9 | Nota | Laudo de `copy-avaliar`, feito por quem não escreveu. Consertar do pior critério para o melhor. Duas rodadas no máximo. Na terceira, voltar à etapa 4. | `copy-avaliar` | Laudo com veredito |
| 10 | Entrega | Montar a saída abaixo. | | |

### Três perguntas para cada linha (etapa 6)
1. **Dá para ver?** Cena, objeto ou número ganha de abstração.
2. **Dá para provar?** Tem linha na folha de provas.
3. **O concorrente assinaria embaixo?** Se sim, a linha não serve.

Passou nas três, fica. Passou em duas, afie a fraca. Menos que isso, reescreva a partir do fato ou marque `[FALTA: ...]`.

A maior parte das linhas deve ser simples e direta. Uma peça aguenta um ou dois momentos de impacto, em geral o gancho e mais um. Com todas as linhas tentando impressionar, nenhuma impressiona.

### Estrutura por formato

| Formato | Estrutura | Atenção |
|---------|-----------|---------|
| Estático (Meta) | Frase na arte (`gancho`) + texto principal + título + descrição + frase de ação (`cta`) | O título não repete a arte: cada campo traz um fato novo. Só cerca de 125 caracteres do texto aparecem antes do "ver mais". Título até 40, descrição até 30. O botão tem rótulo fixo, escolhido numa lista: a frase de ação vai no fim do texto ou na arte. |
| Vídeo curto | Gancho em três partes (0 a 3 s) → ponte que continua a promessa do gancho (3 a 15 s) → prova ou demonstração → oferta → ação | A ponte não pode trocar de assunto para falar da marca. Trocar o gancho obriga a reescrever a ponte. |
| Legenda ou post | Primeira linha é o gancho → uma ideia → ação | A primeira linha é a única que todo mundo lê. |
| Carrossel | Capa é o gancho → uma ideia por card → último card é a ação | Cada card precisa dar motivo para passar ao próximo. |
| WhatsApp | Primeira linha diz quem fala e por quê → até 3 linhas → uma pergunta ou uma ação | Parece mensagem de pessoa, não de panfleto. |
| Página | Abertura (incômodo atual → como fica → caminho) → prova → como funciona → objeções → ação | O título da página continua a promessa do anúncio que trouxe a pessoa. |
| Google (pesquisa) | Até 15 títulos de 30 caracteres e 4 descrições de 90 | Cada título precisa fazer sentido sozinho e em qualquer combinação. |

## Saida obrigatoria
1. A copy final em campos (`gancho:`, `texto:`, `titulo:`, `descricao:`, `cta:`, `roteiro:`).
2. O ângulo escolhido e os descartados, uma linha cada.
3. A fonte de cada afirmação: número da folha de provas ou da frase do cliente.
4. O que ficou como `[FALTA: ...]` e a evidência que destravaria.
5. O laudo de `copy-avaliar`, com a hipótese de teste.

## Criterios de aceite
- Nenhum número, prazo, preço, depoimento ou resultado fora da folha de provas.
- Pelo menos 3 ângulos de motivações diferentes foram escritos antes de escolher.
- `checar.py` roda sem ERRO, com os termos vetados do briefing em `--proibidas`.
- Toda ressalva da folha de provas está junto da afirmação que ela limita e com a mesma visibilidade: afirmação na arte ou antes do "ver mais" pede ressalva no mesmo lugar.
- Cena que ilustra não promete o que a loja não entrega.
- O laudo veio de avaliador que não escreveu a copy, ou está marcado como autoavaliação.
- Com menos de 5 frases de cliente, a entrega diz "sem base de cliente".
- Afirmação pedida e sem prova não some em silêncio: a entrega diz qual é, por que não entrou e o que a destravaria.

## Arquivos de apoio
- `briefing.md`: modelo de briefing, folha de provas e banco de frases.
- `../copy-avaliar/regua.md`: a régua que vai julgar a copy. Leia antes de escrever.
- `../copy-avaliar/cara-de-ia.md`: vícios de IA em português.
- `../copy-avaliar/checar.py`: checagem mecânica.
- Skills instaladas: `customer-research`, `offers`, `marketing-psychology`, `ad-creative`, `copywriting`, `copy-editing`. Estão em inglês e pensadas para o mercado americano: use o método, escreva em português e deixe o briefing mandar nos fatos.

## Exemplos de uso
- "Monta um estático de Meta para a oferta de novembro da ótica."
- "Me dá 10 ganchos para um vídeo de 20 segundos sobre lente multifocal."
- "Reescreve esta legenda, mantendo a voz da dona da loja."
