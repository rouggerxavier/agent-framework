"""Rodar: python3 test_checar.py"""
import os
import subprocess
import sys
import tempfile

from checar import checar, ler_campos


def regras(texto, **kw):
    return {(nivel, regra) for nivel, _campo, regra, _msg, _trecho in checar(texto, **kw)}


FRACA = """gancho: Descubra o óculos perfeito para você!
texto: No mundo de hoje, enxergar bem não é luxo, é necessidade. Aqui você encontra qualidade, conforto e estilo — sem complicação, sem demora, sem surpresas. O resultado? Uma experiência única, com o melhor atendimento da região! Leve seu visual para o próximo nível.
titulo: Transforme seu olhar com a Ótica Horizonte e viva o melhor
descricao: Qualidade e sofisticação que você merece
cta: Saiba mais
"""

LIMPA = """gancho: Duas semanas esperando o óculos? Aqui o seu fica pronto em 1 hora.
texto: A lente é montada no laboratório da própria loja. Você escolhe a armação, espera ali mesmo e sai de óculos novo. Armação e lente com antirreflexo por R$ 299 em até 10x.
titulo: Óculos pronto em 1 hora
descricao: R$ 299 em até 10x
cta: Mande a foto da receita no WhatsApp
"""

# cada vício da copy fraca é pego, no nível certo
achou = regras(FRACA, plataforma="meta")
for esperado in [("ERRO", "contraste"), ("ERRO", "negacoes"), ("ERRO", "pergunta-respondida"),
                 ("ERRO", "frase-pronta"), ("ERRO", "travessao"), ("AVISO", "palavra-vazia"),
                 ("AVISO", "cta-generico"), ("AVISO", "exclamacao"), ("AVISO", "limite")]:
    assert esperado in achou, "faltou %s em %s" % (esperado, sorted(achou))

# todas as ocorrências aparecem, não só a primeira de cada regra
prontas = [t for _n, c, r, _m, t in checar(FRACA) if r == "frase-pronta" and c == "texto"]
assert prontas == ["No mundo de hoje", "próximo nível"], prontas
vazias = [t for _n, _c, r, _m, t in checar(FRACA) if r == "palavra-vazia"]
assert "o melhor atendimento da região" in vazias, vazias  # superlativo sem prova
for ok in ["texto: Qual o melhor horário para você?", "texto: O maior prazo é 10x."]:
    assert ("AVISO", "palavra-vazia") not in regras(ok), ok

# exclamação conta na peça inteira: uma no gancho, uma no texto
assert ("AVISO", "exclamacao") in regras("gancho: Chegou!\ntexto: Venha ver!")
assert ("AVISO", "exclamacao") not in regras("gancho: Chegou!\ntexto: Venha ver.")

# copy limpa passa sem erro e sem aviso; a nota mostra onde a Meta corta o texto
limpa = checar(LIMPA, plataforma="meta")
assert [a for a in limpa if a[0] != "NOTA"] == [], limpa
corte = [t for n, _c, r, _m, t in limpa if (n, r) == ("NOTA", "corte")]
assert len(corte) == 1 and len(corte[0]) == 126, corte

# frases normais que parecem vício não podem dar erro
for ok in ["texto: Não é preciso marcar horário. É só chegar.",
           "texto: O óculos não é barato, mas dura cinco anos.",
           "texto: Sem juros e sem entrada.",
           "texto: Armação, lente e antirreflexo por R$ 299.",
           "gancho: Duas semanas esperando o óculos? Aqui o seu fica pronto em 1 hora."]:
    assert not [a for a in checar(ok) if a[0] == "ERRO"], (ok, checar(ok))

# limites: Google dá erro, Meta avisa
longo = "titulo: Óculos de grau pronto em uma hora na loja"
assert ("ERRO", "limite") in regras(longo, plataforma="google")
assert ("AVISO", "limite") in regras(longo, plataforma="meta")
assert regras(longo) == set()

# termo vetado no briefing: pega com ou sem acento, só quando pedido
assert ("ERRO", "proibida") in regras("gancho: Exame de vista GRATIS", proibidas=["grátis"])
assert regras("gancho: Exame de vista na hora") == set()
assert regras("texto: Quem procura acha, sem juros.", proibidas=["cura", "juro"]) == set()

# travessão: erro em campo curto, aviso em texto corrido sem plataforma, ignorado em roteiro
assert ("ERRO", "travessao") in regras("titulo: Pronto em 1 hora — de verdade")
assert ("AVISO", "travessao") in regras("Um parágrafo de página — com travessão.")
assert regras("roteiro: (corta para a loja) — Oi, eu sou a Ana.") == set()

# roteiro: 100 palavras dão 40s de fala; estoura 30s, cabe em 45s
roteiro = "roteiro: " + " ".join(["palavra"] * 100)
assert ("AVISO", "duracao") in regras(roteiro, segundos=30)
assert ("AVISO", "duracao") not in regras(roteiro, segundos=45)

# atributo pessoal só vale para Meta
assert ("AVISO", "atributo-pessoal") in regras("gancho: Você tem miopia?", plataforma="meta")
assert ("AVISO", "atributo-pessoal") not in regras("gancho: Você tem miopia?")
assert ("AVISO", "atributo-pessoal") in regras("gancho: Sua vista está cansada?", plataforma="meta")
assert ("AVISO", "atributo-pessoal") not in regras(LIMPA, plataforma="meta")

# campos: acento, numeração, markdown e continuação de linha
campos = ler_campos("**Título 2:** Um\n- descrição: Dois\nroteiro: linha um\nlinha dois\n\nsolto\n")
assert campos == [("titulo", "Um"), ("descricao", "Dois"), ("roteiro", "linha um\nlinha dois")], campos
assert ler_campos("só um parágrafo") == [("texto", "só um parágrafo")]

# linha de comando: código 1 com erro, 0 sem
aqui = os.path.dirname(os.path.abspath(__file__))
for texto, codigo in [(FRACA, 1), (LIMPA, 0)]:
    with tempfile.NamedTemporaryFile("w", suffix=".md", encoding="utf-8", delete=False) as f:
        f.write(texto)
    saida = subprocess.run([sys.executable, os.path.join(aqui, "checar.py"), f.name, "--plataforma", "meta"],
                           capture_output=True, text=True)
    os.unlink(f.name)
    assert saida.returncode == codigo, saida.stdout

print("ok")
