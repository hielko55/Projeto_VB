"""Etapa 2 - Tratamento: limpeza, deduplicação, filtro de relevância e enriquecimento.

Lê todos os arquivos JSONL de data/raw/ e gera arquivos TSV (sem cabeçalho problemático
para o Hive) em data/processed/, prontos para envio ao HDFS:
    videos.tsv, comentarios.tsv, dim_temas.tsv

Uso:
    python src/tratamento.py
"""
import csv
import json
import os
import re
import sys
import unicodedata

import pandas as pd

sys.path.insert(0, os.path.dirname(__file__))
import config as cfg  # noqa: E402

RE_DURACAO = re.compile(r"PT(?:(\d+)H)?(?:(\d+)M)?(?:(\d+)S)?")
RE_URL = re.compile(r"https?://\S+")
RE_MARCAS = {k: re.compile(v) for k, v in cfg.MARCAS.items()}
RE_CULTURAS = {k: re.compile(v) for k, v in cfg.CULTURAS.items()}
RE_GOIAS = re.compile(cfg.REGIAO_GOIAS)
RE_AGRO = re.compile(cfg.FILTRO_AGRO)


def normalizar(txt: str) -> str:
    txt = unicodedata.normalize("NFKD", txt or "").encode("ascii", "ignore").decode()
    txt = RE_URL.sub(" ", txt.lower())
    return re.sub(r"\s+", " ", txt).strip()


def limpar(txt: str) -> str:
    """Remove tabs/quebras de linha (delimitadores do TSV) e espaços extras."""
    return re.sub(r"[\s\x07]+", " ", txt or "").strip()


def rotulos(texto_norm: str, dicionario: dict) -> str:
    return "|".join(k for k, rx in dicionario.items() if rx.search(texto_norm))


def sentimento(texto_norm: str) -> int:
    score = 0
    for e in cfg.EXPRESSOES_POSITIVAS:
        score += texto_norm.count(e)
    for e in cfg.EXPRESSOES_NEGATIVAS:
        score -= 2 * texto_norm.count(e)   # compensa a palavra positiva contida na expressão
    tokens = re.findall(r"[a-z]+", texto_norm)
    for i, tok in enumerate(tokens):
        polaridade = (tok in cfg.POSITIVAS) - (tok in cfg.NEGATIVAS)
        if polaridade and i > 0 and tokens[i - 1] in cfg.NEGADORES:
            polaridade = -polaridade
        score += polaridade
    return score


def classe(score: int) -> str:
    return "positivo" if score > 0 else "negativo" if score < 0 else "neutro"


def duracao_seg(iso: str) -> int:
    m = RE_DURACAO.fullmatch(iso or "")
    if not m:
        return 0
    h, mi, s = (int(x or 0) for x in m.groups())
    return h * 3600 + mi * 60 + s


def ler_jsonl(prefixo: str) -> list[dict]:
    linhas = []
    for arq in sorted(cfg.DIR_RAW.glob(f"{prefixo}_*.jsonl")):
        with arq.open(encoding="utf-8") as f:
            linhas.extend(json.loads(l) for l in f if l.strip())
    return linhas


def tratar_videos(brutos: list[dict]) -> pd.DataFrame:
    regs = []
    for v in brutos:
        sn, st = v.get("snippet", {}), v.get("statistics", {})
        texto = " ".join([sn.get("title", ""), sn.get("description", ""), " ".join(sn.get("tags", []))])
        tnorm = normalizar(texto)
        if not RE_AGRO.search(tnorm):
            continue  # fora do tema (ex.: drones de filmagem)
        data = sn.get("publishedAt", "")[:10]
        regs.append({
            "video_id": v["id"],
            "termos_busca": "|".join(v.get("termos_busca", [])),
            "titulo": limpar(sn.get("title")),
            "canal": limpar(sn.get("channelTitle")),
            "data_publicacao": data,
            "ano_mes": data[:7],
            "views": int(st.get("viewCount", 0)),
            "likes": int(st.get("likeCount", 0)),
            "n_comentarios": int(st.get("commentCount", 0)),
            "duracao_seg": duracao_seg(v.get("contentDetails", {}).get("duration")),
            "marcas": rotulos(tnorm, RE_MARCAS),
            "culturas": rotulos(tnorm, RE_CULTURAS),
            "menciona_goias": int(bool(RE_GOIAS.search(tnorm))),
            "texto_norm": limpar(tnorm)[:2000],
        })
    df = pd.DataFrame(regs)
    return df.sort_values("views", ascending=False).drop_duplicates("video_id")


