# Régua de copy

Duas camadas. As travas dizem se a copy **pode** sair. As notas dizem se ela é **boa**. Uma trava reprovada derruba a peça, não importa a nota.

A nota mede o ofício do texto. Quem decide se a copy vende é a conta de anúncios. Por isso toda peça aprovada sai com uma hipótese de teste.

## Regras de quem avalia

1. **Quem escreveu não dá nota.** O autor lê o que quis dizer, não o que está escrito.
2. **Avalie o que está na página.** Intenção não conta.
3. **Comece do 5.** Suba ou desça só com uma linha da copy citada como evidência.
4. **Nota sem conserto não vale.** Para cada critério, diga o que levaria a nota 2 pontos acima. De 8 para cima, diga o que levaria ao 10 ou escreva "nada que valha o esforço".
5. **9 e 10 são raros.** Só quando você não consegue apontar melhora que valha o esforço.
6. **Com controle, compare.** Se existe uma peça validada, diga por critério se a nova é melhor, igual ou pior.
7. **Sem briefing, não aprove.** As travas 1, 2 e 3 ficam "não verificado" e o veredito máximo é AJUSTA.

## Travas

Responda sim, não ou não verificado. Um "não" basta para o veredito NÃO PUBLICA.

"Não verificado" não reprova, mas vai escrito no veredito como pendência: *"PUBLICA, com a trava 7 a conferir"*.

| # | Trava | Pergunta | Como conferir |
|---|-------|----------|---------------|
| 1 | Verdade | Toda afirmação da marca tem fonte no briefing? | Liste as afirmações na tabela do laudo, cada uma com sua fonte. Sem fonte, reprova. |
| 2 | Oferta fiel | A oferta é a do briefing e cada ressalva está visível junto da afirmação que ela limita? | Compare preço, pagamento, garantia e validade campo a campo. Veja "ressalva visível" abaixo. |
| 3 | Regras | Respeita as regras da plataforma, do setor e do cliente listadas no briefing? | Rode o `checar.py` com `--proibidas` para os termos vetados. Veja "característica pessoal" abaixo. |
| 4 | Formato | Cabe nos limites do canal? | `checar.py` sem ERRO de `limite`. Na Meta o script só avisa: título ou descrição cortados não reprovam aqui, descontam em Clareza. |
| 5 | Uma ação | A peça pede só a ação do briefing? | Veja "um pedido" abaixo. |
| 6 | Cara de IA | Livre dos vícios mecânicos? | `checar.py` sem ERRO de vício. Os vícios que só o olho pega descontam na nota de Voz, não reprovam aqui. |
| 7 | Continuidade | A promessa do anúncio é a mesma do destino do clique? | Página: o título repete a promessa. WhatsApp: a primeira resposta da loja confirma a mesma oferta. Sem acesso ao destino, "não verificado". |

### O que conta como afirmação (trava 1)

Afirmação é o que a marca promete ou declara sobre si: número, prazo, preço, depoimento, resultado, comparação, nota de avaliação.

| Tipo de linha | Fonte aceita |
|---------------|--------------|
| Promessa ou fato da marca | Folha de provas (P1, P2...) |
| Dor, situação ou fala de quem lê, inclusive em pergunta | Banco de frases (C1, C2...) |
| O que acontece depois do pedido ("a gente responde se fica pronto hoje") | Seção 1 do briefing: a ação e o destino. Prazo de resposta ("em 5 minutos") é promessa e pede linha na folha |
| Cena que ilustra | Não precisa de fonte, desde que não prometa nada que a loja tenha de entregar |

*"Toma um café enquanto espera"* promete café. Sem linha na folha, vira `[FALTA: ...]` ou sai.

A coluna de ressalva da folha é condição, não fato. *"Em estoque na loja"* autoriza *"se a lente estiver em estoque"*. Não autoriza *"a gente tem em estoque"*.

Ressalva que falta é assunto da trava 2, não desta.

### Ressalva visível (trava 2)

