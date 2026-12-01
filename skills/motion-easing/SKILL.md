---
name: motion-easing
description: Use em toda animacao (video em motion ou UI) para escolher a curva de cada movimento - entrada ease-out, saida ease-in, interface com mola de overshoot leve, nada linear - mais anchor point, ritmo e motion blur, e para auditar curvas.
---

# Motion Easing

## Objetivo
Tirar a cara robotica do motion. Linear comeca e para de uma vez; cada movimento ganha a curva do papel dele.

## Quando usar
- Ao criar, editar ou revisar qualquer animacao: video em codigo (HyperFrames, Remotion, RAEA, canvas) ou UI
  (CSS, Motion/Framer Motion, React Native Reanimated, SwiftUI).
- Ao auditar um projeto atras de curvas lineares ou overshoot exagerado.

## Quando nao usar
- Movimento continuo sem comeco nem fim na tela (esteira de texto, rotacao de loop, spinner, barra que segue o
  tempo real do audio ou do upload): ai linear e o certo.
- Ajuste de performance de animacao: `animation-performance`.

## A regra

| Papel | Curva | Efeito |
|---|---|---|
| Entrada (aparece) | ease-out | chega rapido e freia, como pousado por uma mao firme |
| Saida (vai embora) | ease-in | comeca devagar e acelera para longe; mais curta que a entrada |
| Interface (botao, card, balao, notificacao, selo, toggle) | mola, overshoot leve | passa um pouco do alvo e assenta, uma vez so |
| Ja na tela de A a B (camera, pan, morph) | ease-in-out | acelera e freia |
| Nada linear | - | inclusive fade de opacidade |

## Valores

| Uso | GSAP / HyperFrames | Remotion / RAEA | CSS | Motion (Framer) / SwiftUI |
|---|---|---|---|---|
| Entrada | `power3.out` (forte `power4.out`/`expo.out`) | `Easing.out(Easing.cubic)` ou `power3.out` do kit | `cubic-bezier(0.23, 1, 0.32, 1)` | `ease: "easeOut"` / `.easeOut` |
| Saida | `power2.in` | `Easing.in(Easing.quad)` | `cubic-bezier(0.55, 0, 1, 0.45)` | `ease: "easeIn"` / `.easeIn` |
| Interface | `back.out(1.2)` (5,3%) | `spring({ frame, fps, config: { damping: 18, stiffness: 170 } })` (5%) | `cubic-bezier(0.34, 1.3, 0.64, 1)` (3%) | `type: "spring", bounce: 0.15` / `.spring(duration: 0.4, bounce: 0.15)` |
| Ja na tela | `power2.inOut` | `Easing.inOut(Easing.cubic)` | `cubic-bezier(0.65, 0, 0.35, 1)` | `ease: "easeInOut"` / `.easeInOut` |

- Duracoes: video, entrada 0,25-0,5 s e saida 60-70% disso; UI, entrada 150-300 ms e saida 100-200 ms.
- Teto de overshoot: 8%. `back.out(1.7)` (padrao do GSAP) da 10%; o `spring` padrao do Remotion/RAEA (damping
  10, stiffness 100) da 16%: nao usar sem config.
- Overshoot leve nao e bounce: quicar varias vezes (`elastic`, `bounce.out`) fica fora.
- Texto e legenda entram com ease-out, nao com mola.

## Alem da curva
- **Ritmo variado:** escalone 40-80 ms entre elementos de um grupo; maior = um pouco mais lento.
- **Anchor point** (`transform-origin`): escala e rotacao partem de onde o objeto se prende. Botao, selo e preco
  do centro; balao do canto da cauda; barra e sublinhado da borda onde nascem (`0% 50%`); card que balanca do
  topo (`50% 0%`); popover da origem do gatilho.
- **Motion blur** (so video): em deslocamento rapido (> ~40 px por quadro a 30 fps). Cena inteira: render a 4x o
  fps (tudo derivado de segundos, nada de tabela em quadro a 30) e
  `ffmpeg -vf "tmix=frames=4,select='eq(mod(n\,4)\,3)',setpts=N/30/TB"`; `framestep=4` sozinho
  mistura quadros vizinhos da filmagem. Prova: PSNR de quadro parado contra o render normal >= 40 dB.
  Um elemento: 3-5 copias em sub-tempos com opacidade decrescente. `filter: blur()` borra para todos os lados: nao serve.

## Workflow
1. Classifique cada elemento animado: entrada, saida, interface, ja na tela ou continuo.
2. Aplique a curva da tabela; escreva o `transform-origin` sempre que houver escala ou rotacao.
3. Audite: `grep -rnE '"(none|linear)"|ease: *"none"|Easing\.linear|transition-timing-function: *linear|ease: *"linear"' <src>`
   e confira tweens sem ease explicito (cada motor tem um padrao; no GSAP e `power1.out`, mas portes caseiros
   costumam cair em linear).
4. Video: quadros fixos nao mostram curva. Compare em camera lenta (`ffmpeg -vf "setpts=4*PTS"`) lado a lado.

## Saida obrigatoria
- Tabela elemento x papel x curva x duracao x origin, com `arquivo:linha`.
- Saida do grep de linear, cada ocorrencia trocada ou justificada como continua.

## Criterios de aceite
- Nenhuma curva linear fora das excecoes justificadas.
- Overshoot <= 8%, um passe so, so em interface.
- Saida mais curta que a entrada.

## Arquivos de apoio
- Video: `motion-video-director`, `hyperframes-animation`. UI: `apple-design`, `emil-design-eng`, `animate`.

## Exemplos de uso
- Claude Code: `/motion-easing Audite as curvas de motion/index.html.`
- Codex: `$motion-easing Troque as curvas lineares do modal por entrada, saida e mola.`
