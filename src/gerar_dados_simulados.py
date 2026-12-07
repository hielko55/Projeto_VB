"""Gerador de base SIMULADA (fictícia) no mesmo formato da coleta real do YouTube.

ATENÇÃO: os dados produzidos aqui NÃO são reais. Eles imitam a estrutura e o comportamento
esperado de vídeos e comentários sobre drones agrícolas de pulverização, para demonstrar a
arquitetura Big Data (HDFS + Hive + dashboard) sem depender de uma API externa.
Canais, autores e textos são inventados. Os arquivos gerados levam "SIMULADO" no nome.

Para usar dados reais, substitua esta etapa por: python src/coleta_youtube.py

Uso:
    python src/gerar_dados_simulados.py [--videos 900] [--seed 42]
"""
import argparse
import hashlib
import json
import math
import os
import random
import sys
from datetime import datetime, timedelta

sys.path.insert(0, os.path.dirname(__file__))
import config as cfg  # noqa: E402

INICIO = datetime(2021, 1, 1)
FIM = datetime(2026, 11, 30)

# marca -> (peso de share of voice, modelos, faixa de preço em mil R$)
MARCAS = {
    "DJI": (0.52, ["DJI Agras T50", "DJI Agras T40", "DJI Agras T25", "DJI Agras T100", "DJI Agras T70P"], (45, 80)),
    "XAG": (0.20, ["XAG P100", "XAG P150", "XAG V40"], (40, 75)),
    "EAVision": (0.09, ["EAVision EA-30X"], (35, 60)),
    "TopXGun": (0.07, ["TopXGun FP300"], (25, 45)),
    "Arpac": (0.06, ["Arpac Pulverizador"], (30, 55)),
    "SkyDrones": (0.06, ["SkyDrones Pelicano"], (20, 40)),
}
CULTURAS = [("soja", 0.36), ("milho", 0.22), ("cana", 0.12), ("algodão", 0.08), ("café", 0.07),
            ("feijão", 0.05), ("pastagem", 0.04), ("laranja", 0.03), ("sorgo", 0.03)]
CIDADES_GO = ["Rio Verde", "Jataí", "Cristalina", "Mineiros", "Chapadão do Céu", "Montividiu",
              "Catalão", "Itumbiara", "Quirinópolis", "Goiânia"]
CIDADES_OUTRAS = ["Sorriso (MT)", "Lucas do Rio Verde (MT)", "Luís Eduardo Magalhães (BA)",
                  "Ribeirão Preto (SP)", "Cascavel (PR)", "Uberlândia (MG)", "Dourados (MS)",
                  "Balsas (MA)", "Primavera do Leste (MT)", "Passo Fundo (RS)"]
CANAIS = ["Campo Conectado", "Agro na Prática", "Drone no Campo TV", "Safra Tech", "Pulveriza Brasil",
          "Produtor Digital", "Cerrado Agro", "Voo Agrícola", "Fazenda Inteligente", "AgroDrone Escola",
          "Tecnologia Rural", "Canal do Agrônomo", "Agricultura de Precisão BR", "Rota da Safra",
          "Aplicação Certa", "Hectare News", "Mundo da Pulverização", "Diário do Produtor",
          "Goiás Agro Tech", "Drone Serviços Cerrado"] + [f"Canal Rural Independente {i:02d}" for i in range(1, 41)]

# (tema, peso, títulos)
TITULOS = [
    ("operacao", 0.26, ["{modelo} pulverizando {cultura} em {cidade}", "Aplicação de fungicida na {cultura} com {modelo}",
                        "Um dia de pulverização com drone na {cultura} | {cidade}", "{modelo} na prática: dessecação na {cultura}"]),
    ("preco", 0.16, ["Quanto custa um drone de pulverização? {modelo} preço e rendimento",
                     "Drone agrícola vale a pena? Fiz as contas na {cultura}", "Preço do {modelo} em 2026 e quanto ele rende"]),
    ("comparacao", 0.13, ["{modelo} vs {modelo2}: qual o melhor para {cultura}?", "Pulverização com drone x avião agrícola x autopropelido",
                          "Comparativo de drones agrícolas: {modelo}, {modelo2}"]),
    ("servico", 0.11, ["Prestação de serviço com drone: quanto cobrar por hectare", "Como abrir uma empresa de pulverização com drone",
                       "Faturei com serviço de drone na safra de {cultura} em {cidade}"]),
    ("legislacao", 0.09, ["Regras do MAPA e ANAC para drone agrícola: o que mudou", "Como legalizar o drone de pulverização (SISANT e MAPA)"]),
    ("curso", 0.08, ["Curso de piloto de drone agrícola: vale a pena?", "Treinamento {modelo}: primeiros voos de pulverização"]),
    ("bateria", 0.08, ["Bateria e gerador: como aumentar o rendimento do {modelo}", "Quantas baterias preciso para o {modelo}?"]),
    ("assistencia", 0.05, ["Manutenção do {modelo}: troca de bicos e bomba", "Assistência técnica de drone agrícola: minha experiência"]),
    ("seguranca", 0.04, ["Acidente com drone agrícola: o que aprendi", "Cuidados com segurança na pulverização com drone"]),
]

