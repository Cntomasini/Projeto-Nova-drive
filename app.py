import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from sqlalchemy import create_engine
from urllib.parse import quote_plus
import time

# ─────────────────────────────────────────
#  CONFIG DA PÁGINA
# ─────────────────────────────────────────
st.set_page_config(
    page_title="NovaDrive · Painel de Vendas",
    page_icon="🚗",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ─────────────────────────────────────────
#  CSS GLOBAL — tema escuro premium
# ─────────────────────────────────────────
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Syne:wght@400;600;700;800&family=DM+Sans:wght@300;400;500&display=swap');

/* Reset e base */
html, body, [class*="css"] {
    font-family: 'DM Sans', sans-serif;
}

/* Fundo geral */
.stApp {
    background: #0a0d14;
    color: #e8eaf0;
}

/* Sidebar */
[data-testid="stSidebar"] {
    background: #0f1320 !important;
    border-right: 1px solid #1e2540;
}
[data-testid="stSidebar"] .stMarkdown p,
[data-testid="stSidebar"] label {
    color: #8891b0 !important;
    font-size: 0.78rem;
    letter-spacing: 0.08em;
    text-transform: uppercase;
}

/* Título principal */
.dash-title {
    font-family: 'Syne', sans-serif;
    font-weight: 800;
    font-size: 2rem;
    background: linear-gradient(135deg, #4f8ef7 0%, #a78bfa 60%, #f472b6 100%);
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
    background-clip: text;
    letter-spacing: -0.02em;
    line-height: 1.1;
    margin-bottom: 0;
}
.dash-subtitle {
    color: #4a5270;
    font-size: 0.82rem;
    letter-spacing: 0.12em;
    text-transform: uppercase;
    margin-top: 2px;
}

/* Cards de métricas */
.metric-card {
    background: linear-gradient(145deg, #131829 0%, #0f1320 100%);
    border: 1px solid #1e2540;
    border-radius: 16px;
    padding: 22px 26px;
    position: relative;
    overflow: hidden;
    transition: transform 0.2s, border-color 0.2s;
}
.metric-card:hover {
    transform: translateY(-2px);
    border-color: #2e3a6e;
}
.metric-card::before {
    content: '';
    position: absolute;
    top: 0; left: 0; right: 0;
    height: 2px;
}
.metric-card.blue::before  { background: linear-gradient(90deg, #4f8ef7, #60a5fa); }
.metric-card.violet::before { background: linear-gradient(90deg, #a78bfa, #c084fc); }
.metric-card.pink::before  { background: linear-gradient(90deg, #f472b6, #fb7185); }
.metric-card.green::before { background: linear-gradient(90deg, #34d399, #6ee7b7); }

.metric-icon { font-size: 1.4rem; margin-bottom: 8px; }
.metric-label {
    font-size: 0.72rem;
    letter-spacing: 0.1em;
    text-transform: uppercase;
    color: #4a5270;
    margin-bottom: 4px;
}
.metric-value {
    font-family: 'Syne', sans-serif;
    font-weight: 700;
    font-size: 1.6rem;
    color: #e8eaf0;
    line-height: 1;
}
.metric-delta {
    font-size: 0.75rem;
    margin-top: 6px;
    color: #34d399;
}

/* Seções */
.section-header {
    font-family: 'Syne', sans-serif;
    font-size: 0.95rem;
    font-weight: 700;
    color: #8891b0;
    letter-spacing: 0.12em;
    text-transform: uppercase;
    margin: 28px 0 14px;
    display: flex;
    align-items: center;
    gap: 8px;
}
.section-header::after {
    content: '';
    flex: 1;
    height: 1px;
    background: #1e2540;
}

/* Botão de compartilhamento */
.share-box {
    background: #0f1320;
    border: 1px solid #1e2540;
    border-radius: 12px;
    padding: 16px 20px;
    margin-top: 8px;
}
.share-url {
    font-family: monospace;
    font-size: 0.75rem;
    color: #4f8ef7;
    word-break: break-all;
    background: #070a10;
    padding: 10px 14px;
    border-radius: 8px;
    border: 1px solid #1e2540;
    margin-top: 8px;
    display: block;
}

/* Divider */
.divider {
    height: 1px;
    background: linear-gradient(90deg, transparent, #1e2540 20%, #1e2540 80%, transparent);
    margin: 24px 0;
}

/* Ocultar elementos padrão do Streamlit */
#MainMenu, footer, header { visibility: hidden; }
[data-testid="stDecoration"] { display: none; }

/* Inputs / selectbox */
.stMultiSelect [data-baseweb="tag"] {
    background-color: #1e2a50 !important;
    border-color: #2e3a6e !important;
}
.stDateInput input, .stMultiSelect [data-baseweb="select"] > div {
    background-color: #0f1320 !important;
    border-color: #1e2540 !important;
    color: #e8eaf0 !important;
}
</style>
""", unsafe_allow_html=True)


# ─────────────────────────────────────────
#  CONEXÃO COM O BANCO
# ─────────────────────────────────────────
USUARIO = "etlreadonly"
SENHA   = "novadrive376A@"
SERVIDOR = "159.223.187.110"
PORTA   = "5432"
BANCO   = "novadrive"

@st.cache_resource
def get_engine():
    senha_segura = quote_plus(SENHA)
    conn = f"postgresql+psycopg2://{USUARIO}:{senha_segura}@{SERVIDOR}:{PORTA}/{BANCO}"
    return create_engine(conn)

engine = get_engine()


# ─────────────────────────────────────────
#  QUERY
# ─────────────────────────────────────────
@st.cache_data(ttl=60)
def carregar_dados():
    query = """
        SELECT
            v.id_vendas,
            v.data_venda,
            v.valor_pago            AS valor_venda,
            vei.nome                AS modelo_veiculo,
            vei.tipo                AS tipo_veiculo,
            ven.nome                AS nome_vendedor,
            c.concessionaria        AS nome_concessionaria
        FROM vendas v
        LEFT JOIN veiculos       vei ON v.id_veiculos       = vei.id_veiculos
        LEFT JOIN vendedores     ven ON v.id_vendedores     = ven.id_vendedores
        LEFT JOIN concessionarias  c ON ven.id_concessionarias = c.id_concessionarias
    """
    df = pd.read_sql(query, engine)
    df['data_venda'] = pd.to_datetime(df['data_venda'])
    return df


# ─────────────────────────────────────────
#  PALETA PLOTLY (dark premium)
# ─────────────────────────────────────────
PLOTLY_LAYOUT = dict(
    paper_bgcolor="rgba(0,0,0,0)",
    plot_bgcolor="rgba(0,0,0,0)",
    font=dict(family="DM Sans", color="#8891b0", size=12),
    hoverlabel=dict(bgcolor="#131829", bordercolor="#2e3a6e", font_color="#e8eaf0"),
)

# Eixos padrão reutilizáveis (passados individualmente por gráfico)
XAXIS_DEFAULT = dict(showgrid=False, zeroline=False, color="#4a5270")
YAXIS_DEFAULT = dict(showgrid=True, gridcolor="#1e2540", zeroline=False, color="#4a5270")
COLORS = ["#4f8ef7", "#a78bfa", "#f472b6", "#34d399", "#fb923c", "#60a5fa", "#c084fc"]


# ─────────────────────────────────────────
#  SIDEBAR — FILTROS + COMPARTILHAMENTO
# ─────────────────────────────────────────
with st.sidebar:
    st.markdown("""
        <div style="padding:16px 0 24px">
            <div style="font-family:Syne,sans-serif;font-weight:800;font-size:1.25rem;
                        background:linear-gradient(135deg,#4f8ef7,#a78bfa);
                        -webkit-background-clip:text;-webkit-text-fill-color:transparent;
                        background-clip:text;">NovaDrive</div>
            <div style="font-size:0.7rem;color:#2e3a6e;letter-spacing:0.1em;
                        text-transform:uppercase;margin-top:2px;">Painel Executivo</div>
        </div>
    """, unsafe_allow_html=True)

    st.markdown("**FILTROS**")

    try:
        df_raw = carregar_dados()

        # Período
        st.markdown("Período")
        dmin = df_raw['data_venda'].min().date()
        dmax = df_raw['data_venda'].max().date()

        # Lê params da URL (compartilhamento)
        params = st.query_params
        data_ini = pd.to_datetime(params.get("di", str(dmin))).date()
        data_fim = pd.to_datetime(params.get("df", str(dmax))).date()

        col_d1, col_d2 = st.columns(2)
        with col_d1:
            data_ini = st.date_input("De", value=data_ini, min_value=dmin, max_value=dmax, label_visibility="collapsed")
        with col_d2:
            data_fim = st.date_input("Até", value=data_fim, min_value=dmin, max_value=dmax, label_visibility="collapsed")

        # Concessionárias — decodifica índices da URL
        st.markdown("Concessionária")
        concessionarias_disponiveis = sorted(df_raw['nome_concessionaria'].dropna().unique())
        conc_param = params.get("c", "")
        if conc_param:
            try:
                default_conc = [concessionarias_disponiveis[int(i)] for i in conc_param.split(",") if i.isdigit()]
            except Exception:
                default_conc = concessionarias_disponiveis
        else:
            default_conc = concessionarias_disponiveis
        selected_conc = st.multiselect("", concessionarias_disponiveis, default=default_conc, label_visibility="collapsed")

        # Tipos — decodifica índices da URL
        st.markdown("Tipo de Veículo")
        tipos_disponiveis = sorted(df_raw['tipo_veiculo'].dropna().unique())
        tipo_param = params.get("t", "")
        if tipo_param:
            try:
                default_tipo = [tipos_disponiveis[int(i)] for i in tipo_param.split(",") if i.isdigit()]
            except Exception:
                default_tipo = tipos_disponiveis
        else:
            default_tipo = tipos_disponiveis
        selected_tipo = st.multiselect("", tipos_disponiveis, default=default_tipo, label_visibility="collapsed")

        # Aplica filtros
        df = df_raw[
            (df_raw['data_venda'].dt.date >= data_ini) &
            (df_raw['data_venda'].dt.date <= data_fim) &
            (df_raw['nome_concessionaria'].isin(selected_conc)) &
            (df_raw['tipo_veiculo'].isin(selected_tipo))
        ].copy()

        st.markdown("<div class='divider'></div>", unsafe_allow_html=True)

        # ── COMPARTILHAMENTO ──────────────────
        st.markdown("**COMPARTILHAR DASHBOARD**")

        base_url = "https://seuapp.streamlit.app"  # ← troque pela sua URL real

        # Codifica filtros como índices numéricos para URL curta
        conc_idx = [str(concessionarias_disponiveis.index(c)) for c in selected_conc if c in concessionarias_disponiveis]
        tipo_idx = [str(tipos_disponiveis.index(t)) for t in selected_tipo if t in tipos_disponiveis]

        params_url = f"?di={data_ini}&df={data_fim}"
        if len(conc_idx) < len(concessionarias_disponiveis):
            params_url += f"&c={','.join(conc_idx)}"
        if len(tipo_idx) < len(tipos_disponiveis):
            params_url += f"&t={','.join(tipo_idx)}"

        share_url = base_url + params_url

        # Usa session_state para evitar conflito de DOM no rerun
        if "show_link" not in st.session_state:
            st.session_state.show_link = False

        if st.button("🔗 Gerar Link Compartilhável", use_container_width=True):
            st.session_state.show_link = True
            new_params = {"di": str(data_ini), "df": str(data_fim)}
            if len(conc_idx) < len(concessionarias_disponiveis):
                new_params["c"] = ",".join(conc_idx)
            if len(tipo_idx) < len(tipos_disponiveis):
                new_params["t"] = ",".join(tipo_idx)
            st.query_params.update(new_params)

        if st.session_state.show_link:
            st.code(share_url, language=None)
            st.caption("✅ Copie o link acima — filtros preservados.")

    except Exception as e:
        st.error(f"Erro ao conectar: {e}")
        st.stop()


# ─────────────────────────────────────────
#  CONTEÚDO PRINCIPAL
# ─────────────────────────────────────────

# Cabeçalho
st.markdown("""
    <div style='padding: 8px 0 24px'>
        <div class='dash-title'>Painel Executivo de Vendas</div>
        <div class='dash-subtitle'>NovaDrive · Inteligência Comercial em Tempo Real</div>
    </div>
""", unsafe_allow_html=True)

# ── MÉTRICAS ─────────────────────────────
faturamento   = df['valor_venda'].sum()
total_vendas  = len(df)
ticket_medio  = df['valor_venda'].mean() if total_vendas > 0 else 0
top_vendedor  = df.groupby('nome_vendedor')['valor_venda'].sum().idxmax() if total_vendas > 0 else "—"

def fmt_brl(v):
    return f"R$ {v:,.2f}".replace(",", "X").replace(".", ",").replace("X", ".")

c1, c2, c3, c4 = st.columns(4)

with c1:
    st.markdown(f"""
        <div class='metric-card blue'>
            <div class='metric-icon'>💰</div>
            <div class='metric-label'>Faturamento Total</div>
            <div class='metric-value'>{fmt_brl(faturamento)}</div>
        </div>""", unsafe_allow_html=True)

with c2:
    st.markdown(f"""
        <div class='metric-card violet'>
            <div class='metric-icon'>🚗</div>
            <div class='metric-label'>Veículos Vendidos</div>
            <div class='metric-value'>{total_vendas:,}</div>
        </div>""", unsafe_allow_html=True)

with c3:
    st.markdown(f"""
        <div class='metric-card pink'>
            <div class='metric-icon'>📈</div>
            <div class='metric-label'>Ticket Médio</div>
            <div class='metric-value'>{fmt_brl(ticket_medio)}</div>
        </div>""", unsafe_allow_html=True)

with c4:
    st.markdown(f"""
        <div class='metric-card green'>
            <div class='metric-icon'>🏆</div>
            <div class='metric-label'>Top Vendedor</div>
            <div class='metric-value' style='font-size:1rem;'>{top_vendedor}</div>
        </div>""", unsafe_allow_html=True)

st.markdown("<div class='divider'></div>", unsafe_allow_html=True)

# ── GRÁFICO 1 + 2 ────────────────────────
st.markdown("<div class='section-header'>Visão por Modelo e Vendedor</div>", unsafe_allow_html=True)

col_a, col_b = st.columns(2)

with col_a:
    top_modelos = df['modelo_veiculo'].value_counts().reset_index()
    top_modelos.columns = ['Modelo', 'Quantidade']

    fig1 = px.bar(
        top_modelos, x='Quantidade', y='Modelo', orientation='h',
        color='Quantidade', color_continuous_scale=["#1e2a50", "#4f8ef7"],
        title="Modelos Mais Vendidos",
    )
    fig1.update_layout(**PLOTLY_LAYOUT, coloraxis_showscale=False,
                       margin=dict(l=10, r=10, t=40, b=10),
                       xaxis=dict(showgrid=True, gridcolor="#1e2540", zeroline=False, color="#4a5270"),
                       yaxis=dict(categoryorder='total ascending', showgrid=False, zeroline=False, color="#4a5270"),
                       title=dict(font=dict(family="Syne", size=14, color="#8891b0")))
    fig1.update_traces(marker_line_width=0)
    st.plotly_chart(fig1, use_container_width=True)

with col_b:
    vendas_vend = (df.groupby('nome_vendedor')['valor_venda']
                   .sum().reset_index()
                   .sort_values('valor_venda', ascending=False).head(15))

    fig2 = px.bar(
        vendas_vend, x='nome_vendedor', y='valor_venda',
        color='valor_venda', color_continuous_scale=["#2a1040", "#a78bfa"],
        title="Top 15 Vendedores por Receita",
        labels={'valor_venda': 'Receita (R$)', 'nome_vendedor': ''},
    )
    fig2.update_layout(**PLOTLY_LAYOUT, coloraxis_showscale=False,
                       margin=dict(l=10, r=10, t=40, b=60),
                       xaxis=dict(tickangle=-35, showgrid=False, zeroline=False, color="#4a5270"),
                       yaxis=dict(showgrid=True, gridcolor="#1e2540", zeroline=False, color="#4a5270"),
                       title=dict(font=dict(family="Syne", size=14, color="#8891b0")))
    fig2.update_traces(marker_line_width=0)
    st.plotly_chart(fig2, use_container_width=True)

st.markdown("<div class='divider'></div>", unsafe_allow_html=True)

# ── GRÁFICO 3 — EVOLUÇÃO TEMPORAL (últimos 5 dias) ──
st.markdown("<div class='section-header'>Evolução Temporal das Vendas</div>", unsafe_allow_html=True)

# Agrega por DIA (últimos 5 dias disponíveis no banco)
df_tempo_dia = (df_raw.groupby(df_raw['data_venda'].dt.date)
                .agg(receita=('valor_venda', 'sum'), qtd=('id_vendas', 'count'))
                .reset_index())
df_tempo_dia.columns = ['data', 'receita', 'qtd']
df_tempo_dia['data'] = pd.to_datetime(df_tempo_dia['data'])
df_tempo_dia = df_tempo_dia.sort_values('data')

# Últimos 5 dias com dados
ultimos_5 = df_tempo_dia.tail(5)

fig3 = go.Figure()

# Área de receita
fig3.add_trace(go.Scatter(
    x=ultimos_5['data'], y=ultimos_5['receita'],
    mode='lines+markers', name='Receita (R$)',
    line=dict(color='#4f8ef7', width=3),
    marker=dict(size=9, color='#4f8ef7', line=dict(color='#0a0d14', width=2)),
    fill='tozeroy',
    fillcolor='rgba(79,142,247,0.15)',
    hovertemplate="<b>%{x|%d/%m/%Y}</b><br>Receita: R$ %{y:,.0f}<extra></extra>",
))

# Linha de quantidade (eixo direito)
fig3.add_trace(go.Scatter(
    x=ultimos_5['data'], y=ultimos_5['qtd'],
    mode='lines+markers', name='Qtd Vendas',
    yaxis='y2',
    line=dict(color='#a78bfa', width=3, dash='dot'),
    marker=dict(size=9, color='#a78bfa', symbol='diamond', line=dict(color='#0a0d14', width=2)),
    hovertemplate="<b>%{x|%d/%m/%Y}</b><br>Qtd: %{y} vendas<extra></extra>",
))

# Anotações de valor em cada ponto
for _, row in ultimos_5.iterrows():
    fig3.add_annotation(
        x=row['data'], y=row['receita'],
        text=f"R$ {row['receita']/1e6:.1f}M",
        showarrow=False,
        yshift=18,
        font=dict(color='#4f8ef7', size=10, family='DM Sans'),
    )

fig3.update_layout(
    **PLOTLY_LAYOUT,
    margin=dict(l=10, r=60, t=50, b=20),
    xaxis=dict(
        showgrid=False, zeroline=False, color="#4a5270",
        tickformat="%d/%m",
        tickmode='array',
        tickvals=ultimos_5['data'].tolist(),
        dtick='D1',
        type="date",
    ),
    yaxis=dict(
        showgrid=True, gridcolor="#1e2540", zeroline=False, color="#4a5270",
        tickformat=",.0f",
        title=dict(text="Receita (R$)", font=dict(color="#4f8ef7", size=11)),
    ),
    yaxis2=dict(
        overlaying='y', side='right', showgrid=False, color="#a78bfa",
        title=dict(text="Qtd Vendas", font=dict(color="#a78bfa", size=11)),
        rangemode='tozero',
    ),
    legend=dict(orientation='h', y=1.18, x=0, bgcolor="rgba(0,0,0,0)"),
    title=dict(
        text=f"Últimos 5 Dias — {ultimos_5['data'].min().strftime('%d/%m')} a {ultimos_5['data'].max().strftime('%d/%m/%Y')}",
        font=dict(family="Syne", size=14, color="#8891b0"),
    ),
    height=380,
)
st.plotly_chart(fig3, use_container_width=True)

st.markdown("<div class='divider'></div>", unsafe_allow_html=True)

# ── GRÁFICO 4 + 5 ────────────────────────
st.markdown("<div class='section-header'>Mix e Concessionárias</div>", unsafe_allow_html=True)

col_c, col_d = st.columns(2)

with col_c:
    tipo_data = df['tipo_veiculo'].value_counts().reset_index()
    tipo_data.columns = ['Tipo', 'Qtd']
    fig4 = px.pie(tipo_data, names='Tipo', values='Qtd',
                  color_discrete_sequence=COLORS,
                  hole=0.55, title="Mix por Tipo de Veículo")
    fig4.update_layout(**PLOTLY_LAYOUT,
                       margin=dict(l=10, r=10, t=40, b=10),
                       title=dict(font=dict(family="Syne", size=14, color="#8891b0")))
    fig4.update_traces(textfont_color="#e8eaf0")
    st.plotly_chart(fig4, use_container_width=True)

with col_d:
    conc_data = (df.groupby('nome_concessionaria')['valor_venda']
                 .sum().reset_index()
                 .sort_values('valor_venda', ascending=False)
                 .head(10))

    # Pega as últimas 2 palavras (parte única do nome, ex: "São Paulo", "Rio Sul")
    def abreviar_unico(nome):
        partes = str(nome).split()
        if len(partes) <= 2:
            return nome
        return " ".join(partes[-2:])  # últimas 2 palavras = parte diferenciadora

    conc_data['label'] = conc_data['nome_concessionaria'].apply(abreviar_unico)
    # Inverte para barras horizontais ficarem em ordem decrescente (maior no topo)
    conc_data = conc_data.iloc[::-1].reset_index(drop=True)

    fig5 = go.Figure(go.Bar(
        x=conc_data['valor_venda'],
        y=conc_data['label'],
        orientation='h',
        marker=dict(
            color=conc_data['valor_venda'],
            colorscale=[[0, '#1a4a35'], [0.5, '#22c97a'], [1, '#34d399']],
            line=dict(width=0),
        ),
        customdata=conc_data['nome_concessionaria'],
        hovertemplate="<b>%{customdata}</b><br>Receita: R$ %{x:,.0f}<extra></extra>",
        text=conc_data['valor_venda'].apply(lambda v: f"R$ {v/1e6:.1f}M"),
        textposition='outside',
        textfont=dict(color="#8891b0", size=10),
    ))
    fig5.update_layout(
        **PLOTLY_LAYOUT,
        xaxis=dict(showgrid=True, gridcolor="#1e2540", zeroline=False, color="#4a5270", tickformat=",.0f"),
        yaxis=dict(showgrid=False, zeroline=False, color="#e8eaf0", tickfont=dict(size=11)),
        title=dict(text="Top 10 Concessionárias por Receita",
                   font=dict(family="Syne", size=14, color="#8891b0")),
        height=400,
        margin=dict(l=10, r=80, t=40, b=10),
    )
    st.plotly_chart(fig5, use_container_width=True)

st.markdown("<div class='divider'></div>", unsafe_allow_html=True)

# ── TABELA ───────────────────────────────
st.markdown("<div class='section-header'>Detalhes das Transações</div>", unsafe_allow_html=True)

df_display = df.copy()
df_display['valor_venda'] = df_display['valor_venda'].apply(fmt_brl)
df_display['data_venda']  = df_display['data_venda'].dt.strftime('%d/%m/%Y')
df_display.columns = ['ID', 'Data', 'Valor', 'Modelo', 'Tipo', 'Vendedor', 'Concessionária']

st.dataframe(
    df_display,
    use_container_width=True,
    hide_index=True,
    height=320,
)

# ── RODAPÉ ───────────────────────────────
st.markdown("""
    <div style='text-align:center;padding:32px 0 8px;
                color:#1e2540;font-size:0.72rem;letter-spacing:0.1em;'>
        NOVADRIVE · PAINEL EXECUTIVO · DADOS ATUALIZADOS A CADA 60s
    </div>
""", unsafe_allow_html=True)

# ── ATUALIZAÇÃO AUTOMÁTICA ───────────────
time.sleep(60)
st.cache_data.clear()
st.rerun()