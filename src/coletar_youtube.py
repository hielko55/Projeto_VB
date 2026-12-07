"""Etapa 1 - Coleta de vídeos e comentários públicos do YouTube (YouTube Data API v3).

Uso:  python src/coletar_youtube.py
Requer YOUTUBE_API_KEY no arquivo .env (veja .env.example).

Cota gratuita: 10.000 unidades/dia. search.list = 100 unid.; videos.list e commentThreads.list = 1 unid.
LGPD: o autor do comentário é gravado apenas como hash (SHA-256 com salt); nome e foto não são coletados.
"""
import hashlib
import json
import os
import sys
import time
from datetime import datetime

import requests
from dotenv import load_dotenv
from unidecode import unidecode

import config as cfg

API = "https://www.googleapis.com/youtube/v3"
load_dotenv(cfg.RAIZ / ".env")
CHAVE = os.getenv("YOUTUBE_API_KEY", "").strip()
SALT = os.getenv("HASH_SALT", "drones-agro-salt")
cota_usada = 0


def chamar(recurso, custo, **params):
    global cota_usada
    params["key"] = CHAVE
    for tentativa in range(4):
        r = requests.get(f"{API}/{recurso}", params=params, timeout=30)
        if r.status_code == 200:
            cota_usada += custo
            return r.json()
        erro = r.json().get("error", {})
        motivo = (erro.get("errors") or [{}])[0].get("reason", "")
        if motivo in ("commentsDisabled", "videoNotFound", "forbidden"):
            return None
        if motivo in ("quotaExceeded", "dailyLimitExceeded"):
            print("\n[!] Cota diária da API esgotada. Os dados coletados até aqui foram salvos.")
            raise SystemExit(2)
        if r.status_code in (400, 401) or motivo in ("keyInvalid", "accessNotConfigured"):
            print(f"[!] Erro de autenticação/configuração da API: {erro.get('message')}")
            raise SystemExit(1)
        time.sleep(2 ** tentativa)
    print(f"[!] Falha em {recurso}: {r.status_code} {r.text[:200]}")
    return None


def anonimizar(valor):
    return hashlib.sha256(f"{SALT}{valor}".encode()).hexdigest()[:16] if valor else ""


def buscar_videos():
    encontrados = {}
    for termo in cfg.TERMOS_BUSCA:
        token = None
        for _ in range(cfg.PAGINAS_POR_TERMO):
            resp = chamar("search", 100, part="snippet", q=termo, type="video", maxResults=50,
                          regionCode="BR", relevanceLanguage="pt", publishedAfter=cfg.PUBLICADO_APOS,
                          pageToken=token)
            if not resp:
                break
            for item in resp.get("items", []):
                encontrados.setdefault(item["id"]["videoId"], termo)
            token = resp.get("nextPageToken")
            if not token:
                break
        print(f"  busca '{termo}': total acumulado {len(encontrados)} vídeos")
    return encontrados


def detalhar_videos(ids_termo):
    ids = list(ids_termo)
    videos = []
    for i in range(0, len(ids), 50):
        resp = chamar("videos", 1, part="snippet,statistics,contentDetails", id=",".join(ids[i:i + 50]))
        for v in (resp or {}).get("items", []):
            sn, st = v["snippet"], v.get("statistics", {})
            texto = unidecode(f"{sn.get('title', '')} {sn.get('description', '')}".lower())
            if "drone" not in texto or not any(t in texto for t in cfg.TERMOS_RELEVANCIA):
                continue
            videos.append({
                "id_video": v["id"], "titulo": sn.get("title", ""), "canal": sn.get("channelTitle", ""),
                "id_canal": sn.get("channelId", ""), "publicado_em": sn.get("publishedAt", ""),
                "visualizacoes": int(st.get("viewCount", 0)), "curtidas": int(st.get("likeCount", 0)),
                "qtd_comentarios": int(st.get("commentCount", 0)),
                "duracao": v.get("contentDetails", {}).get("duration", ""),
                "idioma": sn.get("defaultAudioLanguage") or sn.get("defaultLanguage") or "",
                "termo_busca": ids_termo[v["id"]],
            })
    return videos


def montar_comentario(sn, id_video, id_comentario, eh_resposta):
    return {
        "id_comentario": id_comentario, "id_video": id_video,
        "id_autor_hash": anonimizar(sn.get("authorChannelId", {}).get("value", "")),
        "eh_resposta": eh_resposta, "texto": sn.get("textOriginal") or sn.get("textDisplay", ""),
        "curtidas": int(sn.get("likeCount", 0)), "publicado_em": sn.get("publishedAt", ""),
    }


def coletar_comentarios(video):
    comentarios, token = [], None
    while len(comentarios) < cfg.MAX_COMENTARIOS_POR_VIDEO:
        resp = chamar("commentThreads", 1, part="snippet,replies", videoId=video["id_video"],
                      maxResults=100, textFormat="plainText", order="relevance", pageToken=token)
        if not resp:
            break
        for th in resp.get("items", []):
            top = th["snippet"]["topLevelComment"]
            comentarios.append(montar_comentario(top["snippet"], video["id_video"], top["id"], 0))
            for rep in th.get("replies", {}).get("comments", []):
                comentarios.append(montar_comentario(rep["snippet"], video["id_video"], rep["id"], 1))
        token = resp.get("nextPageToken")
        if not token:
            break
    return comentarios


def salvar_jsonl(caminho, registros):
    with open(caminho, "w", encoding="utf-8") as f:
        for r in registros:
            f.write(json.dumps(r, ensure_ascii=False) + "\n")


def main():
    if not CHAVE:
        sys.exit("[!] Defina YOUTUBE_API_KEY no arquivo .env (copie de .env.example).")
    cfg.DIR_RAW.mkdir(parents=True, exist_ok=True)
    inicio = datetime.now()

    print("1/3 Buscando vídeos...")
    ids = buscar_videos()
    print("2/3 Detalhando e filtrando vídeos relevantes...")
    videos = detalhar_videos(ids)
    for v in videos:
        v["id_canal"] = anonimizar(v["id_canal"])
    salvar_jsonl(cfg.DIR_RAW / "videos.jsonl", videos)
    print(f"  {len(videos)} vídeos relevantes salvos")

    print("3/3 Coletando comentários...")
    todos = []
    try:
        for i, v in enumerate(sorted(videos, key=lambda x: -x["qtd_comentarios"]), 1):
            if v["qtd_comentarios"] == 0:
                continue
            todos.extend(coletar_comentarios(v))
            if i % 10 == 0:
                print(f"  {i}/{len(videos)} vídeos | {len(todos)} comentários | cota ~{cota_usada}")
    finally:
        salvar_jsonl(cfg.DIR_RAW / "comentarios.jsonl", todos)
        meta = {"inicio": inicio.isoformat(), "fim": datetime.now().isoformat(), "videos": len(videos),
                "comentarios": len(todos), "cota_estimada": cota_usada, "termos": cfg.TERMOS_BUSCA}
        (cfg.DIR_RAW / "metadados_coleta.json").write_text(json.dumps(meta, ensure_ascii=False, indent=2), encoding="utf-8")
        print(f"Concluído: {len(videos)} vídeos, {len(todos)} comentários, cota estimada {cota_usada}")


if __name__ == "__main__":
    main()
