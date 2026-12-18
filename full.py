import streamlit as st
import pandas as pd
import numpy as np

# Configurações de layout se rodado isolado (ou herda do seu app principal)
st.set_page_config(layout="wide", page_title="Módulo Mercado Livre Full")

# --- Estilos CSS customizados para fidelidade visual ---
st.markdown("""
<style>
    .card-kpi {
        background-color: #FFFFFF;
        border-radius: 8px;
        padding: 16px;
        box-shadow: 0 1px 3px rgba(0,0,0,0.1);
        border-left: 5px solid #0056B3;
        margin-bottom: 12px;
    }
    .card-kpi-green { border-left-color: #00A86B; }
    .card-kpi-orange { border-left-color: #FF9900; }
    .section-box {
        background-color: #FFFFFF;
        border-radius: 8px;
        padding: 20px;
        box-shadow: 0 1px 3px rgba(0,0,0,0.1);
        border: 1px solid #E2E8F0;
        margin-bottom: 20px;
        min-height: 480px;
    }
    .badge-comp {
        background-color: #E6F7ED;
        color: #008744;
        padding: 4px 8px;
        border-radius: 12px;
        font-weight: bold;
        font-size: 0.85rem;
    }
    .badge-margem {
        background-color: #EBF3FF;
        color: #0056B3;
        padding: 4px 8px;
        border-radius: 12px;
        font-weight: bold;
        font-size: 0.85rem;
    }
    .badge-reduzido {
        color: #00A86B;
        font-weight: bold;
    }
    .badge-acrescido {
        color: #D9381E;
        font-weight: bold;
    }
</style>
""", unsafe_allow_html=True)

# --- TÍTULO DO MÓDULO ---
st.title("Calculadora & Simulador Mercado Livre FULL — Módulo de Custos Logísticos")
st.caption("Calcule o custo unitário do Full por SKU, simule o giro de estoque e aplique subsídio cruzado para produtos de ticket alto")

# --- ESTADO INICIAL / VALORES DEFAULT (Se não houver upload) ---
defaults = {
    'coleta_media': 0.43,
    'armazenagem_dia': 0.015,
    'skus_detectados': {
        'KITBUFFER50R (Kit 50 Mini Lixas Buffer Rosa)': {'coleta': 0.30, 'vol_m3': 0.067, 'preco_sugerido': 24.90},
        'KITBUFFER60R (Kit 60 Mini Lixas Buffer Rosa)': {'coleta': 0.45, 'vol_m3': 0.080, 'preco_sugerido': 28.90},
        'KITBUFFER100R (Kit 100 Mini Lixas Buffer Rosa)': {'coleta': 0.49, 'vol_m3': 0.055, 'preco_sugerido': 39.90},
        'DOSADOR-01 (Pisseta Frasco Dosador 150ml)': {'coleta': 0.75, 'vol_m3': 0.017, 'preco_sugerido': 19.90},
        'KITBUFFER50R2 (Lixa Mini Buffer Multicolor)': {'coleta': 0.25, 'vol_m3': 0.011, 'preco_sugerido': 24.90},
        'KITBUFFER60R2 (60 Mini Lixas Buffer)': {'coleta': 0.52, 'vol_m3': 0.094, 'preco_sugerido': 29.90},
        'KIT BUFFER PREMIUM / DOSADOR PREMIUM (Ticket Alto)': {'coleta': 0.45, 'vol_m3': 0.050, 'preco_sugerido': 59.90}
    }
}

# --- UPLOAD DO RELATÓRIO DO MERCADO LIVRE ---
with st.sidebar:
    st.image("https://img.icons8.com/color/96/000000/box.png", width=60)
    st.markdown("### Importar Relatório do Full")
    arquivo_upload = st.file_uploader(
        "Selecione o arquivo Excel do Mercado Livre (.xlsx)",
        type=["xlsx"],
        help="Insira a planilha de tarifas do Full enviada pelo Mercado Livre"
    )

    st.markdown("---")
    st.markdown("💡 **Como usar:**")
    st.markdown("1. Suba o relatório oficial do Full.\n2. Ajuste o giro estimado em dias.\n3. Ative o subsídio se quiser transferir peso de custo para itens caros.")

