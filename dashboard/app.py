"""Dashboard analítico - Inteligência de mercado para drones agrícolas de pulverização.

Lê os resultados das consultas HiveQL exportados em results/*.csv.
Uso:  streamlit run dashboard/app.py
"""
import json
from pathlib import Path

import pandas as pd
import plotly.express as px
import streamlit as st

RES = Path(__file__).resolve().parent.parent / "results"
COR = "#2E7D32"
CORES_SENT = {"positivos": "#2E7D32", "neutros": "#9E9E9E", "negativos": "#C62828"}

st.set_page_config(page_title="Drones Agrícolas | Inteligência de Mercado", page_icon="🚁", layout="wide")


@st.cache_data
def ler(nome: str) -> pd.DataFrame:
    arq = RES / f"{nome}.csv"
    if not arq.exists():
        return pd.DataFrame()
    df = pd.read_csv(arq)
    df.columns = [c.split(".")[-1] for c in df.columns]  # remove prefixo tabela.coluna do Beeline
    return df


def fmt(n) -> str:
    n = float(n)
    if n >= 1e6:
        return f"{n / 1e6:.1f} mi".replace(".", ",")
    if n >= 1e3:
        return f"{n / 1e3:.1f} mil".replace(".", ",")
    return f"{n:.0f}"


kpi = ler("q00_kpis")
if kpi.empty:
    st.error("Nenhum resultado encontrado em results/. Execute o pipeline: python src/pipeline_hive.py")
    st.stop()
k = kpi.iloc[0]

try:
    SIMULADO = json.loads((RES / "meta.json").read_text(encoding="utf-8")).get("fonte") == "simulada"
except Exception:
    SIMULADO = False

st.title("🚁 Drones agrícolas de pulverização: o que o mercado está dizendo")
if SIMULADO:
    st.warning("**Base de dados SIMULADA (fictícia).** Os números abaixo demonstram a arquitetura e o método "
               "de análise; não representam o mercado real. Para dados reais, use `src/coleta_youtube.py`.")
fonte = "base simulada no formato do YouTube" if SIMULADO else "vídeos e comentários públicos do YouTube"
st.caption(
    f"Fonte: {fonte} ({k['data_inicial']} a {k['data_final']}) · "
    "Armazenamento: Hadoop HDFS · Análise: Apache Hive (HiveQL) · Projeto Integrador V-B PUC Goiás"
)

c = st.columns(6)
c[0].metric("Vídeos analisados", fmt(k["total_videos"]))
c[1].metric("Visualizações", fmt(k["total_views"]))
c[2].metric("Canais", fmt(k["total_canais"]))
c[3].metric("Comentários", fmt(k["total_comentarios"]))
c[4].metric("Comentários positivos", f"{k['pct_positivo']}%")
c[5].metric("Comentários negativos", f"{k['pct_negativo']}%")

abas = st.tabs(["📈 Tendência", "🏷️ Marcas", "💬 Temas e objeções", "🌱 Culturas",
                "🛒 Intenção de compra", "📍 Goiás", "🎬 Conteúdos e canais", "✅ Recomendações"])

# ---------------- Tendência ----------------
with abas[0]:
    t = ler("q01_tendencia_mensal")
    if not t.empty:
        t["ano_mes"] = pd.to_datetime(t["ano_mes"])
        col1, col2 = st.columns(2)
        col1.plotly_chart(px.bar(t, x="ano_mes", y="videos_publicados", title="Vídeos publicados por mês",
                                 color_discrete_sequence=[COR], labels={"ano_mes": "", "videos_publicados": "vídeos"}),
                          width="stretch")
        col2.plotly_chart(px.line(t, x="ano_mes", y="comentarios", title="Comentários por mês (engajamento do público)",
                                  markers=True, color_discrete_sequence=[COR], labels={"ano_mes": ""}),
                          width="stretch")
    s = ler("q04_sentimento_mensal")
    if not s.empty:
        s["ano_mes"] = pd.to_datetime(s["ano_mes"])
        longo = s.melt(id_vars="ano_mes", value_vars=["positivos", "neutros", "negativos"],
                       var_name="sentimento", value_name="qtd")
        st.plotly_chart(px.bar(longo, x="ano_mes", y="qtd", color="sentimento", color_discrete_map=CORES_SENT,
                               title="Sentimento dos comentários ao longo do tempo", labels={"ano_mes": ""}),
                        width="stretch")