def tratar_comentarios(brutos: list[dict], ids_validos: set) -> pd.DataFrame:
    regs = []
    for c in brutos:
        if c["video_id"] not in ids_validos:
            continue
        tnorm = normalizar(c.get("texto", ""))
        if len(tnorm) < 2:
            continue
        sc = sentimento(tnorm)
        data = c.get("publicado_em", "")[:10]
        regs.append({
            "comment_id": c["comment_id"],
            "video_id": c["video_id"],
            "autor_hash": c["autor_hash"],
            "texto": limpar(c.get("texto"))[:1500],
            "texto_norm": limpar(tnorm)[:1500],
            "likes": int(c.get("likes", 0)),
            "data_publicacao": data,
            "ano_mes": data[:7],
            "eh_resposta": int(c.get("eh_resposta", 0)),
            "sent_score": sc,
            "sentimento": classe(sc),
            "marcas": rotulos(tnorm, RE_MARCAS),
            "culturas": rotulos(tnorm, RE_CULTURAS),
            "menciona_goias": int(bool(RE_GOIAS.search(tnorm))),
        })
    return pd.DataFrame(regs).drop_duplicates("comment_id")


def salvar_tsv(df: pd.DataFrame, nome: str):
    caminho = cfg.DIR_PROC / nome
    # QUOTE_NONE + quotechar inexistente: o Hive (LazySimpleSerDe) não interpreta aspas
    df.to_csv(caminho, sep="\t", index=False, header=False, encoding="utf-8",
              lineterminator="\n", quoting=csv.QUOTE_NONE, quotechar="\x07")
    (cfg.DIR_PROC / f"{nome}.colunas.txt").write_text("\t".join(df.columns), encoding="utf-8")
    print(f"  {nome}: {len(df)} linhas")


def main():
    cfg.DIR_PROC.mkdir(parents=True, exist_ok=True)
    vids_brutos = ler_jsonl("videos")
    if not vids_brutos:
        sys.exit("Nenhum arquivo em data/raw/. Rode antes: python src/coleta_youtube.py")
    videos = tratar_videos(vids_brutos)
    coments = tratar_comentarios(ler_jsonl("comentarios"), set(videos["video_id"]))
    print(f"Vídeos brutos: {len(vids_brutos)} -> relevantes e únicos: {len(videos)}")
    salvar_tsv(videos, "videos.tsv")
    salvar_tsv(coments, "comentarios.tsv")
    salvar_tsv(pd.DataFrame([{"tema": k, "regex": v} for k, v in cfg.TEMAS.items()]), "dim_temas.tsv")
    salvar_tsv(pd.DataFrame([{"regex": cfg.INTENCAO_COMPRA}]), "dim_intencao.tsv")

    # Registra a origem da base para o dashboard (dados simulados x coleta real)
    simulado = any("SIMULADO" in p.name for p in cfg.DIR_RAW.glob("videos_*.jsonl"))
    cfg.DIR_RESULTADOS.mkdir(exist_ok=True)
    (cfg.DIR_RESULTADOS / "meta.json").write_text(
        json.dumps({"fonte": "simulada" if simulado else "youtube_api"}), encoding="utf-8")
    print(f"Fonte da base: {'SIMULADA (fictícia)' if simulado else 'YouTube Data API (real)'}")


if __name__ == "__main__":
    main()
