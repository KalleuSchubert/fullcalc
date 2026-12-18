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
# ESTILOS CSS
# ---------------------------------------------------------------------------
st.markdown(
    """
<style>
    .stApp { background-color: #F1F5F9; }
    section[data-testid="stSidebar"] { background-color: #0F172A; }
    section[data-testid="stSidebar"] * { color: #E2E8F0 !important; }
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
    .kpi-title { font-size: 0.82rem; color: #64748B; font-weight: 600; margin-bottom: 6px; }
    .kpi-value { font-size: 1.65rem; font-weight: 700; color: #0F172A; margin: 0; line-height: 1.2; }
    .kpi-sub { font-size: 0.78rem; color: #64748B; margin-top: 6px; }
    .badge-green {
        display: inline-block; background-color: #DCFCE7; color: #166534;
        padding: 2px 8px; border-radius: 999px; font-size: 0.72rem; font-weight: 700; margin-top: 6px;
    }
    .badge-full {
        display: inline-block; background-color: #FEF3C7; color: #92400E;
        padding: 2px 7px; border-radius: 6px; font-size: 0.70rem; font-weight: 700; margin-left: 6px;
    }
    .badge-roas {
        display: inline-block; background-color: #DCFCE7; color: #166534;
        padding: 3px 10px; border-radius: 999px; font-size: 0.76rem; font-weight: 700; margin: 4px 0 8px 0;
    }
    .panel-box {
        background-color: #FFFFFF;
        border-radius: 10px;
        padding: 18px 20px;
        box-shadow: 0 1px 3px rgba(15, 23, 42, 0.06);
        border: 1px solid #E2E8F0;
        margin-bottom: 16px;
    }
    .result-card {
        background-color: #FFFFFF;
        border-radius: 10px;
        padding: 16px;
        box-shadow: 0 1px 3px rgba(15, 23, 42, 0.06);
        border: 1px solid #E2E8F0;
        margin-bottom: 12px;
    }
    .canal-tag {
        display: inline-block; background-color: #9A3412; color: #FFFFFF;
        padding: 3px 10px; border-radius: 999px; font-size: 0.74rem; font-weight: 700; margin-bottom: 8px;
    }
    .footer-bar {
        background-color: #ECFDF5; border: 1px solid #A7F3D0;
        border-radius: 10px; padding: 14px 18px; color: #065F46; font-weight: 600; margin-top: 10px;
    }
    .status-pill {
        padding: 4px 10px; border-radius: 999px; font-size: 0.74rem; font-weight: 700; display: inline-block;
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
# DADOS PADRÃO PARA O SIMULADOR FULL
# ---------------------------------------------------------------------------
DEFAULT_SKUS = [
    {"SKU": "KITBUFFER50R", "Nome": "Kit 50 Mini Lixas Buffer Rosa", "CMV": 9.50, "Preco_Venda": 24.90, "Categoria": "Baixo", "Coleta_Unit": 0.30, "Vol_m3_Unit": 0.0671, "Venda_Dia": 4.2, "Estoque_Full": 12, "Em_Transito": 0},
    {"SKU": "KITBUFFER100R", "Nome": "Kit 100 Mini Lixas Buffer Rosa", "CMV": 16.00, "Preco_Venda": 39.90, "Categoria": "Baixo", "Coleta_Unit": 0.49, "Vol_m3_Unit": 0.0551, "Venda_Dia": 1.8, "Estoque_Full": 5, "Em_Transito": 0},
    {"SKU": "KITBUFFER50R2", "Nome": "Lixa Mini Buffer 50 Multicolor", "CMV": 9.20, "Preco_Venda": 24.90, "Categoria": "Baixo", "Coleta_Unit": 0.25, "Vol_m3_Unit": 0.0111, "Venda_Dia": 1.5, "Estoque_Full": 10, "Em_Transito": 0},
    {"SKU": "DOSADOR-01", "Nome": "Pisseta Frasco Dosador 150ml", "CMV": 7.50, "Preco_Venda": 19.90, "Categoria": "Baixo", "Coleta_Unit": 0.75, "Vol_m3_Unit": 0.0168, "Venda_Dia": 0.4, "Estoque_Full": 8, "Em_Transito": 0},
    {"SKU": "KITBUFFER60R", "Nome": "Kit 60 Mini Lixas Buffer Rosa", "CMV": 11.00, "Preco_Venda": 28.90, "Categoria": "Baixo", "Coleta_Unit": 0.45, "Vol_m3_Unit": 0.0804, "Venda_Dia": 0.2, "Estoque_Full": 25, "Em_Transito": 0},
    {"SKU": "KITBUFFER100V", "Nome": "Kit 100 Mini Lixas Buffer Violeta", "CMV": 16.00, "Preco_Venda": 39.90, "Categoria": "Baixo", "Coleta_Unit": 0.48, "Vol_m3_Unit": 0.0323, "Venda_Dia": 0.8, "Estoque_Full": 6, "Em_Transito": 0},
    {"SKU": "KITBUFFER60R2", "Nome": "60 Mini Lixas Buffer Polidora", "CMV": 11.20, "Preco_Venda": 29.90, "Categoria": "Baixo", "Coleta_Unit": 0.52, "Vol_m3_Unit": 0.0943, "Venda_Dia": 0.6, "Estoque_Full": 10, "Em_Transito": 0},
    {"SKU": "PREMIUM-59", "Nome": "Kit Buffer Premium / Dosador Premium", "CMV": 20.00, "Preco_Venda": 59.90, "Categoria": "Alto", "Coleta_Unit": 0.45, "Vol_m3_Unit": 0.0500, "Venda_Dia": 0.8, "Estoque_Full": 8, "Em_Transito": 0},
]

# ---------------------------------------------------------------------------
# ESTADO INICIAL (prefixado para evitar colisões)
# ---------------------------------------------------------------------------
DEFAULTS_STATE = {
    "hub_df_skus": pd.DataFrame(DEFAULT_SKUS),
    "full_coleta_media": 0.43,
    "full_arm_dia": 0.015,
    "full_prep_extra": 0.15,
    "full_prep_ativo": True,
    "full_custo_aplicado": 0.55,
    "full_sku_aplicado": "KITBUFFER50R",
    "rota_ativa": "Calc — Precificação Individual",
    # Histórico de simulações individuais
    "calc_historico": [],
    # Campos livres da Precificação Individual
    "ind_nome": "",
    "ind_sku": "",
    "ind_custo": 0.0,
    "ind_emb": 0.0,
    "ind_imposto": 4.0,
    "ind_adicional_imp": 5.0,
    "ind_margem_obj": 20.0,
    "ind_usar_full": False,
    "ind_custo_full_manual": 0.55,
    # Configurações globais por canal
    "cfg_imposto": 4.0,
    "cfg_adicional_imp": 5.0,
    # Mercado Livre
    "cfg_ml_premium": 17.0,
    "cfg_ml_classico": 12.0,
    "cfg_ml_taxa_fixa": 6.50,
    "cfg_ml_frete_vendedor": 0.0,
    "cfg_ml_ads": 10.70,
    "cfg_ml_desconto": 0.0,
    "cfg_ml_afiliados": 0.0,
    # Shopee
    "cfg_sh_comissao": 20.0,
    "cfg_sh_antecipa": 0.0,
    "cfg_sh_devolucao": True,
    "cfg_sh_eventos": False,
    "cfg_sh_taxa_fixa": 4.49,
    "cfg_sh_ads": 6.80,
    "cfg_sh_desconto": 0.0,
    "cfg_sh_afiliados": 0.0,
    # TikTok Shop
    "cfg_tt_override": False,
    "cfg_tt_comissao_manual": 10.0,
    "cfg_tt_fixa_manual": 4.0,
    "cfg_tt_frete_manual": 6.0,
    "cfg_tt_ads": 0.0,
    "cfg_tt_desconto": 0.0,
    "cfg_tt_afiliados": 0.0,
    # Amazon
    "cfg_amz_categoria": "Saúde e cuidados pessoais — 12%",
    "cfg_amz_comissao": 12.0,
    "cfg_amz_modalidade": "DBA — Delivery by Amazon",
    "cfg_amz_regiao": "Sul / Sudeste (exceto SP Capital)",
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


def imposto_efetivo(imp_pct, add_pct):
    return imp_pct * (1.0 + add_pct / 100.0)


def calcular_preco_alvo(custo_total, taxa_fixa_total, pct_total, margem_obj_pct):
    """Resolve P = (custo_total + taxa_fixa_total) / (1 - (pct_total + margem_obj_pct)/100)."""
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
        "preco": preco,
        "lucro": lucro,
        "margem": margem,
        "imp_val": imp_val,
        "com_val": com_val,
        "extra_val": extra_val,
        "taxa_fixa": taxa_fixa,
    }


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
            qtd_rec, status, pill = 0, "NÃO ENVIAR (Estoque alto / Risco)", "st-nao"
        else:
            if usar_multiplo and multiplo > 1 and bruto > 0:
                qtd_rec = int(math.ceil(bruto / multiplo) * multiplo)
            else:
                qtd_rec = int(round(bruto))

            if cobertura_dias <= 5 and qtd_rec > 0:
                status, pill = "REABASTECER URGENTE", "st-urgente"
            elif venda_dia < 0.6 and qtd_rec > 0:
                status, pill = "ENVIAR LOTE REDUZIDO", "st-reduzido"
            elif qtd_rec > 0:
                status, pill = "REABASTECER", "st-reabastecer"
            else:
                status, pill = "NÃO ENVIAR", "st-nao"

        giro_est = min(dias_alvo, 60) if cobertura_dias < 60 else min(cobertura_dias, 120)
        custo_full_est = coleta + (arm_dia * giro_est) + prep_extra
        vol_envio = qtd_rec * float(r["Vol_m3_Unit"])

        linhas.append({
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
        })
    return pd.DataFrame(linhas)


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


# ---------------------------------------------------------------------------
# SIDEBAR — MENUS EXPANSÍVEIS + ATALHO EXTERNO PARA ADS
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
        for op in [
            "Calc — Precificação Individual",
            "Calc — Tabela em Massa",
            "Calc — Histórico / Planilha",
        ]:
            if st.button(op.replace("Calc — ", ""), key=f"btn_{op}", use_container_width=True):
                st.session_state["rota_ativa"] = op

    with st.expander("📦 Simulador FULL", expanded=True):
        for op in [
            "FULL — Importar Relatório .xlsx",
            "FULL — Recomendação de Envio",
            "FULL — Prep Center / Custos Extras",
            "FULL — Profit Center",
        ]:
            if st.button(op.replace("FULL — ", ""), key=f"btn_{op}", use_container_width=True):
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
if rota == "Dashboard Geral":
    st.title("Dashboard Geral — Operação FULL & Precificação")
    df = st.session_state["hub_df_skus"]
    c1, c2, c3, c4 = st.columns(4)
    render_kpi(c1, "SKUs na Base FULL", f"{len(df)}", "Usada no Simulador e Massa", "Ativo")
    render_kpi(c2, "Custo Médio de Coleta", f"R$ {st.session_state['full_coleta_media']:.2f}", "Por unidade enviada")
    render_kpi(c3, "Armazenagem Média", f"R$ {st.session_state['full_arm_dia']:.3f}", "/ unid / dia (Tamanho Médio)")
    render_kpi(c4, "Simulações Salvas", f"{len(st.session_state['calc_historico'])}", "Na Precificação Individual")

    st.subheader("Base de SKUs FULL (editável)")
    editado = st.data_editor(df, num_rows="dynamic", use_container_width=True, key="editor_mestre_dash")
    if st.button("💾 Salvar alterações na Base FULL", type="primary"):
        st.session_state["hub_df_skus"] = editado
        st.success("Base FULL atualizada na sessão.")

elif rota == "Calc — Precificação Individual":
    st.title("Precificação Individual")
    st.caption("Preencha livremente o produto, ajuste as regras por canal e compare os resultados finais.")

    # --- 1. Identificação e Custos Globais ---
    st.markdown('<div class="panel-box">', unsafe_allow_html=True)
    st.subheader("🏷️ Identificação e Custos Globais")
    ci1, ci2 = st.columns([3, 1])
    with ci1:
        nome_prod = st.text_input("Nome do Produto *", value=st.session_state["ind_nome"], placeholder="Ex: Camiseta Básica Algodão", key="inp_ind_nome")
    with ci2:
        sku_prod = st.text_input("SKU / Ref.", value=st.session_state["ind_sku"], placeholder="Ex: CAM-AL-01", key="inp_ind_sku")

    cc1, cc2, cc3, cc4, cc5 = st.columns(5)
    with cc1:
        custo_prod = st.number_input("Custo Produto (R$) *", min_value=0.0, value=float(st.session_state["ind_custo"]), step=0.10, format="%.2f", key="inp_ind_custo")
    with cc2:
        embalagem = st.number_input("Embalagem / Unid. (R$)", min_value=0.0, value=float(st.session_state["ind_emb"]), step=0.10, format="%.2f", key="inp_ind_emb")
    with cc3:
        imp_pct = st.number_input("Imposto (%)", min_value=0.0, max_value=30.0, value=float(st.session_state["ind_imposto"]), step=0.10, format="%.2f", key="inp_ind_imp")
    with cc4:
        add_imp_pct = st.number_input("Adicional base imposto (%)", min_value=0.0, max_value=50.0, value=float(st.session_state["ind_adicional_imp"]), step=0.50, format="%.2f", key="inp_ind_add_imp")
    with cc5:
        margem_obj = st.number_input("Margem Objetivo (%)", min_value=0.0, max_value=80.0, value=float(st.session_state["ind_margem_obj"]), step=0.5, format="%.1f", key="inp_ind_margem")

    custo_base = custo_prod + embalagem
    imp_ef = imposto_efetivo(imp_pct, add_imp_pct)
    st.caption(f"Custo unitário (produto + embalagem): **R$ {custo_base:.2f}** | Imposto efetivo: **{imp_ef:.2f}%** ({imp_pct:.1f}% × (1 + {add_imp_pct:.1f}% de base adicional)).")
    st.markdown("</div>", unsafe_allow_html=True)

    # --- 2. Regras dos Marketplaces (2x2) ---
    with st.expander("⚙️ Regras dos marketplaces", expanded=True):
        r1c1, r1c2 = st.columns(2)
        with r1c1:
            st.markdown('<div class="panel-box">', unsafe_allow_html=True)
            st.subheader("🤝 Regras Mercado Livre")
            m1, m2 = st.columns(2)
            with m1:
                ml_prem = st.number_input("COMISSÃO PREMIUM %", 0.0, 40.0, float(st.session_state["cfg_ml_premium"]), 0.5, key="ind_ml_prem")
                ml_fixa = st.number_input("Taxa Fixa (< R$ 79)", 0.0, 30.0, float(st.session_state["cfg_ml_taxa_fixa"]), 0.10, key="ind_ml_fixa")
            with m2:
                ml_clas = st.number_input("COMISSÃO CLÁSSICO %", 0.0, 40.0, float(st.session_state["cfg_ml_classico"]), 0.5, key="ind_ml_clas")
                ml_frete = st.number_input("Frete Vendedor (R$)", 0.0, 100.0, float(st.session_state["cfg_ml_frete_vendedor"]), 0.50, key="ind_ml_frete")

            st.divider()
            st.markdown("**⚡ Operação Mercado Envios FULL**")
            usar_full = st.toggle("Incluir custos do FULL (Transporte + Custos Mensais)", value=bool(st.session_state["ind_usar_full"]), key="ind_toggle_full")
            custo_full_ativo = 0.0
            if usar_full:
                custo_full_ativo = st.number_input(
                    "Custo FULL por unidade (R$)",
                    min_value=0.0,
                    value=float(st.session_state["full_custo_aplicado"]),
                    step=0.05,
                    key="ind_custo_full_val",
                )
                st.caption(f"Puxado do Simulador FULL (ref.: {st.session_state['full_sku_aplicado']})")

            st.divider()
            ml_ads = st.slider("Custo Marketing / Ads (%) — ML", 0.0, 40.0, float(st.session_state["cfg_ml_ads"]), 0.1, key="ind_ml_ads")
            roas_ml = (100.0 / ml_ads) if ml_ads > 0 else 0.0
            st.markdown(f'<span class="badge-roas">🔥 ROAS {roas_ml:.1f}</span>', unsafe_allow_html=True)
            ma1, ma2 = st.columns(2)
            with ma1:
                ml_desc = st.number_input("Desconto (%) ML", 0.0, 50.0, float(st.session_state["cfg_ml_desconto"]), 0.5, key="ind_ml_desc")
            with ma2:
                ml_afil = st.number_input("Afiliados (%) ML", 0.0, 30.0, float(st.session_state["cfg_ml_afiliados"]), 0.5, key="ind_ml_afil")
            st.markdown("</div>", unsafe_allow_html=True)

        with r1c2:
            st.markdown('<div class="panel-box">', unsafe_allow_html=True)
            st.subheader("🛍️ Regras Shopee")
            s1, s2 = st.columns(2)
            with s1:
                sh_com = st.number_input("Comissão Shopee (%)", 0.0, 40.0, float(st.session_state["cfg_sh_comissao"]), 0.5, key="ind_sh_com")
            with s2:
                sh_ant = st.number_input("Shopee Antecipa (%)", 0.0, 15.0, float(st.session_state["cfg_sh_antecipa"]), 0.5, key="ind_sh_ant")
            sh_dev = st.checkbox("Devolução Fácil (R$ 0,49)", value=bool(st.session_state["cfg_sh_devolucao"]), key="ind_sh_dev")
            sh_evt = st.checkbox("Eventos Oficiais (+2.5%)", value=bool(st.session_state["cfg_sh_eventos"]), key="ind_sh_evt")
            sh_fixa = st.number_input("Taxa Fixa por Item (R$) — Shopee", 0.0, 30.0, float(st.session_state["cfg_sh_taxa_fixa"]), 0.10, key="ind_sh_fixa")
            st.divider()
            sh_ads = st.slider("Custo Marketing / Ads (%) — Shopee", 0.0, 40.0, float(st.session_state["cfg_sh_ads"]), 0.1, key="ind_sh_ads")
            roas_sh = (100.0 / sh_ads) if sh_ads > 0 else 0.0
            st.markdown(f'<span class="badge-roas">🔥 ROAS {roas_sh:.1f}</span>', unsafe_allow_html=True)
            sa1, sa2 = st.columns(2)
            with sa1:
                sh_desc = st.number_input("Desconto (%) Shopee", 0.0, 50.0, float(st.session_state["cfg_sh_desconto"]), 0.5, key="ind_sh_desc")
            with sa2:
                sh_afil = st.number_input("Afiliados (%) Shopee", 0.0, 30.0, float(st.session_state["cfg_sh_afiliados"]), 0.5, key="ind_sh_afil")
            st.markdown("</div>", unsafe_allow_html=True)

        r2c1, r2c2 = st.columns(2)
        with r2c1:
            st.markdown('<div class="panel-box">', unsafe_allow_html=True)
            st.subheader("🎵 Regras TikTok Shop")
            st.info("Taxas automáticas por preço:\n- < R$ 50: comissão **10%** + item **R$ 4,00**\n- ≥ R$ 50: comissão **6%** + item **R$ 6,00**\n- Frete (envio): **6%** sobre o preço")
            tt_override = st.checkbox("Sobrescrever taxas TikTok manualmente", value=bool(st.session_state["cfg_tt_override"]), key="ind_tt_ov")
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
            st.divider()
            tt_ads = st.slider("Custo Marketing / Ads (%) — TikTok", 0.0, 40.0, float(st.session_state["cfg_tt_ads"]), 0.1, key="ind_tt_ads")
            ta1, ta2 = st.columns(2)
            with ta1:
                tt_desc = st.number_input("Desconto (%) TikTok", 0.0, 50.0, float(st.session_state["cfg_tt_desconto"]), 0.5, key="ind_tt_desc")
            with ta2:
                tt_afil = st.number_input("Afiliados (%) TikTok", 0.0, 30.0, float(st.session_state["cfg_tt_afiliados"]), 0.5, key="ind_tt_afil")
            st.markdown("</div>", unsafe_allow_html=True)

        with r2c2:
            st.markdown('<div class="panel-box">', unsafe_allow_html=True)
            st.subheader("📦 Regras Amazon")
            amz_cat = st.selectbox(
                "Categoria",
                ["Saúde e cuidados pessoais — 12%", "Beleza — 13%", "Casa e cozinha — 15%", "Eletrônicos — 10%"],
                index=0,
                key="ind_amz_cat",
            )
            amz_com_val = float(amz_cat.split("—")[-1].replace("%", "").strip())
            amz_mod = st.selectbox("Modalidade logística", ["DBA — Delivery by Amazon", "FBA", "Envio próprio"], index=0, key="ind_amz_mod")
            amz_reg = st.selectbox("Região de origem do envio", ["Sul / Sudeste (exceto SP Capital)", "SP Capital", "Norte / Nordeste / CO"], index=0, key="ind_amz_reg")
            amz_envio = st.number_input("Tarifa de Envio Amazon (R$)", 0.0, 60.0, float(st.session_state["cfg_amz_tarifa_envio"]), 0.10, key="ind_amz_env")
            amz_mv = st.checkbox("Amazon Mais Vantagens (2,5%)", value=bool(st.session_state["cfg_amz_mais_vantagens"]), key="ind_amz_mv")
            amz_vp = st.checkbox("Amazon Vantagens — parcelamento ou Pix (1,5%)", value=bool(st.session_state["cfg_amz_vantagens_pix"]), key="ind_amz_vp")
            st.divider()
            amz_ads = st.slider("Custo Marketing / Ads (%) — Amazon", 0.0, 40.0, float(st.session_state["cfg_amz_ads"]), 0.1, key="ind_amz_ads")
            roas_amz = (100.0 / amz_ads) if amz_ads > 0 else 0.0
            st.markdown(f'<span class="badge-roas">🔥 ROAS {roas_amz:.1f}</span>', unsafe_allow_html=True)
            amz_desc = st.number_input("Desconto (%) Amazon", 0.0, 50.0, float(st.session_state["cfg_amz_desconto"]), 0.5, key="ind_amz_desc")
            st.markdown("</div>", unsafe_allow_html=True)

    # --- 3. Cálculo por canal ---
    c_full_ml = custo_full_ativo if usar_full else 0.0
    ml_extras = ml_ads + ml_desc + ml_afil
    sh_extras = sh_ant + (2.5 if sh_evt else 0.0) + sh_ads + sh_desc + sh_afil
    sh_fixa_tot = sh_fixa + (0.49 if sh_dev else 0.0)
    tt_extras = tt_ads + tt_desc + tt_afil
    amz_extras = (2.5 if amz_mv else 0.0) + (1.5 if amz_vp else 0.0) + amz_ads + amz_desc

    # Preço automático TikTok respeitando faixa < 50 vs >= 50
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
        "ML Premium": (
            calcular_preco_alvo(custo_base + c_full_ml, ml_fixa + ml_frete, imp_ef + ml_prem + ml_extras, margem_obj),
            c_full_ml, ml_prem, ml_fixa + ml_frete, ml_extras,
        ),
        "ML Clássico": (
            calcular_preco_alvo(custo_base + c_full_ml, ml_fixa + ml_frete, imp_ef + ml_clas + ml_extras, margem_obj),
            c_full_ml, ml_clas, ml_fixa + ml_frete, ml_extras,
        ),
        "Shopee": (
            calcular_preco_alvo(custo_base, sh_fixa_tot, imp_ef + sh_com + sh_extras, margem_obj),
            0.0, sh_com, sh_fixa_tot, sh_extras,
        ),
        "TikTok Shop": (
            p_tt_auto,
            0.0, tt_com_use, tt_fix_use, tt_frt_use + tt_extras,
        ),
        "Amazon": (
            calcular_preco_alvo(custo_base, amz_envio, imp_ef + amz_com_val + amz_extras, margem_obj),
            0.0, amz_com_val, amz_envio, amz_extras,
        ),
    }

    # --- 4. Resultados Finais (Cards) ---
    st.subheader("📊 Resultados Finais")
    st.caption("Compare lucro líquido unitário e margem em cada canal ou digite em **Editar Preço Final**.")
    todos_canais = list(canais_calc.keys())
    selecionados = st.multiselect("COMPARAR CANAIS:", todos_canais, default=todos_canais)

    resultados_render = {}
    cols = st.columns(3)
    for idx, nome_canal in enumerate(selecionados):
        p_auto, c_full_c, com_c, fixa_c, ext_c = canais_calc[nome_canal]
        with cols[idx % 3]:
            st.markdown('<div class="result-card">', unsafe_allow_html=True)
            st.markdown(f'<span class="canal-tag">{nome_canal}</span>', unsafe_allow_html=True)
            st.caption("Preço Calculado pela Margem")
            st.markdown(f"### R$ {p_auto:.2f}")
            p_edit = st.number_input("Editar Preço Final (0 = auto)", min_value=0.0, value=0.0, step=0.50, key=f"edit_{nome_canal}")
            preco_final = p_edit if p_edit > 0 else p_auto
            m = calcular_metricas_canal(preco_final, custo_base, c_full_c, imp_ef, com_c, fixa_c, ext_c)
            resultados_render[nome_canal] = m

            cor_lucro = "#DCFCE7;color:#166534" if m["lucro"] >= 0 else "#FEE2E2;color:#991B1B"
            st.markdown(
                f"""
                <div style="margin:6px 0 10px 0;">
                    <span style="background:{cor_lucro};padding:3px 8px;border-radius:6px;font-size:0.78rem;font-weight:700;">
                        Lucro: R$ {m['lucro']:.2f}
                    </span>
                    <span style="background:#FFEDD5;color:#9A3412;padding:3px 8px;border-radius:6px;font-size:0.78rem;font-weight:700;margin-left:6px;">
                        % Margem: {m['margem']:.1f}%
                    </span>
                </div>
                <hr style="margin:8px 0;border:none;border-top:1px solid #E2E8F0;">
                <div style="font-size:0.82rem;color:#334155;line-height:1.7;">
                    <div style="display:flex;justify-content:space-between;"><span>Custo do Produto</span><strong>R$ {custo_base:.2f}</strong></div>
                    <div style="display:flex;justify-content:space-between;"><span>Custo FULL</span><strong>R$ {c_full_c:.2f}</strong></div>
                    <div style="display:flex;justify-content:space-between;"><span>Imposto ({imp_ef:.1f}%)</span><strong>R$ {m['imp_val']:.2f}</strong></div>
                    <div style="display:flex;justify-content:space-between;"><span>Comissão Marketplace</span><strong>R$ {m['com_val']:.2f}</strong></div>
                    <div style="display:flex;justify-content:space-between;"><span>Taxas Fixas / Frete</span><strong>R$ {m['taxa_fixa']:.2f}</strong></div>
                </div>
                """,
                unsafe_allow_html=True,
            )
            st.markdown("</div>", unsafe_allow_html=True)

    # --- 5. Salvar / Nova Simulação ---
    b1, b2 = st.columns(2)
    with b1:
        if st.button("💾 Salvar Simulação", type="primary", use_container_width=True):
            if not nome_prod.strip():
                st.warning("Informe ao menos o **Nome do Produto** para salvar.")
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
                    "shopee": round(resultados_render.get("Shopee", {"preco": canais_calc["Shopee"][0]})["preco"], 2),
                    "tiktok": round(resultados_render.get("TikTok Shop", {"preco": canais_calc["TikTok Shop"][0]})["preco"], 2),
                    "amazon": round(resultados_render.get("Amazon", {"preco": canais_calc["Amazon"][0]})["preco"], 2),
                    "margem_obj": round(margem_obj, 1),
                }
                st.session_state["calc_historico"].insert(0, item)
                st.success(f"Simulação '{item['produto']}' salva no Histórico!")
    with b2:
        if st.button("➕ Nova Simulação", use_container_width=True):
            st.session_state["ind_nome"] = ""
            st.session_state["ind_sku"] = ""
            st.session_state["ind_custo"] = 0.0
            st.session_state["ind_emb"] = 0.0
            st.rerun()

    # --- 6. Histórico ---
    st.markdown('<div class="panel-box">', unsafe_allow_html=True)
    hist = st.session_state["calc_historico"]
    h1, h2, h3 = st.columns([2, 2, 1])
    with h1:
        st.subheader(f"🕒 Histórico ({len(hist)})")
    with h2:
        busca = st.text_input("Pesquisar produto ou SKU...", label_visibility="collapsed", placeholder="🔍 Pesquisar produto ou SKU...")
    with h3:
        ordem = st.selectbox("Ordenar", ["Mais recentes", "Mais antigos", "Maior custo"], label_visibility="collapsed")

    if hist:
        filtrados = [x for x in hist if busca.lower() in x["produto"].lower() or busca.lower() in x["sku"].lower()]
        if ordem == "Mais antigos":
            filtrados = list(reversed(filtrados))
        elif ordem == "Maior custo":
            filtrados = sorted(filtrados, key=lambda x: x["custo"], reverse=True)

        for x in filtrados:
            cols_h = st.columns([2.2, 1.0, 1.1, 1.1, 1.1, 1.1, 0.8])
            badge_f = '<span class="badge-full">FULL</span>' if x["usou_full"] else ""
            cols_h[0].markdown(f"**{x['produto']}** {badge_f}<br><small style='color:#64748B;'>SKU: {x['sku']} — {x['data']}</small>", unsafe_allow_html=True)
            cols_h[1].markdown(f"<small style='color:#64748B;'>CUSTO</small><br>R$ {x['custo']:.2f}", unsafe_allow_html=True)
            cols_h[2].markdown(f"<small style='color:#64748B;'>ML PREMIUM</small><br><strong style='color:#16A34A;'>R$ {x['ml_premium']:.2f}</strong><br><small>Margem {x['margem_obj']:.1f}%</small>", unsafe_allow_html=True)
            cols_h[3].markdown(f"<small style='color:#64748B;'>SHOPEE</small><br><strong style='color:#EA580C;'>R$ {x['shopee']:.2f}</strong><br><small>Margem {x['margem_obj']:.1f}%</small>", unsafe_allow_html=True)
            cols_h[4].markdown(f"<small style='color:#64748B;'>TIKTOK</small><br><strong style='color:#DB2777;'>R$ {x['tiktok']:.2f}</strong><br><small>Margem {x['margem_obj']:.1f}%</small>", unsafe_allow_html=True)
            cols_h[5].markdown(f"<small style='color:#64748B;'>AMAZON</small><br><strong style='color:#2563EB;'>R$ {x['amazon']:.2f}</strong><br><small>Margem {x['margem_obj']:.1f}%</small>", unsafe_allow_html=True)
            with cols_h[6]:
                if st.button("🗑️", key=f"del_{x['id']}", help="Excluir"):
                    st.session_state["calc_historico"] = [i for i in st.session_state["calc_historico"] if i["id"] != x["id"]]
                    st.rerun()
            st.divider()
    else:
        st.caption("Nenhuma simulação salva ainda.")
    st.markdown("</div>", unsafe_allow_html=True)

elif rota == "Calc — Tabela em Massa":
    st.title("Calculadora de Preços — Importação em Massa")
    st.caption("Suba uma planilha `.xlsx` ou `.csv` com colunas `SKU`, `Nome`, `Custo` (ou `CMV`) e `Embalagem` (opcional).")

    up_massa = st.file_uploader("Subir planilha de produtos (.xlsx ou .csv)", type=["xlsx", "csv"])
    if up_massa is not None:
        try:
            df_in = pd.read_csv(up_massa) if up_massa.name.lower().endswith(".csv") else pd.read_excel(up_massa)
            df_in.columns = [c.strip() for c in df_in.columns]
            col_custo = "CMV" if "CMV" in df_in.columns else ("Custo" if "Custo" in df_in.columns else None)
            if col_custo is None:
                st.error("A planilha precisa ter uma coluna chamada `CMV` ou `Custo`.")
            else:
                imp_ef = imposto_efetivo(st.session_state["cfg_imposto"], st.session_state["cfg_adicional_imp"])
                base_full = st.session_state["hub_df_skus"].set_index("SKU")["Coleta_Unit"].to_dict()
                arm_30 = st.session_state["full_arm_dia"] * 30
                prep_val = st.session_state["full_prep_extra"] if st.session_state["full_prep_ativo"] else 0.0

                out = []
                for _, r in df_in.iterrows():
                    sku = str(r.get("SKU", "")).strip()
                    nome = str(r.get("Nome", sku))
                    cmv = parse_ptbr_float(r.get(col_custo, 0.0))
                    emb = parse_ptbr_float(r.get("Embalagem", 0.0))
                    c_base = cmv + emb
                    c_full = (base_full.get(sku, st.session_state["full_coleta_media"]) + arm_30 + prep_val) if sku else 0.0
                    p_ml_prem = calcular_preco_alvo(c_base + c_full, st.session_state["cfg_ml_taxa_fixa"], imp_ef + st.session_state["cfg_ml_premium"], 20.0)
                    p_ml_clas = calcular_preco_alvo(c_base + c_full, st.session_state["cfg_ml_taxa_fixa"], imp_ef + st.session_state["cfg_ml_classico"], 20.0)
                    p_sh = calcular_preco_alvo(c_base, st.session_state["cfg_sh_taxa_fixa"], imp_ef + st.session_state["cfg_sh_comissao"], 20.0)
                    out.append({
                        "SKU": sku, "Nome": nome, "Custo Base": round(c_base, 2), "Custo FULL 30d": round(c_full, 2),
                        "ML Premium (20%)": round(p_ml_prem, 2), "ML Clássico (20%)": round(p_ml_clas, 2), "Shopee (20%)": round(p_sh, 2),
                    })
                df_out = pd.DataFrame(out)
                st.dataframe(df_out, use_container_width=True)
                st.download_button("📥 Exportar CSV Calculado", df_out.to_csv(index=False).encode("utf-8-sig"), "precificacao_massa.csv", "text/csv")
        except Exception as e:
            st.error(f"Erro ao processar planilha: {e}")

elif rota == "Calc — Histórico / Planilha":
    st.title("Histórico Geral / Planilha")
    if st.session_state["calc_historico"]:
        df_h = pd.DataFrame(st.session_state["calc_historico"])
        st.dataframe(df_h, use_container_width=True)
        st.download_button("📥 Exportar Histórico CSV", df_h.to_csv(index=False).encode("utf-8-sig"), "historico_simulacoes.csv", "text/csv")
    else:
        st.info("Salve simulações na **Precificação Individual** para visualizá-las e exportá-las aqui.")

elif rota == "FULL — Importar Relatório .xlsx":
    st.title("Importar Relatório Mercado Livre FULL (.xlsx)")
    up = st.file_uploader("Selecione o arquivo Excel do Mercado Livre Full", type=["xlsx"])
    if up is not None:
        try:
            arm_dia, coleta_media, n_skus = ler_relatorio_ml(up)
            st.success(f"Importado! Armazenagem: R$ {arm_dia:.3f}/unid/dia | Coleta média: R$ {coleta_media:.2f}/unid | SKUs: {n_skus}")
        except Exception as e:
            st.error(f"Erro ao ler planilha: {e}")
    st.dataframe(st.session_state["hub_df_skus"], use_container_width=True)

elif rota == "FULL — Recomendação de Envio":
    st.title("Calculadora & Simulador Mercado Livre FULL")
    df = st.session_state["hub_df_skus"]
    c1, c2, c3, c4 = st.columns(4)
    custo_30d = st.session_state["full_coleta_media"] + (st.session_state["full_arm_dia"] * 30)
    render_kpi(c1, "Custo Médio de Coleta", f"R$ {st.session_state['full_coleta_media']:.2f} / unid", "Histórico do relatório", "Base Full")
    render_kpi(c2, "Armazenagem Média", f"R$ {st.session_state['full_arm_dia']:.3f} / unid/dia", f"~R$ {st.session_state['full_arm_dia']*30:.2f}/mês")
    render_kpi(c3, "Custo Full Recomendado", f"R$ {custo_30d:.2f} / unid", "Giro ótimo (30 dias)")

    col_esq, col_dir = st.columns(2)
    with col_esq:
        st.markdown('<div class="panel-box">', unsafe_allow_html=True)
        st.subheader("Configuração do Lote & Custos")
        dias_alvo = st.slider("Dias de Cobertura Alvo", 5, 60, 30, 5)
        dias_seg = st.slider("Margem de Segurança (dias)", 0, 20, 7, 1)
        prep_ativo = st.toggle("Prep Center / Custos Extras", value=st.session_state["full_prep_ativo"])
        st.session_state["full_prep_ativo"] = prep_ativo
        prep_extra = st.number_input("Custo Prep Center (R$/unid)", 0.0, 10.0, float(st.session_state["full_prep_extra"]), 0.05, disabled=not prep_ativo)
        st.session_state["full_prep_extra"] = prep_extra
        prep_val = prep_extra if prep_ativo else 0.0
        usar_mult = st.toggle("Múltiplos de Embalagem (Caixas de 10)", value=True)
        st.markdown("</div>", unsafe_allow_html=True)

    df_rec = calcular_recomendacoes(df, dias_alvo, dias_seg, usar_mult, 10 if usar_mult else 1, prep_val)
    total_unid = int(df_rec["Qtd_Recomendada"].sum())
    total_vol = float(df_rec["Vol_Total_m3"].sum())
    total_custo = float(df_rec["Custo_Total_Lote"].sum())
    skus_enviar = int((df_rec["Qtd_Recomendada"] > 0).sum())
    render_kpi(c4, "Volume Total do Envio", f"{total_unid} Unidades", f"Total: {total_vol:.2f} m³ — {skus_enviar} SKUs")

    with col_dir:
        st.markdown('<div class="panel-box">', unsafe_allow_html=True)
        st.subheader("Estratégia de Subsídio Cruzado")
        sub_ativo = st.toggle("Ativar Subsídio Cruzado", value=True)
        skus_baixo = df[df["Categoria"] == "Baixo"]["SKU"].tolist() or df["SKU"].tolist()
        skus_alto = df[df["Categoria"] == "Alto"]["SKU"].tolist() or df["SKU"].tolist()
        sku_baixo = st.selectbox("Ticket Baixo", skus_baixo, index=0)
        sku_alto = st.selectbox("Ticket Alto (Âncora)", skus_alto, index=0)
        proporcao = st.slider("Vendas Ticket Baixo por 1 Ticket Alto", 1, 15, 5, 1)
        r_baixo = df[df["SKU"] == sku_baixo].iloc[0]
        r_alto = df[df["SKU"] == sku_alto].iloc[0]
        base_b = float(r_baixo["Coleta_Unit"]) + (st.session_state["full_arm_dia"] * dias_alvo) + prep_val
        base_a = float(r_alto["Coleta_Unit"]) + (st.session_state["full_arm_dia"] * min(dias_alvo * 1.5, 60)) + prep_val
        transf = st.slider("Transferência p/ 1 Ticket Alto (R$)", 0.0, 4.0, 1.75 if sub_ativo else 0.0, 0.05, disabled=not sub_ativo)
        final_b = max(0.30, base_b - (transf / proporcao)) if sub_ativo else base_b
        final_a = base_a + transf if sub_ativo else base_a
        st.info(f"Baixo ({sku_baixo}): **R$ {final_b:.2f}** | Alto ({sku_alto}): **R$ {final_a:.2f}**")
        if st.button(f"✨ Aplicar R$ {final_b:.2f} na Precificação Individual", use_container_width=True, type="primary"):
            st.session_state["full_custo_aplicado"] = round(final_b, 2)
            st.session_state["full_sku_aplicado"] = sku_baixo
            st.success(f"Custo R$ {final_b:.2f} salvo! Ative o toggle FULL na Precificação Individual.")
        st.markdown("</div>", unsafe_allow_html=True)

    st.dataframe(df_rec[["SKU", "Venda_Dia", "Estoque_Full", "Cobertura_Dias", "Qtd_Recomendada", "Custo_Full_Est", "Status"]], use_container_width=True)
    st.markdown(f'<div class="footer-bar">Resumo: {skus_enviar} SKUs | {total_unid} unidades | Custo estimado: R$ {total_custo:.2f}</div>', unsafe_allow_html=True)

elif rota == "FULL — Prep Center / Custos Extras":
    st.title("Prep Center / Custos Extras")
    st.session_state["full_prep_ativo"] = st.toggle("Ativar Prep Center nos cálculos FULL", value=st.session_state["full_prep_ativo"])
    c1, c2, c3 = st.columns(3)
    with c1:
        caixa = st.number_input("Caixa / Fita / Embalagem (R$/envio)", 0.0, value=12.0, step=1.0)
    with c2:
        frete_cd = st.number_input("Frete até o CD (R$/envio)", 0.0, value=15.0, step=1.0)
    with c3:
        qtd_lote = st.number_input("Unidades no lote", 1, value=185, step=5)
    prep_u = (caixa + frete_cd) / qtd_lote
    st.metric("Custo Extra Diluído / Unidade", f"R$ {prep_u:.2f}")
    if st.button("Salvar custo extra padrão", type="primary"):
        st.session_state["full_prep_extra"] = round(prep_u, 2)
        st.success(f"Salvo: R$ {prep_u:.2f}/unid.")

elif rota == "FULL — Profit Center":
    st.title("Profit Center — Margem Líquida Pós-FULL")
    df = st.session_state["hub_df_skus"].copy()
    prep_val = st.session_state["full_prep_extra"] if st.session_state["full_prep_ativo"] else 0.0
    imp_ef = imposto_efetivo(st.session_state["cfg_imposto"], st.session_state["cfg_adicional_imp"])
    rows = []
    for _, r in df.iterrows():
        c_full = float(r["Coleta_Unit"]) + (st.session_state["full_arm_dia"] * 30) + prep_val
        m = calcular_metricas_canal(
            float(r["Preco_Venda"]), float(r["CMV"]), c_full, imp_ef,
            st.session_state["cfg_ml_premium"], st.session_state["cfg_ml_taxa_fixa"],
        )
        rows.append({
            "SKU": r["SKU"], "CMV (R$)": round(float(r["CMV"]), 2), "Full 30d (R$)": round(c_full, 2),
            "Preço Venda (R$)": round(float(r["Preco_Venda"]), 2), "Lucro Líq. (R$)": round(m["lucro"], 2),
            "Margem (%)": round(m["margem"], 1), "Lucro Mensal Est. (R$)": round(m["lucro"] * float(r["Venda_Dia"]) * 30, 2),
        })
    df_p = pd.DataFrame(rows)
    st.dataframe(df_p, use_container_width=True)
    st.metric("Lucro Mensal Consolidado Estimado", f"R$ {df_p['Lucro Mensal Est. (R$)'].sum():,.2f}")

elif rota == "Configurações":
    st.title("Configurações Globais por Canal")
    c1, c2 = st.columns(2)
    with c1:
        st.subheader("Imposto")
        st.session_state["cfg_imposto"] = st.number_input("Imposto (%)", 0.0, 30.0, float(st.session_state["cfg_imposto"]), 0.1)
        st.session_state["cfg_adicional_imp"] = st.number_input("Adicional base imposto (%)", 0.0, 50.0, float(st.session_state["cfg_adicional_imp"]), 0.5)
        st.subheader("Mercado Livre")
        st.session_state["cfg_ml_premium"] = st.number_input("Comissão Premium (%)", 0.0, 40.0, float(st.session_state["cfg_ml_premium"]), 0.5)
        st.session_state["cfg_ml_classico"] = st.number_input("Comissão Clássico (%)", 0.0, 40.0, float(st.session_state["cfg_ml_classico"]), 0.5)
        st.session_state["cfg_ml_taxa_fixa"] = st.number_input("Taxa Fixa ML (< R$ 79)", 0.0, 30.0, float(st.session_state["cfg_ml_taxa_fixa"]), 0.1)
        st.session_state["cfg_ml_frete_vendedor"] = st.number_input("Frete Vendedor ML (R$)", 0.0, 100.0, float(st.session_state["cfg_ml_frete_vendedor"]), 0.5)
    with c2:
        st.subheader("Shopee")
        st.session_state["cfg_sh_comissao"] = st.number_input("Comissão Shopee (%)", 0.0, 40.0, float(st.session_state["cfg_sh_comissao"]), 0.5)
        st.session_state["cfg_sh_taxa_fixa"] = st.number_input("Taxa Fixa Shopee (R$)", 0.0, 30.0, float(st.session_state["cfg_sh_taxa_fixa"]), 0.1)
        st.session_state["cfg_sh_devolucao"] = st.checkbox("Devolução Fácil (R$ 0,49)", value=bool(st.session_state["cfg_sh_devolucao"]))
        st.session_state["cfg_sh_eventos"] = st.checkbox("Eventos Oficiais (+2.5%)", value=bool(st.session_state["cfg_sh_eventos"]))
        st.subheader("TikTok Shop & Amazon")
        st.session_state["cfg_tt_override"] = st.checkbox("Sobrescrever taxas TikTok por padrão", value=bool(st.session_state["cfg_tt_override"]))
        st.session_state["cfg_amz_tarifa_envio"] = st.number_input("Tarifa de Envio Amazon (R$)", 0.0, 60.0, float(st.session_state["cfg_amz_tarifa_envio"]), 0.1)
    st.success("Configurações padrão atualizadas para todas as telas.")