# (texto, sentimento esperado implícito no léxico) por tema dos comentários
COMENTARIOS = {
    "preco": (0.20, ["Quanto custa esse {modelo}?", "Qual o valor do {modelo} com 3 baterias?", "Muito caro pra pequeno produtor",
                     "Tem financiamento pelo Pronaf ou Moderfrota?", "Paguei {preco} mil no {modelo}, se paga em duas safras",
                     "Investimento alto mas o retorno é rápido, vale a pena", "Qual o preço com o gerador incluso?",
                     "Caro demais, não compensa pra quem tem menos de 300 hectares", "Onde compro esse drone aqui em {cidade}?",
                     "Tenho interesse, passa o contato", "Quanto sai a parcela?"]),
    "rendimento": (0.12, ["Quantos hectares por dia ele faz?", "Faço {ha} hectares por dia com o {modelo} na {cultura}",
                          "Rendimento excelente, muito melhor que eu esperava", "Duvido que rende isso tudo por dia",
                          "Na {cultura} com taxa de 10 L/ha rende bem", "Quantos alqueires dá pra fazer com uma carga?"]),
    "bateria": (0.10, ["A bateria dura quantos voos?", "O problema é a bateria, tem que ter gerador e 4 jogos",
                       "Bateria cara demais e dura pouco", "Com gerador de 12 kVA roda o dia inteiro, top",
                       "Minha bateria estufou com 600 ciclos, prejuízo", "Quanto custa uma bateria extra do {modelo}?"]),
    "legislacao": (0.08, ["Precisa de registro no MAPA pra prestar serviço?", "Tem que cadastrar no SISANT da ANAC?",
                          "A fiscalização tá apertando, legalizem os drones", "Muita burocracia, complicado demais regularizar",
                          "A portaria do MAPA facilitou bastante, ótimo"]),
    "curso": (0.07, ["Onde faço o curso de piloto em {cidade}?", "Fiz o curso CAAR e recomendo", "O curso é caro mas obrigatório",
                     "Tem treinamento incluso na compra do {modelo}?", "Quero aprender a pilotar, alguém indica curso?"]),
    "assistencia": (0.09, ["Assistência técnica aqui em {cidade} é ruim, peça demora 60 dias",
                           "Tem revenda ou representante em {cidade}?", "Garantia funcionou bem, suporte rápido",
                           "Meu {modelo} ficou parado na safra esperando peça, prejuízo enorme",
                           "Falta assistência no interior, esse é o maior problema", "Manutenção barata e fácil"]),
    "qualidade": (0.09, ["E a deriva com vento?", "A cobertura no baixeiro da {cultura} é boa?",
                         "Gota fina com vento forte não presta", "Excelente penetração no dossel, aplicação perfeita",
                         "Qual vazão vocês usam no fungicida?", "A faixa de aplicação é de quantos metros?"]),
    "servico": (0.07, ["Quanto cobrar por hectare de serviço?", "Cobro R$ {valor} por hectare na {cultura}",
                       "Falta prestador de serviço aqui na região de {cidade}", "Prestação de serviço dá lucro bom na safra",
                       "Tem empresa de pulverização com drone em {cidade}?"]),
    "comparacao": (0.06, ["Melhor que avião porque não depende de pista", "Sem amassamento da lavoura, ótimo",
                          "Autopropelido ainda rende mais em área grande", "O {modelo} é melhor que o {modelo2}?",
                          "Troquei o {modelo2} pelo {modelo} e não me arrependi"]),
    "seguranca": (0.03, ["Meu drone caiu na linha de energia, cuidado", "Cuidado com intoxicação no preparo da calda",
                         "Tem seguro pra drone agrícola?"]),
    "geral": (0.19, ["Parabéns pelo vídeo, muito bom", "Tecnologia é o futuro do agro", "Show demais", "Isso aí é só propaganda",
                     "Conteúdo top, obrigado", "Sou de {cidade} e já vi esse drone trabalhando", "Que máquina incrível",
                     "Deus abençoe o trabalho de vocês", "Ficou bacana o vídeo", "Explica melhor a calibração"]),
}


def escolher(pares):
    itens, pesos = zip(*pares)
    return random.choices(itens, weights=pesos)[0]


def marca_modelo():
    marca = random.choices(list(MARCAS), weights=[v[0] for v in MARCAS.values()])[0]
    return marca, random.choice(MARCAS[marca][1])


def peso_mes(d: datetime) -> float:
    t = (d.year - INICIO.year) * 12 + d.month - 1
    crescimento = math.exp(0.035 * t)                 # interesse crescente
    safra = 1.45 if d.month in (10, 11, 12, 1, 2, 3) else 0.85  # sazonalidade da safra de verão
    return crescimento * safra


def data_aleatoria() -> datetime:
    meses = []
    d = INICIO
    while d <= FIM:
        meses.append(d)
        d = (d.replace(day=28) + timedelta(days=4)).replace(day=1)
    mes = random.choices(meses, weights=[peso_mes(m) for m in meses])[0]
    return mes + timedelta(days=random.randint(0, 27), hours=random.randint(6, 21), minutes=random.randint(0, 59))


