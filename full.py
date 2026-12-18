import streamlit as st
import pandas as pd
import numpy as np
import math
from datetime import datetime
import uuid

st.set_page_config(
    page_title="Mercado Livre FULL — Custos & Precificação",
    page_icon="📦",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ---------------------------------------------------------------------------
# DADOS PADRÃO PARA O SIMULADOR FULL
# ---------------------------------------------------------------------------
DEFAULT_SKUS = [
    {"SKU": "KITBUFFER50R", "Nome": "Kit 50 Mini Lixas Buffer Rosa", "CMV": 9.50, "Preco_Venda": 24.90, "Categoria": "Baixo", "Coleta_Unit": 0.30, "Vol_m3_Unit": 0.0671, "Estoque_Full": 12, "Qtd_Simulada": 20, "Dias_No_Full": 30},
    {"SKU": "KITBUFFER100R", "Nome": "Kit 100 Mini Lixas Buffer Rosa", "CMV": 16.00, "Preco_Venda": 39.90, "Categoria": "Baixo", "Coleta_Unit": 0.49, "Vol_m3_Unit": 0.0551, "Estoque_Full": 5, "Qtd_Simulada": 20, "Dias_No_Full": 30},
    {"SKU": "KITBUFFER50R2", "Nome": "Lixa Mini Buffer 50 Multicolor", "CMV": 9.20, "Preco_Venda": 24.90, "Categoria": "Baixo", "Coleta_Unit": 0.25, "Vol_m3_Unit": 0.0111, "Estoque_Full": 10, "Qtd_Simulada": 10, "Dias_No_Full": 30},
    {"SKU": "DOSADOR-01", "Nome": "Pisseta Frasco Dosador 150ml", "CMV": 7.50, "Preco_Venda": 19.90, "Categoria": "Baixo", "Coleta_Unit": 0.75, "Vol_m3_Unit": 0.0168, "Estoque_Full": 8, "Qtd_Simulada": 10, "Dias_No_Full": 30},
    {"SKU": "KITBUFFER60R", "Nome": "Kit 60 Mini Lixas Buffer Rosa", "CMV": 11.00, "Preco_Venda": 28.90, "Categoria": "Baixo", "Coleta_Unit": 0.45, "Vol_m3_Unit": 0.0804, "Estoque_Full": 25, "Qtd_Simulada": 0, "Dias_No_Full": 30},
    {"SKU": "KITBUFFER100V", "Nome": "Kit 100 Mini Lixas Buffer Violeta", "CMV": 16.00, "Preco_Venda": 39.90, "Categoria": "Baixo", "Coleta_Unit": 0.48, "Vol_m3_Unit": 0.0323, "Estoque_Full": 6, "Qtd_Simulada": 10, "Dias_No_Full": 30},
    {"SKU": "KITBUFFER60R2", "Nome": "60 Mini Lixas Buffer Polidora", "CMV": 11.20, "Preco_Venda": 29.90, "Categoria": "Baixo", "Coleta_Unit": 0.52, "Vol_m3_Unit": 0.0943, "Estoque_Full": 10, "Qtd_Simulada": 10, "Dias_No_Full": 30},
    {"SKU": "PREMIUM-59", "Nome": "Kit Buffer Premium / Dosador Premium", "CMV": 20.00, "Preco_Venda": 59.90, "Categoria": "Alto", "Coleta_Unit": 0.45, "Vol_m3_Unit": 0.0500, "Estoque_Full": 8, "Qtd_Simulada": 10, "Dias_No_Full": 30},
]

DEFAULTS_STATE = {
    "hub_df_skus": pd.DataFrame(DEFAULT_SKUS),
    "full_coleta_media": 0.43,
    "full_arm_dia": 0.015,
    "full_prep_extra": 0.15,
    "full_prep_ativo": True,
    "full_custo_aplicado": 0.55,
    "full_sku_aplicado": "KITBUFFER50R",
    "rota_ativa": "Análise — Dashboard Geral",
    "calc_historico": [],
    "app_dark_mode": False,
    "gsheet_status": None,
    "ind_nome": "",
    "ind_sku": "",
    "ind_custo": 0.0,
    "ind_emb": 0.0,
    "ind_imposto": 4.0,
    "ind_adicional_imp": 5.0,
    "ind_margem_obj": 20.0,
    "ind_usar_full": False,
    "cfg_imposto": 4.0,
    "cfg_adicional_imp": 5.0,
    "cfg_ml_premium": 17.0,
    "cfg_ml_classico": 12.0,
    "cfg_ml_taxa_fixa": 6.50,
    "cfg_ml_frete_vendedor": 0.0,
    "cfg_ml_ads": 10.70,
    "cfg_ml_desconto": 0.0,
    "cfg_ml_afiliados": 0.0,
    "cfg_sh_comissao": 20.0,
    "cfg_sh_antecipa": 0.0,
    "cfg_sh_devolucao": True,
    "cfg_sh_eventos": False,
    "cfg_sh_taxa_fixa": 4.49,
    "cfg_sh_ads": 6.80,
    "cfg_sh_desconto": 0.0,
    "cfg_sh_afiliados": 0.0,
    "cfg_tt_override": False,
    "cfg_tt_comissao_manual": 10.0,
    "cfg_tt_fixa_manual": 4.0,
    "cfg_tt_frete_manual": 6.0,
    "cfg_tt_ads": 0.0,
    "cfg_tt_desconto": 0.0,
    "cfg_tt_afiliados": 0.0,
    "cfg_amz_comissao": 12.0,
    "cfg_amz_tarifa_envio": 7.95,
    "cfg_amz_mais_vantagens": True,
    "cfg_amz_vantagens_pix": False,
    "cfg_amz_ads": 6.80,
    "cfg_amz_desconto": 0.0,
}

for k, v in DEFAULTS_STATE.items():
    if k not in st.session_state:
        st.session_state[k] = v


# ---------------------------------------------------------------------------
# FUNÇÕES UTILITÁRIAS
# ---------------------------------------------------------------------------
def testar_conexao_gsheet():
    try:
        import gspread
        from google.oauth2.service_account import Credentials
    except ImportError:
        return False, "Pacote gspread/google-auth não instalado no ambiente."

    if "gcp_service_account" not in st.secrets:
        return False, "Chave gcp_service_account não encontrada em st.secrets."

    sheet_id = st.secrets.get("GSHEET_ID", "")
    sheet_url = st.secrets.get("GSHEET_URL", "")
    if not sheet_id and not sheet_url:
        return False, "Configure GSHEET_ID ou GSHEET_URL em st.secrets."

    try:
        scopes = [
            "https://www.googleapis.com/auth/spreadsheets",
            "https://www.googleapis.com/auth/drive",
        ]
        creds = Credentials.from_service_account_info(
            dict(st.secrets["gcp_service_account"]), scopes=scopes
        )
        gc = gspread.authorize(creds)
        sh = gc.open_by_key(sheet_id) if sheet_id else gc.open_by_url(sheet_url)
        abas = [ws.title for ws in sh.worksheets()]
        return True, f"Conectado a '{sh.title}' ({len(abas)} abas)."
    except Exception as e:
        return False, f"Falha na conexão: {e}"


def imposto_efetivo(imp_pct, add_pct):
    return imp_pct * (1.0 + add_pct / 100.0)


def calcular_preco_alvo(custo_total, taxa_fixa_total, pct_total, margem_obj_pct):
    denom = 1.0 - (pct_total + margem_obj_pct) / 100.0
    if denom <= 0.01:
        return 0.0
    return (custo_total + taxa_fixa_total) / denom


def calcular_metricas_canal(preco, custo_base, custo_full, imp_ef_pct, com_pct, taxa_fixa, extra_pct=0.0):
    imp_val = preco * (imp_ef_pct / 100.0)
    com_val = preco * (com_pct / 100.0)
    extra_val = preco * (extra_pct / 100.0)
    lucro = preco - custo_base - custo_full - imp_val - com_val - taxa_fixa - extra_val
    margem = (lucro / preco * 100.0) if preco > 0 else 0.0
    return {
        "preco": preco, "lucro": lucro, "margem": margem,
        "imp_val": imp_val, "com_val": com_val, "extra_val": extra_val, "taxa_fixa": taxa_fixa,
    }


def recalcular_item_historico(item):
    custo_base = float(item.get("custo", 0.0))
    margem_obj = float(item.get("margem_obj", 20.0))
    c_full_ml = float(item.get("custo_full", 0.0)) if item.get("usou_full", False) else 0.0

    imp_ef = imposto_efetivo(st.session_state["cfg_imposto"], st.session_state["cfg_adicional_imp"])
    ml_fixa = float(st.session_state["cfg_ml_taxa_fixa"]) + float(st.session_state["cfg_ml_frete_vendedor"])
    ml_extras = float(st.session_state["cfg_ml_ads"]) + float(st.session_state["cfg_ml_desconto"]) + float(st.session_state["cfg_ml_afiliados"])

    sh_fixa_tot = float(st.session_state["cfg_sh_taxa_fixa"]) + (0.49 if st.session_state["cfg_sh_devolucao"] else 0.0)
    sh_extras = (
        float(st.session_state["cfg_sh_antecipa"])
        + (2.5 if st.session_state["cfg_sh_eventos"] else 0.0)
        + float(st.session_state["cfg_sh_ads"])
        + float(st.session_state["cfg_sh_desconto"])
        + float(st.session_state["cfg_sh_afiliados"])
    )

    tt_extras = float(st.session_state["cfg_tt_ads"]) + float(st.session_state["cfg_tt_desconto"]) + float(st.session_state["cfg_tt_afiliados"])
    if st.session_state["cfg_tt_override"]:
        p_tt = calcular_preco_alvo(
            custo_base, float(st.session_state["cfg_tt_fixa_manual"]),
            imp_ef + float(st.session_state["cfg_tt_comissao_manual"]) + float(st.session_state["cfg_tt_frete_manual"]) + tt_extras,
            margem_obj,
        )
    else:
        p_tt_try = calcular_preco_alvo(custo_base, 4.0, imp_ef + 10.0 + 6.0 + tt_extras, margem_obj)
        p_tt = calcular_preco_alvo(custo_base, 6.0, imp_ef + 6.0 + 6.0 + tt_extras, margem_obj) if p_tt_try >= 50.0 else p_tt_try

    amz_extras = (
        (2.5 if st.session_state["cfg_amz_mais_vantagens"] else 0.0)
        + (1.5 if st.session_state["cfg_amz_vantagens_pix"] else 0.0)
        + float(st.session_state["cfg_amz_ads"])
        + float(st.session_state["cfg_amz_desconto"])
    )

    item["ml_premium"] = round(calcular_preco_alvo(custo_base + c_full_ml, ml_fixa, imp_ef + float(st.session_state["cfg_ml_premium"]) + ml_extras, margem_obj), 2)
    item["ml_classico"] = round(calcular_preco_alvo(custo_base + c_full_ml, ml_fixa, imp_ef + float(st.session_state["cfg_ml_classico"]) + ml_extras, margem_obj), 2)
    item["shopee"] = round(calcular_preco_alvo(custo_base, sh_fixa_tot, imp_ef + float(st.session_state["cfg_sh_comissao"]) + sh_extras, margem_obj), 2)
    item["tiktok"] = round(p_tt, 2)
    item["amazon"] = round(calcular_preco_alvo(custo_base, float(st.session_state["cfg_amz_tarifa_envio"]), imp_ef + float(st.session_state["cfg_amz_comissao"]) + amz_extras, margem_obj), 2)
    return item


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
                    "SKU": sku, "Nome": titulo or sku, "CMV": 0.0, "Preco_Venda": 29.90,
                    "Categoria": "Baixo", "Coleta_Unit": round(c_unit, 4), "Vol_m3_Unit": round(v_unit, 4),
                    "Estoque_Full": 0, "Qtd_Simulada": 10, "Dias_No_Full": 30,
                }
                df_atual = pd.concat([df_atual, pd.DataFrame([novo])], ignore_index=True)

    st.session_state["full_arm_dia"] = arm_dia
    st.session_state["full_coleta_media"] = coleta_media
    st.session_state["hub_df_skus"] = df_atual
    return arm_dia, coleta_media, len(df_atual)


