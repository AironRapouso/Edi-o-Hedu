# Gera a narração das aulas do HEDU LAB: um MP3 por trecho narrado (mono, 48 kbps, volume normalizado).
#
# Uso (a partir da pasta _fonte):
#   python -X utf8 motor/narrar_aulas.py --motor edge                 voz escolhida pelo dono (pt-BR-ThalitaMultilingualNeural, Microsoft)
#   python -X utf8 motor/narrar_aulas.py --motor gemini               voz definitiva (Zubenelgenubi, Google Gemini TTS)
#   python -X utf8 motor/narrar_aulas.py --motor edge fis-02 qui      só algumas aulas (id da aula ou prefixo do laboratório)
#
# - Pula o trecho que já existe com o mesmo texto e o mesmo motor; se o texto da aula mudou, ou se o trecho foi
#   gravado com o outro motor, grava de novo. Pode ser interrompido e retomado à vontade.
# - O motor gemini lê a chave SOMENTE da variável de ambiente GEMINI_API_KEY (nunca de arquivo). Ao bater no
#   limite diário gratuito ele para com uma mensagem clara; rode de novo no dia seguinte e ele continua de onde parou.
# - Precisa do ffmpeg instalado. O motor edge precisa do pacote edge-tts (pip install edge-tts).
# Baseado em referencia_voz/narrar.py (programa de narração do Airon).
import argparse, asyncio, base64, json, os, re, shutil, subprocess, sys, tempfile, time, urllib.error, urllib.request
from pathlib import Path

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import comum

VOZ_EDGE = "pt-BR-ThalitaMultilingualNeural"
RITMO_EDGE = "+0%"
VOZ_GEMINI = "Zubenelgenubi"
MODELO_GEMINI = "gemini-3.8-flash-tts"
ESTILO_GEMINI = ("Young Brazilian male narrator speaking Brazilian Portuguese, casual and curious, like the host of a "
                 "short science-curiosity video talking directly to a teenager; lively, agile pace of a short video, "
                 "clear diction, friendly, asks questions with real curiosity, never formal or solemn")
TEMPERATURA_GEMINI = 1.2


class Erro(Exception):
    pass


class LimiteDiario(Erro):
    pass


# ---------------------------------------------------------------- ffmpeg
def achar_ffmpeg():
    p = shutil.which("ffmpeg")
    if p:
        return p
    local = os.environ.get("LOCALAPPDATA")
    if local:
        achados = sorted(Path(local, "Microsoft", "WinGet").glob("**/ffmpeg.exe"))
        if achados:
            return str(achados[-1])
    raise Erro("Não encontrei o ffmpeg. Instale com:  winget install Gyan.FFmpeg  e abra o programa de novo.")


def _ff(ffmpeg, args):
    try:
        r = subprocess.run([ffmpeg, "-hide_banner", "-nostdin", "-y"] + args, capture_output=True, timeout=300)
    except subprocess.TimeoutExpired:
        raise Erro("O ffmpeg demorou demais e foi interrompido. Rode de novo; continua de onde parou.")
    if r.returncode != 0:
        raise Erro("O ffmpeg falhou: " + r.stderr.decode("utf8", errors="replace").strip()[-300:])
    return r


def finalizar_mp3(ffmpeg, bruto, destino, formato_entrada=None, filtro_antes=None):
    """Áudio bruto -> MP3 mono 48 kbps, 24 kHz, silêncio aparado, volume normalizado em -16 LUFS (duas passadas)."""
    ent = (formato_entrada or []) + ["-i", str(bruto)]
    base = (filtro_antes + "," if filtro_antes else "") + \
        "silenceremove=start_periods=1:start_threshold=-50dB:start_silence=0.08," \
        "areverse,silenceremove=start_periods=1:start_threshold=-50dB:start_silence=0.25,areverse"
    r = _ff(ffmpeg, ["-nostats"] + ent + ["-af", base + ",loudnorm=I=-16:TP=-1.5:LRA=11:print_format=json", "-f", "null", "-"])
    m = re.search(r"\{[^{}]*\"input_i\"[^{}]*\}", r.stderr.decode("utf8", errors="replace"), re.S)
    norm = "loudnorm=I=-16:TP=-1.5:LRA=11"
    if m:
        d = json.loads(m.group(0))
        try:
            float(d["input_i"]); float(d["input_tp"])
            norm += (f":measured_I={d['input_i']}:measured_TP={d['input_tp']}:measured_LRA={d['input_lra']}"
                     f":measured_thresh={d['input_thresh']}:offset={d['target_offset']}:linear=true")
        except (KeyError, ValueError):
            pass
    tmp = str(destino) + ".tmp.mp3"
    _ff(ffmpeg, ["-loglevel", "error"] + ent + ["-af", base + "," + norm, "-ac", "1", "-ar", "24000",
                                                "-c:a", "libmp3lame", "-b:a", "48k", tmp])
    os.replace(tmp, destino)


