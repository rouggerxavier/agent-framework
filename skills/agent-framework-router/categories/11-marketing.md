---
{
  "category": "marketing",
  "keywords": [
    "ads\\b",
    "anuncio",
    "campanha",
    "trafego",
    "crm\\b",
    "customer match",
    "audiencia",
    "copy",
    "copywrit",
    "gancho",
    "headline",
    "cta\\b",
    "oferta",
    "carrossel",
    "texto de venda",
    "roteiro de venda"
  ],
  "required": []
}
---

# Marketing, anuncios e copy

| Situacao | Skill | Apoio |
|---|---|---|
| Diagnosticar campanhas e trafego pago (Google Ads) | ads-performance-auditor | rubrics/ads-performance, templates/ads-performance-audit-report |
| Planejar, analisar ou decidir campanha no Meta Ads (manter, pausar, escalar, fadiga) | ads | rubrics/ads-performance |
| Sincronizar CRM e audiencias com Ads (Customer Match) | crm-ad-sync-planner | templates/crm-ad-sync-plan, authn-authz-auditor, security-privacy-audit |
| Escrever copy, ideias, angulos ou ganchos (anuncio, roteiro, legenda, carrossel, WhatsApp, pagina) | copy-montar | copy-avaliar, customer-research, offers, ad-creative, copywriting |
| Avaliar, dar nota ou comparar copy pronta | copy-avaliar | copy-editing, marketing-psychology |

Copy: `copy-montar` termina sempre em `copy-avaliar`, com avaliador que nao escreveu a peca.
As skills de apoio de copy sao externas, em ingles, de `coreyhaines31/marketingskills` (MIT):
`npx skills add coreyhaines31/marketingskills -g -a claude-code -s copywriting ad-creative copy-editing marketing-psychology offers customer-research`.
Sem elas, `copy-montar` e `copy-avaliar` funcionam sozinhas; os apoios so aprofundam etapas.
`ads` tambem e externa, do mesmo repo: `npx skills add coreyhaines31/marketingskills -g -a claude-code codex -s ads`.
Os limites de Meta dela foram feitos para B2B: regra do projeto (ex.: `docs/manual-regras.md` do `analista-de-trafego`) prevalece.
Otica cliente da Vostok: as skills da casa (`criativos-estaticos-otica`, `proposta-criativos-otica`, `vostok-video`) decidem formato e oferta; copy entra como metodo de texto e regua.