A ressalva precisa estar **junto** da afirmação que ela limita (mesma frase ou frase vizinha, antes ou depois) e com a **mesma visibilidade**:

- Afirmação na arte: a ressalva está na arte.
- Afirmação antes do "ver mais" do texto: a ressalva também está antes do corte. O `checar.py` mostra onde o corte cai.
- Afirmação no título ou na descrição: a ressalva está no próprio campo, na arte ou antes do corte do texto.

Oferta com muita ressalva não cabe antes do corte. Ou vão as duas para a arte, ou as duas para depois do corte. Preço à vista com a ressalva escondida é a única saída proibida.

Ressalva escondida, ausente ou presa a outra afirmação reprova. Peça que não traz a oferta do briefing, ou traz outra, também reprova.

### Característica pessoal (trava 3)

Na Meta, a copy não pode afirmar nem sugerir característica pessoal de quem lê, e saúde entra nisso. Sugere quando a frase diz ou pressupõe uma condição ou um diagnóstico da pessoa: *"Você tem miopia?"*, *"Sua vista está cansada?"*. Falar do produto ou de uma situação não sugere: *"Óculos pronto em 1 hora"*, *"Duas semanas esperando o óculos?"*. Em dúvida, marque "não verificado" e confira a política vigente.

### Um pedido (trava 5)

Pedido é toda frase que manda a pessoa fazer algo. A peça passa quando todos os pedidos levam à ação do briefing. Repetir a mesma ação com outras palavras passa. Um convite com outro destino reprova: *"Venha conhecer a loja"* numa peça cuja ação é mandar mensagem no WhatsApp.

## Notas

Sete critérios, de 0 a 10. Em anúncio e em vídeo, **gancho vale peso 2**.

Leia a copy em voz alta e passe pela lista "só o olho pega" de `cara-de-ia.md` **antes** de dar as notas.

### 1. Gancho
Cubra tudo menos o gancho. A pessoa certa para? Dá para saber para quem é e por que continuar?

O gancho é a frase da arte no estático, os 3 primeiros segundos no vídeo e a primeira linha na legenda.

- **3**: serve para qualquer marca do setor. *"Descubra o óculos perfeito para você."*
- **6**: fala da categoria e traz um fato, mas não dá motivo para parar. *"Óculos de grau a partir de R$ 299."*
- **9**: uma cena ou fato que só esse público reconhece, na fala dele, com tensão ou prova. *"Duas semanas esperando o óculos? Aqui o seu fica pronto em 1 hora."*

Desça 2 pontos quando as partes se repetem: em vídeo, duas das três partes (cena, fala, texto na tela) dizendo a mesma coisa; em estático, título que repete a arte.

### 2. Clareza
Um desconhecido lê uma vez, por 5 segundos. Ele sabe dizer o que é, para quem é e o que fazer?

- **3**: precisa reler, ou sai sem saber o que está sendo vendido.
- **6**: entende o produto, mas não a oferta ou o próximo passo.
- **9**: repete a oferta com as próprias palavras depois de uma leitura.

### 3. Especificidade
Teste da troca: ponha o nome do concorrente no lugar. A copy continua valendo?

- **3**: adjetivos no lugar de fatos. Qualquer concorrente assinaria.
- **6**: tem preço ou prazo, mas o resto é genérico.
- **9**: números, nomes, lugares e cenas que só essa marca pode dizer.

### 4. Língua do cliente
A copy usa as palavras e as dores do banco de frases do briefing? Está no nível certo para o que a pessoa já sabe?

- **3**: fala de marca, palavras que cliente nenhum usa.
- **6**: dor certa, dita com palavras de quem vende.
- **9**: dá para apontar a frase do cliente que originou cada linha forte.

Sem banco de frases no briefing, a nota máxima aqui é 6.

### 5. Oferta e prova
Fica claro o que a pessoa ganha, por que acreditar e por que agir agora?