# ---------------------------------------------------------------------------
# CSS DINÂMICO (MODO CLARO / ESCURO + INPUTS COMPACTOS + DIVISÓRIAS)
# ---------------------------------------------------------------------------
dark = st.session_state["app_dark_mode"]
bg_app = "#0B1120" if dark else "#F1F5F9"
bg_card = "#111827" if dark else "#FFFFFF"
border_col = "#334155" if dark else "#CBD5E1"
text_main = "#F8FAFC" if dark else "#0F172A"
text_muted = "#94A3B8" if dark else "#64748B"
inp_bg = "#1E293B" if dark else "#FFFFFF"

st.markdown(
    f"""
<style>
    .stApp {{ background-color: {bg_app}; color: {text_main}; }}
    h1, h2, h3, p, label, .stMarkdown {{ color: {text_main}; }}
    section[data-testid="stSidebar"] {{ background-color: #0F172A; }}
    section[data-testid="stSidebar"] * {{ color: #E2E8F0 !important; }}
    section[data-testid="stSidebar"] .stExpander {{
        border: 1px solid #1E293B !important;
        border-radius: 6px;
        background-color: #111827;
    }}
    div[data-baseweb="input"] > div,
    div[data-baseweb="select"] > div {{
        min-height: 34px !important;
        background-color: {inp_bg} !important;
        border-color: {border_col} !important;
        font-size: 0.85rem !important;
    }}
    div[data-testid="stNumberInput"] input,
    div[data-testid="stTextInput"] input {{
        padding-top: 4px !important;
        padding-bottom: 4px !important;
        font-size: 0.85rem !important;
    }}
    .stButton > button {{ padding: 0.35rem 0.75rem !important; font-size: 0.84rem !important; }}
    .kpi-card {{
        background-color: {bg_card}; border-radius: 8px; padding: 12px 14px; border: 1px solid {border_col};
    }}
    .kpi-title {{ font-size: 0.75rem; color: {text_muted}; font-weight: 600; }}
    .kpi-value {{ font-size: 1.35rem; font-weight: 700; color: {text_main}; margin-top: 2px; }}
    .result-card {{
        background-color: {bg_card}; border-radius: 8px; padding: 12px 14px; border: 1px solid {border_col}; margin-bottom: 10px;
    }}
    .canal-tag {{
        display: inline-block; background-color: #9A3412; color: #FFFFFF; padding: 2px 8px; border-radius: 4px; font-size: 0.72rem; font-weight: 700; margin-bottom: 6px;
    }}
    .badge-full {{
        display: inline-block; background-color: #FEF3C7; color: #92400E; padding: 1px 6px; border-radius: 4px; font-size: 0.68rem; font-weight: 700; margin-left: 6px;
    }}
    .footer-bar {{
        background-color: #ECFDF5; border: 1px solid #A7F3D0; border-radius: 8px; padding: 10px 14px; color: #065F46; font-weight: 600; font-size: 0.86rem;
    }}
    .v-divider {{ width: 1px; background-color: {border_col}; height: 100%; min-height: 290px; margin: 0 auto; }}
    .h-divider {{ height: 1px; background-color: {border_col}; margin: 24px 0 22px 0; width: 100%; }}
</style>
""",
    unsafe_allow_html=True,
)

