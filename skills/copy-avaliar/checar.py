#!/usr/bin/env python3
"""Checagem mecânica de copy em português: limites de formato e vícios de IA.

Uso:  python3 checar.py copy.md [--plataforma meta|google] [--segundos 30]
                               [--proibidas "grátis,exame de vista"]

Lê campos escritos como "campo: texto" (titulo, texto, descricao, gancho, cta,
roteiro). O valor continua nas linhas de baixo até uma linha em branco, um
título markdown ou o próximo campo. Arquivo sem campos é checado inteiro como
"texto".

Três níveis: ERRO precisa de conserto e faz o script sair com código 1.
AVISO pede olho humano. NOTA só informa.
"""
import argparse
import re
import sys
import unicodedata

CURTOS = ("titulo", "descricao", "gancho", "cta")

# Google recusa acima do limite. Na Meta o limite é recomendação: acima dele o texto pode ser cortado.
LIMITES = {
    "meta": {
        "titulo": (40, "AVISO", "passa de 40 caracteres, a Meta pode cortar"),
        "descricao": (30, "AVISO", "passa de 30 caracteres, a Meta pode cortar"),
    },
    "google": {
        "titulo": (30, "ERRO", "passa de 30 caracteres, o Google recusa"),
        "descricao": (90, "ERRO", "passa de 90 caracteres, o Google recusa"),
    },
}

# shortcut: o corte do "ver mais" no feed varia por aparelho, 125 é a referência; conferir na prévia do anúncio
CORTE_META = 125
# shortcut: 2,5 palavras por segundo é média de locução de anúncio, cronometrar a fala real antes de gravar
PALAVRAS_POR_SEGUNDO = 2.5

I = re.IGNORECASE
VICIOS = [
    ("ERRO", "contraste",
     r"\bnão (é|são)(?! (preciso|necessári[oa]|obrigatóri[oa]))\b[^.!?\n]{0,60}[,.;:]\s*(é|são)\b"
     r"|\bnão (é )?(apenas|só|somente)\b[^.!?\n]{0,60}\bmas\b",
     'revelação por contraste ("não é X, é Y"): diga o Y direto, com o motivo'),
    ("ERRO", "negacoes",
     r"\bsem\b[^!?\n]{1,40}?\bsem\b[^!?\n]{1,40}?\bsem\b",
     'lista de negações ("sem X, sem Y, sem Z"): diga o que acontece; deixe no máximo uma ausência, perto da ação'),
    ("ERRO", "pergunta-respondida",
     r"\b(o resultado|e o melhor|o melhor|a melhor parte|o melhor de tudo|o segredo|a verdade|a diferença|por quê|spoiler)\s*[?:]",
     'pergunta que rotula a própria afirmação ("O resultado? ..."): apague a pergunta, fique com a resposta'),
    ("ERRO", "frase-pronta",
     r"\b(no mundo (de hoje|atual|acelerado|moderno)|nos dias de hoje|(em um|num) mundo (onde|em que|cada vez)"
     r"|seja você|(diga|dê) adeus|chegou a hora de|(próximo|outro) nível|desbloque(ie|ar)|descubra o (poder|segredo)"
     r"|o poder d[aeo]|você merece|você não vai acreditar|pare de rolar|ninguém te (conta|contou|fala)"
     r"|e não para por aí|prepare-se para|a verdade é que|muito (mais|além) d?[oe]? ?que|mais (do )?que uma?\b"
     r"|reinventad[oa]|(eleve|transforme) (o |a )?(seu|sua))",
     "corte e abra com o problema de quem lê ou com o fato"),
    ("AVISO", "palavra-vazia",
     r"\b(incrív(el|eis)|inovador(a|es|as)?|revolucionári[oa]s?|imperdív(el|eis)|sofisticad[oa]s?|sofisticação"
     r"|excelência|alta qualidade|experiência única|soluç(ão|ões)|jornada|potencializ\w+|otimiz\w+"
     r"|exclusiv[oa]s?|únic[oa]s?|perfeit[oa]s?"
     r"|(o|a)s? (melhor|maior)(es)?( [\wÀ-ÿ]+)? d[aeo]s? (região|cidade|bairro|mercado|brasil|mundo|país|estado))\b",
     "troque pelo fato que ela esconde (número, prazo, nome)"),
    ("AVISO", "cta-generico",
     r"\b(saiba mais|clique aqui|garanta (já )?(o seu|a sua|já)|não perca|aproveite|corra|confira"
     r"|venha (conhecer|conferir)|fale conosco|entre em contato)\b",
     "diga a ação e o que a pessoa recebe"),
    ("AVISO", "caixa-alta",
     r"\b[A-ZÁÉÍÓÚÂÊÔÃÕÇ]{2,}(\s+[A-ZÁÉÍÓÚÂÊÔÃÕÇ]{2,}){2,}\b",
     "três ou mais palavras em caixa alta: grito não é ênfase"),
]
VICIOS = [(n, r, re.compile(p, 0 if r == "caixa-alta" else I), m) for n, r, p, m in VICIOS]

ATRIBUTO = re.compile(r"\bvocê (tem|sofre|está com|foi diagnosticad[oa])\b"
                      r"|\b(seu|sua|seus|suas)\b[^.!?\n]{0,50}\?", I)
