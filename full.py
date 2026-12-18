import streamlit as st
import pandas as pd
import numpy as np
import math

st.set_page_config(
    page_title="Mercado Livre FULL — Custos & Precificação",
    page_icon="📦",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ---------------------------------------------------------------------------
# ESTILOS CSS (layout fiel ao mockup: sidebar escura + cards brancos)
# ---------------------------------------------------------------------------
st.markdown(
    """
<style>
    .stApp {
        background-color: #F1F5F9;
    }
    section[data-testid="stSidebar"] {
        background-color: #0F172A;
    }
    section[data-testid="stSidebar"] * {
        color: #E2E8F0 !important;
    }
    section[data-testid="stSidebar"] .stExpander {
        border: 1px solid #1E293B !important;
        border-radius: 8px;
        background-color: #111827;
    }
    section[data-testid="stSidebar"] div[data-baseweb="radio"] label {
        padding: 4px 8px;
        border-radius: 6px;
    }
    .kpi-card {
        background-color: #FFFFFF;
        border-radius: 10px;
        padding: 16px 18px;
        box-shadow: 0 1px 3px rgba(15, 23, 42, 0.08);
        border: 1px solid #E2E8F0;
        min-height: 118px;
    }
    .kpi-title {
        font-size: 0.82rem;
        color: #64748B;
        font-weight: 600;
        margin-bottom: 6px;
    }
    .kpi-value {
        font-size: 1.65rem;
        font-weight: 700;
        color: #0F172A;
        margin: 0;
        line-height: 1.2;
    }
    .kpi-sub {
        font-size: 0.78rem;
        color: #64748B;
        margin-top: 6px;
    }
    .badge-green {
        display: inline-block;
        background-color: #DCFCE7;
        color: #166534;
        padding: 2px 8px;
        border-radius: 999px;
        font-size: 0.72rem;
        font-weight: 700;
        margin-top: 6px;
    }
    .panel-box {
        background-color: #FFFFFF;
        border-radius: 10px;
        padding: 18px 20px;
        box-shadow: 0 1px 3px rgba(15, 23, 42, 0.06);
        border: 1px solid #E2E8F0;
        margin-bottom: 16px;
    }
    .footer-bar {
        background-color: #ECFDF5;
        border: 1px solid #A7F3D0;
        border-radius: 10px;
        padding: 14px 18px;
        color: #065F46;
        font-weight: 600;
        margin-top: 10px;
    }
    .status-pill {
        padding: 4px 10px;
        border-radius: 999px;
        font-size: 0.74rem;
        font-weight: 700;
        display: inline-block;
    }
    .st-urgente { background: #FEE2E2; color: #991B1B; }
    .st-reabastecer { background: #FEF3C7; color: #92400E; }
    .st-reduzido { background: #DBEAFE; color: #1E40AF; }
    .st-nao { background: #E2E8F0; color: #475569; }
</style>
""",
    unsafe_allow_html=True,
)

# ---------------------------------------------------------------------------
# DADOS PADRÃO (baseados no relatório Nov/2026 — atualizáveis via upload .xlsx)
# ---------------------------------------------------------------------------
DEFAULT_SKUS = [
    {
        "SKU": "KITBUFFER50R",
        "Nome": "Kit 50 Mini Lixas Buffer Rosa",
        "CMV": 9.50,
        "Preco_Venda": 24.90,
        "Categoria": "Baixo",
        "Coleta_Unit": 0.30,
        "Vol_m3_Unit": 0.0671,
        "Venda_Dia": 4.2,
        "Estoque_Full": 12,
        "Em_Transito": 0,
    },
    {
        "SKU": "KITBUFFER100R",
        "Nome": "Kit 100 Mini Lixas Buffer Rosa",
        "CMV": 16.00,
        "Preco_Venda": 39.90,
        "Categoria": "Baixo",
        "Coleta_Unit": 0.49,
        "Vol_m3_Unit": 0.0551,
        "Venda_Dia": 1.8,
        "Estoque_Full": 5,
        "Em_Transito": 0,
    },
    {
        "SKU": "KITBUFFER50R2",
        "Nome": "Lixa Mini Buffer 50 Multicolor",
        "CMV": 9.20,
        "Preco_Venda": 24.90,
        "Categoria": "Baixo",
        "Coleta_Unit": 0.25,
        "Vol_m3_Unit": 0.0111,
        "Venda_Dia": 1.5,
        "Estoque_Full": 10,
        "Em_Transito": 0,
    },
    {
        "SKU": "DOSADOR-01",
        "Nome": "Pisseta Frasco Dosador 150ml",
        "CMV": 7.50,
        "Preco_Venda": 19.90,
        "Categoria": "Baixo",
        "Coleta_Unit": 0.75,
        "Vol_m3_Unit": 0.0168,
        "Venda_Dia": 0.4,
        "Estoque_Full": 8,
        "Em_Transito": 0,
    },
    {
        "SKU": "KITBUFFER60R",
        "Nome": "Kit 60 Mini Lixas Buffer Rosa",
        "CMV": 11.00,
        "Preco_Venda": 28.90,
        "Categoria": "Baixo",
        "Coleta_Unit": 0.45,
        "Vol_m3_Unit": 0.0804,
        "Venda_Dia": 0.2,
        "Estoque_Full": 25,
        "Em_Transito": 0,
    },
    {
        "SKU": "KITBUFFER100V",
        "Nome": "Kit 100 Mini Lixas Buffer Violeta",
        "CMV": 16.00,
        "Preco_Venda": 39.90,
        "Categoria": "Baixo",
        "Coleta_Unit": 0.48,
        "Vol_m3_Unit": 0.0323,
        "Venda_Dia": 0.8,
        "Estoque_Full": 6,
        "Em_Transito": 0,
    },
    {
        "SKU": "KITBUFFER60R2",
        "Nome": "60 Mini Lixas Buffer Polidora",
        "CMV": 11.20,
        "Preco_Venda": 29.90,
        "Categoria": "Baixo",
        "Coleta_Unit": 0.52,
        "Vol_m3_Unit": 0.0943,
        "Venda_Dia": 0.6,
        "Estoque_Full": 10,
        "Em_Transito": 0,
    },
    {
        "SKU": "PREMIUM-59",
        "Nome": "Kit Buffer Premium / Dosador Premium",
        "CMV": 20.00,
        "Preco_Venda": 59.90,
        "Categoria": "Alto",
        "Coleta_Unit": 0.45,
        "Vol_m3_Unit": 0.0500,
        "Venda_Dia": 0.8,
        "Estoque_Full": 8,
        "Em_Transito": 0,
    },
]

# Inicialização de session_state prefixado (evita colisões)
if "hub_df_skus" not in st.session_state:
    st.session_state["hub_df_skus"] = pd.DataFrame(DEFAULT_SKUS)
if "full_coleta_media" not in st.session_state:
    st.session_state["full_coleta_media"] = 0.43
if "full_arm_dia" not in st.session_state:
    st.session_state["full_arm_dia"] = 0.015
if "full_prep_extra" not in st.session_state:
    st.session_state["full_prep_extra"] = 0.15
if "full_prep_ativo" not in st.session_state:
    st.session_state["full_prep_ativo"] = True
if "full_custo_aplicado" not in st.session_state:
    st.session_state["full_custo_aplicado"] = 0.55
if "full_sku_aplicado" not in st.session_state:
    st.session_state["full_sku_aplicado"] = "KITBUFFER50R"
if "cfg_comissao_ml" not in st.session_state:
    st.session_state["cfg_comissao_ml"] = 16.5
if "cfg_imposto" not in st.session_state:
    st.session_state["cfg_imposto"] = 6.0
if "cfg_taxa_fixa_ml" not in st.session_state:
    st.session_state["cfg_taxa_fixa_ml"] = 6.0
if "rota_ativa" not in st.session_state:
    st.session_state["rota_ativa"] = "FULL — Recomendação de Envio"


# ---------------------------------------------------------------------------
# FUNÇÕES UTILITÁRIAS
# ---------------------------------------------------------------------------
def parse_ptbr_float(val, default=0.0):
    if val is None or (isinstance(val, float) and math.isnan(val)):
        return default
    if isinstance(val, (int, float)):
        return float(val)
    s = str(val).strip().replace("R$", "").replace(" ", "")
    if "," in s and "." in s:
        s = s.replace(".", "").replace(",", ".")
    elif "," in s:
        s = s.replace(",", ".")
    try:
        return float(s)
    except ValueError:
        return default


def ler_relatorio_ml(uploaded_file):
    xls = pd.ExcelFile(uploaded_file)
    arm_dia = st.session_state["full_arm_dia"]
    coleta_media = st.session_state["full_coleta_media"]
    df_atual = st.session_state["hub_df_skus"].copy()

    if "Tarifa de armazenamento" in xls.sheet_names:
        df_arm = pd.read_excel(xls, sheet_name="Tarifa de armazenamento", header=5)
        df_arm = df_arm.iloc[:, :9].dropna(subset=[df_arm.columns[1]])
        tarifas = pd.to_numeric(df_arm.iloc[:, 8], errors="coerce").dropna()
        if len(tarifas) > 0:
            arm_dia = float(tarifas.median())

    if "Custo por serviço de coleta" in xls.sheet_names:
        df_col = pd.read_excel(xls, sheet_name="Custo por serviço de coleta", header=5)
        df_col = df_col.dropna(subset=[df_col.columns[1]])
        df_col["Valor do custo"] = pd.to_numeric(df_col["Valor do custo"], errors="coerce")
        df_col["Unidades coletadas"] = pd.to_numeric(df_col["Unidades coletadas"], errors="coerce")
        df_col["Volume total (m3)"] = pd.to_numeric(df_col["Volume total (m3)"], errors="coerce")

        total_c = df_col["Valor do custo"].sum()
        total_u = df_col["Unidades coletadas"].sum()
        if total_u > 0:
            coleta_media = float(total_c / total_u)

        for _, row in df_col.iterrows():
            sku = str(row["SKU"]).strip()
            qtd = float(row["Unidades coletadas"]) if pd.notna(row["Unidades coletadas"]) else 0
            if qtd <= 0:
                continue
            c_unit = float(row["Valor do custo"]) / qtd
            v_unit = float(row["Volume total (m3)"]) / qtd if pd.notna(row["Volume total (m3)"]) else 0.05

            mask = df_atual["SKU"] == sku
            if mask.any():
                df_atual.loc[mask, "Coleta_Unit"] = round(c_unit, 4)
                df_atual.loc[mask, "Vol_m3_Unit"] = round(v_unit, 4)
            else:
                titulo = str(row.get("Título do anúncio", ""))[:38]
                novo = {
                    "SKU": sku,
                    "Nome": titulo or sku,
                    "CMV": 0.0,
                    "Preco_Venda": 29.90,
                    "Categoria": "Baixo",
                    "Coleta_Unit": round(c_unit, 4),
                    "Vol_m3_Unit": round(v_unit, 4),
                    "Venda_Dia": 1.0,
                    "Estoque_Full": 0,
                    "Em_Transito": 0,
                }
                df_atual = pd.concat([df_atual, pd.DataFrame([novo])], ignore_index=True)

    st.session_state["full_arm_dia"] = arm_dia
    st.session_state["full_coleta_media"] = coleta_media
    st.session_state["hub_df_skus"] = df_atual
    return arm_dia, coleta_media, len(df_atual)


def calcular_recomendacoes(df, dias_alvo, dias_seg, usar_multiplo, multiplo, prep_extra):
    arm_dia = st.session_state["full_arm_dia"]
    linhas = []
    for _, r in df.iterrows():
        venda_dia = max(0.0, float(r["Venda_Dia"]))
        estoque = max(0, int(r["Estoque_Full"]))
        transito = max(0, int(r["Em_Transito"]))
        coleta = float(r["Coleta_Unit"])

        cobertura_dias = round(estoque / venda_dia) if venda_dia > 0 else 999
        demanda_alvo = venda_dia * (dias_alvo + dias_seg)
        bruto = max(0.0, demanda_alvo - estoque - transito)

        if cobertura_dias >= 60:
            qtd_rec = 0
            status = "NÃO ENVIAR (Estoque alto / Risco)"
            pill = "st-nao"
        else:
            if usar_multiplo and multiplo > 1 and bruto > 0:
                qtd_rec = int(math.ceil(bruto / multiplo) * multiplo)
            else:
                qtd_rec = int(round(bruto))

            if cobertura_dias <= 5 and qtd_rec > 0:
                status = "REABASTECER URGENTE"
                pill = "st-urgente"
            elif venda_dia < 0.6 and qtd_rec > 0:
                status = "ENVIAR LOTE REDUZIDO"
                pill = "st-reduzido"
            elif qtd_rec > 0:
                status = "REABASTECER"
                pill = "st-reabastecer"
            else:
                status = "NÃO ENVIAR"
                pill = "st-nao"

        giro_est = min(dias_alvo, 60) if cobertura_dias < 60 else min(cobertura_dias, 120)
        custo_full_est = coleta + (arm_dia * giro_est) + prep_extra
        vol_envio = qtd_rec * float(r["Vol_m3_Unit"])

        linhas.append(
            {
                "SKU": r["SKU"],
                "Nome": r["Nome"],
                "Categoria": r["Categoria"],
                "Venda_Dia": venda_dia,
                "Estoque_Full": estoque,
                "Cobertura_Dias": cobertura_dias,
                "Qtd_Recomendada": qtd_rec,
                "Caixas": int(math.ceil(qtd_rec / multiplo)) if (usar_multiplo and multiplo > 0 and qtd_rec > 0) else 0,
                "Custo_Full_Est": round(custo_full_est, 2),
                "Vol_Total_m3": round(vol_envio, 3),
                "Custo_Total_Lote": round(qtd_rec * custo_full_est, 2),
                "Status": status,
                "Pill": pill,
            }
        )
    return pd.DataFrame(linhas)


def calcular_preco_e_margem(cmv, custo_full, preco_venda, comissao_pct, imposto_pct, taxa_fixa):
    comissao = preco_venda * (comissao_pct / 100.0)
    imposto = preco_venda * (imposto_pct / 100.0)
    taxa = taxa_fixa if preco_venda < 79.0 else 0.0
    lucro = preco_venda - cmv - custo_full - comissao - imposto - taxa
    margem = (lucro / preco_venda * 100.0) if preco_venda > 0 else 0.0
    return lucro, margem, comissao, imposto, taxa


# ---------------------------------------------------------------------------
# SIDEBAR — MENUS EXPANSÍVEIS/RECOLHÍVEIS + ATALHO EXTERNO ADS
# ---------------------------------------------------------------------------
ADS_URL = st.secrets.get("ADS_APP_URL", "https://seu-ads-app.streamlit.app")

with st.sidebar:
    st.markdown(
        """
        <div style="padding: 4px 0 14px 0;">
            <div style="font-size: 1.15rem; font-weight: 800; color: #FACC15;">📦 Mercado Livre FULL</div>
            <div style="font-size: 0.78rem; color: #94A3B8;">Sistema de Custos & Precificação</div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    if st.button("🏠 Dashboard Geral", use_container_width=True):
        st.session_state["rota_ativa"] = "Dashboard Geral"

    with st.expander("🧮 Calculadora de Preços", expanded=True):
        opcoes_calc = [
            "Calc — Precificação Individual",
            "Calc — Tabela em Massa",
            "Calc — Comparador de Canais",
            "Calc — Histórico / Planilha",
        ]
        for op in opcoes_calc:
            label = op.replace("Calc — ", "")
            if st.button(label, key=f"btn_{op}", use_container_width=True):
                st.session_state["rota_ativa"] = op

    with st.expander("📦 Simulador FULL", expanded=True):
        opcoes_full = [
            "FULL — Importar Relatório .xlsx",
            "FULL — Simulador & Subsídio",
            "FULL — Recomendação de Envio",
            "FULL — Prep Center / Custos Extras",
            "FULL — Profit Center",
        ]
        for op in opcoes_full:
            label = op.replace("FULL — ", "")
            if st.button(label, key=f"btn_{op}", use_container_width=True):
                st.session_state["rota_ativa"] = op

    st.divider()
    st.markdown("**📣 Ads (Shopee & Mercado Ads)**")
    st.caption("Abre em outro núcleo / nova aba")
    st.link_button("Abrir Ads em nova aba ↗", ADS_URL, use_container_width=True)

    st.divider()
    if st.button("⚙️ Configurações", use_container_width=True):
        st.session_state["rota_ativa"] = "Configurações"

rota = st.session_state["rota_ativa"]


# ---------------------------------------------------------------------------
# TELAS
# ---------------------------------------------------------------------------
def render_kpi(col, titulo, valor, sub, badge=None):
    badge_html = f'<span class="badge-green">{badge}</span>' if badge else ""
    with col:
        st.markdown(
            f"""
            <div class="kpi-card">
                <div class="kpi-title">{titulo}</div>
                <div class="kpi-value">{valor}</div>
                <div class="kpi-sub">{sub}</div>
                {badge_html}
            </div>
            """,
            unsafe_allow_html=True,
        )


if rota == "Dashboard Geral":
    st.title("Dashboard Geral — Operação FULL & Precificação")
    st.caption("Visão consolidada da tabela mestre, custos logísticos e atalhos rápidos")

    df = st.session_state["hub_df_skus"]
    c1, c2, c3, c4 = st.columns(4)
    render_kpi(c1, "SKUs na Tabela Mestre", f"{len(df)}", "Fonte única p/ FULL e Calc", "Ativo")
    render_kpi(c2, "Custo Médio de Coleta", f"R$ {st.session_state['full_coleta_media']:.2f}", "Por unidade enviada")
    render_kpi(c3, "Armazenagem Média", f"R$ {st.session_state['full_arm_dia']:.3f}", "/ unid / dia (Tamanho Médio)")
    render_kpi(
        c4,
        "Custo Full Padrão (30d)",
        f"R$ {st.session_state['full_coleta_media'] + st.session_state['full_arm_dia'] * 30:.2f}",
        "Coleta + 30 dias armazenagem",
    )

    st.markdown("<br>", unsafe_allow_html=True)
    st.subheader("Tabela Mestre de SKUs (editável)")
    editado = st.data_editor(df, num_rows="dynamic", use_container_width=True, key="editor_mestre_dash")
    if st.button("💾 Salvar alterações na Tabela Mestre", type="primary"):
        st.session_state["hub_df_skus"] = editado
        st.success("Tabela mestre atualizada na sessão.")

elif rota == "FULL — Importar Relatório .xlsx":
    st.title("Importar Relatório Mercado Livre FULL (.xlsx)")
    st.caption("Atualiza automaticamente as tarifas de armazenamento diário e coleta por SKU")

    up = st.file_uploader("Selecione o arquivo Excel do Mercado Livre Full", type=["xlsx"])
    if up is not None:
        try:
            arm_dia, coleta_media, n_skus = ler_relatorio_ml(up)
            st.success(
                f"Relatório importado! Armazenagem: R$ {arm_dia:.3f}/unid/dia | "
                f"Coleta média: R$ {coleta_media:.2f}/unid | SKUs na base: {n_skus}"
            )
        except Exception as e:
            st.error(f"Erro ao processar planilha: {e}")

    st.markdown("<br>", unsafe_allow_html=True)
    st.dataframe(st.session_state["hub_df_skus"], use_container_width=True)

elif rota in ("FULL — Recomendação de Envio", "FULL — Simulador & Subsídio"):
    st.title("Calculadora & Simulador Mercado Livre FULL")
    st.caption("Análise de custos logísticos, reabastecimento inteligente por giro de estoque e subsídio cruzado entre SKUs")

    df = st.session_state["hub_df_skus"]
    prep_val = st.session_state["full_prep_extra"] if st.session_state["full_prep_ativo"] else 0.0

    # --- 4 KPIs do topo ---
    c1, c2, c3, c4 = st.columns(4)
    custo_30d = st.session_state["full_coleta_media"] + (st.session_state["full_arm_dia"] * 30)
    render_kpi(c1, "Custo Médio de Coleta", f"R$ {st.session_state['full_coleta_media']:.2f} / unid", "Histórico do relatório", "Base Full")
    render_kpi(c2, "Armazenagem Média", f"R$ {st.session_state['full_arm_dia']:.3f} / unid/dia", f"~R$ {st.session_state['full_arm_dia']*30:.2f} por mês (Tamanho Médio)")
    render_kpi(c3, "Custo Full Recomendado", f"R$ {custo_30d:.2f} / unid", "Giro ótimo (30 dias)")

    # --- Duas colunas centrais ---
    col_esq, col_dir = st.columns(2)

    with col_esq:
        st.markdown('<div class="panel-box">', unsafe_allow_html=True)
        st.subheader("Configuração do Lote & Custos")
        estrategia = st.selectbox(
            "Estratégia de Envio",
            [
                "Reabastecimento Mensal (30 dias + 7 dias segurança)",
                "Giro Rápido (15 dias + 5 dias segurança)",
                "Cobertura Estendida (45 dias + 7 dias segurança)",
            ],
        )
        dias_alvo_default = 30 if "Mensal" in estrategia else (15 if "Rápido" in estrategia else 45)
        dias_alvo = st.slider("Dias de Cobertura Alvo", 5, 60, dias_alvo_default, 5)
        dias_seg = st.slider("Margem de Segurança (dias)", 0, 20, 7, 1)

        prep_ativo = st.toggle("Prep Center / Custos Extras", value=st.session_state["full_prep_ativo"])
        st.session_state["full_prep_ativo"] = prep_ativo
        prep_extra = st.number_input(
            "Custo Prep Center / Embalagem (R$ por unid)",
            min_value=0.0,
            max_value=10.0,
            value=float(st.session_state["full_prep_extra"]),
            step=0.05,
            disabled=not prep_ativo,
        )
        st.session_state["full_prep_extra"] = prep_extra
        prep_val = prep_extra if prep_ativo else 0.0

        usar_mult = st.toggle("Múltiplos de Embalagem (Caixas de 10)", value=True)
        multiplo = 10 if usar_mult else 1
        st.button("🔄 Recalcular Envio & Custos", use_container_width=True, type="primary")
        st.markdown("</div>", unsafe_allow_html=True)

    df_rec = calcular_recomendacoes(df, dias_alvo, dias_seg, usar_mult, multiplo, prep_val)
    total_unid = int(df_rec["Qtd_Recomendada"].sum())
    total_vol = float(df_rec["Vol_Total_m3"].sum())
    total_custo = float(df_rec["Custo_Total_Lote"].sum())
    skus_enviar = int((df_rec["Qtd_Recomendada"] > 0).sum())

    render_kpi(c4, "Volume Total do Envio", f"{total_unid} Unidades", f"Total estimado: {total_vol:.2f} m³ — {skus_enviar} SKUs")

    with col_dir:
        st.markdown('<div class="panel-box">', unsafe_allow_html=True)
        st.subheader("Estratégia de Subsídio Cruzado (Ticket Alto vs Ticket Baixo)")
        sub_ativo = st.toggle("Ativar Subsídio Cruzado", value=True)

        skus_baixo = df[df["Categoria"] == "Baixo"]["SKU"].tolist() or df["SKU"].tolist()
        skus_alto = df[df["Categoria"] == "Alto"]["SKU"].tolist() or df["SKU"].tolist()

        sku_baixo = st.selectbox("Produto Ticket Baixo (a aliviar)", skus_baixo, index=0)
        sku_alto = st.selectbox("Produto Âncora (Ticket Alto)", skus_alto, index=0)
        proporcao = st.slider("Vendas Ticket Baixo por 1 Ticket Alto", 1, 15, 5, 1)

        r_baixo = df[df["SKU"] == sku_baixo].iloc[0]
        r_alto = df[df["SKU"] == sku_alto].iloc[0]
        base_baixo = float(r_baixo["Coleta_Unit"]) + (st.session_state["full_arm_dia"] * dias_alvo) + prep_val
        base_alto = float(r_alto["Coleta_Unit"]) + (st.session_state["full_arm_dia"] * min(dias_alvo * 1.5, 60)) + prep_val

        transferencia = st.slider(
            "Valor transferido p/ 1 Ticket Alto (R$)",
            0.0,
            4.0,
            1.75 if sub_ativo else 0.0,
            0.05,
            disabled=not sub_ativo,
        )

        if sub_ativo:
            final_baixo = max(0.30, base_baixo - (transferencia / proporcao))
            final_alto = base_alto + transferencia
        else:
            final_baixo = base_baixo
            final_alto = base_alto

        pct_red = ((base_baixo - final_baixo) / base_baixo * 100) if base_baixo > 0 else 0
        lucro_alto, margem_alto, _, _, _ = calcular_preco_e_margem(
            float(r_alto["CMV"]),
            final_alto,
            float(r_alto["Preco_Venda"]),
            st.session_state["cfg_comissao_ml"],
            st.session_state["cfg_imposto"],
            st.session_state["cfg_taxa_fixa_ml"],
        )

        st.markdown(
            f"""
            <div style="background:#F8FAFC;border:1px solid #E2E8F0;border-radius:8px;padding:12px 14px;margin:10px 0;">
                <div style="display:flex;justify-content:space-between;gap:12px;">
                    <div>
                        <small style="color:#64748B;">Ticket Baixo ({sku_baixo})</small><br>
                        <strong>Repassa: R$ {final_baixo:.2f}</strong>
                        <small style="color:#16A34A;"> (-{pct_red:.0f}%)</small>
                    </div>
                    <div style="text-align:right;">
                        <small style="color:#64748B;">Ticket Alto ({sku_alto})</small><br>
                        <strong>Absorve: R$ {final_alto:.2f}</strong>
                        <small style="color:#2563EB;"> (Margem: {margem_alto:.1f}%)</small>
                    </div>
                </div>
            </div>
            """,
            unsafe_allow_html=True,
        )

        if margem_alto < 15:
            st.warning("⚠️ Alerta de falso subsídio: a margem do produto âncora ficou baixa com esse repasse.")

        if st.button(f"✨ Aplicar R$ {final_baixo:.2f} na Calculadora de Preços", use_container_width=True, type="primary"):
            st.session_state["full_custo_aplicado"] = round(final_baixo, 2)
            st.session_state["full_sku_aplicado"] = sku_baixo
            st.success(f"Custo R$ {final_baixo:.2f} aplicado para {sku_baixo} no Calc!")
        st.markdown("</div>", unsafe_allow_html=True)

    # --- Tabela de recomendações ---
    st.subheader("Recomendações por SKU com Base em Vendas e Armazenagem")
    html_rows = ""
    for _, r in df_rec.iterrows():
        rec_txt = f"{r['Qtd_Recomendada']} un"
        if r["Caixas"] > 0:
            rec_txt += f" ({r['Caixas']} caixas)"
        elif r["Qtd_Recomendada"] == 0:
            rec_txt = "0 un (Não enviar)"
        cob_txt = f"{r['Cobertura_Dias']} dias" if r["Cobertura_Dias"] < 999 else "—"
        html_rows += f"""
        <tr style="border-bottom:1px solid #F1F5F9;">
            <td style="padding:11px 14px;font-weight:600;color:#0F172A;">{r['SKU']}</td>
            <td style="padding:11px 14px;">{r['Venda_Dia']:.1f} /dia</td>
            <td style="padding:11px 14px;">{r['Estoque_Full']} un</td>
            <td style="padding:11px 14px;">{cob_txt}</td>
            <td style="padding:11px 14px;font-weight:600;">{rec_txt}</td>
            <td style="padding:11px 14px;">R$ {r['Custo_Full_Est']:.2f}</td>
            <td style="padding:11px 14px;"><span class="status-pill {r['Pill']}">{r['Status']}</span></td>
        </tr>
        """

    st.markdown(
        f"""
        <div class="panel-box" style="padding:0;overflow:hidden;">
            <table style="width:100%;border-collapse:collapse;font-size:0.88rem;">
                <thead>
                    <tr style="background:#F8FAFC;border-bottom:1px solid #E2E8F0;text-align:left;color:#475569;">
                        <th style="padding:11px 14px;">SKU</th>
                        <th style="padding:11px 14px;">Venda Média</th>
                        <th style="padding:11px 14px;">Est. Atual Full</th>
                        <th style="padding:11px 14px;">Cobertura Atual</th>
                        <th style="padding:11px 14px;">Recomendação</th>
                        <th style="padding:11px 14px;">Custo Full Est.</th>
                        <th style="padding:11px 14px;">Status</th>
                    </tr>
                </thead>
                <tbody>{html_rows}</tbody>
            </table>
        </div>
        """,
        unsafe_allow_html=True,
    )

    custo_medio_lote = (total_custo / total_unid) if total_unid > 0 else 0.0
    col_f1, col_f2 = st.columns([3, 1])
    with col_f1:
        st.markdown(
            f"""
            <div class="footer-bar">
                Resumo do Envio Recomendado: {skus_enviar} SKUs | {total_unid} unidades totais |
                Custo Logístico Estimado: R$ {total_custo:.2f} | Custo Médio: R$ {custo_medio_lote:.2f}/unid.
            </div>
            """,
            unsafe_allow_html=True,
        )
    with col_f2:
        csv = df_rec.to_csv(index=False).encode("utf-8-sig")
        st.download_button(
            "📥 Exportar Lista de Coleta",
            data=csv,
            file_name="lista_coleta_full.csv",
            mime="text/csv",
            use_container_width=True,
        )

elif rota == "FULL — Prep Center / Custos Extras":
    st.title("Prep Center / Custos Extras")
    st.caption("Configure custos fixos diluíveis fora da tabela do Mercado Livre (caixa, fita, etiquetagem, frete até o CD)")

    st.session_state["full_prep_ativo"] = st.toggle("Ativar Prep Center nos cálculos do FULL", value=st.session_state["full_prep_ativo"])
    c1, c2, c3 = st.columns(3)
    with c1:
        caixa = st.number_input("Caixa / Fita / Embalagem (R$ por envio)", min_value=0.0, value=12.0, step=1.0)
    with c2:
        frete_cd = st.number_input("Frete / Deslocamento até o CD (R$ por envio)", min_value=0.0, value=15.0, step=1.0)
    with c3:
        qtd_lote = st.number_input("Unidades no lote", min_value=1, value=185, step=5)

    prep_por_unid = (caixa + frete_cd) / qtd_lote
    st.metric("Custo Extra Diluído / Unidade", f"R$ {prep_por_unid:.2f}")
    if st.button("Salvar como custo extra padrão do FULL", type="primary"):
        st.session_state["full_prep_extra"] = round(prep_por_unid, 2)
        st.success(f"Salvo: R$ {prep_por_unid:.2f} por unidade.")

elif rota == "FULL — Profit Center":
    st.title("Profit Center — Margem Líquida Pós-FULL")
    st.caption("Consolida CMV + Custo Full (30d + Prep) + Comissão + Imposto + Taxa Fixa")

    df = st.session_state["hub_df_skus"].copy()
    prep_val = st.session_state["full_prep_extra"] if st.session_state["full_prep_ativo"] else 0.0
    rows = []
    for _, r in df.iterrows():
        c_full = float(r["Coleta_Unit"]) + (st.session_state["full_arm_dia"] * 30) + prep_val
        lucro, margem, _, _, _ = calcular_preco_e_margem(
            float(r["CMV"]),
            c_full,
            float(r["Preco_Venda"]),
            st.session_state["cfg_comissao_ml"],
            st.session_state["cfg_imposto"],
            st.session_state["cfg_taxa_fixa_ml"],
        )
        rows.append(
            {
                "SKU": r["SKU"],
                "CMV (R$)": round(float(r["CMV"]), 2),
                "Custo Full 30d (R$)": round(c_full, 2),
                "Preço Venda (R$)": round(float(r["Preco_Venda"]), 2),
                "Lucro Líq. (R$)": round(lucro, 2),
                "Margem (%)": round(margem, 1),
                "Lucro Mensal Est. (R$)": round(lucro * float(r["Venda_Dia"]) * 30, 2),
            }
        )
    df_p = pd.DataFrame(rows)
    st.dataframe(df_p, use_container_width=True)
    st.metric("Lucro Mensal Consolidado Estimado", f"R$ {df_p['Lucro Mensal Est. (R$)'].sum():,.2f}")

elif rota == "Calc — Precificação Individual":
    st.title("Calculadora de Preços — Individual")
    st.caption("Puxa automaticamente o Custo FULL aplicado no simulador")

    c1, c2 = st.columns(2)
    with c1:
        sku = st.selectbox("SKU", st.session_state["hub_df_skus"]["SKU"].tolist(), index=0)
        row = st.session_state["hub_df_skus"][st.session_state["hub_df_skus"]["SKU"] == sku].iloc[0]
        cmv = st.number_input("CMV (R$)", min_value=0.0, value=float(row["CMV"]), step=0.10)
        custo_full = st.number_input(
            "Custo Full (R$)",
            min_value=0.0,
            value=float(st.session_state["full_custo_aplicado"]),
            step=0.05,
        )
        st.info(f"💡 Valor puxado do Simulador FULL: R$ {st.session_state['full_custo_aplicado']:.2f} ({st.session_state['full_sku_aplicado']})")
    with c2:
        preco = st.number_input("Preço de Venda (R$)", min_value=1.0, value=float(row["Preco_Venda"]), step=0.50)
        com = st.number_input("Comissão Canal (%)", min_value=0.0, max_value=40.0, value=float(st.session_state["cfg_comissao_ml"]), step=0.5)
        imp = st.number_input("Imposto (%)", min_value=0.0, max_value=30.0, value=float(st.session_state["cfg_imposto"]), step=0.5)
        fixa = st.number_input("Taxa Fixa (< R$ 79) (R$)", min_value=0.0, value=float(st.session_state["cfg_taxa_fixa_ml"]), step=0.5)

    lucro, margem, v_com, v_imp, v_fixa = calcular_preco_e_margem(cmv, custo_full, preco, com, imp, fixa)
    k1, k2, k3 = st.columns(3)
    render_kpi(k1, "Lucro Líquido / Unid", f"R$ {lucro:.2f}", f"Taxas + Imposto: R$ {v_com + v_imp + v_fixa:.2f}")
    render_kpi(k2, "Margem Líquida", f"{margem:.1f}%", "Sobre o preço de venda")
    render_kpi(k3, "Custo Total (CMV + Full)", f"R$ {cmv + custo_full:.2f}", "Antes de comissão e imposto")

elif rota == "Calc — Tabela em Massa":
    st.title("Calculadora de Preços — Tabela em Massa")
    st.caption("Edite CMV e Preço de Venda de todos os SKUs de uma vez")

    df = st.session_state["hub_df_skus"].copy()
    prep_val = st.session_state["full_prep_extra"] if st.session_state["full_prep_ativo"] else 0.0
    edit = st.data_editor(
        df[["SKU", "Nome", "CMV", "Preco_Venda", "Coleta_Unit", "Categoria"]],
        use_container_width=True,
        num_rows="dynamic",
    )
    if st.button("Recalcular e Atualizar Sessão", type="primary"):
        for col in ["CMV", "Preco_Venda", "Coleta_Unit"]:
            edit[col] = edit[col].apply(parse_ptbr_float)
        st.session_state["hub_df_skus"].update(edit)
        st.success("Tabela atualizada com sucesso.")

    csv_out = edit.to_csv(index=False).encode("utf-8-sig")
    st.download_button("📥 Exportar CSV para ERP/Marketplace", data=csv_out, file_name="precificacao_massa.csv", mime="text/csv")

elif rota == "Calc — Comparador de Canais":
    st.title("Comparador de Canais")
    preco = st.number_input("Preço de referência (R$)", min_value=1.0, value=24.90, step=0.50)
    cmv = st.number_input("CMV (R$)", min_value=0.0, value=9.50, step=0.50)
    c_full = st.number_input("Custo Full (se aplicável) (R$)", min_value=0.0, value=float(st.session_state["full_custo_aplicado"]), step=0.05)

    canais = [
        ("ML Clássico (Full)", 12.0, c_full, 6.0),
        ("ML Premium (Full)", 17.0, c_full, 6.0),
        ("Shopee Padrão", 20.0, 0.0, 4.0),
        ("TikTok Shop", 14.0, 0.0, 4.0),
    ]
    comp = []
    for nome, com, log, fixa in canais:
        lucro, margem, _, _, _ = calcular_preco_e_margem(cmv, log, preco, com, st.session_state["cfg_imposto"], fixa)
        comp.append({"Canal": nome, "Comissão %": com, "Logística/Full": log, "Taxa Fixa": fixa, "Lucro (R$)": round(lucro, 2), "Margem %": round(margem, 1)})
    st.dataframe(pd.DataFrame(comp), use_container_width=True)

elif rota == "Calc — Histórico / Planilha":
    st.title("Histórico / Planilha")
    st.info("Espaço pronto para conectar sua aba `SKUs_Mestre` do Google Sheets via `gspread` / `st.secrets`.")
    st.dataframe(st.session_state["hub_df_skus"], use_container_width=True)

elif rota == "Configurações":
    st.title("Configurações Globais")
    st.session_state["cfg_comissao_ml"] = st.number_input("Comissão padrão Mercado Livre (%)", 0.0, 40.0, float(st.session_state["cfg_comissao_ml"]), 0.5)
    st.session_state["cfg_imposto"] = st.number_input("Alíquota Simples Nacional (%)", 0.0, 30.0, float(st.session_state["cfg_imposto"]), 0.5)
    st.session_state["cfg_taxa_fixa_ml"] = st.number_input("Taxa fixa ML (< R$ 79) (R$)", 0.0, 20.0, float(st.session_state["cfg_taxa_fixa_ml"]), 0.5)
    st.success("Configurações salvas na sessão.")
