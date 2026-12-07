"""Configurações centrais do projeto: termos de busca e dicionários de classificação.

Todos os padrões são aplicados sobre texto NORMALIZADO (minúsculo e sem acentos).
"""
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
DIR_RAW = RAIZ / "data" / "raw"
DIR_PROC = RAIZ / "data" / "processed"
DIR_RESULTADOS = RAIZ / "results"

# --------------------------------------------------------------------------
# Coleta (YouTube Data API v3)
# --------------------------------------------------------------------------
TERMOS_BUSCA = [
    "drone pulverização agrícola",
    "drone agrícola pulverização soja",
    "pulverização com drone milho",
    "drone pulverização cana de açúcar",
    "drone pulverizador preço",
    "drone agrícola vale a pena",
    "drone agrícola Goiás",
    "pulverização drone Rio Verde",
    "DJI Agras T50",
    "DJI Agras T40",
    "DJI Agras T25",
    "XAG P100 drone",
    "EAVision drone pulverização",
    "curso piloto drone agrícola",
    "drone agrícola regulamentação MAPA ANAC",
    "prestação de serviço pulverização drone",
]
PUBLICADO_APOS = "2021-01-01T00:00:00Z"
PAGINAS_POR_TERMO = 2          # 50 vídeos por página (cada página custa 100 unidades de cota)
MAX_VIDEOS_COMENTARIOS = 150   # vídeos com mais comentários que terão comentários coletados
PAGINAS_COMENTARIOS = 3        # até 100 comentários por página (1 unidade de cota cada)

# Filtro de relevância: o vídeo precisa conter ao menos um destes termos
FILTRO_AGRO = (
    r"pulveriz|agric|agro|lavoura|plantac|fazenda|soja|milho|cana|algodao|cafe|"
    r"defensiv|agrotox|herbicid|fungicid|inseticid|hectare|agras|xag|eavision|"
    r"safra|produtor|aplicac|calda|tanque"
)

# --------------------------------------------------------------------------
# Dicionários de classificação (regex sobre texto normalizado)
# --------------------------------------------------------------------------
MARCAS = {
    "DJI": r"\bdji\b|\bagras\b|\bt(10|16|20p?|25p?|30|40|50|60|70p?|100)\b|\bmg-?1p?\b",
    "XAG": r"\bxag\b|\bp(20|30|40|100|150)\b|\bv40\b|\bv50\b",
    "EAVision": r"eavision|\bea-?30x\b",
    "Arpac": r"\barpac\b",
    "SkyDrones": r"sky ?drones",
    "Hylio": r"\bhylio\b",
    "TopXGun": r"topxgun|\btta\b",
}

CULTURAS = {
    "Soja": r"\bsoja",
    "Milho": r"\bmilho",
    "Cana": r"\bcana\b|canavi|cana-de-acucar|cana de acucar",
    "Algodão": r"algodao",
    "Café": r"\bcafe\b|cafeza|cafeicult",
    "Feijão": r"feijao",
    "Pastagem": r"pastage|\bpasto\b",
    "Citros": r"citros|laranja|limao",
    "Sorgo": r"\bsorgo",
    "Trigo": r"\btrigo",
    "Eucalipto": r"eucalipto",
    "Hortifruti": r"hortali|tomate|batata|banana|uva\b",
}

REGIAO_GOIAS = (
    r"goias|goiania|rio verde|jatai|cristalina|catalao|mineiros|chapadao do ceu|"
    r"itumbiara|luziania|anapolis|formosa|morrinhos|quirinopolis|montividiu|"
    r"santa helena de goias|acreuna|ipameri|silvania|planaltina de goias"
)

# Temas de interesse/objeção. Exportado como tabela-dimensão para o Hive (dim_temas),
# onde o cruzamento comentário x tema é feito com RLIKE.
TEMAS = {
    "Preço e investimento": r"preco|valor|quanto custa|quanto sai|caro|barato|reais|financ|parcel|investimento|custo|retorno",
    "Bateria e autonomia": r"bateria|autonomia|gerador|recarga|carregador|ciclo",
    "Rendimento (ha/dia)": r"hectare|\bha\b|rendimento|por dia|alqueire|produtividade|area por",
    "Legislação e registro": r"anac|\bmapa\b|decea|sisant|regulament|legaliz|licenca|registro|homolog|portaria|lei\b|fiscaliz",
    "Curso e capacitação": r"curso|treinamento|capacitac|certificad|habilitac|aprender|piloto",
    "Assistência e peças": r"assistencia|suporte|manutenc|\bpeca|garantia|conserto|revenda|represent|concession",
    "Qualidade da aplicação": r"deriva|vento|gota|cobertura|vazao|eficien|penetra|dossel|calda|faixa|bico",
    "Prestação de serviço": r"prestador|prestac|terceiriz|por hectare|cobra|empresa de pulveriz|servico",
    "Comparação c/ avião e terrestre": r"aviao|aviacao|aeronave|uniport|autopropel|terrestre|trator|amass|pisotei",
    "Segurança e riscos": r"acidente|perigo|risco|caiu|queda|bateu|intoxic|seguro",
}

INTENCAO_COMPRA = (
    r"quanto custa|quanto sai|qual o valor|qual valor|qual o preco|qual preco|"
    r"onde (compro|comprar|encontro|acho)|quero comprar|tenho interesse|"
    r"tem (contato|whats|telefone)|passa o contato|financia|parcela|orcamento"
)

# --------------------------------------------------------------------------
# Léxico de sentimento (pt-BR, normalizado). Abordagem simples e transparente.
# --------------------------------------------------------------------------
POSITIVAS = {
    "bom", "boa", "otimo", "otima", "excelente", "top", "show", "parabens", "perfeito",
    "perfeita", "eficiente", "recomendo", "gostei", "sucesso", "incrivel", "sensacional",
    "melhor", "rapido", "rapida", "economia", "economiza", "lucro", "bacana", "massa",
    "maravilha", "maravilhoso", "fantastico", "espetacular", "funciona", "aprovado",
    "satisfeito", "confiavel", "facil", "pratico", "futuro", "evolucao", "tecnologia",
    "lindo", "legal", "obrigado", "valeu", "abencoe",
}
NEGATIVAS = {
    "ruim", "pessimo", "pessima", "caro", "cara", "carissimo", "problema", "problemas",
    "defeito", "quebrou", "quebra", "prejuizo", "decepcao", "decepcionado", "golpe",
    "perigo", "perigoso", "pior", "lento", "falha", "falhou", "caiu", "queda", "fraco",
    "fraca", "horrivel", "arrependi", "arrependido", "enganacao", "furada", "duvido",
    "mentira", "lixo", "desperdicio", "dificil", "complicado", "deriva", "intoxicacao",
    "veneno", "absurdo",
}
EXPRESSOES_POSITIVAS = ["vale a pena", "muito bom", "nota 10", "deus abencoe"]
EXPRESSOES_NEGATIVAS = ["nao vale", "nao funciona", "nao presta", "nao compensa", "nao recomendo"]
NEGADORES = {"nao", "nem", "nunca", "jamais"}