TRIO = re.compile(r"\b[\wÀ-ÿ]+, [\wÀ-ÿ]+ e [\wÀ-ÿ]+\b")
EMOJI = re.compile("[\U0001F300-\U0001FAFF☀-➿]")
CAMPO = re.compile(
    r"^\s*[-*]?\s*\**(título|titulo|texto|descrição|descricao|gancho|cta|roteiro)\**\s*\d*\s*:\**\s*(.*)$", I)


def sem_acento(s):
    return "".join(c for c in unicodedata.normalize("NFD", s) if unicodedata.category(c) != "Mn")


def ler_campos(bruto):
    bruto = unicodedata.normalize("NFC", bruto)
    campos, atual = [], None
    for linha in bruto.splitlines():
        m = CAMPO.match(linha)
        if m:
            atual = [sem_acento(m.group(1).lower()), m.group(2).strip()]
            campos.append(atual)
        elif not linha.strip() or linha.lstrip().startswith(("#", "```")):
            atual = None
        elif atual is not None:
            atual[1] = (atual[1] + "\n" + linha.strip()).strip()
    return [tuple(c) for c in campos] or [("texto", bruto.strip())]


def checar(bruto, plataforma=None, segundos=None, proibidas=()):
    """Devolve lista de (nivel, campo, regra, mensagem, trecho)."""
    achados = []
    limites = LIMITES.get(plataforma, {})
    campos = ler_campos(bruto)
    for campo, valor in campos:
        plano = " ".join(valor.split())

        if campo in limites and len(plano) > limites[campo][0]:
            limite, nivel, msg = limites[campo]
            achados.append((nivel, campo, "limite", "%d caracteres: %s" % (len(plano), msg), plano[:limite] + "|"))
        if plataforma == "meta" and campo == "texto" and len(plano) > CORTE_META:
            achados.append(("NOTA", campo, "corte", "%d caracteres; antes do 'ver mais' aparece só isto" % len(plano),
                            plano[:CORTE_META] + "|"))

        if campo == "roteiro" and segundos:
            estimado = len(plano.split()) / PALAVRAS_POR_SEGUNDO
            if estimado > segundos:
                achados.append(("AVISO", campo, "duracao",
                                "fala estimada em %ds para um vídeo de %ds" % (round(estimado), segundos), ""))

        for nivel, regra, padrao, msg in VICIOS:
            for m in padrao.finditer(valor):
                achados.append((nivel, campo, regra, msg, m.group(0)))
        for termo in proibidas:  # palavra inteira: vetar "cura" não pega "procura"
            if re.search(r"(?<!\w)%s(?!\w)" % re.escape(sem_acento(termo.lower())), sem_acento(valor.lower())):
                achados.append(("ERRO", campo, "proibida", "termo vetado no briefing", termo))

        if campo != "roteiro" and re.search("[—–]", valor):
            curto = campo in CURTOS or (campo == "texto" and plataforma)
            achados.append(("ERRO" if curto else "AVISO", campo, "travessao",
                            "travessão em copy curta: use ponto, vírgula ou dois-pontos", "—"))
        if plataforma == "meta":
            for m in ATRIBUTO.finditer(valor):
                achados.append(("AVISO", campo, "atributo-pessoal",
                                "pode afirmar ou sugerir característica pessoal de quem lê (saúde entra nisso): a Meta barra, confira a política vigente",
                                m.group(0)))
        if len(EMOJI.findall(valor)) > 2:
            achados.append(("AVISO", campo, "emoji", "mais de dois emojis", ""))
        if len(TRIO.findall(valor)) > 1:
            achados.append(("AVISO", campo, "trio", "mais de uma lista de três: confira se são três fatos, não enfeite",
                            TRIO.search(valor).group(0)))
        for frase in re.split(r"(?<=[.!?])\s+", plano):
            if len(frase.split()) > 25:
                achados.append(("AVISO", campo, "frase-longa", "frase com mais de 25 palavras", frase[:60] + "..."))

    exclamacoes = sum(valor.count("!") for _campo, valor in campos)
    if exclamacoes > 1:
        achados.append(("AVISO", "peça", "exclamacao", "%d exclamações na peça: deixe o fato dar a ênfase" % exclamacoes, ""))
    return achados


def main(argv=None):
    p = argparse.ArgumentParser(description="Checagem mecânica de copy: limites de formato e vícios de IA.")
    p.add_argument("arquivo")
    p.add_argument("--plataforma", choices=sorted(LIMITES))
    p.add_argument("--segundos", type=int, help="duração alvo do vídeo, para conferir o campo roteiro")
    p.add_argument("--proibidas", default="", help="termos vetados no briefing, separados por vírgula")
    a = p.parse_args(argv)
    proibidas = [t.strip() for t in a.proibidas.split(",") if t.strip()]
    with open(a.arquivo, encoding="utf-8") as f:
        achados = checar(f.read(), a.plataforma, a.segundos, proibidas)
    for nivel, campo, regra, msg, trecho in achados:
        print("%-5s %-10s %s: %s" % (nivel, campo, regra, msg))
        if trecho:
            print("      > %s" % trecho)
    erros = sum(1 for x in achados if x[0] == "ERRO")
    avisos = sum(1 for x in achados if x[0] == "AVISO")
    print("%d erros, %d avisos" % (erros, avisos))
    return 1 if erros else 0


if __name__ == "__main__":
    sys.exit(main())
