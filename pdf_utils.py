# Arquivo: pdf_utils.py (COMPLETO E FINAL)

from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, PageBreak, Table, TableStyle
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.pagesizes import A4, landscape, portrait
from reportlab.lib.units import inch, cm
from reportlab.lib.enums import TA_JUSTIFY, TA_LEFT, TA_CENTER, TA_RIGHT
from reportlab.lib import colors
from io import BytesIO
from datetime import datetime

# Função auxiliar para formatar texto (do)
def format_text_for_pdf(text):
    if text:
        return text.replace('\n', '<br/>')
    return "N/A"

# --- Estilos Padrão ---
styles = getSampleStyleSheet()
style_h1 = ParagraphStyle(name='Heading1', fontSize=16, alignment=TA_CENTER, spaceAfter=14)
style_h2 = ParagraphStyle(name='Heading2', fontSize=12, fontName="Helvetica-Bold", alignment=TA_LEFT, spaceAfter=10)
style_body = ParagraphStyle(name='BodyText', fontSize=10, alignment=TA_LEFT, spaceAfter=6)
style_body_right = ParagraphStyle(name='BodyTextRight', fontSize=10, alignment=TA_RIGHT)
style_body_bold = ParagraphStyle(name='BodyTextBold', fontSize=10, fontName="Helvetica-Bold", alignment=TA_LEFT)
style_total_bold_right = ParagraphStyle(name='Total', fontSize=12, fontName="Helvetica-Bold", alignment=TA_RIGHT, spaceBefore=10)


def generate_sales_report_pdf(vendas_filtradas, stats, data_inicio, data_fim, funcionario_nome):
    """
    Gera um PDF para o relatório de vendas filtrado.
    Baseado na lógica de PDF do app.py original
    """
    
    f = BytesIO()
    doc = SimpleDocTemplate(f, pagesize=landscape(A4), rightMargin=cm, leftMargin=cm, topMargin=cm, bottomMargin=cm)
    story = []

    # --- Título e Filtros ---
    story.append(Paragraph('Relatório de Vendas - Gestão Dondoca', style_h1))
    
    periodo = f"Período de {data_inicio.strftime('%d/%m/%Y')} até {data_fim.strftime('%d/%m/%Y')}"
    story.append(Paragraph(periodo, style_body))
    
    func_filtro = f"Funcionário: {funcionario_nome or 'Todos'}"
    story.append(Paragraph(func_filtro, style_body))
    story.append(Spacer(1, 0.2 * inch))

    # --- Resumo (Stats) ---
    story.append(Paragraph('Resumo do Período', style_h2))
    
    stats_data = [
        ['Total Vendido (R$)', f"R$ {stats['total_vendido']:.2f}"],
        ['Total de Vendas (Qtd)', f"{stats['total_vendas']}"],
        ['Total de Itens Vendidos', f"{stats['total_itens']}"],
        ['Ticket Médio (R$)', f"R$ {stats['ticket_medio']:.2f}"],
    ]
    stats_table = Table(stats_data, colWidths=[3 * inch, 2 * inch])
    stats_table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (0, -1), colors.grey),
        ('FONTNAME', (0, 0), (0, -1), 'Helvetica-Bold'),
        ('GRID', (0, 0), (-1, -1), 0.5, colors.black),
        ('BOX', (0, 0), (-1, -1), 1, colors.black),
        ('ALIGN', (1, 0), (1, -1), 'RIGHT'),
    ]))
    story.append(stats_table)
    story.append(Spacer(1, 0.3 * inch))

    # --- Tabela de Vendas Detalhada ---
    story.append(Paragraph('Vendas Detalhadas', style_h2))
    
    table_data = [[
        Paragraph('ID', style_body_bold),
        Paragraph('Data', style_body_bold),
        Paragraph('Funcionário', style_body_bold),
        Paragraph('Cliente', style_body_bold),
        Paragraph('Itens', style_body_bold),
        Paragraph('Pagamento', style_body_bold),
        Paragraph('Total (R$)', style_body_bold)
    ]]

    for venda in vendas_filtradas:
        itens_str = ""
        for item in venda.itens:
            itens_str += f"{item.quantidade}x {item.produto.nome or 'N/A'}<br/>"
        
        table_data.append([
            venda.id,
            venda.data.strftime('%d/%m %H:%M'),
            venda.vendedor.username,
            venda.cliente.nome if venda.cliente else 'Consumidor Final',
            Paragraph(itens_str, style_body),
            venda.forma_pagamento or 'N/A',
            Paragraph(f"R$ {venda.valor_total:.2f}", style_body_right)
        ])

    if len(vendas_filtradas) == 0:
        table_data.append([Paragraph('Nenhuma venda encontrada para este período.', colSpan=7, style=style_body_right)])

    col_widths = [0.5*inch, 1.2*inch, 1.5*inch, 2*inch, 3.5*inch, 1*inch, 1*inch]
    sales_table = Table(table_data, colWidths=col_widths)
    sales_table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), colors.lightgrey),
        ('GRID', (0, 0), (-1, -1), 0.5, colors.black),
        ('BOX', (0, 0), (-1, -1), 1, colors.black),
        ('VALIGN', (0, 0), (-1, -1), 'TOP'),
        ('ALIGN', (0, 0), (0, -1), 'LEFT'),
        ('ALIGN', (-1, 0), (-1, -1), 'RIGHT'),
    ]))
    
    story.append(sales_table)
    
    doc.build(story)
    f.seek(0)
    return f