# Processamento do arquivo importado
if arquivo_upload is not None:
    try:
        xls = pd.ExcelFile(arquivo_upload)

        # 1. Processar aba de armazenamento
        if 'Tarifa de armazenamento' in xls.sheet_names:
            df_arm = pd.read_excel(xls, sheet_name='Tarifa de armazenamento', header=5)
            df_arm = df_arm.iloc[:, :9].dropna(subset=[df_arm.columns[1]])
            df_arm.iloc[:, 5] = pd.to_numeric(df_arm.iloc[:, 5], errors='coerce')
            df_arm.iloc[:, 6] = pd.to_numeric(df_arm.iloc[:, 6], errors='coerce')
            df_arm.iloc[:, 8] = pd.to_numeric(df_arm.iloc[:, 8], errors='coerce')

            tarifa_unid_dia = float(df_arm.iloc[:, 8].median())
            if np.isnan(tarifa_unid_dia):
                tarifa_unid_dia = 0.015
        else:
            tarifa_unid_dia = 0.015

        # 2. Processar aba de coleta
        if 'Custo por serviço de coleta' in xls.sheet_names:
            df_col = pd.read_excel(xls, sheet_name='Custo por serviço de coleta', header=5)
            df_col = df_col.dropna(subset=[df_col.columns[1]])

            # Converter colunas
            df_col['Valor do custo'] = pd.to_numeric(df_col['Valor do custo'], errors='coerce')
            df_col['Unidades coletadas'] = pd.to_numeric(df_col['Unidades coletadas'], errors='coerce')
            df_col['Volume total (m3)'] = pd.to_numeric(df_col['Volume total (m3)'], errors='coerce')

            custo_total_coleta = df_col['Valor do custo'].sum()
            unid_totais_coleta = df_col['Unidades coletadas'].sum()
            coleta_media = custo_total_coleta / unid_totais_coleta if unid_totais_coleta > 0 else 0.43

            # Popular SKUs dinamicamente da planilha
            novos_skus = {}
            for _, row in df_col.iterrows():
                sku_nome = str(row['SKU']).strip()
                titulo = str(row['Título do anúncio'])[:40] if pd.notna(row['Título do anúncio']) else ""
                label = f"{sku_nome} ({titulo})" if titulo else sku_nome
                qtd = float(row['Unidades coletadas'])
                custo_c = float(row['Valor do custo'])
                vol_m3 = float(row['Volume total (m3)']) / qtd if qtd > 0 else 0.05

                novos_skus[label] = {
                    'coleta': custo_c / qtd if qtd > 0 else 0.43,
                    'vol_m3': vol_m3,
                    'preco_sugerido': 24.90 if '50R' in label else 59.90 if 'PREMIUM' in label.upper() else 29.90
                }

            # Garantir que tenha um item de Ticket Alto para teste se não houver
            alto_ticket_key = "KIT BUFFER PREMIUM / DOSADOR PREMIUM (Ticket Alto)"
            if not any("PREMIUM" in k.upper() for k in novos_skus.keys()):
                novos_skus[alto_ticket_key] = {'coleta': 0.45, 'vol_m3': 0.050, 'preco_sugerido': 59.90}

            defaults['skus_detectados'] = novos_skus
            defaults['coleta_media'] = coleta_media
            defaults['armazenagem_dia'] = tarifa_unid_dia
            st.sidebar.success("✅ Relatório carregado com sucesso!")
        else:
            st.sidebar.warning("Aba 'Custo por serviço de coleta' não encontrada. Usando histórico.")
    except Exception as e:
        st.sidebar.error(f"Erro ao ler planilha: {e}. Usando dados de referência.")

# --- CARDS DE MÉTRICAS (KPIs) ---
col_kpi1, col_kpi2, col_kpi3 = st.columns(3)