# ---------------- Marcas ----------------
with abas[1]:
    m = ler("q02_marcas")
    if not m.empty:
        col1, col2 = st.columns(2)
        col1.plotly_chart(px.pie(m, names="marca", values="views", hole=0.45,
                                 title="Share of voice: visualizações por marca"), width="stretch")
        col2.plotly_chart(px.bar(m, x="marca", y=["pct_positivo", "pct_negativo"], barmode="group",
                                 color_discrete_sequence=["#2E7D32", "#C62828"],
                                 title="Percepção nos comentários (% positivo e % negativo)",
                                 labels={"value": "%", "variable": ""}), width="stretch")
        st.dataframe(m, width="stretch", hide_index=True)

# ---------------- Temas ----------------
with abas[2]:
    tm = ler("q03_temas")
    if not tm.empty:
        tm = tm.sort_values("comentarios")
        col1, col2 = st.columns(2)
        col1.plotly_chart(px.bar(tm, x="comentarios", y="tema", orientation="h", color_discrete_sequence=[COR],
                                 title="Assuntos mais citados nos comentários", labels={"tema": ""}),
                          width="stretch")
        col2.plotly_chart(px.bar(tm, x="pct_negativo", y="tema", orientation="h",
                                 color_discrete_sequence=["#C62828"],
                                 title="% de comentários negativos por tema (pontos de dor)",
                                 labels={"tema": "", "pct_negativo": "% negativo"}), width="stretch")
    pf = ler("q10_perguntas_frequentes")
    if not pf.empty:
        st.subheader("Perguntas mais curtidas do público")
        st.dataframe(pf[["texto", "likes", "ano_mes", "marcas"]], width="stretch", hide_index=True)

# ---------------- Culturas ----------------
with abas[3]:
    cu = ler("q05_culturas")
    if not cu.empty:
        col1, col2 = st.columns(2)
        col1.plotly_chart(px.bar(cu.sort_values("views"), x="views", y="cultura", orientation="h",
                                 color_discrete_sequence=[COR], title="Visualizações de vídeos por cultura",
                                 labels={"cultura": ""}), width="stretch")
        col2.plotly_chart(px.bar(cu.sort_values("mencoes_comentarios"), x="mencoes_comentarios", y="cultura",
                                 orientation="h", color_discrete_sequence=["#F9A825"],
                                 title="Menções nos comentários por cultura", labels={"cultura": ""}),
                          width="stretch")

# ---------------- Intenção de compra ----------------
with abas[4]:
    ic = ler("q08_intencao_compra")
    if not ic.empty:
        ic["ano_mes"] = pd.to_datetime(ic["ano_mes"])
        total = int(ic["com_intencao_compra"].sum())
        st.metric("Comentários com sinal de compra (preço, contato, financiamento)", fmt(total),
                  f"{100 * total / max(ic['comentarios'].sum(), 1):.1f}% dos comentários")
        st.plotly_chart(px.bar(ic, x="ano_mes", y="com_intencao_compra", color_discrete_sequence=["#F9A825"],
                               title="Sinais de intenção de compra por mês", labels={"ano_mes": ""}),
                        width="stretch")

# ---------------- Goiás ----------------
with abas[5]:
    st.metric("Vídeos que mencionam Goiás ou cidades goianas", fmt(k["videos_goias"]),
              f"{100 * k['videos_goias'] / k['total_videos']:.1f}% da base")
    g = ler("q09_goias_vs_brasil")
    if not g.empty:
        g["% Goiás"] = 100 * g["comentarios_goias"] / max(g["comentarios_goias"].sum(), 1)
        g["% demais"] = 100 * g["comentarios_outros"] / max(g["comentarios_outros"].sum(), 1)
        st.plotly_chart(px.bar(g.melt(id_vars="tema", value_vars=["% Goiás", "% demais"]),
                               x="value", y="tema", color="variable", barmode="group", orientation="h",
                               color_discrete_sequence=["#1565C0", "#9E9E9E"],
                               title="Distribuição de temas: conversas que citam Goiás x demais",
                               labels={"value": "% dos comentários com tema", "tema": "", "variable": ""}),
                        width="stretch")
        st.caption("Amostra de comentários que citam Goiás tende a ser pequena; interprete como indicativo.")

