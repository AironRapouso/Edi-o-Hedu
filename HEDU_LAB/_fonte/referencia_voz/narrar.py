#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
narrar.py - transforma um roteiro em português (pt-BR) em narração pronta para vídeo.

Uso rápido (sempre com "python -X utf8"):
    python -X utf8 narrar.py roteiro.txt
    python -X utf8 narrar.py roteiro.txt -o saida.mp3 --voz antonio --velocidade 1.3
    python -X utf8 narrar.py --texto "Olá, tudo bem?" -o teste.mp3
    python -X utf8 narrar.py --vozes

Motores de voz:
    edge    vozes neurais da Microsoft (precisa de internet, não precisa de chave)  [padrão]
    kokoro  voz offline (modelo na pasta _modelos, não precisa de internet)
    gemini  vozes do Google AI Studio (opcional; só aparece se existir GEMINI_API_KEY)

Saída: MP3 48 kHz ajustado em -16 LUFS + legenda .srt com o tempo de cada frase.
"""

import argparse
import array
import asyncio
import base64
import json
import math
import os
import re
import shutil
import subprocess
import sys
import time
import unicodedata
import urllib.error
import urllib.request
import wave
from pathlib import Path

AQUI = Path(__file__).resolve().parent
PASTA_MODELOS = AQUI / "_modelos"
PASTA_TEMP = AQUI / "_temp"

SR = 24000            # taxa interna de montagem (a mesma que os três motores entregam)
SR_SAIDA = 48000      # taxa do arquivo final
ALVO_LUFS = -16.0     # volume final (padrão de vídeo na internet)
TETO_PICO_DB = -2.0   # teto do limitador (pico de amostra); deixa folga para o MP3
VOZ_PADRAO = "antonio"
VOZ_OFFLINE = "pf_dora"
VELOCIDADE_PADRAO = 1.3
PAUSA_FRASE_BASE = 0.40       # segundos em velocidade 1.0 (vira ~0,31 s em 1.3x)
PAUSA_PARAGRAFO_BASE = 0.78   # segundos em velocidade 1.0 (vira ~0,60 s em 1.3x)
PAUSA_VIRGULA_BASE = 0.14     # só o motor offline usa; os outros fazem essa pausa sozinhos
FOLGA_ANTES, FOLGA_DEPOIS = 0.02, 0.08   # silêncio mantido nas pontas de cada trecho

SEM_JANELA = getattr(subprocess, "CREATE_NO_WINDOW", 0)


class Erro(Exception):
    """Erro com mensagem pronta para mostrar a quem está usando."""


def aviso(msg):
    print(msg, flush=True)


def _qtd(n, um, varios):
    return f"{n} {um if n == 1 else varios}"


# ----------------------------------------------------------------------------
# Catálogo de vozes
# ----------------------------------------------------------------------------

# (apelido, nome completo, gênero, observação)
VOZES_EDGE = [
    ("thalita", "pt-BR-ThalitaMultilingualNeural", "feminina", "brasileira, geração nova (multilíngue)"),
    ("francisca", "pt-BR-FranciscaNeural", "feminina", "brasileira"),
    ("antonio", "pt-BR-AntonioNeural", "masculina", "brasileira"),
    ("andrew", "en-US-AndrewMultilingualNeural", "masculina", "multilíngue, fala português"),
    ("brian", "en-US-BrianMultilingualNeural", "masculina", "multilíngue, fala português"),
    ("ava", "en-US-AvaMultilingualNeural", "feminina", "multilíngue, fala português"),
    ("emma", "en-US-EmmaMultilingualNeural", "feminina", "multilíngue, fala português"),
    ("william", "en-AU-WilliamMultilingualNeural", "masculina", "multilíngue, fala português"),
    ("remy", "fr-FR-RemyMultilingualNeural", "masculina", "multilíngue, fala português"),
    ("vivienne", "fr-FR-VivienneMultilingualNeural", "feminina", "multilíngue, fala português"),
    ("giuseppe", "it-IT-GiuseppeMultilingualNeural", "masculina", "multilíngue, fala português"),
    ("hyunsu", "ko-KR-HyunsuMultilingualNeural", "masculina", "multilíngue, fala português"),
]

VOZES_KOKORO = [
    ("pf_dora", "feminina"),
    ("pm_alex", "masculina"),
    ("pm_santa", "masculina"),
]

# Vozes prontas do Gemini TTS (documentação do Google AI Studio lida em nov/2026)
VOZES_GEMINI = [
    ("Zephyr", "Bright"), ("Puck", "Upbeat"), ("Charon", "Informative"), ("Kore", "Firm"),
    ("Fenrir", "Excitable"), ("Leda", "Youthful"), ("Orus", "Firm"), ("Aoede", "Breezy"),
    ("Callirrhoe", "Easy-going"), ("Autonoe", "Bright"), ("Enceladus", "Breathy"),
    ("Iapetus", "Clear"), ("Umbriel", "Easy-going"), ("Algieba", "Smooth"),
    ("Despina", "Smooth"), ("Erinome", "Clear"), ("Algenib", "Gravelly"),
    ("Rasalgethi", "Informative"), ("Laomedeia", "Upbeat"), ("Achernar", "Soft"),
    ("Alnilam", "Firm"), ("Schedar", "Even"), ("Gacrux", "Mature"), ("Pulcherrima", "Forward"),
    ("Achird", "Friendly"), ("Zubenelgenubi", "Casual"), ("Vindemiatrix", "Gentle"),
    ("Sadachbia", "Lively"), ("Sadaltager", "Knowledgeable"), ("Sulafat", "Warm"),
]
GEMINI_MODELO_PADRAO = "gemini-3.8-flash-tts"
GEMINI_ESTILO_PADRAO = "warm, engaging, conversational narration"
GEMINI_TEMPERATURA = 1.4


def chave_gemini():
    return os.environ.get("GEMINI_API_KEY") or os.environ.get("GOOGLE_API_KEY") or ""


def kokoro_arquivos():
    return PASTA_MODELOS / "kokoro-v1.0.onnx", PASTA_MODELOS / "voices-v1.0.bin"


def kokoro_disponivel():
    import importlib.util
    modelo, vozes = kokoro_arquivos()
    if not (modelo.is_file() and vozes.is_file()):
        return False
    try:
        return importlib.util.find_spec("kokoro_onnx") is not None
    except Exception:
        return False


def _chave(s):
    s = unicodedata.normalize("NFD", s)
    return "".join(c for c in s if unicodedata.category(c) != "Mn").strip().lower()


def apelido_edge(nome):
    """pt-BR-ThalitaMultilingualNeural -> thalita"""
    return re.sub(r"(Multilingual)?Neural$", "", nome.split("-")[-1]).lower()


def listar_edge_online():
    """Consulta a lista de vozes no serviço. Devolve None se não houver internet."""
    try:
        import edge_tts
    except ImportError:
        return None

    async def _pega():
        return await asyncio.wait_for(edge_tts.list_voices(), timeout=20)

    try:
        return asyncio.run(_pega())
    except Exception:
        return None


def resolver_voz(nome, motor):
    """Devolve (motor, nome_da_voz). 'motor' pode ser 'auto' ou um motor fixo."""
    n = _chave(nome)
    usar = (lambda m: motor in ("auto", m))

    if usar("edge"):
        for ap, completo, _g, _o in VOZES_EDGE:
            if n in (ap, completo.lower()):
                return "edge", completo
    if usar("kokoro"):
        for v, _g in VOZES_KOKORO:
            if n == v:
                return "kokoro", v
    if usar("gemini"):
        for v, _d in VOZES_GEMINI:
            if n == v.lower():
                if not chave_gemini():
                    raise Erro(
                        f'A voz "{v}" é do Google Gemini e só funciona com a variável de ambiente '
                        "GEMINI_API_KEY definida neste computador. Sem ela, escolha uma voz da lista: "
                        "python -X utf8 narrar.py --vozes"
                    )
                return "gemini", v
        if motor == "gemini" and re.fullmatch(r"(voice|voicekey)_[\w-]+", nome.strip()):
            return "gemini", nome.strip()      # voz personalizada criada no AI Studio

    # pedaço do nome (ex.: "franc")
    achados = []
    if usar("edge"):
        achados += [("edge", c) for _ap, c, _g, _o in VOZES_EDGE if n and n in c.lower()]
    if usar("kokoro"):
        achados += [("kokoro", v) for v, _g in VOZES_KOKORO if n and n in v]
    if usar("gemini") and chave_gemini():
        achados += [("gemini", v) for v, _d in VOZES_GEMINI if n and n in v.lower()]
    if len(achados) == 1:
        return achados[0]

    # outra voz da Microsoft, pelo nome completo (ex.: pt-PT-RaquelNeural) ou pelo apelido
    if usar("edge") and not achados and n:
        nome_completo = re.fullmatch(r"[a-z]{2,3}-[a-z]{2,4}(-[a-z]+)?-[a-z]+neural", n)
        vozes = listar_edge_online()
        if vozes is None and nome_completo:
            return "edge", nome.strip()       # sem internet para conferir; o erro de conexão vem depois
        for v in vozes or []:
            curto = v["ShortName"]
            if curto.lower() == n:
                return "edge", curto
            if apelido_edge(curto) == n and (v.get("Locale") == "pt-BR" or "Multilingual" in curto):
                return "edge", curto

    dica = ""
    if len(achados) > 1:
        dica = " Nomes parecidos: " + ", ".join(v for _m, v in achados) + "."
    elif motor == "kokoro":
        dica = " Sem internet só funcionam as vozes: " + ", ".join(v for v, _g in VOZES_KOKORO) + "."
    raise Erro(
        f'Voz não encontrada: "{nome}".{dica} '
        "Veja as vozes deste computador com: python -X utf8 narrar.py --vozes"
    )


def mostrar_vozes():
    print("VOZES DISPONÍVEIS NESTE COMPUTADOR")
    print()
    print("Microsoft (motor edge) - precisa de internet, não precisa de chave")
    online = listar_edge_online()
    if online is None:
        print("  (sem internet agora: esta é a lista interna, não conferida no serviço)")
        linhas = list(VOZES_EDGE)
    else:
        obs = {c: o for _a, c, _g, o in VOZES_EDGE}
        ordem = {c: i for i, (_a, c, _g, _o) in enumerate(VOZES_EDGE)}
        escolhidas = [v for v in online
                      if v.get("Locale") == "pt-BR" or "Multilingual" in v.get("ShortName", "")]
        escolhidas.sort(key=lambda v: (ordem.get(v["ShortName"], 999), v["ShortName"]))
        linhas = []
        for v in escolhidas:
            nome = v["ShortName"]
            genero = {"Female": "feminina", "Male": "masculina"}.get(v.get("Gender"), "")
            padrao = "brasileira" if v.get("Locale") == "pt-BR" else "multilíngue, fala português"
            linhas.append((apelido_edge(nome), nome, genero, obs.get(nome, padrao)))
    for ap, nome, genero, o in linhas:
        marca = "  <- padrão" if ap == VOZ_PADRAO else ""
        print(f"  --voz {ap:<10} {nome:<34} {genero:<10} {o}{marca}")
    print()
    if kokoro_disponivel():
        print("Kokoro (motor kokoro) - funciona SEM internet")
        for v, g in VOZES_KOKORO:
            marca = "  <- usada com --offline" if v == VOZ_OFFLINE else ""
            print(f"  --voz {v:<10} {'':<34} {g:<10} brasileira, offline{marca}")
    else:
        print("Kokoro (voz offline): não instalado neste computador (veja o LEIA-ME).")
    if chave_gemini():
        print()
        print("Google Gemini (motor gemini) - precisa de internet; chave GEMINI_API_KEY encontrada")
        for v, d in VOZES_GEMINI:
            print(f"  --voz {v:<14} {d}")
    print()
    print("Exemplo: python -X utf8 narrar.py roteiro.txt --voz antonio --velocidade 1.3")


# ----------------------------------------------------------------------------
# ffmpeg
# ----------------------------------------------------------------------------

def achar_ffmpeg():
    """Procura o ffmpeg: PATH, pasta conhecida do WinGet, depois busca nos pacotes do WinGet."""
    no_path = shutil.which("ffmpeg")
    if no_path:
        return no_path
    local = os.environ.get("LOCALAPPDATA") or str(Path.home() / "AppData" / "Local")
    winget = Path(local) / "Microsoft" / "WinGet"
    conhecidos = [
        winget / "Packages" / "Gyan.FFmpeg_Microsoft.Winget.Source_8wekyb3d8bbwe"
        / "ffmpeg-9.0.2-full_build" / "bin" / "ffmpeg.exe",
        winget / "Links" / "ffmpeg.exe",
    ]
    for c in conhecidos:
        if c.is_file():
            return str(c)
    pacotes = winget / "Packages"
    if pacotes.is_dir():
        achados = sorted(pacotes.glob("*FFmpeg*/**/ffmpeg.exe")) or sorted(pacotes.glob("**/ffmpeg.exe"))
        if achados:
            return str(achados[-1])
    raise Erro(
        "Não encontrei o ffmpeg neste computador. Ele é necessário para montar e ajustar o áudio. "
        "Instale com o comando:  winget install Gyan.FFmpeg  (e abra o terminal de novo). "
        f"Procurei no PATH e em {pacotes}."
    )


def rodar_ffmpeg(ffmpeg, args, entrada=None):
    cmd = [ffmpeg, "-hide_banner", "-y"] + ([] if entrada is not None else ["-nostdin"]) + args
    r = subprocess.run(cmd, input=entrada, capture_output=True, creationflags=SEM_JANELA)
    if r.returncode != 0:
        fim = r.stderr.decode("utf-8", errors="replace").strip().splitlines()[-3:]
        raise Erro("O ffmpeg falhou ao processar o áudio: " + " | ".join(fim))
    return r


def decodificar(ffmpeg, dados, formato_entrada=None, filtro=None):
    """Qualquer áudio em memória -> PCM 16 bits mono na taxa interna."""
    args = ["-loglevel", "error"] + (formato_entrada or []) + ["-i", "pipe:0"]
    if filtro:
        args += ["-af", filtro]
    args += ["-f", "s16le", "-acodec", "pcm_s16le", "-ac", "1", "-ar", str(SR), "pipe:1"]
    pcm = rodar_ffmpeg(ffmpeg, args, entrada=dados).stdout
    return pcm[: len(pcm) - (len(pcm) % 2)]


def medir_volume(ffmpeg, arquivo, filtro_antes=None):
    """Mede o volume integrado (LUFS) e o pico real (dBTP) de um arquivo."""
    af = "loudnorm=I=-16:TP=-1.5:LRA=11:print_format=json"
    if filtro_antes:
        af = filtro_antes + "," + af
    r = rodar_ffmpeg(ffmpeg, ["-nostats", "-i", str(arquivo), "-af", af, "-f", "null", "-"])
    m = re.search(r"\{[^{}]*\"input_i\"[^{}]*\}", r.stderr.decode("utf-8", errors="replace"), re.S)
    if not m:
        raise Erro("Não consegui medir o volume do áudio com o ffmpeg.")
    d = json.loads(m.group(0))

    def num(v):
        try:
            return float(v)
        except (TypeError, ValueError):
            return float("-inf")

    return num(d.get("input_i")), num(d.get("input_tp"))


# ----------------------------------------------------------------------------
# Texto: números, abreviações, frases e parágrafos
# ----------------------------------------------------------------------------

_UN = ["zero", "um", "dois", "três", "quatro", "cinco", "seis", "sete", "oito", "nove", "dez",
       "onze", "doze", "treze", "quatorze", "quinze", "dezesseis", "dezessete", "dezoito", "dezenove"]
_DEZ = ["", "", "vinte", "trinta", "quarenta", "cinquenta", "sessenta", "setenta", "oitenta", "noventa"]
_CEN = ["", "cento", "duzentos", "trezentos", "quatrocentos", "quinhentos", "seiscentos",
        "setecentos", "oitocentos", "novecentos"]
_ESCALAS = [("", ""), ("mil", "mil"), ("milhão", "milhões"), ("bilhão", "bilhões"), ("trilhão", "trilhões")]


def _ate_999(n):
    if n == 100:
        return "cem"
    partes = []
    c, r = divmod(n, 100)
    if c:
        partes.append(_CEN[c])
    if r:
        if r < 20:
            partes.append(_UN[r])
        else:
            d, u = divmod(r, 10)
            partes.append(_DEZ[d] + (" e " + _UN[u] if u else ""))
    return " e ".join(partes)


def por_extenso(n):
    """Número inteiro por extenso: 2026 -> dois mil e vinte e seis."""
    if n == 0:
        return "zero"
    if n < 0 or n >= 10 ** 15:
        return str(n)
    grupos = []
    i = 0
    while n:
        n, g = divmod(n, 1000)
        if g:
            if i == 0:
                t = _ate_999(g)
            elif i == 1:
                t = "mil" if g == 1 else _ate_999(g) + " mil"
            else:
                t = _ate_999(g) + " " + (_ESCALAS[i][0] if g == 1 else _ESCALAS[i][1])
            grupos.append((g, t))
        i += 1
    grupos.reverse()
    saida = grupos[0][1]
    for k in range(1, len(grupos)):
        g, t = grupos[k]
        ultimo = k == len(grupos) - 1
        saida += (" e " if ultimo and (g < 100 or g % 100 == 0) else " ") + t
    return saida


_MOEDAS = {"R$": ("real", "reais"), "US$": ("dólar", "dólares"), "€": ("euro", "euros")}
_RE_MOEDA = re.compile(
    r"(R\$|US\$|€)\s?(\d{1,3}(?:\.\d{3})+|\d+)(?:,(\d{1,2})|\.(\d{2}))?(?!\d)"
    r"(?:\s?(mil|milhão|milhões|bilhão|bilhões|trilhão|trilhões)\b)?"
)


def _moeda(m):
    """R$ 49,90 -> quarenta e nove reais e noventa centavos."""
    sing, plur = _MOEDAS[m.group(1)]
    inteiro = int(m.group(2).replace(".", ""))
    dec = m.group(3) or m.group(4)
    escala = m.group(5)
    if escala:
        num = por_extenso(inteiro) + (" vírgula " + por_extenso(int(dec)) if dec else "")
        de = "" if escala == "mil" else " de"
        return f"{num} {escala}{de} {plur}"
    cent = int(dec.ljust(2, "0")) if dec else 0
    partes = []
    if inteiro or not cent:
        de = " de" if inteiro >= 1_000_000 and inteiro % 1_000_000 == 0 else ""
        partes.append(f"{por_extenso(inteiro)}{de} {sing if inteiro == 1 else plur}")
    if cent:
        partes.append(f"{por_extenso(cent)} centavo{'' if cent == 1 else 's'}")
    return " e ".join(partes)


# Abreviações cujo ponto NÃO termina a frase ("Dr. Hélio", "Cel. Luiz", "pág. 3")
_TITULOS = {"Dr", "Dra", "Drs", "Sr", "Sra", "Srs", "Srta", "Prof", "Profa", "Cel", "Gen", "Ten",
            "Sgt", "Cap", "Maj", "Eng", "Av", "Sto", "Sta"}
_MINUSCULAS = {"n", "p", "vs", "pág", "pag", "tel", "art", "cap", "vol", "séc", "núm", "fig",
               "obs", "aprox", "máx", "mín"}
_ANTES_DE_NOME = r"(?=\s+[A-ZÀ-Ý])"
_ABREV = [(re.compile(p), r) for p, r in [
    (r"\bDra\.(?=\s)", "Doutora"),
    (r"\bDrs\.(?=\s)", "Doutores"),
    (r"\bDr\.(?=\s)", "Doutor"),
    (r"\bSra\.(?=\s)", "Senhora"),
    (r"\bSrta\.(?=\s)", "Senhorita"),
    (r"\bSr\.(?=\s)", "Senhor"),
    (r"\bProfa\.(?=\s)", "Professora"),
    (r"\bProfª\.?(?=\s)", "Professora"),
    (r"\bProf\.(?=\s)", "Professor"),
    (r"\bCel\." + _ANTES_DE_NOME, "Coronel"),
    (r"\bGen\." + _ANTES_DE_NOME, "General"),
    (r"\bTen\." + _ANTES_DE_NOME, "Tenente"),
    (r"\bSgt\." + _ANTES_DE_NOME, "Sargento"),
    (r"\bCap\." + _ANTES_DE_NOME, "Capitão"),
    (r"\bMaj\." + _ANTES_DE_NOME, "Major"),
    (r"\bEng\." + _ANTES_DE_NOME, "Engenheiro"),
    (r"\b[Aa]v\." + _ANTES_DE_NOME, "Avenida"),
    (r"\b[Nn](?:\.º|[º°]\.?)\s*", "número "),
    (r"\b[Pp]\.\s?ex\.", "por exemplo"),
    (r"\b[Oo]bs\.:?", "observação:"),
    (r"\b[Ee]tc\.(?=\s*$)", "etcétera."),
    (r"\b[Ee]tc\.", "etcétera"),
]]
_ORDINAIS = {
    "1": "primeir", "2": "segund", "3": "terceir", "4": "quart", "5": "quint",
    "6": "sext", "7": "sétim", "8": "oitav", "9": "non", "10": "décim",
}
_RE_ORDINAL = re.compile(r"\b(10|[1-9])([ºª])(?![\w])")
_RE_HORA = re.compile(r"\b([01]?\d|2[0-3])h([0-5]\d)?\b")


def _hora(m):
    h = int(m.group(1))
    mi = int(m.group(2)) if m.group(2) else 0
    horas = {1: "uma hora", 2: "duas horas"}.get(h, f"{por_extenso(h)} horas")
    if not mi:
        return horas
    return horas + (" e meia" if mi == 30 else f" e {por_extenso(mi)}")


_FIM_DE_FRASE = r"[.!?…:;,]['\"”’)»]*$"


def normalizar_fala(texto, motor):
    """Texto de uma frase -> texto que o motor de voz vai ler.

    Conferido por transcrição automática: os três motores leem bem anos, porcentagem e
    números comuns. Dinheiro e abreviações são escritos por extenso aqui para ficarem
    iguais em todos; o motor offline ainda recebe ajuda em ordinais, horas e travessões.
    """
    t = _RE_MOEDA.sub(_moeda, texto)
    for rx, por in _ABREV:
        t = rx.sub(por, t)
    t = t.replace("&", " e ").replace("…", "...")
    if motor == "kokoro":
        t = _RE_ORDINAL.sub(lambda m: _ORDINAIS[m.group(1)] + ("o" if m.group(2) == "º" else "a"), t)
        t = _RE_HORA.sub(_hora, t)
        t = re.sub(r"\s*[—–]\s*", ", ", t)
        t = re.sub(r"\s+-\s+", ", ", t)
        t = re.sub(r"[\"“”«»]", "", t)
        t = re.sub(r"\s*[()]\s*", ", ", t)
        t = re.sub(r"(,\s*)+([.!?;:,])", r"\2", t)
    t = re.sub(r"\s+", " ", t).strip()
    t = re.sub(r"\s+([,.;:!?])", r"\1", t).strip(" ,")
    if t and not re.search(_FIM_DE_FRASE, t):
        t += "."
    return t


_RE_CORTE = re.compile(r"([.!?…]+)(['\"”’)»\]]*)\s+")


def dividir_frases(par):
    """Divide um parágrafo em frases sem quebrar em abreviações, iniciais e listas numeradas."""
    frases = []
    ini = 0
    for m in _RE_CORTE.finditer(par):
        pont = m.group(1)
        resto = par[m.end():]
        if not resto.strip():
            break
        if set(pont) <= {".", "…"}:
            antes = par[ini:m.start()]
            proximo = resto.lstrip("\"“‘'([¿¡«—–- ")
            if proximo[:1].islower():
                continue                               # "Então... ele foi", abreviação desconhecida
            if pont == ".":
                ult = re.search(r"([^\W\d_]+)$", antes)
                palavra = ult.group(1) if ult else ""
                if palavra in _TITULOS or palavra.lower() in _MINUSCULAS:
                    continue                           # "Dr. Hélio", "pág. 3"
                if len(palavra) == 1 and palavra.isupper():
                    continue                           # iniciais: "J. K. Rowling"
                if re.fullmatch(r"\s*\d{1,3}", antes):
                    continue                           # lista numerada: "1. Primeiro passo"
        frases.append(par[ini:m.end()].strip())
        ini = m.end()
    resto = par[ini:].strip()
    if resto:
        frases.append(resto)
    return frases


_RE_PAUSA = re.compile(r"\[\s*pausa(?:\s+(\d+(?:[.,]\d+)?))?\s*s?\s*\]", re.I)
_RE_COLCHETES = re.compile(r"\[[^\]\n]*\]")


def separar_paragrafos(texto):
    """Devolve (lista de [texto_do_parágrafo, pausa_pedida_ou_None], nº de trechos entre colchetes ignorados)."""
    t = texto.replace("\r\n", "\n").replace("\r", "\n").replace(" ", " ").replace("\t", " ")
    t = t.replace("﻿", "")
    t = _RE_PAUSA.sub(lambda m: "\n\x00" + (m.group(1) or "1.0").replace(",", ".") + "\n", t)
    t, ignorados = _RE_COLCHETES.subn(" ", t)    # indicações entre colchetes não são lidas
    pars = []
    quebra = True
    for ln in t.split("\n"):
        ln = ln.strip()
        if not ln:
            quebra = True
            continue
        if ln.startswith("\x00"):
            if pars:
                pars[-1][1] = float(ln[1:])
            quebra = True
            continue
        ln = re.sub(r"^(#{1,6}\s+|[-*•]\s+|>\s+)", "", ln)      # títulos e marcadores (markdown)
        ln = re.sub(r"(\*\*|__|\*|`)", "", ln)                  # negrito e itálico (markdown)
        ln = re.sub(r"\s{2,}", " ", ln).strip()
        if not ln:
            continue
        emenda = (pars and not quebra and ln[:1].islower()
                  and not re.search(r"[.!?…:;]['\"”’)»]*$", pars[-1][0]))
        if emenda:
            pars[-1][0] += " " + ln               # linha quebrada no meio da frase
        else:
            pars.append([ln, None])
        quebra = False
    return pars, ignorados


class Frase:
    __slots__ = ("orig", "fala", "ini", "fim")

    def __init__(self, orig, fala):
        self.orig, self.fala, self.ini, self.fim = orig, fala, None, None


class Bloco:
    """Trecho enviado de uma vez ao motor de voz (uma ou mais frases do mesmo parágrafo)."""
    __slots__ = ("frases", "pausa", "texto", "trechos")

    def __init__(self, frases, pausa):
        self.frases, self.pausa = frases, pausa
        self.texto = " ".join(f.fala for f in frases)
        self.trechos = []
        pos = 0
        for f in frases:
            self.trechos.append((pos, pos + len(f.fala)))
            pos += len(f.fala) + 1


def montar_blocos(texto, motor, limite, pausa_frase, pausa_paragrafo):
    pars, ignorados = separar_paragrafos(texto)
    blocos = []
    n_par = 0
    for txt, extra in pars:
        frases = [Frase(o, normalizar_fala(o, motor)) for o in dividir_frases(txt)]
        frases = [f for f in frases if re.search(r"[^\W_]", f.fala)]
        if not frases:
            if extra is not None and blocos:
                blocos[-1].pausa = extra
            continue
        n_par += 1
        # parágrafo maior que o limite vira trechos de tamanho parecido (nada de sobra curtinha no fim)
        total = sum(len(f.fala) + 1 for f in frases)
        faltam = math.ceil(total / limite)
        grupo, tam = [], 0
        for f in frases:
            # 'total' e 'faltam' contam só o que ainda não foi fechado em trecho
            if grupo and faltam > 1 and tam + (len(f.fala) + 1) / 2 > total / faltam:
                blocos.append(Bloco(grupo, pausa_frase))
                total -= tam
                faltam -= 1
                grupo, tam = [], 0
            grupo.append(f)
            tam += len(f.fala) + 1
        blocos.append(Bloco(grupo, extra if extra is not None else pausa_paragrafo))
    if blocos:
        blocos[-1].pausa = 0.0
    return blocos, n_par, ignorados


# ----------------------------------------------------------------------------
# Motores de voz. Cada um devolve (pcm_16bits_mono, tempos) para um bloco;
# tempos = [(início, fim)] de cada frase em segundos, ou None se o motor não informa.
# ----------------------------------------------------------------------------

def _tempos_por_palavras(bloco, palavras):
    """Usa o tempo de cada palavra (edge) para achar início e fim de cada frase."""
    tempos = [[None, None] for _ in bloco.frases]
    texto, baixo = bloco.texto, bloco.texto.lower()
    cursor, k = 0, 0
    for ini, dur, palavra in palavras:
        p = palavra.strip()
        if not p:
            continue
        pos = texto.find(p, cursor)
        if pos < 0:
            pos = baixo.find(p.lower(), cursor)
        if 0 <= pos <= cursor + 80:
            cursor = pos + len(p)
            while k < len(bloco.trechos) - 1 and pos >= bloco.trechos[k][1]:
                k += 1
        if tempos[k][0] is None:
            tempos[k][0] = ini
        tempos[k][1] = ini + dur
    if all(a is None for a, _ in tempos):
        return None
    for i, (a, _z) in enumerate(tempos):           # frase sem palavra localizada: emenda
        if a is None:
            antes = next((tempos[j][1] for j in range(i - 1, -1, -1) if tempos[j][1] is not None), 0.0)
            depois = next((tempos[j][0] for j in range(i + 1, len(tempos)) if tempos[j][0] is not None), antes)
            tempos[i] = [antes, depois]
    return [(a, z) for a, z in tempos]


MSG_SEM_INTERNET = (
    "Sem conexão com a internet (ou o serviço de vozes da Microsoft não respondeu). "
    "As vozes da Microsoft precisam de internet. Confira a conexão e tente de novo, "
    "ou narre sem internet com a voz offline:  python -X utf8 narrar.py roteiro.txt --offline"
)


def edge_bloco(ffmpeg, bloco, voz, velocidade, tentativas=4):
    try:
        import aiohttp
        import edge_tts
        from edge_tts import exceptions as edge_erros
    except ImportError:
        raise Erro("O pacote edge-tts não está instalado. Instale com:  python -m pip install edge-tts")

    pct = int(round((velocidade - 1.0) * 100))
    ritmo = f"{'+' if pct >= 0 else '-'}{abs(pct)}%"      # velocidade nativa da voz, sem esticar o áudio

    async def _uma_vez():
        try:
            com = edge_tts.Communicate(bloco.texto, voz, rate=ritmo, boundary="WordBoundary")
        except TypeError:                           # versões antigas do edge-tts
            com = edge_tts.Communicate(bloco.texto, voz, rate=ritmo)
        audio, palavras = bytearray(), []
        async for parte in com.stream():
            if parte["type"] == "audio":
                audio.extend(parte["data"])
            elif parte["type"] == "WordBoundary":
                palavras.append((parte["offset"] / 1e7, parte["duration"] / 1e7, parte["text"]))
        return bytes(audio), palavras

    erro = None
    for tentativa in range(tentativas):
        if tentativa:
            time.sleep(1 + 3 * tentativa)
        try:
            mp3, palavras = asyncio.run(_uma_vez())
            if not mp3:
                raise edge_erros.NoAudioReceived("vazio")
            return decodificar(ffmpeg, mp3), _tempos_por_palavras(bloco, palavras)
        except edge_erros.NoAudioReceived:
            erro = Erro(
                f'O serviço da Microsoft não devolveu áudio para a voz "{voz}". Confira o nome da voz '
                "(python -X utf8 narrar.py --vozes) e se o texto tem palavras para ler."
            )
        except aiohttp.WSServerHandshakeError as e:
            erro = Erro(
                f"O serviço de vozes da Microsoft recusou a conexão (código {e.status}). Tente de novo em "
                "alguns minutos; se continuar, atualize o pacote:  python -m pip install -U edge-tts"
            )
        except (aiohttp.ClientError, asyncio.TimeoutError, OSError, edge_erros.EdgeTTSException) as e:
            erro = Erro(MSG_SEM_INTERNET + f"  (detalhe técnico: {type(e).__name__})")
    raise erro


_KOKORO = None


def kokoro_carregar():
    global _KOKORO
    if _KOKORO is not None:
        return _KOKORO
    modelo, vozes = kokoro_arquivos()
    if not (modelo.is_file() and vozes.is_file()):
        raise Erro(
            f"A voz offline precisa dos arquivos do modelo Kokoro na pasta {PASTA_MODELOS} "
            "(kokoro-v1.0.onnx e voices-v1.0.bin). Eles ficam em "
            "https://github.com/thewh1teagle/kokoro-onnx/releases (model-files-v1.1)."
        )
    try:
        from kokoro_onnx import Kokoro
    except ImportError:
        raise Erro("O pacote da voz offline não está instalado. Instale com:  python -m pip install kokoro-onnx")
    try:
        _KOKORO = Kokoro(str(modelo), str(vozes))
    except Exception as e:
        raise Erro(f"Não consegui carregar o modelo da voz offline ({type(e).__name__}: {e}).")
    return _KOKORO


def kokoro_bloco(bloco, voz, velocidade, pausa_frase, pausa_virgula):
    import numpy as np
    k = kokoro_carregar()
    marcas = None
    try:
        audio, taxa, marcas = k.create_timed(
            bloco.texto, voice=voz, speed=velocidade, lang="pt-br",
            sentence_pause=pausa_frase, clause_pause=pausa_virgula)
    except AttributeError:                          # versões antigas do kokoro-onnx
        audio, taxa = k.create(bloco.texto, voice=voz, speed=velocidade, lang="pt-br")
    except ValueError as e:
        raise Erro(f"A voz offline não conseguiu ler este trecho: {e}")
    if taxa != SR:
        raise Erro(f"Taxa de áudio inesperada da voz offline: {taxa} Hz.")
    pcm = (np.clip(audio, -1.0, 1.0) * 32767.0).astype("<i2").tobytes()

    # o modelo informa o tempo de cada fonema: o ponto final marca o fim de cada frase
    tempos = None
    if marcas:
        achados, ini, fim, em_marca = [], None, None, False
        for m in marcas:
            if m.phoneme in ".!?…":
                if ini is not None and not em_marca:
                    achados.append((ini, fim))
                    ini = None
                em_marca = True
            elif not m.phoneme.isspace():
                em_marca = False
                if ini is None:
                    ini = m.start
                fim = m.end
        if ini is not None:
            achados.append((ini, fim))
        if len(achados) == len(bloco.frases):
            tempos = achados
    return pcm, tempos


_GEMINI_AVISOS = set()


def _gemini_post(url, corpo, chave):
    req = urllib.request.Request(
        url, data=json.dumps(corpo).encode("utf-8"), method="POST",
        headers={"x-goog-api-key": chave, "Content-Type": "application/json"})
    try:
        with urllib.request.urlopen(req, timeout=300) as r:
            return json.loads(r.read().decode("utf-8"))
    except urllib.error.HTTPError as e:
        try:
            detalhe = json.loads(e.read().decode("utf-8", errors="replace")).get("error", {}).get("message", "")
        except Exception:
            detalhe = ""
        erro = Erro(f"O Google Gemini recusou o pedido (código {e.code}). {detalhe[:300]}")
        erro.codigo, erro.detalhe = e.code, detalhe
        raise erro
    except (urllib.error.URLError, TimeoutError, OSError) as e:
        raise Erro("Sem conexão com a internet (ou o Google Gemini não respondeu). "
                   f"Confira a conexão e tente de novo.  (detalhe técnico: {type(e).__name__})")


def gemini_bloco(ffmpeg, bloco, voz, velocidade, estilo, temperatura, modelo):
    """Gemini TTS pela API do Google AI Studio.

    ATENÇÃO: este caminho foi ESCRITO MAS NÃO TESTADO (não havia chave no computador).
    Segue a documentação lida em nov/2026: API "interactions" para os modelos 3.8 e
    "generateContent" para os modelos antigos (nome com "preview").
    """
    chave = chave_gemini()
    if not chave:
        raise Erro("O motor gemini precisa da variável de ambiente GEMINI_API_KEY (ou GOOGLE_API_KEY).")
    base = "https://generativelanguage.googleapis.com/v1beta"
    antigo = "preview" in modelo
    estilo = (estilo or "").strip()

    def pedir(com_temperatura):
        if antigo:
            cfg = {"responseModalities": ["AUDIO"],
                   "speechConfig": {"voiceConfig": {"prebuiltVoiceConfig": {"voiceName": voz}}}}
            if com_temperatura:
                cfg["temperature"] = temperatura
            texto = (estilo + ": " if estilo else "") + bloco.texto
            resp = _gemini_post(f"{base}/models/{modelo}:generateContent",
                                {"contents": [{"parts": [{"text": texto}]}], "generationConfig": cfg}, chave)
            for cand in resp.get("candidates", []):
                for parte in cand.get("content", {}).get("parts", []):
                    dado = parte.get("inlineData") or parte.get("inline_data")
                    if dado and dado.get("data"):
                        return base64.b64decode(dado["data"])
            return b""
        item = {"type": "text", "text": bloco.texto}
        if estilo:
            item["annotations"] = [{"type": "speech_metadata", "style": estilo}]
        cfg = {"speech_config": [{"voice": voz}]}
        if com_temperatura:
            cfg["temperature"] = temperatura
        resp = _gemini_post(f"{base}/interactions", {
            "model": modelo,
            "input": [{"type": "user_input", "content": [item]}],
            "response_format": {"type": "audio"},
            "generation_config": cfg,
        }, chave)
        audio = b""
        for passo in resp.get("steps", []):
            if passo.get("type") != "model_output":
                continue
            for c in passo.get("content", []):
                if c.get("type") == "audio" and c.get("data"):
                    audio = base64.b64decode(c["data"])
        return audio

    try:
        dados = pedir(True)
    except Erro as e:
        if getattr(e, "codigo", 0) == 400 and "temperature" in getattr(e, "detalhe", "").lower():
            if "temp" not in _GEMINI_AVISOS:
                _GEMINI_AVISOS.add("temp")
                aviso("  (aviso: este modelo do Gemini não aceita temperatura; seguindo sem ela)")
            dados = pedir(False)
        else:
            raise
    if not dados:
        raise Erro("O Google Gemini respondeu sem áudio para este trecho.")
    entrada = None if dados[:4] == b"RIFF" else ["-f", "s16le", "-ar", "24000", "-ac", "1"]
    # o Gemini não tem ajuste numérico de velocidade: aqui ela é aplicada pelo ffmpeg (atempo)
    filtro = None if abs(velocidade - 1.0) < 0.005 else f"atempo={velocidade:.3f}"
    return decodificar(ffmpeg, dados, formato_entrada=entrada, filtro=filtro), None


# ----------------------------------------------------------------------------
# Montagem, ajuste de volume e legenda
# ----------------------------------------------------------------------------

def aparar(pcm, limiar_db=-48.0):
    """Corta o silêncio do começo e do fim. Devolve (pcm, segundos_cortados_no_início)."""
    a = array.array("h")
    a.frombytes(pcm)
    n = len(a)
    jan = SR // 100
    lim = int(32768 * 10 ** (limiar_db / 20))

    def tem_som(i):
        w = a[i:i + jan]
        return bool(w) and (max(w) > lim or min(w) < -lim)

    ini = 0
    while ini < n and not tem_som(ini):
        ini += jan
    if ini >= n:
        return b"", 0.0
    fim = n
    while fim - jan > ini and not tem_som(fim - jan):
        fim -= jan
    ini = max(0, ini - int(FOLGA_ANTES * SR))
    fim = min(n, fim + int(FOLGA_DEPOIS * SR))
    b = a[ini:fim]
    rampa = min(int(0.004 * SR), len(b) // 2)
    for i in range(rampa):                          # rampa curta para não dar estalo na emenda
        g = i / rampa
        b[i] = int(b[i] * g)
        b[-1 - i] = int(b[-1 - i] * g)
    return b.tobytes(), ini / SR


def encurtar_pausas(pcm, maximo, limiar_db=-48.0):
    """Encurta os silêncios internos maiores que 'maximo' segundos (algumas vozes param
    0,7 s a cada ponto final, o que deixa a narração lenta). O corte é feito no meio do
    silêncio, então nenhuma fala é tocada. Devolve (pcm, cortes), com cortes = [(posição, duração)]."""
    a = array.array("h")
    a.frombytes(pcm)
    n = len(a)
    jan = SR // 100
    lim = int(32768 * 10 ** (limiar_db / 20))
    alvo = int(maximo * SR)
    tolerancia = int(0.05 * SR)
    saida = array.array("h")
    cortes = []
    ini_sil, copiado = None, 0
    for i in range(0, n, jan):
        w = a[i:i + jan]
        if max(w) <= lim and min(w) >= -lim:
            if ini_sil is None:
                ini_sil = i
            continue
        if ini_sil is not None and ini_sil > 0 and i - ini_sil > alvo + tolerancia:
            tira = i - ini_sil - alvo
            c0 = ini_sil + alvo // 2
            saida.extend(a[copiado:c0])
            copiado = c0 + tira
            cortes.append((c0 / SR, tira / SR))
        ini_sil = None
    saida.extend(a[copiado:])
    return saida.tobytes(), cortes


def _apos_cortes(t, cortes):
    """Tempo 't' de antes dos cortes -> tempo depois dos cortes."""
    desconto = 0.0
    for pos, tam in cortes:
        if t >= pos + tam:
            desconto += tam
        elif t > pos:
            desconto += t - pos
    return t - desconto


def masterizar(ffmpeg, bruto, saidas):
    """Leva o volume para -16 LUFS com limitador (sem clipar) e grava em 48 kHz."""
    filtro_base = "highpass=f=60"
    lufs, pico = medir_volume(ffmpeg, bruto, filtro_base)
    if lufs == float("-inf") or lufs < -60:
        # áudio curto demais para medir loudness: ajusta pelo pico
        if pico == float("-inf") or pico < -60:
            raise Erro("O áudio gerado saiu mudo. Nada foi gravado.")
        ganho, conferir = (-3.0 - pico), False
    else:
        ganho, conferir = (ALVO_LUFS - lufs), True
    teto = 10 ** (TETO_PICO_DB / 20)
    medido = (float("nan"), float("nan"))
    for _rodada in range(3):
        af = (f"{filtro_base},aresample={SR_SAIDA},volume={ganho:.2f}dB,"
              f"alimiter=limit={teto:.4f}:attack=5:release=60:level=0")
        for destino in saidas:
            codec = (["-c:a", "pcm_s16le"] if destino.suffix.lower() == ".wav"
                     else ["-c:a", "libmp3lame", "-b:a", "192k"])
            rodar_ffmpeg(ffmpeg, ["-loglevel", "error", "-i", str(bruto), "-af", af,
                                  "-ar", str(SR_SAIDA), "-ac", "1"] + codec + [str(destino)])
        medido = medir_volume(ffmpeg, saidas[0])
        if not conferir or abs(medido[0] - ALVO_LUFS) <= 0.3:
            break
        ganho += ALVO_LUFS - medido[0]              # o limitador tirou um pouco: compensa
    return medido


def _hms(t):
    ms = int(round(max(t, 0.0) * 1000))
    h, ms = divmod(ms, 3600000)
    m, ms = divmod(ms, 60000)
    s, ms = divmod(ms, 1000)
    return f"{h:02d}:{m:02d}:{s:02d},{ms:03d}"


def _partir_legenda(texto, maximo=84):
    """Frase longa vira 2 ou mais legendas de tamanho parecido, cortando de preferência na vírgula."""
    if len(texto) <= maximo:
        return [texto]
    n = math.ceil(len(texto) / maximo)
    partes, resto = [], texto
    for k in range(n - 1):
        alvo = len(resto) / (n - k)
        espacos = [i for i, c in enumerate(resto) if c == " " and 0 < i <= maximo]
        if not espacos:
            break
        corte = min(espacos, key=lambda i: abs(i - alvo) - (14 if resto[i - 1] in ",;:—–" else 0))
        partes.append(resto[:corte])
        resto = resto[corte + 1:]
    partes.append(resto)
    return partes


def _duas_linhas(texto, largura=42):
    if len(texto) <= largura:
        return texto
    meio = len(texto) // 2
    espacos = [i for i, c in enumerate(texto) if c == " "]
    if not espacos:
        return texto
    corte = min(espacos, key=lambda i: abs(i - meio))
    return texto[:corte] + "\n" + texto[corte + 1:]


def escrever_srt(caminho, frases):
    falas = []
    for f in frases:
        partes = _partir_legenda(f.orig)
        total = sum(len(p) for p in partes)
        dur = max(f.fim - f.ini, 0.05)
        t = f.ini
        for p in partes:
            d = dur * len(p) / total
            falas.append([t, t + d, p])
            t += d
    for i, fala in enumerate(falas):
        prox = falas[i + 1][0] if i + 1 < len(falas) else fala[1] + 0.15
        fala[1] = max(min(fala[1] + 0.12, prox), fala[0] + 0.05)
    with open(caminho, "w", encoding="utf-8", newline="\n") as fp:
        for i, (a, z, txt) in enumerate(falas, 1):
            fp.write(f"{i}\n{_hms(a)} --> {_hms(z)}\n{_duas_linhas(txt)}\n\n")
    return len(falas)


def ler_roteiro(caminho):
    p = Path(caminho)
    if not p.is_file():
        raise Erro(f"Não encontrei o arquivo do roteiro: {p}")
    bruto = p.read_bytes()
    if bruto[:2] in (b"\xff\xfe", b"\xfe\xff"):
        return bruto.decode("utf-16")
    for cod in ("utf-8-sig", "cp1252"):
        try:
            return bruto.decode(cod)
        except UnicodeDecodeError:
            pass
    return bruto.decode("utf-8", errors="replace")


def narrar(args):
    velocidade = args.velocidade
    if not 0.5 <= velocidade <= 2.0:
        raise Erro("A velocidade precisa ficar entre 0.5 e 2.0 (o padrão é 1.3).")

    if args.texto is not None:
        texto = args.texto
        saida_padrao = Path.cwd() / "narracao.mp3"
    elif args.roteiro:
        texto = ler_roteiro(args.roteiro)
        saida_padrao = Path(args.roteiro).resolve().with_suffix(".mp3")
    else:
        raise Erro('Informe o arquivo do roteiro ou use --texto "...". Ajuda: python -X utf8 narrar.py -h')

    motor_pedido = "kokoro" if args.offline and args.motor == "auto" else args.motor
    nome_voz = args.voz or (VOZ_OFFLINE if motor_pedido == "kokoro" else
                            "Kore" if motor_pedido == "gemini" else VOZ_PADRAO)
    motor, voz = resolver_voz(nome_voz, motor_pedido)

    saida = Path(args.saida).resolve() if args.saida else saida_padrao
    if saida.suffix.lower() not in (".mp3", ".wav"):
        saida = saida.with_name(saida.name + ".mp3")
    saidas = [saida]
    if args.wav and saida.suffix.lower() != ".wav":
        saidas.append(saida.with_suffix(".wav"))
    if not saida.parent.is_dir():
        raise Erro(f"A pasta de saída não existe: {saida.parent}")

    ffmpeg = achar_ffmpeg()

    pausa_frase = args.pausa_frase if args.pausa_frase is not None else PAUSA_FRASE_BASE / velocidade
    pausa_par = args.pausa_paragrafo if args.pausa_paragrafo is not None else PAUSA_PARAGRAFO_BASE / velocidade
    if not (0.05 <= pausa_frase <= 5 and 0.05 <= pausa_par <= 10):
        raise Erro("As pausas precisam ficar entre 0.05 e 5 segundos (frase) e até 10 segundos (parágrafo).")
    pausa_virgula = PAUSA_VIRGULA_BASE / velocidade
    limite = {"edge": 900, "kokoro": 900, "gemini": 1500}[motor]     # caracteres por trecho
    blocos, n_par, ignorados = montar_blocos(texto, motor, limite, pausa_frase, pausa_par)
    frases = [f for b in blocos for f in b.frases]
    if not frases:
        raise Erro("O roteiro está vazio (não encontrei texto para ler).")

    onde = {"edge": "Microsoft, online", "kokoro": "Kokoro, offline", "gemini": "Google Gemini, online"}[motor]
    aviso(f"Roteiro: {_qtd(len(frases), 'frase', 'frases')} em {_qtd(n_par, 'parágrafo', 'parágrafos')}, "
          f"{sum(len(f.orig) for f in frases)} caracteres")
    if ignorados:
        aviso(f"  (obs.: {_qtd(ignorados, 'trecho', 'trechos')} entre colchetes fora da leitura)")
    aviso(f"Voz: {voz} ({onde})  |  velocidade {velocidade:g}x")
    if motor == "kokoro":
        aviso("Carregando a voz offline...")
        kokoro_carregar()

    PASTA_TEMP.mkdir(exist_ok=True)
    pasta = PASTA_TEMP / f"narrar_{os.getpid()}_{int(time.time())}"
    pasta.mkdir()
    bruto = pasta / "bruto.wav"
    folgas = FOLGA_ANTES + FOLGA_DEPOIS
    try:
        pos = int(0.10 * SR)                        # amostras já gravadas (começa com 0,1 s de silêncio)
        with wave.open(str(bruto), "wb") as w:
            w.setnchannels(1)
            w.setsampwidth(2)
            w.setframerate(SR)
            w.writeframes(b"\x00\x00" * pos)
            for i, b in enumerate(blocos, 1):
                t0 = time.time()
                if motor == "edge":
                    pcm, tempos = edge_bloco(ffmpeg, b, voz, velocidade, tentativas=2 if i == 1 else 4)
                elif motor == "kokoro":
                    pcm, tempos = kokoro_bloco(b, voz, velocidade, pausa_frase, pausa_virgula)
                else:
                    pcm, tempos = gemini_bloco(ffmpeg, b, voz, velocidade, args.estilo,
                                               args.temperatura, args.modelo)
                pcm, corte = aparar(pcm)
                if not pcm:
                    raise Erro(f"O trecho {i} voltou sem som do motor de voz. Tente de novo.")
                pcm, cortes = encurtar_pausas(pcm, pausa_frase)
                ini_bloco = pos / SR
                dur = len(pcm) / 2 / SR
                if tempos is None:                  # motor sem marcação: reparte pelo tamanho do texto
                    total = sum(len(f.fala) for f in b.frases)
                    t, util, tempos = FOLGA_ANTES, max(dur - folgas, 0.05), []
                    for f in b.frases:
                        d = util * len(f.fala) / total
                        tempos.append((t, t + d))
                        t += d
                else:                               # desconta o silêncio aparado e as pausas encurtadas
                    tempos = [(_apos_cortes(a - corte, cortes), _apos_cortes(z - corte, cortes))
                              for a, z in tempos]
                for f, (a, z) in zip(b.frases, tempos):
                    f.ini = min(max(ini_bloco, ini_bloco + a), ini_bloco + dur)
                    f.fim = min(max(f.ini + 0.05, ini_bloco + z), ini_bloco + dur)
                w.writeframes(pcm)
                pos += len(pcm) // 2
                silencio = int(max(b.pausa - folgas, 0.0) * SR)   # desconta a folga das pontas
                w.writeframes(b"\x00\x00" * silencio)
                pos += silencio
                aviso(f"  trecho {i}/{len(blocos)}: {dur:.1f} s de voz ({time.time() - t0:.1f} s para gerar)")
            fim = int(0.25 * SR)
            w.writeframes(b"\x00\x00" * fim)
            pos += fim

        aviso("Ajustando o volume (-16 LUFS) e gravando...")
        lufs, pico = masterizar(ffmpeg, bruto, saidas)
    finally:
        shutil.rmtree(pasta, ignore_errors=True)
        try:
            PASTA_TEMP.rmdir()
        except OSError:
            pass

    duracao = pos / SR
    for s in saidas:
        aviso(f"Pronto: {s}")
    medida = f"{lufs:.1f} LUFS, pico {pico:.1f} dBTP" if not math.isnan(lufs) else "volume não medido"
    aviso(f"  duração {int(duracao // 60):02d}:{duracao % 60:04.1f}  |  {SR_SAIDA} Hz  |  {medida}")
    if not args.sem_srt:
        srt = saida.with_suffix(".srt")
        n = escrever_srt(srt, frases)
        aviso(f"Legenda: {srt} ({_qtd(n, 'fala', 'falas')})")
    return 0


def _numero(v):
    try:
        return float(str(v).replace(",", "."))
    except ValueError:
        raise argparse.ArgumentTypeError(f"número inválido: {v}")


def main(argv=None):
    for fluxo in (sys.stdout, sys.stderr):
        try:
            fluxo.reconfigure(errors="replace")
        except Exception:
            pass
    ap = argparse.ArgumentParser(
        prog="narrar.py",
        description="Transforma um roteiro em português em narração (MP3 + legenda SRT).",
        epilog='Exemplos:  python -X utf8 narrar.py roteiro.txt   |   '
               'python -X utf8 narrar.py roteiro.txt -o saida.mp3 --voz antonio --velocidade 1.3   |   '
               'python -X utf8 narrar.py --vozes')
    ap.add_argument("roteiro", nargs="?", help="arquivo .txt com o roteiro")
    ap.add_argument("-o", "--saida", help="arquivo de saída (.mp3 ou .wav). Padrão: mesmo nome do roteiro, em .mp3")
    ap.add_argument("--texto", help="texto direto, em vez de arquivo")
    ap.add_argument("--voz", help=f"nome ou apelido da voz (padrão: {VOZ_PADRAO}). Veja --vozes")
    ap.add_argument("--velocidade", type=_numero, default=VELOCIDADE_PADRAO,
                    help="velocidade da fala, de 0.5 a 2.0 (padrão: 1.3)")
    ap.add_argument("--motor", choices=["auto", "edge", "kokoro", "gemini"], default="auto",
                    help="motor de voz (padrão: auto, escolhido pela voz)")
    ap.add_argument("--offline", action="store_true", help="narra sem internet, com a voz offline (Kokoro)")
    ap.add_argument("--wav", action="store_true", help="grava também um .wav ao lado do .mp3")
    ap.add_argument("--sem-srt", action="store_true", help="não grava a legenda .srt")
    ap.add_argument("--pausa-frase", type=_numero, default=None, metavar="SEG",
                    help="pausa máxima entre frases, em segundos (padrão: 0.31 em 1.3x)")
    ap.add_argument("--pausa-paragrafo", type=_numero, default=None, metavar="SEG",
                    help="pausa entre parágrafos, em segundos (padrão: 0.6 em 1.3x)")
    ap.add_argument("--vozes", action="store_true", help="lista as vozes disponíveis neste computador")
    ap.add_argument("--estilo", default=GEMINI_ESTILO_PADRAO, help="(só Gemini) estilo da fala, em inglês")
    ap.add_argument("--temperatura", type=_numero, default=GEMINI_TEMPERATURA, help="(só Gemini) padrão 1.4")
    ap.add_argument("--modelo", default=os.environ.get("GEMINI_TTS_MODEL", GEMINI_MODELO_PADRAO),
                    help="(só Gemini) modelo de voz")
    if argv is None:
        argv = sys.argv[1:]
    if not argv:
        ap.print_help()
        return 0
    args = ap.parse_args(argv)
    try:
        if args.vozes:
            mostrar_vozes()
            return 0
        return narrar(args)
    except Erro as e:
        print(f"ERRO: {e}", file=sys.stderr)
        return 1
    except KeyboardInterrupt:
        print("Interrompido.", file=sys.stderr)
        return 130


if __name__ == "__main__":
    sys.exit(main())