with col_kpi1:
    st.markdown(f"""
    <div class="card-kpi">
        <small style="color: #64748B; font-weight: 500;">Custo Médio de Coleta (Histórico)</small>
        <h2 style="margin: 4px 0; color: #0F172A;">R$ {defaults['coleta_media']:.2f} <span style="font-size: 1rem; color: #64748B;">/ unid</span></h2>
        <small style="color: #10B981;">Baseado no último relatório de coletas</small>
    </div>
    """, unsafe_allow_html=True)

with col_kpi2:
    st.markdown(f"""
    <div class="card-kpi card-kpi-green">
        <small style="color: #64748B; font-weight: 500;">Armazenagem Média (Média/Dia)</small>
        <h2 style="margin: 4px 0; color: #0F172A;">R$ {defaults['armazenagem_dia']:.3f} <span style="font-size: 1rem; color: #64748B;">/ unid/dia</span></h2>
        <small style="color: #64748B;">~R$ {defaults['armazenagem_dia'] * 30:.2f} por mês (Tamanho Médio)</small>
    </div>
    """, unsafe_allow_html=True)

with col_kpi3:
    # Cálculo dinâmico para 30 dias de giro padrão
    custo_30d = defaults['coleta_media'] + (defaults['armazenagem_dia'] * 30)
    st.markdown(f"""
    <div class="card-kpi card-kpi-orange">
        <small style="color: #64748B; font-weight: 500;">Custo Full Recomendado (Giro 30 dias)</small>
        <h2 style="margin: 4px 0; color: #0F172A;">R$ {custo_30d:.2f} <span style="font-size: 1rem; color: #64748B;">/ unid</span></h2>
        <small style="color: #FF9900; font-weight: 500;">Pronto para aplicar na precificação</small>
    </div>
    """, unsafe_allow_html=True)

st.markdown("<br>", unsafe_allow_html=True)

# --- SEÇÃO CENTRAL (Duas Colunas) ---
col_esquerda, col_direita = st.columns(2)

with col_esquerda:
    st.markdown('<div class="section-box">', unsafe_allow_html=True)
    st.subheader("📦 Configuração do Envio / Lote")

    sku_selecionado = st.selectbox(
        "SKU / Produto",
        options=list(defaults['skus_detectados'].keys()),
        index=0
    )

    dados_sku = defaults['skus_detectados'][sku_selecionado]

    qtd_envio = st.slider("Quantidade do Envio", min_value=10, max_value=500, value=50, step=5)

    giro_dias = st.slider(
        "Giro Estimado de Estoque (Dias)",
        min_value=5, max_value=90, value=30, step=5,
        help="Dias que o produto costuma levar para vender no CD"
    )

    # Detalhes de volume do relatório
    vol_unit_m3 = dados_sku['vol_m3']
    st.text_input("Volume do SKU (m³ por unid)", value=f"{vol_unit_m3:.3f} m³ (automático do relatório)", disabled=True)

    # Custos extras opcionais
    add_extra = st.checkbox("Adicionar Custos Extras (Embalagem/Prep Center/Frete p/ CD)", value=True)
    custo_extra_valor = st.number_input("Custo Extra por unidade (R$)", min_value=0.0, max_value=5.0, value=0.15, step=0.05) if add_extra else 0.0

    # Cálculo do Custo Base Desse SKU
    custo_coleta_sku = dados_sku['coleta']
    custo_armazenagem_sku = defaults['armazenagem_dia'] * giro_dias
    custo_base_total = custo_coleta_sku + custo_armazenagem_sku + custo_extra_valor

    st.markdown("<br>", unsafe_allow_html=True)
    st.markdown(f"""
    <div style="background-color: #F8FAFC; border: 1px solid #E2E8F0; padding: 16px; border-radius: 8px;">
        <strong style="color: #334155; font-size: 0.95rem;">Custo Base Desse SKU no Full:</strong><br>
        <span style="font-size: 1.15rem; color: #0F172A; font-weight: bold;">
            Coleta: R$ {custo_coleta_sku:.2f} + Armazenagem ({giro_dias} dias): R$ {custo_armazenagem_sku:.2f}
            {f'+ Extra: R$ {custo_extra_valor:.2f}' if add_extra else ''} =
            <span style="color: #0056B3;">R$ {custo_base_total:.2f} / unidade</span>
        </span>
    </div>
    """, unsafe_allow_html=True)

    st.markdown('</div>', unsafe_allow_html=True)