# ===================================
#     *** NOVA FUNÇÃO ADICIONADA ***
# ===================================
def generate_cash_report_pdf(stats, data_inicio, data_fim):
    """
    Gera um PDF para o relatório de Fecho de Caixa.
    """
    
    f = BytesIO()
    doc = SimpleDocTemplate(f, pagesize=portrait(A4), rightMargin=cm, leftMargin=cm, topMargin=cm, bottomMargin=cm)
    story = []

    # --- Título e Filtros ---
    story.append(Paragraph('Relatório de Fecho de Caixa - Gestão Dondoca', style_h1))
    
    periodo = f"Período de {data_inicio.strftime('%d/%m/%Y')} até {data_fim.strftime('%d/%m/%Y')}"
    story.append(Paragraph(periodo, style_body))
    story.append(Spacer(1, 0.3 * inch))

    # --- Tabela de Resumo ---
    story.append(Paragraph('Resumo por Forma de Pagamento', style_h2))
    
    table_data = [[
        Paragraph('Forma de Pagamento', style_body_bold),
        Paragraph('Qtd. Vendas', style_body_bold),
        Paragraph('Valor Total (R$)', style_body_bold)
    ]]

    for pgto in stats['pagamentos']:
        table_data.append([
            pgto['forma'],
            pgto['quantidade'],
            Paragraph(f"R$ {pgto['total']:.2f}", style_body_right)
        ])
    
    # --- Linha de Total ---
    table_data.append([
        Paragraph('TOTAL GERAL', style_body_bold),
        Paragraph(str(stats['total_vendas']), style_body_bold),
        Paragraph(f"R$ {stats['total_vendido']:.2f}", style_total_bold_right)
    ])

    summary_table = Table(table_data, colWidths=[3 * inch, 2 * inch, 2 * inch])
    summary_table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), colors.lightgrey), # Cabeçalho
        ('BACKGROUND', (0, -1), (-1, -1), colors.grey), # Linha Total
        ('FONTNAME', (0, -1), (-1, -1), 'Helvetica-Bold'),
        ('GRID', (0, 0), (-1, -1), 0.5, colors.black),
        ('BOX', (0, 0), (-1, -1), 1, colors.black),
        ('ALIGN', (1, 0), (-1, -1), 'RIGHT'),
    ]))
    
    story.append(summary_table)
    
    doc.build(story)
    f.seek(0)
    return f