def preencher(txt: str, modelo: str, cultura: str, cidade: str, marca: str) -> str:
    outros = [m for k, v in MARCAS.items() if k != marca for m in v[1]]
    lo, hi = MARCAS[marca][2]
    return txt.format(modelo=modelo, modelo2=random.choice(outros), cultura=cultura, cidade=cidade,
                      preco=random.randint(lo, hi), ha=random.choice([60, 80, 100, 120, 150, 200]),
                      valor=random.choice([35, 40, 45, 50, 60, 70]))


def gerar(n_videos: int):
    videos, comentarios = [], []
    canais_peso = [1 / (i + 1) ** 0.9 for i in range(len(CANAIS))]   # poucos canais concentram audiência
    for i in range(n_videos):
        marca, modelo = marca_modelo()
        cultura = escolher(CULTURAS)
        goias = random.random() < 0.22
        cidade = random.choice(CIDADES_GO if goias else CIDADES_OUTRAS)
        tema = escolher([(t, p) for t, p, _ in TITULOS])
        titulo = preencher(random.choice(next(x[2] for x in TITULOS if x[0] == tema)), modelo, cultura, cidade, marca)
        pub = data_aleatoria()
        canal_idx = random.choices(range(len(CANAIS)), weights=canais_peso)[0]
        views = int(random.lognormvariate(8.3, 1.5) * (1.8 if canal_idx < 5 else 1))
        likes = int(views * random.uniform(0.015, 0.06))
        n_com = max(0, int(views * random.uniform(0.001, 0.008)))
        vid = hashlib.md5(f"sim-video-{i}".encode()).hexdigest()[:11]
        descricao = (f"Vídeo sobre pulverização agrícola com drone na cultura de {cultura}, "
                     f"com o {modelo}. Gravado na região de {cidade}.")
        videos.append({
            "id": vid,
            "termos_busca": [random.choice(cfg.TERMOS_BUSCA)],
            "snippet": {"title": titulo, "description": descricao, "channelTitle": CANAIS[canal_idx],
                        "publishedAt": pub.strftime("%Y-%m-%dT%H:%M:%SZ"),
                        "tags": ["drone agrícola", "pulverização", cultura, marca]},
            "statistics": {"viewCount": str(views), "likeCount": str(likes), "commentCount": str(n_com)},
            "contentDetails": {"duration": f"PT{random.randint(2, 28)}M{random.randint(0, 59)}S"},
        })
        # comentários (limitados como na coleta real: até ~300 por vídeo)
        for j in range(min(n_com, 300)):
            tema_c = random.choices(list(COMENTARIOS), weights=[v[0] for v in COMENTARIOS.values()])[0]
            usa_modelo = random.random() < 0.6
            m_marca, m_modelo = (marca, modelo) if random.random() < 0.7 else marca_modelo()
            c_cidade = random.choice(CIDADES_GO) if (goias and random.random() < 0.35) else random.choice(CIDADES_OUTRAS + CIDADES_GO[:2])
            texto = preencher(random.choice(COMENTARIOS[tema_c][1]), m_modelo if usa_modelo else "drone",
                              cultura, c_cidade, m_marca)
            if goias and "{cidade}" not in texto and random.random() < 0.15:
                texto += random.choice([" Aqui em {c} é assim também.", " Sou de {c}.", " Pergunto daqui de {c}, GO."]).format(
                    c=random.choice(CIDADES_GO))
            atraso = timedelta(days=min(random.expovariate(1 / 40), 700), hours=random.randint(0, 23))
            data_c = min(pub + atraso, FIM)
            comentarios.append({
                "comment_id": hashlib.md5(f"sim-c-{i}-{j}".encode()).hexdigest()[:20],
                "video_id": vid,
                "autor_hash": hashlib.sha256(f"sim-autor-{random.randint(1, 9000)}".encode()).hexdigest()[:16],
                "texto": texto,
                "likes": int(random.paretovariate(1.6)) - 1,
                "publicado_em": data_c.strftime("%Y-%m-%dT%H:%M:%SZ"),
                "eh_resposta": int(random.random() < 0.18),
            })
    return videos, comentarios


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--videos", type=int, default=900)
    ap.add_argument("--seed", type=int, default=42)
    a = ap.parse_args()
    random.seed(a.seed)
    cfg.DIR_RAW.mkdir(parents=True, exist_ok=True)
    for antigo in cfg.DIR_RAW.glob("*_SIMULADO.jsonl"):
        antigo.unlink()
    videos, comentarios = gerar(a.videos)
    for nome, linhas in (("videos_SIMULADO.jsonl", videos), ("comentarios_SIMULADO.jsonl", comentarios)):
        with (cfg.DIR_RAW / nome).open("w", encoding="utf-8") as f:
            for l in linhas:
                f.write(json.dumps(l, ensure_ascii=False) + "\n")
    print(f"Base SIMULADA gerada: {len(videos)} vídeos, {len(comentarios)} comentários em data/raw/")


if __name__ == "__main__":
    main()
