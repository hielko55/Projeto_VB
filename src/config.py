"""Configurações e dicionários de domínio do projeto (drones agrícolas)."""
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]
DIR_RAW = RAIZ / "data" / "raw"
DIR_PROCESSED = RAIZ / "data" / "processed"
DIR_RESULTADOS = RAIZ / "data" / "resultados"
DIR_REF = RAIZ / "ref"

# ---------------------------------------------------------------- coleta
TERMOS_BUSCA = [
    "drone pulverização agrícola",
    "drone agrícola pulverização soja",
    "drone pulverização milho",
    "drone pulverização cana",
    "drone agrícola Goiás",
    "pulverização com drone vale a pena",
    "quanto custa drone agrícola",
    "prestação de serviço drone agrícola",
    "DJI Agras T50",
    "DJI Agras T40",
    "DJI Agras T25",
    "XAG P100 drone",
    "EAVision drone pulverização",
    "drone pulverizador review",
    "aplicação de defensivos com drone",
]
PUBLICADO_APOS = "2022-01-01T00:00:00Z"
PAGINAS_POR_TERMO = 1          # cada página de busca = 50 vídeos e custa 100 unidades de cota
MAX_COMENTARIOS_POR_VIDEO = 500

# Um vídeo só é mantido se o título/descrição tiver "drone" + algum termo agrícola
TERMOS_RELEVANCIA = ["pulveriz", "agric", "agras", "xag", "eavision", "lavoura", "aplicac",
                     "defensiv", "fazenda", "soja", "milho", "cana", "algodao", "agro", "hectare"]

# ---------------------------------------------------------------- dicionários (texto normalizado: minúsculo, sem acento)
# Termos com * no final são prefixos; os demais são palavras/expressões exatas.
MARCAS = {
    "DJI": ["dji", "agras", "t10", "t16", "t20", "t20p", "t25", "t30", "t40", "t50", "t60", "t70", "t100", "mg-1p"],
    "XAG": ["xag", "p100", "p150", "v40", "v50", "xp2020"],
    "EAVision": ["eavision", "ea vision", "ea30", "ea-30x"],
    "TopXGun": ["topxgun"],
    "Hylio": ["hylio"],
    "Joyance": ["joyance"],
    "Arpac": ["arpac"],
}

TEMAS = {
    "preco": ["preco*", "valor", "valores", "caro", "caros", "barato*", "custa", "custo*", "investimento*", "reais", "r$"],
    "financiamento": ["financ*", "parcel*", "credito", "pronaf", "consorcio", "leasing", "banco"],
    "bateria_autonomia": ["bateria*", "autonomia", "recarga*", "carregar", "gerador*", "tempo de voo"],
    "manutencao_assistencia": ["manutenc*", "assistencia*", "conserto*", "peca", "pecas", "suporte", "garantia", "quebr*", "defeito*", "reparo*"],
    "regulamentacao": ["anac", "mapa", "licenca*", "habilitac*", "curso*", "caar", "registro", "sisant", "portaria", "legaliz*", "homolog*", "certificad*"],
    "eficiencia_rendimento": ["hectare*", "ha/h", "rendimento*", "produtividade", "eficien*", "cobertura", "vazao", "litros", "por hora"],
    "deriva_qualidade_aplicacao": ["deriva", "gota*", "faixa", "vento", "uniformidade", "calda", "bico*", "atomizador*", "penetrac*"],
    "comparacao_aviao_trator": ["aviao", "avioes", "aeronave*", "trator*", "uniport", "autopropelido*", "pulverizador terrestre"],
    "seguranca_ambiente": ["intoxic*", "saude", "ambiente", "abelha*", "contamin*", "risco*", "perigo*", "acidente*"],
    "operacao_treinamento": ["piloto*", "operador*", "treinamento*", "aprender", "operar", "pilotar", "mapeamento", "rtk"],
    "servico_negocio": ["prestacao de servico*", "prestar servico*", "presto servico*", "por hectare", "cobrar", "cobra", "cobro", "clientes", "renda", "negocio", "lucro*", "faturamento"],
}
# Temas considerados objeções/barreiras de compra
OBJECOES = ["preco", "financiamento", "bateria_autonomia", "manutencao_assistencia",
            "regulamentacao", "deriva_qualidade_aplicacao", "seguranca_ambiente", "operacao_treinamento"]