# ---------------------------------------------------------------------------
# SIDEBAR FIXA
# ---------------------------------------------------------------------------
ADS_URL = st.secrets.get("ADS_APP_URL", "https://seu-ads-app.streamlit.app")

with st.sidebar:
    st.markdown("**Mercado Livre FULL**")
    st.caption("Custos & Precificação")

    with st.expander("Análise de Dados", expanded=True):
        if st.button("Dashboard Geral", key="btn_analise_dash", use_container_width=True):
            st.session_state["rota_ativa"] = "Análise — Dashboard Geral"
        if st.button("Profit Center", key="btn_analise_profit", use_container_width=True):
            st.session_state["rota_ativa"] = "Análise — Profit Center"

    with st.expander("Calculadora de Preços", expanded=True):
        for op in ["Calc — Precificação Individual", "Calc — Histórico / Planilha"]:
            if st.button(op.replace("Calc — ", ""), key=f"btn_{op}", use_container_width=True):
                st.session_state["rota_ativa"] = op

    with st.expander("Simulador FULL", expanded=True):
        for op in [
            "FULL — Importar Relatório .xlsx",
            "FULL — Recomendação de Envio",
            "FULL — Prep Center / Custos Extras",
        ]:
            if st.button(op.replace("FULL — ", ""), key=f"btn_{op}", use_container_width=True):
                st.session_state["rota_ativa"] = op

    st.divider()
    st.caption("Ads (núcleo externo)")
    st.link_button("Abrir Ads", ADS_URL, use_container_width=True)

    st.divider()
    st.caption("Sistema")
    dark_toggle = st.toggle("Modo escuro", value=bool(st.session_state["app_dark_mode"]), key="sb_dark_toggle")
    if dark_toggle != st.session_state["app_dark_mode"]:
        st.session_state["app_dark_mode"] = dark_toggle
        st.rerun()

    if st.button("Verificar Google Sheets", use_container_width=True):
        ok, msg = testar_conexao_gsheet()
        st.session_state["gsheet_status"] = (ok, msg)

    if st.session_state["gsheet_status"] is not None:
        ok, msg = st.session_state["gsheet_status"]
        (st.success if ok else st.warning)(msg)

rota = st.session_state["rota_ativa"]


# ---------------------------------------------------------------------------
# TELAS
# ---------------------------------------------------------------------------
if rota == "Análise — Dashboard Geral":
    st.title("Dashboard Geral")
    df = st.session_state["hub_df_skus"].copy()
    arm_dia = st.session_state["full_arm_dia"]

    c1, c2, c3, c4 = st.columns(4)
    c1.markdown(f'<div class="kpi-card"><div class="kpi-title">SKUs na Base FULL</div><div class="kpi-value">{len(df)}</div></div>', unsafe_allow_html=True)
    c2.markdown(f'<div class="kpi-card"><div class="kpi-title">Coleta Média</div><div class="kpi-value">R$ {st.session_state["full_coleta_media"]:.2f}</div></div>', unsafe_allow_html=True)
    c3.markdown(f'<div class="kpi-card"><div class="kpi-title">Armazenagem / Dia</div><div class="kpi-value">R$ {arm_dia:.3f}</div></div>', unsafe_allow_html=True)
    c4.markdown(f'<div class="kpi-card"><div class="kpi-title">Simulações Salvas</div><div class="kpi-value">{len(st.session_state["calc_historico"])}</div></div>', unsafe_allow_html=True)

    st.markdown("<br>", unsafe_allow_html=True)
    st.markdown("**Base de SKUs FULL (editável)**")
    editado = st.data_editor(df, num_rows="dynamic", use_container_width=True)
    if st.button("Salvar Base FULL", type="primary"):
        st.session_state["hub_df_skus"] = editado
        st.success("Base atualizada.")

