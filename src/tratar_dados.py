"""Etapa 2 - Tratamento: limpeza, enriquecimento (sentimento, marcas, temas, culturas, UF,
intenção de compra, perfil) e exportação em TSV (sem cabeçalho) para carga no HDFS.

Uso:  python src/tratar_dados.py
"""
import json
import re

import pandas as pd
from unidecode import unidecode

import config as cfg

RE_URL = re.compile(r"https?://\S+|www\.\S+")
RE_NAO_ALFA = re.compile(r"[^a-z0-9$/\s-]")
RE_ESPACOS = re.compile(r"\s+")


def ler_jsonl(caminho):
    with open(caminho, encoding="utf-8") as f:
        return [json.loads(l) for l in f if l.strip()]


def limpar_texto(t):
    """Texto legível para armazenamento: sem quebras de linha/tabs (seguro para TSV)."""
    return RE_ESPACOS.sub(" ", RE_URL.sub(" ", str(t))).strip()


def normalizar(t):
    """Minúsculo, sem acento, sem pontuação/emoji - usado nas regras de classificação."""
    t = unidecode(RE_URL.sub(" ", str(t)).lower())
    return RE_ESPACOS.sub(" ", RE_NAO_ALFA.sub(" ", t)).strip()


def compilar(termos):
    """Converte lista de termos (com * = prefixo) em uma regex com fronteira de palavra."""
    partes = []
    for t in termos:
        t = unidecode(t.lower())
        partes.append(re.escape(t[:-1]) + r"\w*" if t.endswith("*") else re.escape(t))
    return re.compile(r"(?<![\w$])(?:" + "|".join(partes) + r")(?![\w])")


REGEX_MARCAS = {k: compilar(v) for k, v in cfg.MARCAS.items()}
REGEX_TEMAS = {k: compilar(v) for k, v in cfg.TEMAS.items()}
REGEX_CULTURAS = {k: compilar(v) for k, v in cfg.CULTURAS.items()}
REGEX_UFS = {k: compilar(v) for k, v in cfg.UFS.items()}
REGEX_INTENCAO = compilar([t + "*" for t in cfg.INTENCAO_COMPRA])
REGEX_PRESTADOR = compilar(cfg.PERFIL_PRESTADOR)
REGEX_PRODUTOR = compilar(cfg.PERFIL_PRODUTOR)
REGEX_POS = compilar(cfg.POSITIVAS)
REGEX_NEG = compilar(cfg.NEGATIVAS)


def categorias(texto, regexes):
    return "|".join(k for k, rx in regexes.items() if rx.search(texto))


def sentimento(texto_original, texto_norm):
    """Léxico de domínio + expressões + negação (janela de 2 palavras) + emojis."""
    score = 0
    t = f" {texto_norm} "
    for e in cfg.EXPR_NEGATIVAS:
        if f" {e} " in t:
            score -= 2
            t = t.replace(f" {e} ", " ")
    for e in cfg.EXPR_POSITIVAS:
        if f" {e} " in t:
            score += 2
            t = t.replace(f" {e} ", " ")
    tokens = t.split()
    for i, tok in enumerate(tokens):
        pol = 1 if REGEX_POS.fullmatch(tok) else -1 if REGEX_NEG.fullmatch(tok) else 0
        if pol and any(p in cfg.NEGADORES for p in tokens[max(0, i - 2):i]):
            pol = -pol
        score += pol
    score += sum(texto_original.count(e) for e in cfg.EMOJIS_POSITIVOS)
    score -= sum(texto_original.count(e) for e in cfg.EMOJIS_NEGATIVOS)
    rotulo = "positivo" if score > 0 else "negativo" if score < 0 else "neutro"
    return rotulo, score


def perfil(texto):
    if REGEX_PRESTADOR.search(texto):
        return "prestador_servico"
    if REGEX_PRODUTOR.search(texto):
        return "produtor"
    return "indefinido"


def duracao_seg(iso):
    m = re.fullmatch(r"P(?:(\d+)D)?T?(?:(\d+)H)?(?:(\d+)M)?(?:(\d+)S)?", iso or "")
    if not m:
        return 0
    d, h, mi, s = (int(x or 0) for x in m.groups())
    return d * 86400 + h * 3600 + mi * 60 + s


def para_local(serie):
    return pd.to_datetime(serie, utc=True).dt.tz_convert("America/Sao_Paulo").dt.tz_localize(None)


