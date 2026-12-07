"""Dashboard de inteligência de mercado - Drones agrícolas (dados do YouTube processados no Hive).

Uso:  streamlit run dashboard/app.py
Lê os resultados das consultas HiveQL exportados em data/resultados/*.tsv.
"""
from pathlib import Path

import pandas as pd
import plotly.express as px
import streamlit as st

DIR = Path(__file__).resolve().parents[1] / "data" / "resultados"
CORES_SENT = {"positivos": "#2e9e5b", "neutros": "#9aa5b1", "negativos": "#d64545"}
NOMES_TEMAS = {
    "preco": "Preço", "financiamento": "Financiamento", "bateria_autonomia": "Bateria/autonomia",
    "manutencao_assistencia": "Manutenção/assistência", "regulamentacao": "Regulamentação/licença",
    "eficiencia_rendimento": "Eficiência/rendimento", "deriva_qualidade_aplicacao": "Deriva/qualidade aplicação",
    "comparacao_aviao_trator": "Comparação avião/trator", "seguranca_ambiente": "Segurança/ambiente",
    "operacao_treinamento": "Operação/treinamento", "servico_negocio": "Prestação de serviço/negócio",
}
MESES = ["Jan", "Fev", "Mar", "Abr", "Mai", "Jun", "Jul", "Ago", "Set", "Out", "Nov", "Dez"]
DIAS = ["Seg", "Ter", "Qua", "Qui", "Sex", "Sáb", "Dom"]

st.set_page_config(page_title="Drones Agrícolas | Inteligência de Mercado", page_icon="🚁", layout="wide")


@st.cache_data
def carregar(nome):
    arq = DIR / f"{nome}.tsv"
    if not arq.exists() or arq.stat().st_size == 0:
        return pd.DataFrame()
    df = pd.read_csv(arq, sep="\t", encoding="utf-8")
    df.columns = [c.split(".")[-1] for c in df.columns]
    return df


def aviso(df, nome):
    if df.empty:
        st.info(f"Sem dados para `{nome}`. Execute a etapa Hive do pipeline.")
        return True
    return False


st.title("🚁 Drones de pulverização agrícola — Inteligência de mercado")
st.caption("Fonte: comentários públicos do YouTube (API v3) · Armazenamento: HDFS · Processamento: Apache Hive (HiveQL)")

kpi = carregar("c00_kpis")
if kpi.empty:
    st.warning("Nenhum resultado encontrado em data/resultados. Rode `scripts\\pipeline.ps1` primeiro.")
    st.stop()
k = kpi.iloc[0]
marcas = carregar("c02_ranking_marcas")
temas = carregar("c04_temas_objecoes")
obj = temas[temas["tipo"] == "objecao"] if not temas.empty else temas

c1, c2, c3, c4, c5 = st.columns(5)
c1.metric("Comentários analisados", f"{int(k.total_comentarios):,}".replace(",", "."))
c2.metric("Vídeos", int(k.videos_com_comentarios))
c3.metric("Sentimento positivo", f"{k.pct_positivo:.1f}%", f"{k.pct_negativo:.1f}% negativo", delta_color="off")
c4.metric("Com intenção de compra", f"{int(k.comentarios_intencao_compra):,}".replace(",", "."), f"{k.pct_intencao_compra:.1f}% do total", delta_color="off")
c5.metric("Principal objeção", NOMES_TEMAS.get(obj.iloc[0]["tema"], "-") if not obj.empty else "-")
st.caption(f"Período dos comentários: {str(k.primeiro_comentario)[:10]} a {str(k.ultimo_comentario)[:10]}")

aba = st.tabs(["📈 Tendência", "🏷️ Marcas", "⚠️ Objeções e temas", "🌾 Culturas e regiões", "👥 Público", "💬 Termos e comentários"])

# ------------------------------------------------------------------ Tendência
with aba[0]:
    vm = carregar("c01_volume_mensal")
    if not aviso(vm, "c01_volume_mensal"):
        periodo = st.select_slider("Período", options=list(vm["ano_mes"]), value=(vm["ano_mes"].iloc[0], vm["ano_mes"].iloc[-1]))
        vm = vm[(vm["ano_mes"] >= periodo[0]) & (vm["ano_mes"] <= periodo[1])]
        fig = px.line(vm, x="ano_mes", y=["comentarios", "intencao_compra"], markers=True,
                      labels={"value": "Comentários", "ano_mes": "Mês", "variable": ""},
                      title="Volume mensal de comentários e de comentários com intenção de compra")
        st.plotly_chart(fig, use_container_width=True)
        fig = px.bar(vm, x="ano_mes", y=["positivos", "negativos"], barmode="group",
                     color_discrete_map=CORES_SENT, labels={"value": "Comentários", "ano_mes": "Mês", "variable": ""},
                     title="Sentimento ao longo do tempo")
        st.plotly_chart(fig, use_container_width=True)
    saz = carregar("c06_intencao_compra")
    if not saz.empty:
        saz["mes_nome"] = saz["mes"].map(lambda m: MESES[int(m) - 1])
        fig = px.bar(saz, x="mes_nome", y="taxa_intencao_pct", text="intencao_compra",
                     labels={"mes_nome": "Mês do ano", "taxa_intencao_pct": "% com intenção de compra"},
                     title="Sazonalidade da intenção de compra (todos os anos)")
        fig.add_vrect(x0=8.5, x1=11.5, fillcolor="#2e9e5b", opacity=0.08, annotation_text="Plantio soja GO", line_width=0)
        fig.add_vrect(x0=0.5, x1=6.5, fillcolor="#e0a800", opacity=0.08, annotation_text="Safrinha milho", line_width=0)
        st.plotly_chart(fig, use_container_width=True)