elif rota == "Análise — Profit Center":
    st.title("Profit Center — FULL (Mercado Livre)")
    st.caption("Compara lucro sem FULL vs. com FULL e classifica o que manter, revisar ou retirar do centro de distribuição.")

    df = st.session_state["hub_df_skus"].copy()
    prep_val = st.session_state["full_prep_extra"] if st.session_state["full_prep_ativo"] else 0.0
    imp_ef = imposto_efetivo(st.session_state["cfg_imposto"], st.session_state["cfg_adicional_imp"])

    f1, f2 = st.columns(2)
    with f1:
        dias_giro = st.slider("Dias de armazenagem considerados", 15, 90, 30, 15)
    with f2:
        margem_minima = st.slider("Margem mínima aceitável (%)", 0.0, 35.0, 10.0, 1.0)

    rows = []
    for _, r in df.iterrows():
        c_full = float(r["Coleta_Unit"]) + (st.session_state["full_arm_dia"] * dias_giro) + prep_val
        m_sem = calcular_metricas_canal(
            float(r["Preco_Venda"]), float(r["CMV"]), 0.0, imp_ef,
            st.session_state["cfg_ml_premium"], st.session_state["cfg_ml_taxa_fixa"],
        )
        m_com = calcular_metricas_canal(
            float(r["Preco_Venda"]), float(r["CMV"]), c_full, imp_ef,
            st.session_state["cfg_ml_premium"], st.session_state["cfg_ml_taxa_fixa"],
        )

        if m_com["lucro"] < 0:
            decisao = "Retirar / Evitar"
        elif m_com["margem"] < margem_minima:
            decisao = "Revisar"
        else:
            decisao = "Manter"

        rows.append({
            "SKU": r["SKU"],
            "Coleta Unit.": round(float(r["Coleta_Unit"]), 2),
            f"Armaz. ({dias_giro}d)": round(st.session_state["full_arm_dia"] * dias_giro, 2),
            "Custo FULL": round(c_full, 2),
            "Lucro s/ FULL": round(m_sem["lucro"], 2),
            "Lucro c/ FULL": round(m_com["lucro"], 2),
            "Margem FULL %": round(m_com["margem"], 1),
            "Decisão": decisao,
        })

    df_p = pd.DataFrame(rows)
    n_manter = int((df_p["Decisão"] == "Manter").sum())
    n_revisar = int((df_p["Decisão"] == "Revisar").sum())
    n_retirar = int((df_p["Decisão"] == "Retirar / Evitar").sum())

    k1, k2, k3 = st.columns(3)
    k1.markdown(f'<div class="kpi-card"><div class="kpi-title">Manter no FULL</div><div class="kpi-value">{n_manter}</div></div>', unsafe_allow_html=True)
    k2.markdown(f'<div class="kpi-card"><div class="kpi-title">Revisar</div><div class="kpi-value">{n_revisar}</div></div>', unsafe_allow_html=True)
    k3.markdown(f'<div class="kpi-card"><div class="kpi-title">Retirar / Evitar</div><div class="kpi-value">{n_retirar}</div></div>', unsafe_allow_html=True)

    st.markdown("<br>", unsafe_allow_html=True)
    filtro = st.selectbox("Filtrar por decisão", ["Todos", "Manter", "Revisar", "Retirar / Evitar"])
    df_view = df_p if filtro == "Todos" else df_p[df_p["Decisão"] == filtro]

    st.dataframe(df_view, use_container_width=True)
    st.download_button(
        "Exportar decisão FULL (CSV)",
        data=df_view.to_csv(index=False).encode("utf-8-sig"),
        file_name="profit_center_full.csv",
        mime="text/csv",
    )