- **3**: pede a ação sem dizer o que se ganha, ou promete sem prova.
- **6**: oferta clara, prova fraca ou sem motivo para agir agora.
- **9**: ganho, prova que quem lê pode conferir e motivo real de prazo, os três na peça.

### 6. Ação
O pedido diz o que fazer, o que a pessoa recebe e o que acontece depois? O atrito é baixo?

- **3**: "Saiba mais", "Clique aqui".
- **6**: ação clara, sem dizer o que vem depois.
- **9**: *"Mande a foto da receita no WhatsApp e a gente responde se fica pronto hoje."*

### 7. Voz
Soa como uma pessoa daquela marca falando com outra pessoa?

- **3**: tom de panfleto ou de robô. Frases do mesmo tamanho, fecho com frase de efeito.
- **6**: correto e neutro, sem ninguém por trás.
- **9**: ritmo que varia, uma escolha de palavra que a marca faria e a concorrente não.

Cada achado da lista "só o olho pega" entra aqui, citado, e desce 1 ponto.

### Variedade (só em lote)

Lote é um conjunto de variações da **mesma peça**, feitas para testar umas contra as outras. Peças de briefings ou propostas diferentes avaliadas juntas não são lote.

No lote, dê uma nota única ao conjunto, fora da média de cada peça: as variações testam motivos diferentes para agir, ou são a mesma ideia reescrita?

- **3**: mesmo ângulo com sinônimos.
- **6**: dois ângulos de verdade, o resto é reescrita.
- **9**: cada variação fala com um recorte ou uma motivação diferente, e as frases abrem de jeitos diferentes.

Abaixo de 7, o lote volta para a etapa de ângulos, mesmo com peças aprovadas.

## Veredito

Média ponderada = soma de (nota × peso) ÷ soma dos pesos.

Leia a tabela de cima para baixo. Vale a primeira linha que se aplicar.

| Veredito | Quando |
|----------|--------|
| **NÃO PUBLICA** | Alguma trava com "não". |
| **REFAZ** | Média abaixo de 6. O problema está no ângulo ou na oferta. Reescrever frases não resolve. |
| **AJUSTA** | Média abaixo de 8, ou algum critério abaixo de 7, ou briefing ausente. |
| **PUBLICA** | O resto: travas sem "não", média 8 ou mais, nenhum critério abaixo de 7. |

Em NÃO PUBLICA, diga também para onde a peça vai depois de destravada: AJUSTA, REFAZ ou PUBLICA.

Limite de duas rodadas de conserto de texto. Na terceira, volte para a etapa de ângulos. Linha que falta na folha de provas não conta como rodada: é pendência de quem preenche o briefing.

Com várias peças, o ranking ordena por veredito e, no empate, pela média.

## Laudo

````markdown
# Laudo: <peça>

Avaliador: independente | autoavaliação
Controle: <peça de comparação ou "sem controle">

## Checagem mecânica
```
<comando usado e saída inteira do checar.py>
```

## Travas
| # | Trava | Passa? | Evidência |

### Afirmações
| Campo | Afirmação | Fonte (P ou C) | Ressalva exigida | Está junto e visível? |

## Notas
| Critério | Peso | Nota | Linha que justifica | O que sobe 2 pontos |

Média ponderada: <n>

## Veredito: PUBLICA | AJUSTA | REFAZ | NÃO PUBLICA
<pendências de "não verificado"; em NÃO PUBLICA, para onde vai depois de destravada>

## Consertos, do mais grave ao mais leve
1. <linha atual> → <o que mudar e por quê>

## Hipótese de teste (só com veredito PUBLICA)
<métrica> contra <comparação>, em <público>: espera-se <direção e tamanho>.
````

A hipótese precisa poder perder. *"Vai conectar com o público"* não perde nunca. *"CTR maior que o do controle no público frio do bairro"* perde.

Sem controle, compare com a média da conta nessa métrica. Em conta nova não há com o que comparar: no lugar da hipótese, escreva "linha de base" e a métrica que será registrada. A próxima peça testa contra ela.