# ===================================
#     *** NOVA FUNÇÃO ADICIONADA ***
# ===================================
def generate_inventory_report_pdf(produtos, stats, categoria_nome):
    """
    Gera um PDF para o relatório de Inventário/Estoque.
    """
    
    f = BytesIO()
    doc = SimpleDocTemplate(f, pagesize=landscape(A4), rightMargin=cm, leftMargin=cm, topMargin=cm, bottomMargin=cm)
    story = []

    # --- Título e Filtros ---
    story.append(Paragraph('Relatório de Inventário - Gestão Dondoca', style_h1))
    
    filtro = f"Categoria: {categoria_nome or 'Todas'}"
    story.append(Paragraph(filtro, style_body))
    story.append(Spacer(1, 0.2 * inch))

    # --- Resumo (Stats) ---
    story.append(Paragraph('Resumo do Estoque', style_h2))
    
    stats_data = [
        ['Nº de Produtos (SKUs)', f"{stats['total_skus']}"],
        ['Total de Itens em Estoque', f"{stats['total_itens_estoque']}"],
        ['Valor Total do Estoque (Custo)', f"R$ {stats['valor_total_custo']:.2f}"],
        ['Valor Total do Estoque (Venda)', f"R$ {stats['valor_total_venda']:.2f}"],
    ]
    stats_table = Table(stats_data, colWidths=[3 * inch, 2 * inch])
    stats_table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (0, -1), colors.grey),
        ('FONTNAME', (0, 0), (0, -1), 'Helvetica-Bold'),
        ('GRID', (0, 0), (-1, -1), 0.5, colors.black),
        ('BOX', (0, 0), (-1, -1), 1, colors.black),
        ('ALIGN', (1, 0), (1, -1), 'RIGHT'),
    ]))
    story.append(stats_table)
    story.append(Spacer(1, 0.3 * inch))

    # --- Tabela de Produtos Detalhada ---
    story.append(Paragraph('Inventário Detalhado', style_h2))
    
    table_data = [[
        Paragraph('SKU', style_body_bold),
        Paragraph('Produto', style_body_bold),
        Paragraph('Categoria', style_body_bold),
        Paragraph('Estoque (Qtd)', style_body_bold),
        Paragraph('Preço Custo (R$)', style_body_bold),
        Paragraph('Preço Venda (R$)', style_body_bold),
        Paragraph('Subtotal Custo (R$)', style_body_bold),
        Paragraph('Subtotal Venda (R$)', style_body_bold)
    ]]

    for p in produtos:
        sub_custo = (p.estoque or 0) * (p.preco_custo or 0)
        sub_venda = (p.estoque or 0) * (p.preco_venda or 0)
        
        table_data.append([
            p.sku or 'N/A',
            Paragraph(p.nome, style_body),
            p.categoria.nome if p.categoria else 'N/A',
            Paragraph(str(p.estoque), style_body_right),
            Paragraph(f"R$ {p.preco_custo or 0.0:.2f}", style_body_right),
            Paragraph(f"R$ {p.preco_venda:.2f}", style_body_right),
            Paragraph(f"R$ {sub_custo:.2f}", style_body_right),
            Paragraph(f"R$ {sub_venda:.2f}", style_body_right)
        ])

    col_widths = [1*inch, 2.5*inch, 1.5*inch, 1*inch, 1.2*inch, 1.2*inch, 1.3*inch, 1.3*inch]
    sales_table = Table(table_data, colWidths=col_widths)
    sales_table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), colors.lightgrey),
        ('GRID', (0, 0), (-1, -1), 0.5, colors.black),
        ('BOX', (0, 0), (-1, -1), 1, colors.black),
        ('VALIGN', (0, 0), (-1, -1), 'TOP'),
        ('ALIGN', (3, 1), (-1, -1), 'RIGHT'), # Alinha números à direita
    ]))
    
    story.append(sales_table)
    
    doc.build(story)
    f.seek(0)
    return f