def duracao(ffmpeg, arquivo):
    r = subprocess.run([ffmpeg, "-hide_banner", "-i", str(arquivo)], capture_output=True)
    m = re.search(r"Duration: (\d+):(\d+):([\d.]+)", r.stderr.decode("utf8", errors="replace"))
    return int(m.group(1)) * 3600 + int(m.group(2)) * 60 + float(m.group(3)) if m else 0.0


# ---------------------------------------------------------------- motor edge (Microsoft)
def edge(ffmpeg, texto, destino, tentativas=4):
    try:
        import edge_tts
        from edge_tts import communicate as _c
    except ImportError:
        raise Erro("Falta o pacote edge-tts. Instale com:  pip install edge-tts")
    ca = os.environ.get("SSL_CERT_FILE")          # redes com proxy que troca o certificado (caso da nuvem)
    ctx = getattr(_c, "SSL_CTX", None) or getattr(_c, "_SSL_CTX", None)
    if ca and ctx is not None and os.path.exists(ca):
        try:
            ctx.load_verify_locations(ca)
        except Exception:
            pass
    proxy = os.environ.get("HTTPS_PROXY") or os.environ.get("https_proxy") or None

    async def gravar(saida):
        await edge_tts.Communicate(texto, VOZ_EDGE, rate=RITMO_EDGE, proxy=proxy).save(saida)

    ultimo = None
    for n in range(tentativas):
        with tempfile.TemporaryDirectory() as d:
            bruto = os.path.join(d, "bruto.mp3")
            try:
                asyncio.run(gravar(bruto))
                if os.path.getsize(bruto) < 2000:
                    raise Erro("áudio vazio")
                finalizar_mp3(ffmpeg, bruto, destino)
                return
            except Exception as e:
                ultimo = e
                time.sleep(2 + 3 * n)
    raise Erro(f"A voz da Microsoft (edge-tts) não respondeu depois de {tentativas} tentativas. "
               f"Confira a internet e rode de novo.  (detalhe: {type(ultimo).__name__}: {str(ultimo)[:160]})")


# ---------------------------------------------------------------- motor gemini (Google AI Studio)
def _gemini_post(url, corpo, chave):
    req = urllib.request.Request(url, data=json.dumps(corpo).encode("utf8"), method="POST",
                                 headers={"x-goog-api-key": chave, "Content-Type": "application/json"})
    try:
        with urllib.request.urlopen(req, timeout=300) as r:
            return json.loads(r.read().decode("utf8"))
    except urllib.error.HTTPError as e:
        corpo_erro = e.read().decode("utf8", errors="replace")
        try:
            err = json.loads(corpo_erro).get("error", {})
        except Exception:
            err = {}
        detalhe = str(err.get("message", ""))[:400]
        if e.code == 429 or err.get("status") == "RESOURCE_EXHAUSTED":
            diario = bool(re.search(r"per ?day|daily|PerDay", corpo_erro, re.I))
            ex = LimiteDiario(detalhe) if diario else Erro("limite por minuto: " + detalhe)
            ex.codigo, ex.por_minuto = 429, not diario
            raise ex
        ex = Erro(f"O Google Gemini recusou o pedido (código {e.code}). {detalhe}")
        ex.codigo, ex.detalhe = e.code, detalhe
        raise ex
    except (urllib.error.URLError, TimeoutError, OSError) as e:
        ex = Erro(f"Sem conexão com o Google Gemini. Confira a internet e rode de novo.  (detalhe: {type(e).__name__})")
        ex.codigo = 0
        raise ex