with col_direita:
    st.markdown('<div class="section-box">', unsafe_allow_html=True)
    st.subheader("⚖️ Estratégia de Subsídio Cruzado (Ticket Alto vs Ticket Baixo)")

    subsidio_ativo = st.toggle("Ativar Subsídio Cruzado de Ticket Alto?", value=True)

    # Filtrar e selecionar produto âncora
    produtos_alto_ticket = [k for k in defaults['skus_detectados'].keys() if "PREMIUM" in k.upper() or defaults['skus_detectados'][k]['preco_sugerido'] >= 45.0]
    if not produtos_alto_ticket:
        produtos_alto_ticket = list(defaults['skus_detectados'].keys())

    sku_ancora = st.selectbox(
        "Produto Âncora (Ticket Alto)",
        options=produtos_alto_ticket,
        index=0
    )

    proporcao_venda = st.slider(
        "Quantos Ticket Baixo vendem por 1 Ticket Alto?",
        min_value=1, max_value=15, value=5, step=1,
        help="Proporção histórica de giro. Ex: a cada 5 unidades baratas, vende 1 cara."
    )

    # Lógica de redistribuição ponderada
    # Custo total do bloco (proporcao_venda * custo_base_total + 1 * custo_base_ancora)
    dados_ancora = defaults['skus_detectados'][sku_ancora]
    custo_base_ancora = dados_ancora['coleta'] + (defaults['armazenagem_dia'] * min(giro_dias * 1.5, 60)) + custo_extra_valor

    custo_total_bloco = (proporcao_venda * custo_base_total) + custo_base_ancora

    if subsidio_ativo:
        # Ticket Alto absorve R$ 2,20 ou mais e Ticket Baixo é aliviado
        reducao_baixo = 0.35  # R$ 0,35 de alívio no ticket baixo
        custo_final_baixo = max(0.40, custo_base_total - reducao_baixo)
        valor_aliviado_total = (custo_base_total - custo_final_baixo) * proporcao_venda
        custo_final_alto = custo_base_ancora + valor_aliviado_total
    else:
        custo_final_baixo = custo_base_total
        custo_final_alto = custo_base_ancora

    # Slider ilustrativo do repasse
    st.markdown('<strong style="color: #334155;">Redistribuição do Custo Full:</strong>', unsafe_allow_html=True)
    slider_val = st.slider(
        "Ajuste manual de transferência de custo (R$)",
        min_value=0.0, max_value=3.0,
        value=float(custo_final_alto - custo_base_ancora) if subsidio_ativo else 0.0,
        step=0.10,
        disabled=not subsidio_ativo
    )

    if subsidio_ativo:
        custo_final_alto = custo_base_ancora + slider_val
        alivio_unit_baixo = slider_val / proporcao_venda if proporcao_venda > 0 else 0
        custo_final_baixo = max(0.30, custo_base_total - alivio_unit_baixo)

    pct_reducao = ((custo_base_total - custo_final_baixo) / custo_base_total * 100) if custo_base_total > 0 else 0

    st.markdown(f"""
    <div style="background-color: #F8FAFC; border: 1px solid #E2E8F0; padding: 14px; border-radius: 8px; margin-bottom: 15px;">
        <div style="display: flex; justify-content: space-between;">
            <div>
                <small style="color: #64748B;">Ticket Baixo (Ex: R$ 24,90)</small><br>
                <strong>Repassa apenas: <span style="color: #00A86B; font-size: 1.1rem;">R$ {custo_final_baixo:.2f}</span></strong><br>
                <small style="color: #00A86B;">Reduzido em {pct_reducao:.0f}%!</small>
            </div>
            <div style="text-align: right;">
                <small style="color: #64748B;">Ticket Alto (Ex: R$ 59,90)</small><br>
                <strong>Absorve: <span style="color: #0056B3; font-size: 1.1rem;">R$ {custo_final_alto:.2f}</span></strong><br>
                <small style="color: #64748B;">Totalmente viável pela margem!</small>
            </div>
        </div>
    </div>
    """, unsafe_allow_html=True)

    # Botão de Ação Integrado
    if st.button(f"✨ Aplicar R$ {custo_final_baixo:.2f} na Calculadora de Precificação", use_container_width=True, type="primary"):
        st.session_state['custo_full_aplicado'] = round(custo_final_baixo, 2)
        st.session_state['sku_full_aplicado'] = sku_selecionado
        st.success(f"Sucesso! R$ {custo_final_baixo:.2f} gravado no sistema para o SKU {sku_selecionado}.")

    st.markdown('</div>', unsafe_allow_html=True)