CULTURAS = {
    "soja": ["soja"], "milho": ["milho"], "cana": ["cana", "canavial*"], "algodao": ["algodao"],
    "feijao": ["feijao"], "cafe": ["cafe", "cafezal"], "trigo": ["trigo"], "arroz": ["arroz"],
    "sorgo": ["sorgo"], "pastagem": ["pasto", "pastagem*"], "citros": ["laranja*", "citros", "limao"],
    "eucalipto": ["eucalipto*"], "hortalicas": ["tomate*", "batata*", "hortalic*", "cebola*"],
    "banana": ["banana*"],
}

UFS = {
    "GO": ["goias", "rio verde", "jatai", "cristalina", "goiania", "anapolis", "catalao", "mineiros",
           "chapadao do ceu", "itumbiara", "luziania", "morrinhos", "montividiu", "santa helena de goias",
           "acreuna", "quirinopolis", "formosa", "ipameri", "parauna", "silvania", "goiatuba", "caiaponia"],
    "MT": ["mato grosso", "sorriso", "sinop", "lucas do rio verde", "rondonopolis", "primavera do leste"],
    "MS": ["mato grosso do sul", "dourados", "campo grande", "maracaju"],
    "MG": ["minas gerais", "uberlandia", "uberaba", "patos de minas", "unai", "paracatu"],
    "PR": ["parana", "cascavel", "londrina", "maringa", "toledo"],
    "SP": ["sao paulo", "ribeirao preto", "piracicaba"],
    "BA": ["bahia", "luis eduardo magalhaes", "barreiras"],
    "RS": ["rio grande do sul", "passo fundo", "cruz alta"],
    "TO": ["tocantins"], "MA": ["maranhao", "balsas"], "PI": ["piaui"], "SC": ["santa catarina"],
    "DF": ["distrito federal", "brasilia"],
}

INTENCAO_COMPRA = [
    "quanto custa", "quanto ta", "quanto esta", "qual o valor", "qual valor", "qual o preco", "qual preco",
    "valor dele", "preco dele", "valor desse", "preco desse", "onde compr", "onde encontr", "onde acho",
    "quero comprar", "quero um", "pretendo comprar", "penso em comprar", "estou pensando em comprar",
    "vale a pena", "compensa", "tem contato", "passa o contato", "whatsapp", "whats", "zap", "orcamento",
    "representante", "revenda", "revendedor", "vende em", "voces vendem", "financ", "parcel",
]

PERFIL_PRESTADOR = ["prestacao de servico", "presto servico", "prestar servico", "faco servico", "faco aplicacao",
                    "meus clientes", "cobro", "cobrar por hectare", "por hectare", "empresa de pulverizacao"]
PERFIL_PRODUTOR = ["tenho fazenda", "tenho uma fazenda", "tenho lavoura", "planto", "plantamos", "minha fazenda", "minha lavoura", "minha roca", "meu sitio", "minha propriedade", "eu planto",
                   "sou produtor", "nossa fazenda", "nossa lavoura", "na fazenda aqui", "meu talhao"]

# ---------------------------------------------------------------- sentimento (léxico de domínio)
POSITIVAS = ["bom", "boa", "bons", "boas", "otimo*", "excelente*", "top", "show", "parabens", "maravilh*", "perfeit*",
             "eficient*", "recomend*", "gostei", "sensacional", "incrive*", "massa", "qualidade", "sucesso",
             "economi*", "rapido*", "satisfeit*", "melhor", "melhores", "lindo*", "linda*", "bacana", "legal",
             "fantastic*", "espetacular*", "aprovad*", "funciona", "funcionou", "ajud*", "obrigad*", "valeu",
             "tecnologia", "futuro", "evolucao", "inovac*", "precisao", "facil", "pratico", "resultado*"]
NEGATIVAS = ["ruim", "ruins", "pessim*", "horrivel*", "caro", "caros", "problema*", "defeito*", "quebr*",
             "falha*", "caiu", "queda", "decepc*", "prejuizo*", "perigo*", "lixo", "golpe*", "engan*", "porcaria",
             "fraco*", "pior", "piores", "demor*", "dificil", "reclam*", "absurd*", "mentira*", "contamin*",
             "intoxic*", "deriva", "nunca", "complicad*", "inviavel", "furada", "arrependi*"]
EXPR_POSITIVAS = ["vale a pena", "vale muito", "nota 10", "muito bom", "muito boa"]
EXPR_NEGATIVAS = ["nao vale a pena", "nao vale", "nao compensa", "nao funciona", "nao presta", "da problema", "deu problema"]
NEGADORES = {"nao", "nem", "jamais", "sem"}
EMOJIS_POSITIVOS = "👍👏🙏❤😍🔥💪🚀✅😀😃😄😁🤩🥰👌💯"
EMOJIS_NEGATIVOS = "👎😡😠😤😞😢😭💩🤬❌"
