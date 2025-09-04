import streamlit as st
import pandas as pd
import plotly.express as px

# =========================
# Configuração inicial
# =========================
st.set_page_config(page_title="Dashboard RH - Business Partner", layout="wide")
st.title("📊 Dashboard de People Analytics - RH Business Partner")

# =========================
# Carregar dados
# =========================
df = pd.read_csv("rh_data.csv")

# Filtros interativos
with st.sidebar:
    st.header("🔎 Filtros")
    depto_filter = st.multiselect("Selecione o(s) departamento(s):", df["Departamento"].unique())
    genero_filter = st.multiselect("Selecione o(s) gênero(s):", df["Genero"].unique())

# Aplicar filtros
df_filtered = df.copy()
if depto_filter:
    df_filtered = df_filtered[df_filtered["Departamento"].isin(depto_filter)]
if genero_filter:
    df_filtered = df_filtered[df_filtered["Genero"].isin(genero_filter)]

# =========================
# KPIs principais
# =========================
col1, col2, col3 = st.columns(3)
col1.metric("👥 Total Colaboradores", df_filtered['FuncionarioID'].nunique())
col2.metric("📉 Turnover (%)", round(df_filtered['Turnover'].mean()*100,2))
col3.metric("⏳ Absenteísmo Médio (%)", round(df_filtered['Absenteismo'].mean()*100,2))

# =========================
# Abas de navegação
# =========================
aba1, aba2, aba3, aba4 = st.tabs(["🏢 Departamentos", "📊 Demografia", "📈 Evolução", "⚠️ Alertas de Risco"])

# -------------------------
# Aba 1: Departamentos
# -------------------------
with aba1:
    st.subheader("📌 Análise por Departamento")
    
    fig_dep = px.bar(df_filtered.groupby("Departamento")["FuncionarioID"].count().reset_index(),
                     x="Departamento", y="FuncionarioID",
                     title="Headcount por Departamento",
                     color="Departamento", text_auto=True)
    st.plotly_chart(fig_dep, use_container_width=True)

    fig_turn = px.bar(df_filtered.groupby("Departamento")["Turnover"].mean().reset_index(),
                      x="Departamento", y="Turnover",
                      title="Turnover por Departamento (%)",
                      color="Departamento", text_auto=True)
    fig_turn.update_yaxes(tickformat=".0%")
    st.plotly_chart(fig_turn, use_container_width=True)

# -------------------------
# Aba 2: Demografia
# -------------------------
with aba2:
    st.subheader("👤 Perfil dos Colaboradores")

    col1, col2 = st.columns(2)
    with col1:
        fig_age = px.histogram(df_filtered, x="Idade", nbins=10, title="Distribuição de Idade", color="Genero")
        st.plotly_chart(fig_age, use_container_width=True)
    with col2:
        fig_gen = px.pie(df_filtered, names="Genero", title="Distribuição por Gênero")
        st.plotly_chart(fig_gen, use_container_width=True)

    fig_time = px.histogram(df_filtered, x="TempoCasa", nbins=10, title="Tempo de Casa (anos)", color="Departamento")
    st.plotly_chart(fig_time, use_container_width=True)

# -------------------------
# Aba 3: Evolução
# -------------------------
with aba3:
    st.subheader("📈 Evolução do Absenteísmo e Turnover")
    df_filtered["Ano"] = pd.to_datetime("2023-01-01") + pd.to_timedelta(df_filtered.index, unit="D")
    df_filtered["Ano"] = df_filtered["Ano"].dt.year

    abs_trend = df_filtered.groupby("Ano")["Absenteismo"].mean().reset_index()
    turn_trend = df_filtered.groupby("Ano")["Turnover"].mean().reset_index()

    fig_abs = px.line(abs_trend, x="Ano", y="Absenteismo", markers=True, title="Evolução do Absenteísmo (%)")
    fig_abs.update_yaxes(tickformat=".0%")
    st.plotly_chart(fig_abs, use_container_width=True)

    fig_turn = px.line(turn_trend, x="Ano", y="Turnover", markers=True, title="Evolução do Turnover (%)")
    fig_turn.update_yaxes(tickformat=".0%")
    st.plotly_chart(fig_turn, use_container_width=True)

# -------------------------
# Aba 4: Alertas
# -------------------------
with aba4:
    st.subheader("⚠️ Áreas de Atenção")

    turnover_por_depto = df_filtered.groupby("Departamento")["Turnover"].mean().reset_index()
    alerta_turnover = turnover_por_depto[turnover_por_depto["Turnover"] > df_filtered["Turnover"].mean()]

    absenteismo_por_depto = df_filtered.groupby("Departamento")["Absenteismo"].mean().reset_index()
    alerta_abs = absenteismo_por_depto[absenteismo_por_depto["Absenteismo"] > df_filtered["Absenteismo"].mean()]

    st.write("📉 **Departamentos com Turnover acima da média:**")
    st.dataframe(alerta_turnover)

    st.write("⏳ **Departamentos com Absenteísmo acima da média:**")
    st.dataframe(alerta_abs)