elif rota == "Calc — Precificação Individual":
    st.title("Precificação Individual")

    st.markdown("#### Identificação e Custos Globais")
    ci1, ci2 = st.columns([3, 1])
    with ci1:
        nome_prod = st.text_input("Nome do Produto *", value=st.session_state["ind_nome"], placeholder="Ex: Camiseta Básica Algodão", key="inp_ind_nome")
    with ci2:
        sku_prod = st.text_input("SKU / Ref.", value=st.session_state["ind_sku"], placeholder="Ex: CAM-AL-01", key="inp_ind_sku")

    cc1, cc2, cc3, cc4, cc5 = st.columns(5)
    with cc1:
        custo_prod = st.number_input("Custo Produto (R$)", min_value=0.0, value=float(st.session_state["ind_custo"]), step=0.10, format="%.2f", key="inp_ind_custo")
    with cc2:
        embalagem = st.number_input("Embalagem (R$)", min_value=0.0, value=float(st.session_state["ind_emb"]), step=0.10, format="%.2f", key="inp_ind_emb")
    with cc3:
        imp_pct = st.number_input("Imposto (%)", min_value=0.0, max_value=30.0, value=float(st.session_state["ind_imposto"]), step=0.10, format="%.2f", key="inp_ind_imp")
    with cc4:
        add_imp_pct = st.number_input("Adicional base (%)", min_value=0.0, max_value=50.0, value=float(st.session_state["ind_adicional_imp"]), step=0.50, format="%.2f", key="inp_ind_add_imp")
    with cc5:
        margem_obj = st.number_input("Margem Objetivo (%)", min_value=0.0, max_value=80.0, value=float(st.session_state["ind_margem_obj"]), step=0.5, format="%.1f", key="inp_ind_margem")

    custo_base = custo_prod + embalagem
    imp_ef = imposto_efetivo(imp_pct, add_imp_pct)
    st.caption(f"Custo unitário: R$ {custo_base:.2f} | Imposto efetivo: {imp_ef:.2f}%")

    with st.expander("Regras dos marketplaces", expanded=True):
        r1c1, r1_sep, r1c2 = st.columns([10, 0.4, 10])
        with r1c1:
            st.markdown("**Mercado Livre**")
            m1, m2 = st.columns(2)
            with m1:
                ml_prem = st.number_input("Comissão Premium %", 0.0, 40.0, float(st.session_state["cfg_ml_premium"]), 0.5, key="ind_ml_prem")
                ml_fixa = st.number_input("Taxa Fixa (< R$ 79)", 0.0, 30.0, float(st.session_state["cfg_ml_taxa_fixa"]), 0.10, key="ind_ml_fixa")
            with m2:
                ml_clas = st.number_input("Comissão Clássico %", 0.0, 40.0, float(st.session_state["cfg_ml_classico"]), 0.5, key="ind_ml_clas")
                ml_frete = st.number_input("Frete Vendedor (R$)", 0.0, 100.0, float(st.session_state["cfg_ml_frete_vendedor"]), 0.50, key="ind_ml_frete")

            usar_full = st.toggle("Incluir custos do FULL (apenas ML)", value=bool(st.session_state["ind_usar_full"]), key="ind_toggle_full")
            custo_full_ativo = st.number_input("Custo FULL médio (R$/unid)", 0.0, 50.0, float(st.session_state["full_custo_aplicado"]), 0.05, key="ind_custo_full_val") if usar_full else 0.0

            ml_ads = st.slider("Ads (%) — ML", 0.0, 40.0, float(st.session_state["cfg_ml_ads"]), 0.1, key="ind_ml_ads")
            st.caption(f"ROAS {(100.0 / ml_ads) if ml_ads > 0 else 0.0:.1f}")
            ma1, ma2 = st.columns(2)
            with ma1:
                ml_desc = st.number_input("Desconto % ML", 0.0, 50.0, float(st.session_state["cfg_ml_desconto"]), 0.5, key="ind_ml_desc")
            with ma2:
                ml_afil = st.number_input("Afiliados % ML", 0.0, 30.0, float(st.session_state["cfg_ml_afiliados"]), 0.5, key="ind_ml_afil")

        with r1_sep:
            st.markdown('<div class="v-divider"></div>', unsafe_allow_html=True)

        with r1c2:
            st.markdown("**Shopee**")
            s1, s2 = st.columns(2)
            with s1:
                sh_com = st.number_input("Comissão Shopee %", 0.0, 40.0, float(st.session_state["cfg_sh_comissao"]), 0.5, key="ind_sh_com")
            with s2:
                sh_ant = st.number_input("Antecipa %", 0.0, 15.0, float(st.session_state["cfg_sh_antecipa"]), 0.5, key="ind_sh_ant")
            sc1, sc2 = st.columns(2)
            with sc1:
                sh_dev = st.checkbox("Devolução Fácil (R$ 0,49)", value=bool(st.session_state["cfg_sh_devolucao"]), key="ind_sh_dev")
            with sc2:
                sh_evt = st.checkbox("Eventos Oficiais (+2.5%)", value=bool(st.session_state["cfg_sh_eventos"]), key="ind_sh_evt")
            sh_fixa = st.number_input("Taxa Fixa Shopee (R$)", 0.0, 30.0, float(st.session_state["cfg_sh_taxa_fixa"]), 0.10, key="ind_sh_fixa")
            sh_ads = st.slider("Ads (%) — Shopee", 0.0, 40.0, float(st.session_state["cfg_sh_ads"]), 0.1, key="ind_sh_ads")
            st.caption(f"ROAS {(100.0 / sh_ads) if sh_ads > 0 else 0.0:.1f}")
            sa1, sa2 = st.columns(2)
            with sa1:
                sh_desc = st.number_input("Desconto % Shopee", 0.0, 50.0, float(st.session_state["cfg_sh_desconto"]), 0.5, key="ind_sh_desc")
            with sa2:
                sh_afil = st.number_input("Afiliados % Shopee", 0.0, 30.0, float(st.session_state["cfg_sh_afiliados"]), 0.5, key="ind_sh_afil")

        st.markdown('<div class="h-divider"></div>', unsafe_allow_html=True)

        r2c1, r2_sep, r2c2 = st.columns([10, 0.4, 10])
        with r2c1:
            st.markdown("**TikTok Shop**")
            st.caption("< R$ 50: 10% + R$ 4,00 | ≥ R$ 50: 6% + R$ 6,00 | Frete: 6%")
            tt_override = st.checkbox("Sobrescrever taxas TikTok", value=bool(st.session_state["cfg_tt_override"]), key="ind_tt_ov")
            if tt_override:
                tc1, tc2, tc3 = st.columns(3)
                with tc1:
                    tt_com_m = st.number_input("Comissão %", 0.0, 40.0, float(st.session_state["cfg_tt_comissao_manual"]), 0.5, key="ind_tt_cm")
                with tc2:
                    tt_fix_m = st.number_input("Item (R$)", 0.0, 20.0, float(st.session_state["cfg_tt_fixa_manual"]), 0.5, key="ind_tt_fm")
                with tc3:
                    tt_frt_m = st.number_input("Frete %", 0.0, 20.0, float(st.session_state["cfg_tt_frete_manual"]), 0.5, key="ind_tt_frt")
            else:
                tt_com_m, tt_fix_m, tt_frt_m = 10.0, 4.0, 6.0
            tt_ads = st.slider("Ads (%) — TikTok", 0.0, 40.0, float(st.session_state["cfg_tt_ads"]), 0.1, key="ind_tt_ads")
            ta1, ta2 = st.columns(2)
            with ta1:
                tt_desc = st.number_input("Desconto % TikTok", 0.0, 50.0, float(st.session_state["cfg_tt_desconto"]), 0.5, key="ind_tt_desc")
            with ta2:
                tt_afil = st.number_input("Afiliados % TikTok", 0.0, 30.0, float(st.session_state["cfg_tt_afiliados"]), 0.5, key="ind_tt_afil")

        with r2_sep:
            st.markdown('<div class="v-divider"></div>', unsafe_allow_html=True)

        with r2c2:
            st.markdown("**Amazon**")
            amz_cat = st.selectbox("Categoria", ["Saúde e cuidados pessoais — 12%", "Beleza — 13%", "Casa e cozinha — 15%", "Eletrônicos — 10%"], index=0, key="ind_amz_cat")
            amz_com_val = float(amz_cat.split("—")[-1].replace("%", "").strip())
            amz_mod = st.selectbox("Modalidade", ["DBA — Delivery by Amazon", "FBA", "Envio próprio"], index=0, key="ind_amz_mod")
            amz_reg = st.selectbox("Região", ["Sul / Sudeste (exceto SP Capital)", "SP Capital", "Norte / Nordeste / CO"], index=0, key="ind_amz_reg")
            amz_envio = st.number_input("Tarifa Envio (R$)", 0.0, 60.0, float(st.session_state["cfg_amz_tarifa_envio"]), 0.10, key="ind_amz_env")
            ac1, ac2 = st.columns(2)
            with ac1:
                amz_mv = st.checkbox("Mais Vantagens (2,5%)", value=bool(st.session_state["cfg_amz_mais_vantagens"]), key="ind_amz_mv")
            with ac2:
                amz_vp = st.checkbox("Vantagens Pix/Parc (1,5%)", value=bool(st.session_state["cfg_amz_vantagens_pix"]), key="ind_amz_vp")
            amz_ads = st.slider("Ads (%) — Amazon", 0.0, 40.0, float(st.session_state["cfg_amz_ads"]), 0.1, key="ind_amz_ads")
            amz_desc = st.number_input("Desconto % Amazon", 0.0, 50.0, float(st.session_state["cfg_amz_desconto"]), 0.5, key="ind_amz_desc")

    st.session_state.update({
        "cfg_imposto": imp_pct, "cfg_adicional_imp": add_imp_pct,
        "cfg_ml_premium": ml_prem, "cfg_ml_classico": ml_clas, "cfg_ml_taxa_fixa": ml_fixa,
        "cfg_ml_frete_vendedor": ml_frete, "cfg_ml_ads": ml_ads, "cfg_ml_desconto": ml_desc, "cfg_ml_afiliados": ml_afil,
        "cfg_sh_comissao": sh_com, "cfg_sh_antecipa": sh_ant, "cfg_sh_devolucao": sh_dev, "cfg_sh_eventos": sh_evt,
        "cfg_sh_taxa_fixa": sh_fixa, "cfg_sh_ads": sh_ads, "cfg_sh_desconto": sh_desc, "cfg_sh_afiliados": sh_afil,
        "cfg_tt_override": tt_override, "cfg_tt_comissao_manual": tt_com_m, "cfg_tt_fixa_manual": tt_fix_m,
        "cfg_tt_frete_manual": tt_frt_m, "cfg_tt_ads": tt_ads, "cfg_tt_desconto": tt_desc, "cfg_tt_afiliados": tt_afil,
        "cfg_amz_comissao": amz_com_val, "cfg_amz_tarifa_envio": amz_envio,
        "cfg_amz_mais_vantagens": amz_mv, "cfg_amz_vantagens_pix": amz_vp, "cfg_amz_ads": amz_ads, "cfg_amz_desconto": amz_desc,
    })

    c_full_ml = custo_full_ativo if usar_full else 0.0
    ml_extras = ml_ads + ml_desc + ml_afil
    sh_extras = sh_ant + (2.5 if sh_evt else 0.0) + sh_ads + sh_desc + sh_afil
    sh_fixa_tot = sh_fixa + (0.49 if sh_dev else 0.0)
    tt_extras = tt_ads + tt_desc + tt_afil
    amz_extras = (2.5 if amz_mv else 0.0) + (1.5 if amz_vp else 0.0) + amz_ads + amz_desc

    if tt_override:
        p_tt_auto = calcular_preco_alvo(custo_base, tt_fix_m, imp_ef + tt_com_m + tt_frt_m + tt_extras, margem_obj)
        tt_com_use, tt_fix_use, tt_frt_use = tt_com_m, tt_fix_m, tt_frt_m
    else:
        p_tt_try = calcular_preco_alvo(custo_base, 4.0, imp_ef + 10.0 + 6.0 + tt_extras, margem_obj)
        if p_tt_try >= 50.0:
            p_tt_auto = calcular_preco_alvo(custo_base, 6.0, imp_ef + 6.0 + 6.0 + tt_extras, margem_obj)
            tt_com_use, tt_fix_use, tt_frt_use = 6.0, 6.0, 6.0
        else:
            p_tt_auto = p_tt_try
            tt_com_use, tt_fix_use, tt_frt_use = 10.0, 4.0, 6.0

    canais_calc = {
        "ML Premium": (calcular_preco_alvo(custo_base + c_full_ml, ml_fixa + ml_frete, imp_ef + ml_prem + ml_extras, margem_obj), c_full_ml, ml_prem, ml_fixa + ml_frete, ml_extras),
        "ML Clássico": (calcular_preco_alvo(custo_base + c_full_ml, ml_fixa + ml_frete, imp_ef + ml_clas + ml_extras, margem_obj), c_full_ml, ml_clas, ml_fixa + ml_frete, ml_extras),
        "Shopee": (calcular_preco_alvo(custo_base, sh_fixa_tot, imp_ef + sh_com + sh_extras, margem_obj), 0.0, sh_com, sh_fixa_tot, sh_extras),
        "TikTok Shop": (p_tt_auto, 0.0, tt_com_use, tt_fix_use, tt_frt_use + tt_extras),
        "Amazon": (calcular_preco_alvo(custo_base, amz_envio, imp_ef + amz_com_val + amz_extras, margem_obj), 0.0, amz_com_val, amz_envio, amz_extras),
    }

    st.markdown("#### Resultados Finais")
    todos_canais = list(canais_calc.keys())
    selecionados = st.multiselect("Comparar canais", todos_canais, default=todos_canais)

    resultados_render = {}
    cols = st.columns(3)
    for idx, nome_canal in enumerate(selecionados):
        p_auto, c_full_c, com_c, fixa_c, ext_c = canais_calc[nome_canal]
        p_breakeven = calcular_preco_alvo(custo_base + c_full_c, fixa_c, imp_ef + com_c + ext_c, 0.0)
        with cols[idx % 3]:
            st.markdown(
                f'<div class="result-card">'
                f'<span class="canal-tag">{nome_canal}</span>'
                f'<div style="display:flex;justify-content:space-between;align-items:baseline;margin-bottom:4px;">'
                f'<span style="font-size:1.25rem;font-weight:700;">R$ {p_auto:.2f}</span>'
                f'<span style="font-size:0.78rem;color:{text_muted};">Break-even: <b>R$ {p_breakeven:.2f}</b></span>'
                f'</div>',
                unsafe_allow_html=True,
            )
            p_edit = st.number_input("Editar Preço Final (0 = auto)", min_value=0.0, value=0.0, step=0.50, key=f"edit_{nome_canal}")
            preco_final = p_edit if p_edit > 0 else p_auto
            m = calcular_metricas_canal(preco_final, custo_base, c_full_c, imp_ef, com_c, fixa_c, ext_c)
            resultados_render[nome_canal] = m
            st.caption(f"Lucro: R$ {m['lucro']:.2f} | Margem: {m['margem']:.1f}% | Imp: R$ {m['imp_val']:.2f} | Com: R$ {m['com_val']:.2f}")
            st.markdown("</div>", unsafe_allow_html=True)

    b1, b2 = st.columns(2)
    with b1:
        if st.button("Salvar Simulação", type="primary", use_container_width=True):
            if not nome_prod.strip():
                st.warning("Informe o Nome do Produto.")
            else:
                item = {
                    "id": str(uuid.uuid4())[:8],
                    "produto": nome_prod.strip(),
                    "sku": sku_prod.strip() or "--",
                    "data": datetime.now().strftime("%d/%m/%Y %H:%M"),
                    "custo": round(custo_base, 2),
                    "usou_full": usar_full,
                    "custo_full": round(c_full_ml, 2),
                    "ml_premium": round(resultados_render.get("ML Premium", {"preco": canais_calc["ML Premium"][0]})["preco"], 2),
                    "ml_classico": round(resultados_render.get("ML Clássico", {"preco": canais_calc["ML Clássico"][0]})["preco"], 2),
                    "shopee": round(resultados_render.get("Shopee", {"preco": canais_calc["Shopee"][0]})["preco"], 2),
                    "tiktok": round(resultados_render.get("TikTok Shop", {"preco": canais_calc["TikTok Shop"][0]})["preco"], 2),
                    "amazon": round(resultados_render.get("Amazon", {"preco": canais_calc["Amazon"][0]})["preco"], 2),
                    "margem_obj": round(margem_obj, 1),
                }
                st.session_state["calc_historico"].insert(0, item)
                st.success("Simulação salva.")
    with b2:
        if st.button("Nova Simulação", use_container_width=True):
            st.session_state["ind_nome"] = ""
            st.session_state["ind_sku"] = ""
            st.session_state["ind_custo"] = 0.0
            st.session_state["ind_emb"] = 0.0
            st.rerun()

    hist = st.session_state["calc_historico"]
    st.markdown(f"#### Histórico ({len(hist)})")
    busca = st.text_input("Pesquisar produto ou SKU", placeholder="Pesquisar produto ou SKU...", label_visibility="collapsed")
    for x in [i for i in hist if busca.lower() in i["produto"].lower() or busca.lower() in i["sku"].lower()]:
        c_h = st.columns([2.5, 1, 1, 1, 1, 1, 0.6])
        badge_f = '<span class="badge-full">FULL</span>' if x["usou_full"] else ""
        c_h[0].markdown(f"**{x['produto']}** {badge_f}<br><small>{x['sku']} — {x['data']}</small>", unsafe_allow_html=True)
        c_h[1].write(f"R$ {x['custo']:.2f}")
        c_h[2].write(f"ML: R$ {x['ml_premium']:.2f}")
        c_h[3].write(f"SH: R$ {x['shopee']:.2f}")
        c_h[4].write(f"TT: R$ {x['tiktok']:.2f}")
        c_h[5].write(f"AMZ: R$ {x['amazon']:.2f}")
        if c_h[6].button("X", key=f"del_{x['id']}"):
            st.session_state["calc_historico"] = [i for i in st.session_state["calc_historico"] if i["id"] != x["id"]]
            st.rerun()