# ---------------- Conteúdos e canais ----------------
with abas[6]:
    tv = ler("q06_top_videos")
    if not tv.empty:
        tv["link"] = "https://youtu.be/" + tv["video_id"]
        st.subheader("Vídeos de maior alcance")
        st.dataframe(tv[["titulo", "canal", "views", "taxa_engajamento_pct", "duracao_min", "marcas", "link"]],
                     width="stretch", hide_index=True,
                     column_config={"link": st.column_config.LinkColumn("vídeo")})
    ca = ler("q07_canais")
    if not ca.empty:
        st.plotly_chart(px.scatter(ca, x="views", y="taxa_engajamento_pct", size="videos", hover_name="canal",
                                   color="ja_falou_de_goias", log_x=True,
                                   title="Canais: alcance x engajamento (potenciais parceiros de divulgação)",
                                   labels={"views": "visualizações (log)", "taxa_engajamento_pct": "engajamento %"}),
                        width="stretch")

# ---------------- Recomendações ----------------
with abas[7]:
    st.subheader("Recomendações para a empresa parceira")
    recs = []
    if not tm.empty:
        top = tm.sort_values("comentarios", ascending=False)
        relevantes = tm[tm["pct_do_total"] >= 5]   # só temas com volume relevante
        dor = (relevantes if not relevantes.empty else tm).sort_values("pct_negativo", ascending=False).iloc[0]
        recs.append(f"**Conteúdo e argumentos de venda:** os temas mais discutidos são "
                    f"*{top.iloc[0]['tema']}*, *{top.iloc[1]['tema']}* e *{top.iloc[2]['tema']}*. "
                    "Use-os como pauta de vídeos, posts e roteiro de atendimento.")
        recs.append(f"**Ponto de dor a tratar:** *{dor['tema']}* concentra a maior proporção de comentários "
                    f"negativos ({dor['pct_negativo']}%). Antecipar essa objeção na negociação "
                    "(demonstração, garantia, suporte local) tende a reduzir a resistência.")
    if not m.empty:
        lider = m.iloc[0]
        recs.append(f"**Portfólio:** *{lider['marca']}* lidera a atenção do público "
                    f"({fmt(lider['views'])} visualizações). Priorizar estoque, peças e capacitação técnica "
                    "na marca de maior procura, e usar as demais como alternativa de preço.")
    if not cu.empty:
        recs.append(f"**Segmentação:** a cultura mais associada a drones é *{cu.iloc[0]['cultura']}*. "
                    "Em Goiás, campanhas no calendário da soja/milho safrinha (out–mar) devem ter prioridade.")
    if not ic.empty:
        recs.append(f"**Geração de leads:** {fmt(total)} comentários pedem preço, contato ou financiamento. "
                    "Responder rapidamente em canais próprios e divulgar simulação de financiamento "
                    "(tickets de R$ 20 mil a R$ 80 mil) e serviço de pulverização por hectare para quem ainda "
                    "não quer comprar.")
    if not g.empty:
        gg = g[g["comentarios_goias"] >= 30].copy()
        if not gg.empty:
            gg["dif"] = gg["sent_goias"] - gg["sent_outros"]
            pior = gg.sort_values("dif").iloc[0]
            if pior["dif"] < 0:
                recs.append(f"**Diferencial em Goiás:** nas conversas que citam Goiás, o tema *{pior['tema']}* é "
                            f"mais negativo que no resto do país (sentimento {pior['sent_goias']:.2f} vs "
                            f"{pior['sent_outros']:.2f}). É nesse ponto que uma empresa com presença física no "
                            "estado (atendimento em campo, demonstração e suporte durante a safra) mais pode se "
                            "diferenciar de vendedores de fora.")
    recs.append("**Parcerias:** os canais com alto engajamento (aba *Conteúdos e canais*) são candidatos a "
                "parcerias de demonstração em campo, especialmente os que já falam de Goiás.")
    for r in recs:
        st.markdown(f"- {r}")