# ------------------------------------------------------------------ Marcas
with aba[1]:
    if not aviso(marcas, "c02_ranking_marcas"):
        a, b = st.columns(2)
        a.plotly_chart(px.pie(marcas, names="marca", values="mencoes_comentarios", hole=0.45,
                              title="Share of voice nos comentários"), use_container_width=True)
        b.plotly_chart(px.bar(marcas, x="marca", y="visualizacoes_videos", title="Visualizações de vídeos por marca (título)"),
                       use_container_width=True)
    sm = carregar("c03_sentimento_marca")
    if not sm.empty:
        longo = sm.melt(id_vars="marca", value_vars=["positivos", "neutros", "negativos"], var_name="sentimento", value_name="qtd")
        st.plotly_chart(px.bar(longo, y="marca", x="qtd", color="sentimento", orientation="h", barmode="stack",
                               color_discrete_map=CORES_SENT, title="Sentimento por marca"), use_container_width=True)
        st.dataframe(sm, hide_index=True, use_container_width=True)

# ------------------------------------------------------------------ Objeções
with aba[2]:
    if not aviso(temas, "c04_temas_objecoes"):
        t = temas.copy()
        t["tema_nome"] = t["tema"].map(NOMES_TEMAS).fillna(t["tema"])
        so_obj = st.toggle("Mostrar apenas objeções de compra", value=False)
        if so_obj:
            t = t[t["tipo"] == "objecao"]
        fig = px.bar(t.sort_values("mencoes"), x="mencoes", y="tema_nome", color="pct_negativo", orientation="h",
                     color_continuous_scale="RdYlGn_r", labels={"mencoes": "Menções", "tema_nome": "", "pct_negativo": "% negativo"},
                     title="Temas mais discutidos (cor = % de comentários negativos)")
        st.plotly_chart(fig, use_container_width=True)
        st.plotly_chart(px.scatter(t, x="mencoes", y="pct_negativo", size="com_intencao_compra", text="tema_nome",
                                   labels={"mencoes": "Menções", "pct_negativo": "% negativo"},
                                   title="Matriz de prioridade: volume × negatividade (bolha = intenção de compra)"),
                        use_container_width=True)

# ------------------------------------------------------------------ Culturas e regiões
with aba[3]:
    a, b = st.columns(2)
    cu = carregar("c05_culturas")
    if not cu.empty:
        a.plotly_chart(px.bar(cu, x="cultura", y="mencoes", color="pct_positivo", color_continuous_scale="Greens",
                              title="Culturas mais citadas"), use_container_width=True)
    uf = carregar("c08_estados")
    if not uf.empty:
        uf["destaque"] = uf["uf"].eq("GO").map({True: "Goiás", False: "Outros"})
        b.plotly_chart(px.bar(uf, x="uf", y="mencoes", color="destaque",
                              color_discrete_map={"Goiás": "#e0a800", "Outros": "#5b7083"},
                              title="Estados citados nos comentários"), use_container_width=True)

# ------------------------------------------------------------------ Público
with aba[4]:
    a, b = st.columns(2)
    pa = carregar("c07_perfil_autor")
    if not pa.empty:
        a.plotly_chart(px.bar(pa, x="perfil_autor", y="pct_intencao_compra", text="comentarios",
                              title="Intenção de compra por perfil (texto = nº comentários)"), use_container_width=True)
    dh = carregar("c12_dia_hora")
    if not dh.empty:
        mapa = dh.pivot_table(index="dia_semana", columns="hora", values="comentarios", fill_value=0)
        mapa.index = [DIAS[int(d) - 1] for d in mapa.index]
        b.plotly_chart(px.imshow(mapa, aspect="auto", color_continuous_scale="Blues",
                                 labels={"x": "Hora", "y": "", "color": "Comentários"},
                                 title="Quando o público interage (dia × hora)"), use_container_width=True)
    ca = carregar("c09_canais_engajamento")
    if not ca.empty:
        st.subheader("Canais com maior alcance (potenciais parceiros de mídia)")
        st.dataframe(ca, hide_index=True, use_container_width=True)

# ------------------------------------------------------------------ Termos
with aba[5]:
    a, b = st.columns(2)
    tg = carregar("c11_termos_geral")
    if not tg.empty:
        a.plotly_chart(px.treemap(tg.head(40), path=["palavra"], values="frequencia",
                                  title="Termos mais frequentes (geral)"), use_container_width=True)
    tn = carregar("c10_termos_negativos")
    if not tn.empty:
        b.plotly_chart(px.bar(tn.head(20).sort_values("frequencia"), x="frequencia", y="palavra", orientation="h",
                              color_discrete_sequence=["#d64545"], title="Termos mais frequentes em comentários negativos"),
                       use_container_width=True)
    ci = carregar("c13_comentarios_intencao")
    if not ci.empty:
        st.subheader("Comentários com intenção de compra mais curtidos")
        st.dataframe(ci, hide_index=True, use_container_width=True)