elif rota == "Calc — Histórico / Planilha":
    st.title("Histórico / Planilha")
    st.caption("Edite Custo (R$) ou Margem (%) diretamente na tabela e clique em **Recalcular**.")

    hist = st.session_state["calc_historico"]
    if not hist:
        st.info("Nenhuma simulação salva ainda.")
    else:
        with st.expander("Ajuste rápido em lote (Custo / Margem)", expanded=False):
            ga1, ga2, ga3 = st.columns(3)
            with ga1:
                add_custo = st.number_input("Somar / subtrair no Custo (R$)", value=0.0, step=0.50, format="%.2f")
            with ga2:
                nova_margem_global = st.number_input("Definir Margem Global (%)", min_value=0.0, max_value=80.0, value=20.0, step=0.5)
            with ga3:
                aplicar_margem = st.checkbox("Aplicar nova margem a todos", value=False)
            if st.button("Aplicar e Recalcular Todos", type="primary"):
                novos = []
                for item in hist:
                    cop = dict(item)
                    cop["custo"] = max(0.0, round(float(cop["custo"]) + add_custo, 2))
                    if aplicar_margem:
                        cop["margem_obj"] = round(float(nova_margem_global), 1)
                    novos.append(recalcular_item_historico(cop))
                st.session_state["calc_historico"] = novos
                st.success("Histórico recalculado.")
                st.rerun()

        df_h = pd.DataFrame(hist)
        cols_edit = ["id", "produto", "sku", "custo", "margem_obj", "usou_full", "custo_full", "ml_premium", "ml_classico", "shopee", "tiktok", "amazon", "data"]
        for c in cols_edit:
            if c not in df_h.columns:
                df_h[c] = 0.0

        editado = st.data_editor(
            df_h[cols_edit],
            use_container_width=True,
            disabled=["id", "ml_premium", "ml_classico", "shopee", "tiktok", "amazon", "data"],
            column_config={
                "produto": "Produto", "sku": "SKU",
                "custo": st.column_config.NumberColumn("Custo (R$)", format="R$ %.2f"),
                "margem_obj": st.column_config.NumberColumn("Margem (%)", format="%.1f%%"),
                "usou_full": st.column_config.CheckboxColumn("FULL"),
                "custo_full": st.column_config.NumberColumn("Custo FULL (R$)", format="R$ %.2f"),
                "ml_premium": st.column_config.NumberColumn("ML Premium", format="R$ %.2f"),
                "ml_classico": st.column_config.NumberColumn("ML Clássico", format="R$ %.2f"),
                "shopee": st.column_config.NumberColumn("Shopee", format="R$ %.2f"),
                "tiktok": st.column_config.NumberColumn("TikTok", format="R$ %.2f"),
                "amazon": st.column_config.NumberColumn("Amazon", format="R$ %.2f"),
                "data": "Data",
            },
            key="editor_historico_planilha",
        )

        cb1, cb2 = st.columns([1, 1])
        with cb1:
            if st.button("Recalcular Custos e Margens", type="primary", use_container_width=True):
                st.session_state["calc_historico"] = [recalcular_item_historico(r) for r in editado.to_dict(orient="records")]
                st.success("Histórico recalculado.")
                st.rerun()
        with cb2:
            st.download_button(
                "Exportar CSV",
                data=editado.to_csv(index=False).encode("utf-8-sig"),
                file_name="historico_recalculado.csv",
                mime="text/csv",
                use_container_width=True,
            )

