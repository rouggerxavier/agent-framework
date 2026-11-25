---
name: copy-avaliar
description: Use para avaliar, dar nota, revisar ou comparar copy em português (anúncio, roteiro, legenda, página). Checagem mecânica, travas de verdade e formato, nota por critério com evidência e veredito.
---

# Copy: avaliar

## Objetivo
Dizer se uma copy pode sair, com uma nota que outra pessoa chegaria perto de repetir, e apontar o conserto que mais sobe essa nota.

## Quando usar
- "Avalia essa copy", "dá uma nota", "qual dessas é melhor", "posso subir esse anúncio?".
- Última etapa de `copy-montar`, antes de entregar.
- Comparar uma peça nova com uma já validada.

## Quando nao usar
- Escrever do zero: `copy-montar`.
- Analisar resultado de campanha que já rodou: `ads-performance-auditor` ou `ad-creative` (modo de iteração por dados).
- Revisar só gramática.

## Entradas esperadas
- A copy em campos, um por linha:
  - `gancho:` a frase da arte (estático), os 3 primeiros segundos (vídeo) ou a primeira linha (legenda). Texto pequeno da arte vai na linha de baixo, no mesmo campo.
  - `texto:` o texto principal do anúncio ou da legenda.
  - `titulo:` e `descricao:` os campos de mesmo nome do anúncio.
  - `cta:` a frase de ação que fecha o texto principal. Se ela for para a arte, escreva no campo `gancho`. O botão da Meta tem rótulo fixo, escolhido numa lista, e não entra aqui.
  - `roteiro:` a fala do vídeo.
- O briefing com a folha de provas (`../copy-montar/briefing.md`). Sem ele, as travas 1, 2 e 3 ficam "não verificado" e o veredito máximo é AJUSTA.
- Plataforma e, em vídeo, a duração alvo.
- Uma peça de controle, se existir.

## Workflow
1. **Separe quem avalia de quem escreveu.** Se você escreveu a copy nesta conversa, passe copy, briefing e `regua.md` para um agente novo, sem o histórico. Sem agente disponível, avalie e marque "autoavaliação" no laudo.
2. **Rode a checagem mecânica** e guarde a saída inteira:
   `python3 checar.py <arquivo> --plataforma meta|google [--segundos N] [--proibidas "termo 1,termo 2"]`
   Em `--proibidas` vão os termos vetados nas regras do briefing, inclusive nomes de concorrentes. Sem essa opção o script não checa termo vetado nenhum: confira no olho e diga isso no laudo.
3. **Responda as 7 travas** de `regua.md`. Preencha a tabela de afirmações: cada afirmação, sua fonte e se a ressalva está junto e visível.
4. **Leia em voz alta** e passe pela lista "só o olho pega" de `cara-de-ia.md`. O que achar entra na nota de Voz.
5. **Dê as notas** dos 7 critérios, começando do 5, com a linha da copy que justifica e o que subiria 2 pontos.
6. **Calcule a média ponderada e dê o veredito** pela tabela de `regua.md`, lida de cima para baixo.
7. **Liste os consertos**, do mais grave ao mais leve. Cada um cita a linha atual e diz o que mudar.
8. **Escreva a hipótese de teste** das peças com veredito PUBLICA.

Com mais de uma peça: um laudo por peça e, no fim, um ranking de uma linha por peça, por veredito e depois por média. Se as peças forem variações da mesma peça, dê também a nota de Variedade do lote.

## Saida obrigatoria
O laudo no formato do fim de `regua.md`: avaliador, saída do `checar.py`, travas, tabela de afirmações, notas, média, veredito com pendências, consertos e hipótese de teste.

## Criterios de aceite
- A saída inteira do `checar.py` está no laudo.
- Toda nota cita uma linha da copy.
- Nenhum veredito PUBLICA com trava reprovada, com critério abaixo de 7 ou sem briefing.
- Trava "não verificado" aparece no veredito como pendência.
- Autoavaliação está marcada como autoavaliação.
- Promessa da marca sem linha na folha de provas reprova a trava 1, mesmo que pareça verdadeira.

## Arquivos de apoio
- `regua.md`: travas, critérios com âncoras, veredito e formato do laudo.
- `cara-de-ia.md`: vícios de IA em português e como consertar.
- `checar.py`: limites de formato, vícios mecânicos e termos vetados. Níveis: ERRO, AVISO e NOTA. Teste: `python3 test_checar.py`.
- Skill `copy-editing`: as sete varreduras, para quem vai consertar.

## Exemplos de uso
- "Avalia este anúncio da ótica contra o que está rodando."
- "Qual destas três legendas eu subo?"
- "Dá uma nota neste roteiro de 30 segundos."