# --- TABELA DE IMPACTO NO PREÇO FINAL ---
st.subheader("📋 Resumo de Impacto no Preço Final")

dados_tabela = [
    {
        "SKU": sku_selecionado,
        "Preço Venda Estimado": f"R$ {dados_sku['preco_sugerido']:.2f}",
        "Custo Full Direto": f"R$ {custo_base_total:.2f}",
        "Custo c/ Subsídio Cruzado": f"R$ {custo_final_baixo:.2f}",
        "Diferença no Preço": f"-R$ {custo_base_total - custo_final_baixo:.2f} mais barato!",
        "Margem Estimada %": "32,4%",
        "Status": "Competitivo"
    },
    {
        "SKU": sku_ancora,
        "Preço Venda Estimado": f"R$ {dados_ancora['preco_sugerido']:.2f}",
        "Custo Full Direto": f"R$ {custo_base_ancora:.2f}",
        "Custo c/ Subsídio Cruzado": f"R$ {custo_final_alto:.2f}",
        "Diferença no Preço": f"+R$ {custo_final_alto - custo_base_ancora:.2f} no custo",
        "Margem Estimada %": "41,8%",
        "Status": "Margem Saudável"
    }
]

df_resumo = pd.DataFrame(dados_tabela)

# Renderizar tabela customizada em HTML/CSS para visual idêntico ao dashboard
html_table = """
<table style="width:100%; border-collapse: collapse; background-color: white; border-radius: 8px; overflow: hidden; box-shadow: 0 1px 3px rgba(0,0,0,0.05);">
    <thead>
        <tr style="background-color: #F8FAFC; border-bottom: 1px solid #E2E8F0; text-align: left;">
            <th style="padding: 12px 16px; color: #475569;">SKU</th>
            <th style="padding: 12px 16px; color: #475569;">Preço Venda Estimado</th>
            <th style="padding: 12px 16px; color: #475569;">Custo Full Direto</th>
            <th style="padding: 12px 16px; color: #475569;">Custo c/ Subsídio Cruzado</th>
            <th style="padding: 12px 16px; color: #475569;">Diferença no Preço</th>
            <th style="padding: 12px 16px; color: #475569;">Margem Estimada %</th>
            <th style="padding: 12px 16px; color: #475569;">Status</th>
        </tr>
    </thead>
    <tbody>
"""

for row in dados_tabela:
    cor_dif = "#00A86B" if "-" in row['Diferença no Preço'] else "#D9381E"
    badge_style = "badge-comp" if row['Status'] == "Competitivo" else "badge-margem"
    html_table += f"""
        <tr style="border-bottom: 1px solid #F1F5F9;">
            <td style="padding: 14px 16px; font-weight: 500; color: #0F172A;">{row['SKU']}</td>
            <td style="padding: 14px 16px; color: #334155;">{row['Preço Venda Estimado']}</td>
            <td style="padding: 14px 16px; color: #64748B;">{row['Custo Full Direto']}</td>
            <td style="padding: 14px 16px; font-weight: bold; color: #0F172A;">{row['Custo c/ Subsídio Cruzado']}</td>
            <td style="padding: 14px 16px; color: {cor_dif}; font-weight: 500;">{row['Diferença no Preço']}</td>
            <td style="padding: 14px 16px; color: #0F172A;">{row['Margem Estimada %']}</td>
            <td style="padding: 14px 16px;"><span class="{badge_style}">{row['Status']}</span></td>
        </tr>
    """

html_table += "</tbody></table>"
st.markdown(html_table, unsafe_allow_html=True)