elif rota == "FULL — Importar Relatório .xlsx":
    st.title("Importar Relatório FULL (.xlsx)")
    up = st.file_uploader("Arquivo Excel do Mercado Livre Full", type=["xlsx"])
    if up is not None:
        arm_dia, coleta_media, n_skus = ler_relatorio_ml(up)
        st.success(f"Armazenagem: R$ {arm_dia:.3f}/unid/dia | Coleta: R$ {coleta_media:.2f}/unid | SKUs: {n_skus}")
    st.dataframe(st.session_state["hub_df_skus"], use_container_width=True)

elif rota == "FULL — Recomendação de Envio":
    st.title("Simulador de Envio FULL — Coleta + Armazenagem")
    st.caption("Informe a quantidade e os dias no FULL para cada SKU. Coleta e armazenagem são calculadas separadamente.")

    df = st.session_state["hub_df_skus"].copy()
    if "Qtd_Simulada" not in df.columns:
        df["Qtd_Simulada"] = 10
    if "Dias_No_Full" not in df.columns:
        df["Dias_No_Full"] = 30

    prep_val = st.session_state["full_prep_extra"] if st.session_state["full_prep_ativo"] else 0.0
    arm_dia = float(st.session_state["full_arm_dia"])

    edit_sim = st.data_editor(
        df[["SKU", "Nome", "Coleta_Unit", "Vol_m3_Unit", "Qtd_Simulada", "Dias_No_Full"]],
        use_container_width=True,
        disabled=["SKU", "Nome"],
        column_config={
            "Coleta_Unit": st.column_config.NumberColumn("Coleta Unit. (R$)", format="R$ %.2f"),
            "Vol_m3_Unit": st.column_config.NumberColumn("Vol. (m³/un)", format="%.4f"),
            "Qtd_Simulada": st.column_config.NumberColumn("Qtd Simulada", min_value=0, step=1),
            "Dias_No_Full": st.column_config.NumberColumn("Dias no FULL", min_value=0, step=5),
        },
        key="editor_sim_full",
    )

    # Atualiza valores editados na base
    df["Coleta_Unit"] = edit_sim["Coleta_Unit"]
    df["Vol_m3_Unit"] = edit_sim["Vol_m3_Unit"]
    df["Qtd_Simulada"] = edit_sim["Qtd_Simulada"]
    df["Dias_No_Full"] = edit_sim["Dias_No_Full"]
    st.session_state["hub_df_skus"] = df

    # Calcula separadamente Coleta, Armazenagem e Custo FULL Unitário
    sim_rows = []
    for _, r in edit_sim.iterrows():
        qtd = max(0, int(r["Qtd_Simulada"]))
        dias = max(0, int(r["Dias_No_Full"]))
        coleta_u = float(r["Coleta_Unit"])
        arm_u = arm_dia * dias
        coleta_lote = qtd * coleta_u
        arm_lote = qtd * arm_u
        custo_full_u = coleta_u + arm_u + prep_val
        sim_rows.append({
            "SKU": r["SKU"],
            "Qtd": qtd,
            "Coleta Lote (R$)": round(coleta_lote, 2),
            "Armaz. Lote (R$)": round(arm_lote, 2),
            "Prep Unit. (R$)": round(prep_val, 2),
            "Custo FULL Unit. (R$)": round(custo_full_u, 2),
            "Total Lote (R$)": round(qtd * custo_full_u, 2),
        })

    df_res = pd.DataFrame(sim_rows)
    total_qtd = int(df_res["Qtd"].sum())
    total_coleta = float(df_res["Coleta Lote (R$)"].sum())
    total_arm = float(df_res["Armaz. Lote (R$)"].sum())
    total_geral = float(df_res["Total Lote (R$)"].sum())
    custo_medio_u = (total_geral / total_qtd) if total_qtd > 0 else 0.0

    k1, k2, k3, k4 = st.columns(4)
    k1.markdown(f'<div class="kpi-card"><div class="kpi-title">Unidades no Lote</div><div class="kpi-value">{total_qtd}</div></div>', unsafe_allow_html=True)
    k2.markdown(f'<div class="kpi-card"><div class="kpi-title">Total Coleta</div><div class="kpi-value">R$ {total_coleta:.2f}</div></div>', unsafe_allow_html=True)
    k3.markdown(f'<div class="kpi-card"><div class="kpi-title">Total Armazenagem</div><div class="kpi-value">R$ {total_arm:.2f}</div></div>', unsafe_allow_html=True)
    k4.markdown(f'<div class="kpi-card"><div class="kpi-title">Custo Médio FULL / un</div><div class="kpi-value">R$ {custo_medio_u:.2f}</div></div>', unsafe_allow_html=True)

    st.markdown("<br>", unsafe_allow_html=True)
    st.dataframe(df_res, use_container_width=True)

    a1, a2 = st.columns(2)
    with a1:
        if st.button(f"Aplicar média R$ {custo_medio_u:.2f} na Precificação Individual", type="primary", use_container_width=True):
            st.session_state["full_custo_aplicado"] = round(custo_medio_u, 2)
            st.session_state["full_sku_aplicado"] = "Média do Lote"
            st.success(f"Custo médio FULL (R$ {custo_medio_u:.2f}) enviado para a Precificação Individual.")
    with a2:
        sku_sel = st.selectbox("Ou aplicar custo de um SKU específico", df_res["SKU"].tolist(), label_visibility="collapsed")
        val_sku = float(df_res[df_res["SKU"] == sku_sel]["Custo FULL Unit. (R$)"].iloc[0])
        if st.button(f"Aplicar {sku_sel} (R$ {val_sku:.2f})", use_container_width=True):
            st.session_state["full_custo_aplicado"] = round(val_sku, 2)
            st.session_state["full_sku_aplicado"] = sku_sel
            st.success(f"Custo de {sku_sel} (R$ {val_sku:.2f}) enviado para a Precificação Individual.")

elif rota == "FULL — Prep Center / Custos Extras":
    st.title("Prep Center / Custos Extras")
    st.session_state["full_prep_ativo"] = st.toggle("Ativar Prep Center", value=st.session_state["full_prep_ativo"])
    caixa = st.number_input("Caixa/Embalagem (R$)", 0.0, value=12.0, step=1.0)
    frete = st.number_input("Frete até o CD (R$)", 0.0, value=15.0, step=1.0)
    qtd = st.number_input("Unidades no lote", 1, value=185, step=5)
    prep_u = round((caixa + frete) / qtd, 2)
    st.metric("Custo / Unidade", f"R$ {prep_u:.2f}")
    if st.button("Salvar", type="primary"):
        st.session_state["full_prep_extra"] = prep_u
        st.success("Salvo.")