def gemini(ffmpeg, texto, destino):
    """Gemini TTS pela API "interactions". Escrito conforme referencia_voz/narrar.py; ainda NÃO testado com chave real."""
    chave = os.environ.get("GEMINI_API_KEY", "").strip()
    if not chave:
        raise Erro("O motor gemini precisa da variável de ambiente GEMINI_API_KEY. "
                   "Use o arquivo GERAR VOZ DO GOOGLE.bat, que explica como criar a chave gratuita.")

    def pedir(com_temperatura):
        cfg = {"speech_config": [{"voice": VOZ_GEMINI}]}
        if com_temperatura:
            cfg["temperature"] = TEMPERATURA_GEMINI
        resp = _gemini_post("https://generativelanguage.googleapis.com/v1beta/interactions", {
            "model": MODELO_GEMINI,
            "input": [{"type": "user_input", "content": [
                {"type": "text", "text": texto, "annotations": [{"type": "speech_metadata", "style": ESTILO_GEMINI}]}]}],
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

    dados, esperas_minuto = b"", 0
    for tentativa in range(6):
        try:
            try:
                dados = pedir(True)
            except Erro as e:
                if getattr(e, "codigo", 0) == 400 and "temperature" in getattr(e, "detalhe", "").lower():
                    dados = pedir(False)
                else:
                    raise
            if dados:
                break
        except LimiteDiario:
            raise
        except Erro as e:
            if getattr(e, "por_minuto", False):
                esperas_minuto += 1
                if esperas_minuto > 3:      # depois de três esperas de um minuto, trata como limite do dia
                    raise LimiteDiario(str(e))
                print("    (limite por minuto do Google; esperando 65 segundos...)", flush=True)
                time.sleep(65)
                continue
            if getattr(e, "codigo", 0) in (0, 500, 502, 503, 504) and tentativa < 5:
                time.sleep(5 + 5 * tentativa)
                continue
            raise
    if not dados:
        raise Erro("O Google Gemini respondeu sem áudio para este trecho.")
    with tempfile.TemporaryDirectory() as d:
        bruto = os.path.join(d, "bruto.bin")
        open(bruto, "wb").write(dados)
        entrada = None if dados[:4] == b"RIFF" else ["-f", "s16le", "-ar", "24000", "-ac", "1"]
        finalizar_mp3(ffmpeg, bruto, destino, formato_entrada=entrada)


MOTORES = {"edge": (edge, VOZ_EDGE), "gemini": (gemini, VOZ_GEMINI)}


def sintetizar(motor, texto, destino, ffmpeg=None):
    """Usado também pelo gravador das demonstrações."""
    MOTORES[motor][0](ffmpeg or achar_ffmpeg(), texto, destino)


# ---------------------------------------------------------------- principal
def main():
    ap = argparse.ArgumentParser(description="Narração das aulas do HEDU LAB")
    ap.add_argument("--motor", choices=["edge", "gemini"], default="edge")
    ap.add_argument("--refazer", action="store_true", help="grava de novo mesmo o que já existe")
    ap.add_argument("alvos", nargs="*", help="ids de aula (fis-02) ou prefixos (fis, qui...). Vazio = todas")
    a = ap.parse_args()
    ffmpeg = achar_ffmpeg()
    if a.motor == "gemini" and not os.environ.get("GEMINI_API_KEY", "").strip():
        raise Erro("Não encontrei a variável de ambiente GEMINI_API_KEY. Use o arquivo GERAR VOZ DO GOOGLE.bat.")
    estado = comum.ler_estado()
    lista = [(lab, n, d) for lab, n, d in comum.aulas() if not a.alvos or any(d["id"].startswith(x) for x in a.alvos)]
    total = sum(len(comum.trechos(d)) for _, _, d in lista)
    feitos = pulados = 0
    print(f"Narração com o motor {a.motor} (voz {MOTORES[a.motor][1]}): {len(lista)} aula(s), {total} trecho(s).")
    try:
        for lab, n, d in lista:
            pasta = os.path.join(comum.AUDIOS, d["id"])
            os.makedirs(pasta, exist_ok=True)
            for nome, _etapa, texto in comum.trechos(d):
                chave = f"{d['id']}/{nome}"
                destino = os.path.join(pasta, nome + ".mp3")
                reg = estado.get(chave, {})
                if (not a.refazer and os.path.exists(destino) and reg.get("motor") == a.motor
                        and reg.get("voz") == MOTORES[a.motor][1] and reg.get("texto") == comum.marca(texto)):
                    pulados += 1
                    continue
                sintetizar(a.motor, texto, destino, ffmpeg)
                estado[chave] = {"motor": a.motor, "voz": MOTORES[a.motor][1], "texto": comum.marca(texto),
                                 "seg": round(duracao(ffmpeg, destino), 1)}
                comum.gravar_estado(estado)
                feitos += 1
                print(f"  ok  {chave}  ({estado[chave]['seg']} s)   [{feitos + pulados}/{total}]", flush=True)
    except LimiteDiario as e:
        comum.gravar_estado(estado)
        print("\nPAREI: o limite diário gratuito do Google foi atingido.")
        print(f"Já gravados nesta execução: {feitos}. Faltam {total - feitos - pulados} trecho(s).")
        print("Não se perdeu nada. Rode de novo amanhã (mesmo arquivo .bat) e a gravação continua de onde parou.")
        if str(e):
            print("Mensagem do Google:", str(e)[:200])
        return 2
    comum.gravar_estado(estado)
    print(f"\nPronto: {feitos} trecho(s) gravado(s), {pulados} já existiam. Agora rode: python -X utf8 motor/montar.py")
    return 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except Erro as e:
        print("\nERRO:", e)
        sys.exit(1)
    except KeyboardInterrupt:
        print("\nInterrompido. O que já foi gravado está salvo; rode de novo para continuar.")
        sys.exit(130)
