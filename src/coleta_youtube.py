"""Etapa 1 - Coleta de dados públicos do YouTube (YouTube Data API v3).

Coleta vídeos sobre drones agrícolas de pulverização e os comentários públicos desses
vídeos. Em conformidade com a LGPD, o nome do autor do comentário NÃO é armazenado:
guarda-se apenas um hash SHA-256 (com salt) para permitir contagem de autores distintos.

Uso:
    python src/coleta_youtube.py
Requer YOUTUBE_API_KEY no arquivo .env (veja .env.example).
"""
import hashlib
import json
import os
import sys
import time
from datetime import datetime

import requests
from dotenv import load_dotenv

sys.path.insert(0, os.path.dirname(__file__))
import config as cfg  # noqa: E402

API = "https://www.googleapis.com/youtube/v3"


class CotaEsgotada(Exception):
    pass


def chamar(endpoint: str, chave: str, **params) -> dict | None:
    params["key"] = chave
    for tentativa in range(3):
        r = requests.get(f"{API}/{endpoint}", params=params, timeout=30)
        if r.status_code == 200:
            return r.json()
        motivo = ""
        try:
            motivo = r.json()["error"]["errors"][0]["reason"]
        except Exception:
            pass
        if motivo in ("quotaExceeded", "dailyLimitExceeded"):
            raise CotaEsgotada(motivo)
        if motivo in ("commentsDisabled", "videoNotFound", "forbidden"):
            return None
        if r.status_code >= 500:
            time.sleep(2 ** tentativa)
            continue
        print(f"  ! erro {r.status_code} em {endpoint}: {motivo or r.text[:200]}")
        return None
    return None


def hash_autor(canal_id: str, salt: str) -> str:
    return hashlib.sha256(f"{salt}:{canal_id}".encode()).hexdigest()[:16]


def buscar_videos(chave: str) -> dict[str, set]:
    """Retorna {video_id: {termos de busca que o encontraram}}."""
    encontrados: dict[str, set] = {}
    for termo in cfg.TERMOS_BUSCA:
        token = None
        for _ in range(cfg.PAGINAS_POR_TERMO):
            resp = chamar(
                "search", chave, part="snippet", q=termo, type="video", maxResults=50,
                regionCode="BR", relevanceLanguage="pt", publishedAfter=cfg.PUBLICADO_APOS,
                order="relevance", pageToken=token,
            )
            if not resp:
                break
            for item in resp.get("items", []):
                encontrados.setdefault(item["id"]["videoId"], set()).add(termo)
            token = resp.get("nextPageToken")
            if not token:
                break
        print(f"  busca '{termo}': total acumulado {len(encontrados)} vídeos")
    return encontrados


def detalhar_videos(chave: str, ids: list[str]) -> list[dict]:
    videos = []
    for i in range(0, len(ids), 50):
        resp = chamar("videos", chave, part="snippet,statistics,contentDetails",
                      id=",".join(ids[i:i + 50]), maxResults=50)
        videos.extend((resp or {}).get("items", []))
    return videos


def coletar_comentarios(chave: str, video_id: str, salt: str) -> list[dict]:
    saida, token = [], None
    for _ in range(cfg.PAGINAS_COMENTARIOS):
        resp = chamar("commentThreads", chave, part="snippet,replies", videoId=video_id,
                      maxResults=100, order="relevance", textFormat="plainText", pageToken=token)
        if not resp:
            break
        for th in resp.get("items", []):
            top = th["snippet"]["topLevelComment"]
            blocos = [(top, 0)] + [(r, 1) for r in th.get("replies", {}).get("comments", [])]
            for c, eh_resposta in blocos:
                s = c["snippet"]
                autor = s.get("authorChannelId", {}).get("value", "anon")
                saida.append({
                    "comment_id": c["id"],
                    "video_id": video_id,
                    "autor_hash": hash_autor(autor, salt),   # LGPD: sem nome/ID do autor
                    "texto": s.get("textDisplay", ""),
                    "likes": s.get("likeCount", 0),
                    "publicado_em": s.get("publishedAt", ""),
                    "eh_resposta": eh_resposta,
                })
        token = resp.get("nextPageToken")
        if not token:
            break
    return saida


def main():
    load_dotenv(cfg.RAIZ / ".env")
    chave = os.getenv("YOUTUBE_API_KEY")
    salt = os.getenv("HASH_SALT", "pi5-drones")
    if not chave:
        sys.exit("Defina YOUTUBE_API_KEY no arquivo .env (copie de .env.example).")

    cfg.DIR_RAW.mkdir(parents=True, exist_ok=True)
    carimbo = datetime.now().strftime("%Y%m%d_%H%M")
    arq_videos = cfg.DIR_RAW / f"videos_{carimbo}.jsonl"
    arq_coment = cfg.DIR_RAW / f"comentarios_{carimbo}.jsonl"

    try:
        print("[1/3] Buscando vídeos...")
        achados = buscar_videos(chave)

        print(f"[2/3] Detalhando {len(achados)} vídeos...")
        videos = detalhar_videos(chave, list(achados))
        with arq_videos.open("w", encoding="utf-8") as f:
            for v in videos:
                v["termos_busca"] = sorted(achados.get(v["id"], []))
                f.write(json.dumps(v, ensure_ascii=False) + "\n")
        print(f"  salvo: {arq_videos.name}")

        print("[3/3] Coletando comentários...")
        alvo = sorted(videos, key=lambda v: int(v.get("statistics", {}).get("commentCount", 0)),
                      reverse=True)[:cfg.MAX_VIDEOS_COMENTARIOS]
        total = 0
        with arq_coment.open("w", encoding="utf-8") as f:
            for n, v in enumerate(alvo, 1):
                if int(v.get("statistics", {}).get("commentCount", 0)) == 0:
                    continue
                for c in coletar_comentarios(chave, v["id"], salt):
                    f.write(json.dumps(c, ensure_ascii=False) + "\n")
                    total += 1
                if n % 25 == 0:
                    print(f"  {n}/{len(alvo)} vídeos processados, {total} comentários")
        print(f"  salvo: {arq_coment.name} ({total} comentários)")
    except CotaEsgotada:
        print("! Cota diária da API esgotada. Dados parciais foram mantidos em data/raw/.")


if __name__ == "__main__":
    main()