def tratar_videos():
    df = pd.DataFrame(ler_jsonl(cfg.DIR_RAW / "videos.jsonl")).drop_duplicates("id_video")
    dt = para_local(df["publicado_em"])
    df["data_publicacao"] = dt.dt.strftime("%Y-%m-%d %H:%M:%S")
    df["ano_mes"] = dt.dt.strftime("%Y-%m")
    df["titulo"] = df["titulo"].map(limpar_texto)
    df["canal"] = df["canal"].map(limpar_texto)
    df["duracao_seg"] = df["duracao"].map(duracao_seg)
    df["marcas"] = df["titulo"].map(normalizar).map(lambda t: categorias(t, REGEX_MARCAS))
    cols = ["id_video", "titulo", "canal", "id_canal", "data_publicacao", "ano_mes", "visualizacoes",
            "curtidas", "qtd_comentarios", "duracao_seg", "termo_busca", "marcas"]
    return df[cols]


def tratar_comentarios(videos):
    df = pd.DataFrame(ler_jsonl(cfg.DIR_RAW / "comentarios.jsonl"))
    n0 = len(df)
    df = df.drop_duplicates("id_comentario")
    df = df[df["id_video"].isin(videos["id_video"])]
    df["texto"] = df["texto"].map(limpar_texto)
    df["texto_norm"] = df["texto"].map(normalizar)
    df = df[df["texto_norm"].str.len() >= 3]                      # remove vazios / só emoji
    df = df.drop_duplicates(["id_autor_hash", "texto_norm"])      # remove spam repetido do mesmo autor

    dt = para_local(df["publicado_em"])
    df["data_publicacao"] = dt.dt.strftime("%Y-%m-%d %H:%M:%S")
    df["ano_mes"] = dt.dt.strftime("%Y-%m")
    df["ano"] = dt.dt.year
    df["mes"] = dt.dt.month
    df["dia_semana"] = dt.dt.dayofweek + 1                           # 1 = segunda ... 7 = domingo
    df["hora"] = dt.dt.hour
    df["qtd_palavras"] = df["texto_norm"].str.split().str.len()

    sent = [sentimento(o, n) for o, n in zip(df["texto"], df["texto_norm"])]
    df["sentimento"] = [s[0] for s in sent]
    df["score_sentimento"] = [s[1] for s in sent]
    df["marcas"] = df["texto_norm"].map(lambda t: categorias(t, REGEX_MARCAS))
    df["temas"] = df["texto_norm"].map(lambda t: categorias(t, REGEX_TEMAS))
    df["culturas"] = df["texto_norm"].map(lambda t: categorias(t, REGEX_CULTURAS))
    df["ufs"] = df["texto_norm"].map(lambda t: categorias(t, REGEX_UFS))
    df["intencao_compra"] = df["texto_norm"].map(lambda t: int(bool(REGEX_INTENCAO.search(t))))
    df["perfil_autor"] = df["texto_norm"].map(perfil)

    cols = ["id_comentario", "id_video", "id_autor_hash", "eh_resposta", "data_publicacao", "ano_mes", "ano",
            "mes", "dia_semana", "hora", "curtidas", "texto", "texto_norm", "qtd_palavras", "sentimento",
            "score_sentimento", "marcas", "temas", "culturas", "ufs", "intencao_compra", "perfil_autor"]
    print(f"  comentários: {n0} brutos -> {len(df)} após limpeza")
    return df[cols]


def salvar_tsv(df, nome):
    caminho = cfg.DIR_PROCESSED / nome
    df.to_csv(caminho, sep="\t", header=False, index=False, encoding="utf-8", lineterminator="\n")
    print(f"  gravado {caminho.relative_to(cfg.RAIZ)} ({len(df)} linhas)")


def main():
    cfg.DIR_PROCESSED.mkdir(parents=True, exist_ok=True)
    videos = tratar_videos()
    comentarios = tratar_comentarios(videos)
    salvar_tsv(videos, "videos.tsv")
    salvar_tsv(comentarios, "comentarios.tsv")
    # amostra com cabeçalho para conferência manual (Excel)
    comentarios.head(300).to_csv(cfg.DIR_PROCESSED / "amostra_conferencia.csv", sep=";", index=False, encoding="utf-8-sig")
    print("\nResumo de sentimento:\n", comentarios["sentimento"].value_counts(normalize=True).round(3).to_string())


if __name__ == "__main__":
    main()
