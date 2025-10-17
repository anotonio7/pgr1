# =================================================================
# CORREÇÃO CRÍTICA PARA AMBIENTES SEM GUI (FLASK/SERVIDOR WEB)
# Deve ser definida antes de 'import matplotlib.pyplot as plt'
import matplotlib
matplotlib.use('Agg')
# =================================================================

from reportlab.lib.pagesizes import A4
from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer, Image, PageBreak
from reportlab.pdfgen import canvas
from reportlab.lib.units import cm
from reportlab.graphics.shapes import Drawing, Rect
from reportlab.graphics.charts.barcharts import VerticalBarChart
from reportlab.graphics.charts.piecharts import Pie
import matplotlib.pyplot as plt
import numpy as np
import io
import os
from datetime import datetime
from database import Empresa, SetorRisco, Psicossocial


class PGRPDFGenerator:
    def __init__(self, filename, empresa, setores_riscos, psicossocial):
        self.filename = filename
        self.empresa = empresa
        self.setores_riscos = setores_riscos
        self.psicossocial = psicossocial
        
        # **MELHORIA: Margens mais equilibradas para melhor uso do espaço**
        self.doc = SimpleDocTemplate(
            filename, 
            pagesize=A4, 
            topMargin=1.5 * cm,      # Reduzido de 2cm
            bottomMargin=1.5 * cm,   # Reduzido de 2cm
            leftMargin=1.2 * cm,     # Reduzido de 1.5cm
            rightMargin=1.2 * cm     # Reduzido de 1.5cm
        )
        self.story = []
        self.styles = getSampleStyleSheet()

        # **MELHORIA: Estilos otimizados para melhor legibilidade e espaço**
        self.styles.add(ParagraphStyle(
            name='CustomTitleMain',
            parent=self.styles['Heading1'],
            fontSize=16,  # Reduzido de 18
            textColor=colors.HexColor('#2c3e50'),
            spaceAfter=20,  # Reduzido de 30
            alignment=1,
            fontName='Helvetica-Bold'
        ))

        self.styles.add(ParagraphStyle(
            name='CustomHeading1',
            parent=self.styles['Heading1'],
            fontSize=12,  # Reduzido de 14
            textColor=colors.HexColor('#34495e'),
            spaceAfter=8,   # Reduzido de 12
            spaceBefore=15, # Reduzido de 20
            fontName='Helvetica-Bold',
            borderColor=colors.HexColor('#3498db'),
            borderWidth=0,
            borderPadding=3,  # Reduzido de 5
            leftIndent=0
        ))

        self.styles.add(ParagraphStyle(
            name='CustomHeading2',
            parent=self.styles['Heading2'],
            fontSize=11,  # Reduzido de 12
            textColor=colors.HexColor('#2c3e50'),
            spaceAfter=6,   # Reduzido de 8
            spaceBefore=12, # Reduzido de 15
            fontName='Helvetica-Bold',
            leftIndent=5    # Reduzido de 10
        ))

        self.styles.add(ParagraphStyle(
            name='CustomNormal',
            parent=self.styles['Normal'],
            fontSize=9,   # Reduzido de 10 para caber mais conteúdo
            textColor=colors.HexColor('#2c3e50'),
            spaceAfter=4,  # Reduzido de 6
            fontName='Helvetica',
            leading=11     # Adicionado: controle de espaçamento entre linhas
        ))

        self.styles.add(ParagraphStyle(
            name='BoxStyle',
            parent=self.styles['Normal'],
            fontSize=9,   # Reduzido de 10
            textColor=colors.black,
            backColor=colors.HexColor('#ecf0f1'),
            borderColor=colors.HexColor('#bdc3c7'),
            borderWidth=1,
            borderPadding=8,  # Reduzido de 10
            spaceAfter=8,     # Reduzido de 10
            leading=10        # Adicionado
        ))

        self.styles.add(ParagraphStyle(
            name='NRBox',
            parent=self.styles['Normal'],
            fontSize=8,   # Reduzido de 9
            textColor=colors.black,
            backColor=colors.HexColor('#e8f4f8'),
            borderColor=colors.HexColor('#3498db'),
            borderWidth=1,
            borderPadding=10, # Reduzido de 12
            spaceAfter=6,     # Reduzido de 8
            leading=10        # Adicionado
        ))

    def gerar_matriz_risco_grafico(self):
        """Gera um gráfico da matriz de risco usando matplotlib - OTIMIZADO"""
        try:
            # **MELHORIA: Tamanho do gráfico otimizado para PDF**
            fig, ax = plt.subplots(figsize=(7, 5))  # Reduzido de (8,6)
            
            # Criar matriz 5x5
            matriz = np.zeros((5, 5))
            risco_details = []

            for setor_risco in self.setores_riscos:
                p = setor_risco.probabilidade - 1
                i = setor_risco.impacto - 1
                if 0 <= p < 5 and 0 <= i < 5:
                    matriz[p][i] += 1
                    risco_details.append((p, i, setor_risco.risco_descricao))

            # Definir cores baseadas no nível de risco
            cmap = plt.cm.get_cmap('RdYlGn_r')
            im = ax.imshow(matriz, cmap=cmap, interpolation='nearest', aspect='equal', vmin=0, vmax=max(1, np.max(matriz)))
            
            # **MELHORIA: Fontes menores para caber melhor**
            ax.set_xticks(np.arange(5))
            ax.set_yticks(np.arange(5))
            ax.set_xticklabels(['1\nM.Baixo', '2\nBaixo', '3\nMédio', '4\nAlto', '5\nM.Alto'])  # Abreviado
            ax.set_yticklabels(['5\nM.Alta', '4\nAlta', '3\nMédia', '2\nBaixa', '1\nM.Baixa'])  # Abreviado
            
            ax.set_xlabel('Nível de Impacto', fontweight='bold', fontsize=10)  # Reduzido
            ax.set_ylabel('Probabilidade', fontweight='bold', fontsize=10)     # Reduzido e simplificado
            ax.set_title('MATRIZ DE RISCO - RISCOS IDENTIFICADOS', 
                        fontweight='bold', fontsize=11, pad=15, color='#2c3e50')  # Reduzido

            # Adicionar valores na matriz
            for i in range(5):
                for j in range(5):
                    text_color = 'black' if matriz[i, j] < (np.max(matriz) / 2) else 'white'
                    if matriz[i, j] > 0:
                        ax.text(j, i, f'{int(matriz[i, j])}',
                                ha="center", va="center", color=text_color, 
                                fontweight='bold', fontsize=12, bbox=dict(boxstyle="round,pad=0.2",  # Reduzido
                                facecolor='white' if matriz[i, j] == 0 else cmap(matriz[i, j]/max(1, np.max(matriz))), 
                                alpha=0.7))

            # **MELHORIA: Legenda mais compacta**
            cbar = plt.colorbar(im, ax=ax, label='Qtd Riscos', shrink=0.8)  # Reduzido
            cbar.ax.tick_params(labelsize=8)
            
            # Adicionar grades
            ax.grid(which='major', color='white', linestyle='-', linewidth=1.5)  # Reduzido
            ax.set_xticks(np.arange(-0.5, 5, 1), minor=True)
            ax.set_yticks(np.arange(-0.5, 5, 1), minor=True)
            ax.grid(which='minor', color='gray', linestyle='-', linewidth=0.3, alpha=0.3)

            plt.tight_layout()

            buffer = io.BytesIO()
            plt.savefig(buffer, format='png', dpi=200, bbox_inches='tight',  # DPI reduzido
                       facecolor='#f8f9fa', edgecolor='none')
            buffer.seek(0)
            plt.close(fig)
            return buffer
        except Exception as e:
            print(f"Erro ao gerar gráfico da matriz: {e}")
            return None

    def gerar_grafico_distribuicao_riscos(self):
        """Gera gráfico de distribuição por nível de risco - OTIMIZADO"""
        try:
            baixo = medio = alto = critico = 0
            for setor_risco in self.setores_riscos:
                nivel = setor_risco.nivel_risco
                if nivel <= 4:
                    baixo += 1
                elif nivel <= 9:
                    medio += 1
                elif nivel <= 16:
                    alto += 1
                else:
                    critico += 1

            # **MELHORIA: Tamanho reduzido do gráfico**
            fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(10, 4))  # Reduzido

            # Gráfico de pizza
            sizes = [baixo, medio, alto, critico]
            labels = [f'Baixo\n({baixo})', f'Médio\n({medio})', f'Alto\n({alto})', f'Crítico\n({critico})']
            colors_map = ['#27ae60', '#f39c12', '#e74c3c', '#8e44ad']
            
            filtered_data = [(s, l, c) for s, l, c in zip(sizes, labels, colors_map) if s > 0]
            if filtered_data:
                sizes_f, labels_f, colors_f = zip(*filtered_data)
                wedges, texts, autotexts = ax1.pie(sizes_f, labels=labels_f, colors=colors_f,
                          autopct='%1.1f%%', startangle=90, 
                          wedgeprops={'edgecolor': 'white', 'linewidth': 1.5})  # Reduzido
                
                # Melhorar aparência dos textos
                for autotext in autotexts:
                    autotext.set_color('white')
                    autotext.set_fontweight('bold')
                    autotext.set_fontsize(8)  # Reduzido
                
                for text in texts:
                    text.set_fontweight('bold')
                    text.set_fontsize(8)  # Reduzido

            ax1.set_title('Distribuição por Nível de Risco', fontweight='bold', fontsize=10, color='#2c3e50')  # Reduzido

            # Gráfico de barras
            categorias = ['Baixo', 'Médio', 'Alto', 'Crítico']
            valores = [baixo, medio, alto, critico]
            cores_barras = ['#27ae60', '#f39c12', '#e74c3c', '#8e44ad']
            
            bars = ax2.bar(categorias, valores, color=cores_barras, edgecolor='white', linewidth=1.5)  # Reduzido
            ax2.set_title('Quantidade de Riscos por Nível', fontweight='bold', fontsize=10, color='#2c3e50')  # Reduzido
            ax2.set_ylabel('Quantidade', fontweight='bold', fontsize=9)  # Reduzido
            
            # Adicionar valores nas barras
            for bar, valor in zip(bars, valores):
                height = bar.get_height()
                ax2.text(bar.get_x() + bar.get_width()/2., height + 0.1,
                        f'{valor}', ha='center', va='bottom', fontweight='bold', fontsize=9)  # Reduzido

            # Configurar fundo
            for ax in [ax1, ax2]:
                ax.set_facecolor('#f8f9fa')

            plt.tight_layout()

            buffer = io.BytesIO()
            plt.savefig(buffer, format='png', dpi=200, bbox_inches='tight',  # DPI reduzido
                       facecolor='#f8f9fa', edgecolor='none')
            buffer.seek(0)
            plt.close(fig)
            return buffer
        except Exception as e:
            print(f"Erro ao gerar gráfico de distribuição: {e}")
            return None

    def gerar_grafico_riscos_por_setor(self):
        """Gera gráfico de barras com quantidade de riscos por setor - OTIMIZADO"""
        try:
            # Agrupar riscos por setor
            setores_riscos = {}
            for sr in self.setores_riscos:
                setor_nome = sr.nome_setor
                if setor_nome not in setores_riscos:
                    setores_riscos[setor_nome] = 0
                setores_riscos[setor_nome] += 1

            if not setores_riscos:
                return None

            # Ordenar por quantidade
            setores_ordenados = dict(sorted(setores_riscos.items(), 
                                          key=lambda x: x[1], reverse=True))

            # **MELHORIA: Tamanho reduzido**
            fig, ax = plt.subplots(figsize=(8, 5))  # Reduzido
            
            setores = list(setores_ordenados.keys())
            quantidades = list(setores_ordenados.values())
            
            # Limitar a 8 setores para melhor visualização
            if len(setores) > 8:
                setores = setores[:8]
                quantidades = quantidades[:8]
                setores[-1] = "Outros"

            bars = ax.barh(setores, quantidades, color='#3498db', edgecolor='white', linewidth=0.8)  # Reduzido
            ax.set_xlabel('Quantidade de Riscos', fontweight='bold', fontsize=10)  # Reduzido
            ax.set_title('TOP SETORES COM MAIS RISCOS',  # Título reduzido
                        fontweight='bold', fontsize=11, color='#2c3e50', pad=15)  # Reduzido
            
            # Adicionar valores nas barras
            for bar, valor in zip(bars, quantidades):
                width = bar.get_width()
                ax.text(width + 0.1, bar.get_y() + bar.get_height()/2., 
                       f'{valor}', ha='left', va='center', fontweight='bold', fontsize=9)  # Reduzido

            # Configurações estéticas
            ax.set_facecolor('#f8f9fa')
            ax.grid(axis='x', alpha=0.3, linestyle='--')
            ax.spines['top'].set_visible(False)
            ax.spines['right'].set_visible(False)

            plt.tight_layout()

            buffer = io.BytesIO()
            plt.savefig(buffer, format='png', dpi=200, bbox_inches='tight',  # DPI reduzido
                       facecolor='#f8f9fa', edgecolor='none')
            buffer.seek(0)
            plt.close(fig)
            return buffer
        except Exception as e:
            print(f"Erro ao gerar gráfico por setor: {e}")
            return None

    def gerar_grafico_evolucao_temporal(self):
        """Gera gráfico de evolução temporal de riscos - OTIMIZADO"""
        try:
            # Agrupar por mês/ano (usando data de cadastro se disponível)
            riscos_por_mes = {}
            for sr in self.setores_riscos:
                if hasattr(sr, 'data_identificacao') and sr.data_identificacao:
                    mes_ano = sr.data_identificacao.strftime('%Y-%m')
                    if mes_ano not in riscos_por_mes:
                        riscos_por_mes[mes_ano] = 0
                    riscos_por_mes[mes_ano] += 1

            if len(riscos_por_mes) < 2:
                return None

            # Ordenar por data
            meses_ordenados = dict(sorted(riscos_por_mes.items()))
            
            # **MELHORIA: Tamanho reduzido**
            fig, ax = plt.subplots(figsize=(8, 3.5))  # Reduzido
            
            meses = list(meses_ordenados.keys())
            quantidades = list(meses_ordenados.values())
            
            ax.plot(meses, quantidades, marker='o', linewidth=1.5, markersize=6,  # Reduzido
                   color='#e74c3c', markerfacecolor='#c0392b')
            ax.fill_between(meses, quantidades, alpha=0.3, color='#e74c3c')
            
            ax.set_xlabel('Período (Mês-Ano)', fontweight='bold', fontsize=9)  # Reduzido
            ax.set_ylabel('Riscos Identificados', fontweight='bold', fontsize=9)  # Reduzido
            ax.set_title('EVOLUÇÃO TEMPORAL - RISCOS POR PERÍODO',  # Título reduzido
                        fontweight='bold', fontsize=10, color='#2c3e50', pad=12)  # Reduzido
            
            # Rotacionar labels do eixo x
            plt.xticks(rotation=45, ha='right', fontsize=8)  # Reduzido
            
            # Adicionar valores nos pontos
            for i, valor in enumerate(quantidades):
                ax.annotate(f'{valor}', (meses[i], quantidades[i]), 
                           textcoords="offset points", xytext=(0,8),  # Reduzido
                           ha='center', fontweight='bold', fontsize=8)  # Reduzido

            ax.set_facecolor('#f8f9fa')
            ax.grid(True, alpha=0.3, linestyle='--')
            ax.spines['top'].set_visible(False)
            ax.spines['right'].set_visible(False)

            plt.tight_layout()

            buffer = io.BytesIO()
            plt.savefig(buffer, format='png', dpi=200, bbox_inches='tight',  # DPI reduzido
                       facecolor='#f8f9fa', edgecolor='none')
            buffer.seek(0)
            plt.close(fig)
            return buffer
        except Exception as e:
            print(f"Erro ao gerar gráfico temporal: {e}")
            return None

    def gerar_grafico_analise_psicossocial(self):
        """Gera gráfico específico para análise psicossocial - OTIMIZADO"""
        try:
            if not self.psicossocial:
                return None

            # Coletar dados psicossociais
            demandas = []
            autonomias = []
            suportes = []
            setores = []

            for psico in self.psicossocial:
                if hasattr(psico, 'demanda') and psico.demanda:
                    try:
                        demandas.append(int(psico.demanda))
                        autonomias.append(int(psico.autonomia))
                        suportes.append(int(psico.suporte))
                        setores.append(getattr(psico, 'setor', 'Setor'))
                    except (ValueError, TypeError):
                        continue

            if not demandas:
                return None

            # **MELHORIA: Tamanho reduzido e layout mais compacto**
            fig, ((ax1, ax2), (ax3, ax4)) = plt.subplots(2, 2, figsize=(10, 8))  # Reduzido

            # Gráfico 1: Radar de fatores psicossociais
            fatores = ['Demanda', 'Autonomia', 'Suporte']
            valores_medio = [np.mean(demandas), np.mean(autonomias), np.mean(suportes)]
            
            angles = np.linspace(0, 2*np.pi, len(fatores), endpoint=False)
            valores_medio = np.concatenate((valores_medio, [valores_medio[0]]))
            angles = np.concatenate((angles, [angles[0]]))
            fatores_radar = fatores + [fatores[0]]

            ax1.plot(angles, valores_medio, 'o-', linewidth=1.5, label='Média', color='#3498db')  # Reduzido
            ax1.fill(angles, valores_medio, alpha=0.25, color='#3498db')
            ax1.set_thetagrids(angles[:-1] * 180/np.pi, fatores, fontsize=9)  # Reduzido
            ax1.set_ylim(0, 5)
            ax1.set_title('PERFIL PSICOSSOCIAL MÉDIO',  # Título reduzido
                         fontweight='bold', fontsize=10, color='#2c3e50', pad=15)  # Reduzido
            ax1.grid(True)

            # Gráfico 2: Distribuição por fator
            dados_fatores = [demandas, autonomias, suportes]
            cores = ['#e74c3c', '#f39c12', '#27ae60']
            fatores_nomes = ['Demanda', 'Autonomia', 'Suporte']

            bp = ax2.boxplot(dados_fatores, labels=fatores_nomes, patch_artist=True)
            for patch, color in zip(bp['boxes'], cores):
                patch.set_facecolor(color)
                patch.set_alpha(0.7)

            ax2.set_title('DISTRIBUIÇÃO DOS ESCOLES POR FATOR',  # Título reduzido
                         fontweight='bold', fontsize=10, color='#2c3e50', pad=15)  # Reduzido
            ax2.grid(True, alpha=0.3)

            # Gráfico 3: Heatmap de correlação
            dados = np.array([demandas, autonomias, suportes])
            correlacao = np.corrcoef(dados)
            
            im = ax3.imshow(correlacao, cmap='RdYlBu', vmin=-1, vmax=1)
            ax3.set_xticks([0, 1, 2])
            ax3.set_yticks([0, 1, 2])
            ax3.set_xticklabels(fatores_nomes, fontsize=9)  # Reduzido
            ax3.set_yticklabels(fatores_nomes, fontsize=9)  # Reduzido
            
            # Adicionar valores na heatmap
            for i in range(3):
                for j in range(3):
                    text = ax3.text(j, i, f'{correlacao[i, j]:.2f}',
                                   ha="center", va="center", color="black", fontweight='bold', fontsize=9)  # Reduzido
            
            ax3.set_title('MATRIZ DE CORRELAÇÃO',  # Título reduzido
                         fontweight='bold', fontsize=10, color='#2c3e50', pad=15)  # Reduzido

            # Gráfico 4: Análise de risco psicossocial
            riscos = []
            for d, a, s in zip(demandas, autonomias, suportes):
                # Fórmula simplificada de risco psicossocial
                risco = (d + (5 - a) + (5 - s)) / 3
                riscos.append(risco)

            niveis_risco = ['Baixo', 'Moderado', 'Alto', 'Crítico']
            contagem = [
                len([r for r in riscos if r <= 2]),
                len([r for r in riscos if 2 < r <= 3]),
                len([r for r in riscos if 3 < r <= 4]),
                len([r for r in riscos if r > 4])
            ]

            cores_risco = ['#27ae60', '#f39c12', '#e74c3c', '#8e44ad']
            ax4.bar(niveis_risco, contagem, color=cores_risco, edgecolor='white', linewidth=1.5)  # Reduzido
            ax4.set_title('DISTRIBUIÇÃO DO RISCO PSICOSSOCIAL',  # Título reduzido
                         fontweight='bold', fontsize=10, color='#2c3e50', pad=15)  # Reduzido
            
            # Adicionar valores nas barras
            for i, v in enumerate(contagem):
                ax4.text(i, v + 0.1, str(v), ha='center', va='bottom', fontweight='bold', fontsize=9)  # Reduzido

            ax4.grid(True, alpha=0.3)

            # Configurações gerais
            for ax in [ax1, ax2, ax3, ax4]:
                ax.set_facecolor('#f8f9fa')

            plt.tight_layout()

            buffer = io.BytesIO()
            plt.savefig(buffer, format='png', dpi=200, bbox_inches='tight',  # DPI reduzido
                       facecolor='#f8f9fa', edgecolor='none')
            buffer.seek(0)
            plt.close(fig)
            return buffer

        except Exception as e:
            print(f"Erro ao gerar gráfico psicossocial: {e}")
            return None

    def criar_cabecalho(self, canvas, doc):
        """Cria cabeçalho para todas as páginas - OTIMIZADO"""
        canvas.saveState()
        
        # **MELHORIA: Cabeçalho mais compacto**
        canvas.setFillColor(colors.HexColor('#2c3e50'))
        canvas.rect(0, A4[1] - 2 * cm, A4[0], 2 * cm, fill=1, stroke=0)  # Reduzido de 2.5cm
        
        # Logo/Texto da empresa
        canvas.setFillColor(colors.white)
        canvas.setFont('Helvetica-Bold', 11)  # Reduzido de 12
        canvas.drawString(1.5 * cm, A4[1] - 1 * cm, f"PGR - {self.empresa.razao_social.upper()}")
        
        canvas.setFont('Helvetica', 7)  # Reduzido de 8
        canvas.drawString(1.5 * cm, A4[1] - 1.5 * cm, f"CNPJ: {self.empresa.cnpj or 'Não Informado'}")
        
        # **MELHORIA: Informações mais compactas**
        page_num = canvas.getPageNumber()
        page_text = f"Pág {page_num}"  # Abreviado
        canvas.drawString(A4[0] - 2.5 * cm, A4[1] - 1.5 * cm, page_text)
        
        data_text = f"Gerado: {datetime.now().strftime('%d/%m/%Y')}"  # Simplificado
        canvas.drawString(A4[0] - 2.5 * cm, A4[1] - 1 * cm, data_text)
        
        canvas.restoreState()

    def criar_rodape(self, canvas, doc):
        """Cria rodapé para todas as páginas - OTIMIZADO"""
        canvas.saveState()
        
        # **MELHORIA: Rodapé mais compacto**
        canvas.setStrokeColor(colors.HexColor('#3498db'))
        canvas.setLineWidth(0.8)  # Reduzido
        canvas.line(1.5 * cm, 1.5 * cm, A4[0] - 1.5 * cm, 1.5 * cm)  # Ajustado
        
        canvas.setFont('Helvetica', 7)  # Reduzido de 8
        canvas.setFillColor(colors.HexColor('#7f8c8d'))
        
        # Texto esquerdo
        canvas.drawString(1.5 * cm, 1 * cm, "Confidencial - Uso interno")  # Simplificado
        
        # Texto central
        rodape_text = "PGR - Conforme NR-01"  # Simplificado
        text_width = canvas.stringWidth(rodape_text, 'Helvetica', 7)
        canvas.drawString((A4[0] - text_width) / 2, 1 * cm, rodape_text)
        
        # Texto direito
        versao_text = "v1.0"
        canvas.drawString(A4[0] - 2.5 * cm, 1 * cm, versao_text)
        
        canvas.restoreState()

    def adicionar_pagina_titulo(self):
        """Adiciona página de título aprimorada - OTIMIZADA"""
        # **MELHORIA: Layout mais compacto**
        title_style = ParagraphStyle(
            'TitlePage',
            parent=self.styles['CustomTitleMain'],
            fontSize=20,  # Reduzido de 22
            textColor=colors.HexColor('#2c3e50'),
            spaceAfter=30,  # Reduzido de 40
            alignment=1
        )
        
        self.story.append(Spacer(1, 6 * cm))  # Reduzido de 8cm
        self.story.append(Paragraph("PROGRAMA DE GERENCIAMENTO DE RISCOS", title_style))
        
        subtitle_style = ParagraphStyle(
            'SubtitlePage',
            parent=self.styles['CustomHeading2'],
            fontSize=14,  # Reduzido de 16
            textColor=colors.HexColor('#34495e'),
            alignment=1,
            spaceAfter=40  # Reduzido de 60
        )
        self.story.append(Paragraph("(PGR)", subtitle_style))
        
        # Caixa de informações da empresa
        info_style = ParagraphStyle(
            'InfoBox',
            parent=self.styles['BoxStyle'],
            alignment=1,
            fontSize=11  # Reduzido de 12
        )
        
        empresa_info = f"""
        <b>EMPRESA:</b> {self.empresa.razao_social}<br/>
        <b>CNPJ:</b> {self.empresa.cnpj or 'Não informado'}<br/>
        <b>ENDEREÇO:</b> {self.empresa.endereco or 'Não informado'}<br/>
        <b>DATA DE ELABORAÇÃO:</b> {datetime.now().strftime('%d/%m/%Y')}
        """
        
        self.story.append(Paragraph(empresa_info, info_style))
        self.story.append(Spacer(1, 3 * cm))  # Reduzido de 5cm
        
        # Assinatura
        self.story.append(Paragraph("___________________________________", 
                                  ParagraphStyle('', alignment=1)))
        self.story.append(Paragraph("<b>Responsável Técnico</b>", 
                                  ParagraphStyle('', alignment=1, spaceBefore=8)))  # Reduzido
        
        self.story.append(PageBreak())

    def adicionar_sumario(self):
        """Adiciona página de sumário - OTIMIZADO"""
        self.story.append(Paragraph("SUMÁRIO EXECUTIVO", self.styles['CustomHeading1']))
        
        total_riscos = len(self.setores_riscos)
        riscos_altos = len([sr for sr in self.setores_riscos if sr.nivel_risco > 16])
        riscos_medios = len([sr for sr in self.setores_riscos if 9 < sr.nivel_risco <= 16])
        riscos_baixos = len([sr for sr in self.setores_riscos if sr.nivel_risco <= 9])
        
        # **MELHORIA: Métricas mais compactas**
        metrics_data = [
            ["Total Riscos", "Críticos/Altos", "Médios", "Baixos"],  # Títulos abreviados
            [str(total_riscos), str(riscos_altos), str(riscos_medios), str(riscos_baixos)]
        ]
        
        metrics_table = Table(metrics_data, colWidths=[3.2 * cm] * 4)  # Larguras ajustadas
        metrics_table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#34495e')),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.white),
            ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, -1), 9),  # Reduzido
            ('BOTTOMPADDING', (0, 0), (-1, 0), 10),  # Reduzido
            ('BACKGROUND', (0, 1), (-1, 1), colors.HexColor('#ecf0f1')),
            ('GRID', (0, 0), (-1, -1), 1, colors.HexColor('#bdc3c7')),
        ]))
        
        self.story.append(metrics_table)
        self.story.append(Spacer(1, 0.3 * cm))  # Reduzido
        
        # **MELHORIA: Texto mais conciso**
        resumo_text = f"""
        <b>ANÁLISE RESUMIDA:</b><br/>
        Este relatório apresenta o Programa de Gerenciamento de Riscos (PGR) da empresa 
        <b>{self.empresa.razao_social}</b>, contemplando a identificação, análise e propostas de 
        tratamento para <b>{total_riscos} riscos</b> identificados.<br/><br/>
        
        <b>Principais achados:</b><br/>
        • <b>{riscos_altos} riscos</b> classificados como Críticos/Altos (atenção imediata)<br/>
        • <b>{riscos_medios} riscos</b> classificados como Médios (monitoramento contínuo)<br/>
        • <b>{riscos_baixos} riscos</b> classificados como Baixos (observação)<br/><br/>
        
        <b>Recomendação inicial:</b> Priorizar a implementação das medidas de controle para os 
        riscos classificados como Críticos/Altos.
        """
        
        self.story.append(Paragraph(resumo_text, self.styles['CustomNormal']))
        self.story.append(Spacer(1, 0.5 * cm))  # Reduzido

    def adicionar_secao_nr1(self):
        """Adiciona seção específica sobre NR-1 - OTIMIZADA"""
        self.story.append(Paragraph("2. FUNDAMENTAÇÃO LEGAL - NR-1", self.styles['CustomHeading1']))
        
        # **MELHORIA: Texto mais conciso**
        nr1_text = """
        <b>2.1 Disposições Gerais da NR-1</b><br/>
        A <b>Norma Regulamentadora nº 1 (NR-1)</b> estabelece as disposições gerais, 
        o campo de aplicação e os termos comuns a todas as demais NRs.<br/><br/>
        
        <b>Principais aspectos aplicáveis ao PGR:</b><br/>
        """
        
        self.story.append(Paragraph(nr1_text, self.styles['CustomNormal']))
        
        # Tabela de aspectos da NR-1 - MAIS COMPACTA
        aspectos_nr1 = [
            ["Art. 1.1", "Aplica-se a todos os empregadores"],
            ["Art. 1.2", "Cumprimento das normas de SST"],
            ["Art. 1.3", "Responsabilidade do empregador"],
            ["Art. 1.4", "Participação dos trabalhadores (CIPA)"],
            ["Art. 1.5", "Programas de prevenção"],
            ["Art. 1.6", "Treinamento e capacitação"],
            ["Art. 1.7", "Documentação comprobatória"]
        ]
        
        table = Table(aspectos_nr1, colWidths=[2.5 * cm, 12.5 * cm])  # Colunas ajustadas
        table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#3498db')),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.white),
            ('ALIGN', (0, 0), (0, -1), 'CENTER'),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, -1), 8),  # Reduzido
            ('BOTTOMPADDING', (0, 0), (-1, -1), 6),  # Reduzido
            ('BACKGROUND', (0, 1), (-1, -1), colors.white),
            ('GRID', (0, 0), (-1, -1), 1, colors.HexColor('#bdc3c7')),
            ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.HexColor('#f8f9fa'), colors.white])
        ]))
        
        self.story.append(table)
        self.story.append(Spacer(1, 0.3 * cm))  # Reduzido
        
        # Caixa de comentários sobre NR-1 - MAIS COMPACTA
        comentarios_nr1 = """
        <b>COMENTÁRIOS TÉCNICOS - NR-1:</b><br/>
        <b>• Integração com Demais NRs:</b> Base integradora para NR-7 (PCMSO), NR-9 (PPRA), NR-17 (Ergonomia), NR-5 (CIPA).<br/>
        <b>• Documentação:</b> Manter documentos por 20 anos (artigo 1.7).<br/>
        <b>• Responsabilidades:</b> Solidária entre empregadores e contratantes.<br/>
        <b>• Atualização:</b> Revisão anual ou com mudanças significativas.
        """
        
        self.story.append(Paragraph(comentarios_nr1, self.styles['NRBox']))
        self.story.append(Spacer(1, 0.3 * cm))  # Reduzido

    def adicionar_dados_empresa(self):
        """Adiciona seção de dados da empresa - OTIMIZADA"""
        self.story.append(Paragraph("3. DADOS CADASTRAIS DA ORGANIZAÇÃO", self.styles['CustomHeading1']))

        empresa_data = [
            ["Razão Social:", self.empresa.razao_social],
            ["CNPJ:", self.empresa.cnpj or 'Não informado'],
            ["Endereço:", self.empresa.endereco or 'Não informado'],
            ["Data de Cadastro:", self.empresa.data_cadastro.strftime('%d/%m/%Y') if hasattr(self.empresa, 'data_cadastro') and self.empresa.data_cadastro else 'Não informada'],
            ["Situação:", "Ativa" if hasattr(self.empresa, 'ativo') and self.empresa.ativo else "Não especificada"]
        ]

        table = Table(empresa_data, colWidths=[3.5 * cm, 11.5 * cm])  # Ajustado
        table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (0, -1), colors.HexColor('#3498db')),
            ('TEXTCOLOR', (0, 0), (0, -1), colors.white),
            ('ALIGN', (0, 0), (0, -1), 'LEFT'),
            ('FONTNAME', (0, 0), (0, -1), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, -1), 9),  # Reduzido
            ('BOTTOMPADDING', (0, 0), (-1, -1), 8),  # Reduzido
            ('BACKGROUND', (1, 0), (1, -1), colors.HexColor('#f8f9fa')),
            ('GRID', (0, 0), (-1, -1), 1, colors.HexColor('#bdc3c7')),
            ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, colors.HexColor('#f8f9fa')])
        ]))

        self.story.append(table)
        self.story.append(Spacer(1, 0.3 * cm))  # Reduzido

    def adicionar_analise_estatistica(self):
        """Adiciona seção completa de análise estatística - OTIMIZADA"""
        self.story.append(Paragraph("4. ANÁLISE ESTATÍSTICA E VISUALIZAÇÃO", self.styles['CustomHeading1']))

        if not self.setores_riscos:
            self.story.append(Paragraph("Não há riscos cadastrados para análise estatística.", self.styles['CustomNormal']))
            return

        # **MELHORIA: Gráficos com tamanhos otimizados**
        
        # Gráfico da matriz de risco
        self.story.append(Paragraph("4.1 Matriz de Risco", self.styles['CustomHeading2']))
        matriz_buffer = self.gerar_matriz_risco_grafico()
        if matriz_buffer:
            img = Image(matriz_buffer, width=14 * cm, height=10 * cm)  # Reduzido
            img.hAlign = 'CENTER'
            self.story.append(img)
            self.story.append(Spacer(1, 0.2 * cm))  # Reduzido

        # Distribuição de riscos
        self.story.append(Paragraph("4.2 Distribuição por Nível de Risco", self.styles['CustomHeading2']))
        dist_buffer = self.gerar_grafico_distribuicao_riscos()
        if dist_buffer:
            img = Image(dist_buffer, width=14 * cm, height=7 * cm)  # Reduzido
            img.hAlign = 'CENTER'
            self.story.append(img)
        self.story.append(Spacer(1, 0.2 * cm))  # Reduzido

        # Riscos por setor
        self.story.append(Paragraph("4.3 Distribuição por Setor", self.styles['CustomHeading2']))
        setor_buffer = self.gerar_grafico_riscos_por_setor()
        if setor_buffer:
            img = Image(setor_buffer, width=14 * cm, height=8 * cm)  # Reduzido
            img.hAlign = 'CENTER'
            self.story.append(img)
        else:
            self.story.append(Paragraph("Não há dados suficientes para análise por setor.", self.styles['CustomNormal']))
        self.story.append(Spacer(1, 0.2 * cm))  # Reduzido

        # Evolução temporal (se aplicável)
        evolucao_buffer = self.gerar_grafico_evolucao_temporal()
        if evolucao_buffer:
            self.story.append(Paragraph("4.4 Evolução Temporal", self.styles['CustomHeading2']))
            img = Image(evolucao_buffer, width=14 * cm, height=5 * cm)  # Reduzido
            img.hAlign = 'CENTER'
            self.story.append(img)

        self.story.append(Spacer(1, 0.3 * cm))  # Reduzido

    def adicionar_inventario_riscos(self):
        """Adiciona inventário detalhado de riscos aprimorado - OTIMIZADO"""
        self.story.append(Paragraph("5. INVENTÁRIO DETALHADO DE RISCOS", self.styles['CustomHeading1']))

        if not self.setores_riscos:
            self.story.append(Paragraph("Nenhum risco cadastrado no sistema.", self.styles['CustomNormal']))
            return

        # **MELHORIA: Tabela mais compacta com fontes menores**
        data = [['Setor', 'Risco', 'Prob.', 'Imp.', 'Nível', 'Classif.', 'Prior.']]  # Cabeçalhos abreviados

        for sr in self.setores_riscos:
            nivel = sr.nivel_risco
            if nivel <= 4:
                classificacao = "BAIXO"
                prioridade = "BAIXA"
            elif nivel <= 9:
                classificacao = "MÉDIO"
                prioridade = "MÉDIA"
            elif nivel <= 16:
                classificacao = "ALTO"
                prioridade = "ALTA"
            else:
                classificacao = "CRÍTICO"
                prioridade = "URGENTE"

            # **MELHORIA: Textos truncados de forma mais agressiva**
            data.append([
                sr.nome_setor[:15] + '...' if len(sr.nome_setor) > 15 else sr.nome_setor,
                sr.risco_descricao[:25] + '...' if len(sr.risco_descricao) > 25 else sr.risco_descricao,
                str(sr.probabilidade),
                str(sr.impacto),
                str(nivel),
                classificacao,
                prioridade
            ])

        # **MELHORIA: Colunas mais estreitas**
        col_widths = [2.2 * cm, 4 * cm, 1 * cm, 1 * cm, 1 * cm, 1.8 * cm, 1.8 * cm]
        table = Table(data, colWidths=col_widths, repeatRows=1)

        # Estilo da tabela com fontes menores
        style = TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#2c3e50')),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.white),
            ('ALIGN', (0, 0), (-1, 0), 'CENTER'),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, -1), 7),  # Reduzido de 8
            ('BOTTOMPADDING', (0, 0), (-1, 0), 10),  # Reduzido
            ('BACKGROUND', (0, 1), (-1, -1), colors.white),
            ('GRID', (0, 0), (-1, -1), 1, colors.HexColor('#bdc3c7')),
            ('ALIGN', (2, 1), (4, -1), 'CENTER'),
            ('ALIGN', (6, 1), (6, -1), 'CENTER'),
            ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.HexColor('#f8f9fa'), colors.white]),
        ])

        # Aplicar cores baseadas na classificação
        for i in range(1, len(data)):
            classificacao = data[i][5]
            if classificacao == "CRÍTICO":
                bg_color = colors.HexColor('#8e44ad')
                text_color = colors.white
            elif classificacao == "ALTO":
                bg_color = colors.HexColor('#e74c3c')
                text_color = colors.white
            elif classificacao == "MÉDIO":
                bg_color = colors.HexColor('#f39c12')
                text_color = colors.black
            else:
                bg_color = colors.HexColor('#27ae60')
                text_color = colors.black

            style.add('BACKGROUND', (5, i), (5, i), bg_color)
            style.add('TEXTCOLOR', (5, i), (5, i), text_color)
            style.add('BACKGROUND', (6, i), (6, i), bg_color)
            style.add('TEXTCOLOR', (6, i), (6, i), text_color)

        table.setStyle(style)
        self.story.append(table)
        self.story.append(Spacer(1, 0.3 * cm))  # Reduzido

        # **MELHORIA: Legenda mais compacta**
        legenda_text = """
        <b>LEGENDA:</b><br/>
        <font color="#27ae60">• BAIXO:</font> Risco aceitável<br/>
        <font color="#f39c12">• MÉDIO:</font> Risco moderado<br/>
        <font color="#e74c3c">• ALTO:</font> Risco significativo<br/>
        <font color="#8e44ad">• CRÍTICO:</font> Risco intolerável
        """
        self.story.append(Paragraph(legenda_text, self.styles['CustomNormal']))

    def adicionar_avaliacao_psicossocial(self):
        """Adiciona seção de avaliação psicossocial - OTIMIZADA"""
        self.story.append(Paragraph("6. AVALIAÇÃO DE RISCOS PSICOSSOCIAIS", self.styles['CustomHeading1']))

        if not self.psicossocial:
            self.story.append(Paragraph("Nenhuma avaliação psicossocial registrada.", self.styles['CustomNormal']))
            return

        for i, psico in enumerate(self.psicossocial, 1):
            # **MELHORIA: Caixa mais compacta para cada avaliação**
            avaliacao_text = f"""
            <b>AVALIAÇÃO {i}: {getattr(psico, 'setor', 'Setor não informado')}</b><br/>
            <b>Data:</b> {psico.data_avaliacao.strftime('%d/%m/%Y') if hasattr(psico, 'data_avaliacao') and psico.data_avaliacao else 'Não informada'}<br/>
            <b>Demanda:</b> {getattr(psico, 'demanda', 'N/I')} | 
            <b>Autonomia:</b> {getattr(psico, 'autonomia', 'N/I')} | 
            <b>Suporte:</b> {getattr(psico, 'suporte', 'N/I')}<br/>
            <b>Recomendações:</b> {getattr(psico, 'recomendacoes', 'Não informadas')}
            """
            
            self.story.append(Paragraph(avaliacao_text, self.styles['BoxStyle']))
            self.story.append(Spacer(1, 0.2 * cm))  # Reduzido

    def adicionar_secao_nr17_psicossocial(self):
        """Adiciona seção específica sobre NR-17 - OTIMIZADA"""
        self.story.append(Paragraph("7. ERGONOMIA E ASPECTOS PSICOSSOCIAIS - NR-17", self.styles['CustomHeading1']))
        
        # **MELHORIA: Texto mais conciso**
        nr17_text = """
         <b>7.1 Fundamentação Legal - NR-17</b><br/>
         A <b>NR-17</b> estabelece parâmetros para adaptação das condições de trabalho 
         às características psicofisiológicas dos trabalhadores, buscando promover 
         bem-estar, saúde e produtividade.<br/><br/>

         <b>Principais aspectos aplicáveis:</b><br/>
         • Ergonomia física: mobiliário, equipamentos, posturas, esforços repetitivos e iluminação adequada.<br/>
         • Ergonomia cognitiva: atenção, memória, percepção e processamento de informações.<br/>
         • Ergonomia organizacional: ritmo de trabalho, pausas, turnos e organização das tarefas.<br/>
         • Fatores psicossociais: estresse, ansiedade, burnout e relações interpessoais.<br/>
         • Avaliação de riscos: levantamento de cargas físicas e mentais no ambiente de trabalho.<br/>
         • Prevenção de acidentes e doenças ocupacionais relacionadas a esforços repetitivos.<br/>
         • Promoção da qualidade de vida no trabalho (QVT) e programas de bem-estar.<br/>
         • Suporte psicológico: acompanhamento de saúde mental e intervenção preventiva.<br/>
         • Treinamentos periódicos: ergonomia, gestão emocional e prevenção de estresse.<br/>
         • Monitoramento de indicadores: absenteísmo, turnover, queixas de fadiga e afastamentos.<br/>
         • Gestão de mudanças: impactos psicossociais em reestruturações e fusões.<br/>
         • Ações corretivas: adaptação de funções, mobiliário e carga de trabalho.<br/>
         • Cultura organizacional: ambiente inclusivo, seguro e equilibrado.<br/>
         • Supervisão empática: lideranças treinadas em escuta ativa e gestão de conflitos.<br/>
         • Conclusão: A NR-17 integra ergonomia física, cognitiva e organizacional para 
         sustentabilidade e bem-estar no trabalho.<br/>
    """

        
        self.story.append(Paragraph(nr17_text, self.styles['CustomNormal']))
        
        # Tabela de aspectos da NR-17 - MAIS COMPACTA
        aspectos_nr17 = [
            ["Item 17.1", "Análise ergonômica do trabalho"],
            ["Item 17.2", "Organização do trabalho"],
            ["Item 17.3", "Características psicofisiológicas"],
            ["Item 17.4", "Ritmo de trabalho"],
            ["Item 17.5", "Mobiliário e equipamentos"],
            ["Item 17.6", "Trabalho em turnos"],
            ["Item 17.7", "Pausas para descanso"]
        ]
        
        table = Table(aspectos_nr17, colWidths=[2.5 * cm, 12.5 * cm])  # Ajustado
        table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#9b59b6')),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.white),
            ('ALIGN', (0, 0), (0, -1), 'CENTER'),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, -1), 8),  # Reduzido
            ('BOTTOMPADDING', (0, 0), (-1, -1), 6),  # Reduzido
            ('BACKGROUND', (0, 1), (-1, -1), colors.white),
            ('GRID', (0, 0), (-1, -1), 1, colors.HexColor('#bdc3c7')),
            ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.HexColor('#f8f9fa'), colors.white])
        ]))
        
        self.story.append(table)
        self.story.append(Spacer(1, 0.3 * cm))  # Reduzido
        
        # Fatores psicossociais avaliados - MAIS COMPACTO
        fatores_text = """
        <b>7.2 Fatores Psicossociais Avaliados</b><br/>
        Avaliação contempla fatores de risco previstos na NR-17 e diretrizes internacionais:<br/><br/>
        """
        
        self.story.append(Paragraph(fatores_text, self.styles['CustomNormal']))
        
        fatores_data = [
            ["DEMANDA", "Volume e ritmo de trabalho"],
            ["AUTONOMIA", "Liberdade para decisões"],
            ["SUPORTE", "Relações com colegas"],
            ["REQUISITOS", "Clareza de funções"],
            ["RECOMPENSAS", "Reconhecimento"],
            ["JUSTIÇA", "Equidade nas decisões"],
            ["VALORES", "Alinhamento pessoal/organizacional"]
        ]
        
        fatores_table = Table(fatores_data, colWidths=[3 * cm, 12 * cm])  # Ajustado
        fatores_table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#3498db')),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.white),
            ('ALIGN', (0, 0), (-1, 0), 'CENTER'),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, -1), 8),  # Reduzido
            ('BOTTOMPADDING', (0, 0), (-1, -1), 6),  # Reduzido
            ('BACKGROUND', (0, 1), (-1, -1), colors.white),
            ('GRID', (0, 0), (-1, -1), 1, colors.HexColor('#bdc3c7')),
            ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.HexColor('#f8f9fa'), colors.white])
        ]))
        
        self.story.append(fatores_table)
        self.story.append(Spacer(1, 0.3 * cm))  # Reduzido
        
        # Comentários técnicos sobre NR-17 - MAIS COMPACTO
        comentarios_nr17 = """
        <b>COMENTÁRIOS TÉCNICOS - NR-17:</b><br/>
        <b>• Interface com Saúde Mental:</b> Inclui aspectos psicossociais após judicialização de casos.<br/>
        <b>• Prevenção:</b> Contribui para prevenção de Burnout, estresse, ansiedade e depressão.<br/>
        <b>• Indicadores:</b> Absenteísmo, turnover, conflitos, queixas de esgotamento.<br/>
        <b>• Obrigações:</b> NR-17, ISO 45003, Lei 13.467/2017, orientações MPT.<br/>
        <b>• Ações:</b> QVT, apoio psicológico, treinamentos, políticas anti-assédio.
        <b>• Interface com Saúde Mental:</b> Inclui aspectos psicossociais após judicialização de casos e diagnósticos de sofrimento laboral.<br/>
        <b>• Prevenção:</b> Atua na prevenção de Burnout, estresse ocupacional, ansiedade, depressão e fadiga crônica.<br/>
       <b>• Indicadores:</b> Absenteísmo, turnover, conflitos interpessoais, queixas de esgotamento e afastamentos médicos frequentes.<br/>
       <b>• Obrigações:</b> Conforme NR-17, ISO 45003, Lei 13.467/2017 e recomendações do MPT e OMS.<br/>
       <b>• Ações:</b> Implementar programas de Qualidade de Vida no Trabalho (QVT), apoio psicológico e gestão humanizada.<br/>
       <b>• Ergonomia Organizacional:</b> Analisar fatores de carga mental, ritmo de trabalho e relações interpessoais.<br/>
      <b>• Ergonomia Física:</b> Avaliar posturas, mobiliário, esforço repetitivo e iluminação adequada.<br/>
      <b>• Ergonomia Cognitiva:</b> Considerar atenção, memória, percepção e processamento de informações durante a jornada.<br/>
      <b>• Gestão de Fatores Psicossociais:</b> Monitorar clima organizacional, comunicação interna e assédio moral.<br/>
     <b>• Estratégias de Intervenção:</b> Implementar planos de ação com base em diagnósticos de ergonomia e saúde mental.<br/>
     <b>• Capacitação:</b> Treinamentos periódicos sobre ergonomia, gestão emocional e prevenção de estresse ocupacional.<br/>
     <b>• Análise Ergonômica do Trabalho (AET):</b> Deve ser revisada periodicamente com foco em aspectos mentais e organizacionais.<br/>
     <b>• Reintegração:</b> Garantir acolhimento e readaptação ergonômica de trabalhadores após afastamento psiquiátrico.<br/>
     <b>• Gestão de Mudanças:</b> Avaliar impactos psicossociais antes de reestruturações, fusões ou mudanças de processos.<br/>
     <b>• Supervisão:</b> Incentivar lideranças a adotar postura empática e escuta ativa frente às demandas emocionais da equipe.<br/>
     <b>• Indicadores de Melhoria:</b> Monitorar evolução dos índices de satisfação, produtividade e clima organizacional.<br/>
     <b>• Relatórios:</b> Documentar evidências das ações preventivas e corretivas em ergonomia e saúde mental.<br/>
     <b>• Cultura Organizacional:</b> Promover ambiente inclusivo, seguro e equilibrado entre demandas
     <b>• Conclusão:</b> A NR-17, ao integrar ergonomia física, cognitiva e organizacional, é essencial
    """
        
        self.story.append(Paragraph(comentarios_nr17, self.styles['NRBox']))
        self.story.append(Spacer(1, 0.3 * cm))  # Reduzido

    def adicionar_analise_psicossocial_avancada(self):
        """Adiciona análise psicossocial avançada - OTIMIZADA"""
        self.story.append(Paragraph("8. ANÁLISE AVANÇADA DE RISCOS PSICOSSOCIAIS", self.styles['CustomHeading1']))

        if not self.psicossocial:
            self.story.append(Paragraph("Não há dados psicossociais disponíveis para análise avançada.", 
                                      self.styles['CustomNormal']))
            return

        # Gráfico de análise psicossocial
        psicossocial_buffer = self.gerar_grafico_analise_psicossocial()
        if psicossocial_buffer:
            img = Image(psicossocial_buffer, width=14 * cm, height=12 * cm)  # Reduzido
            img.hAlign = 'CENTER'
            self.story.append(img)
            self.story.append(Spacer(1, 0.3 * cm))  # Reduzido

        # **MELHORIA: Interpretação mais concisa**
        interpretacao_text = """
        <b>8.1 Interpretação dos Resultados</b><br/>
        <b>• Demanda (Vermelho):</b> Escores >3.5 indicam pressão excessiva, risco de Burnout.<br/>
        <b>• Autonomia (Laranja):</b> Escores <2.5 sugerem microgerenciamento, baixa satisfação.<br/>
        <b>• Suporte (Verde):</b> Escores <2.0 indicam isolamento, fator protetor contra estresse.<br/><br/>
        
        <b>8.2 Recomendações Técnicas NR-17</b><br/>
        <b>Organizacionais:</b> Revisão de tarefas/prazos, gestão do tempo, metas realistas.<br/>
        <b>Relacionais:</b> Comunicação não-violenta, mentoria, liderança facilitadora.<br/>
        <b>Individuais:</b> PAE, gestão do estresse, resiliência, autocuidado.<br/><br/>
        
        <b>8.3 Indicadores de Monitoramento</b><br/>
        <b>Quantitativos:</b> Absenteísmo, turnover, afastamentos, pesquisas de clima.<br/>
        <b>Qualitativos:</b> Grupos focais, denúncias, mudanças comportamentais, feedback.<br/><br/>
        
        <b>Referências:</b> NR-17, ISO 45003, Lei 13.467/2017, MPT
        """
        
        self.story.append(Paragraph(interpretacao_text, self.styles['CustomNormal']))
        self.story.append(Spacer(1, 3.0 * cm))  # Reduzido

    def adicionar_quadro_responsabilidades(self):
        """Adiciona quadro de responsabilidades - OTIMIZADO"""
        self.story.append(Paragraph("9. QUADRO DE RESPONSABILIDADES - NR-1", self.styles['CustomHeading1']))
        
        # **MELHORIA: Texto introdutório mais conciso**
        responsabilidades_text = """
        <b>9.1 Atribuições conforme NR-1</b><br/>
        Distribuição de responsabilidades na implementação do PGR:<br/><br/>
        """
        
        self.story.append(Paragraph(responsabilidades_text, self.styles['CustomNormal']))
        
        # **MELHORIA: Tabela mais compacta**
        responsabilidades = [
            ["NÍVEL", "RESPONSABILIDADES", "PRAZOS", "INDICADORES"],
            ["Diretoria", "• Alocação recursos<br/>• Aprovação PGR", "Contínuo", "• Orçamento<br/>•Políticas"],
            ["Gerência", "• Implementação<br/>• Acompanhamento", "Mensal", "• Plano<br/>• Metas"],
            ["Supervisão", "• Aplicação medidas<br/>• Treinamento", "Semanal", "• Treinamentos<br/>• Riscos"],
            ["CIPA", "• Inspeções<br/>• Participação", "Quinzenal", "• Inspeções<br/>• Demandas"],
            ["Trabalhadores", "• Cumprimento<br/>• Reportar riscos","Diário","• Procedimentos<br/>• Relatórios"]
        ]
        
        table = Table(responsabilidades, colWidths=[2.9 * cm, 5.9 * cm, 2.9 * cm, 3.9 * cm])  # Ajustado
        table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#2c3e50')),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.white),
            ('ALIGN', (0, 0), (-1, 0), 'CENTER'),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, -1), 7),  # Reduzido
            ('BOTTOMPADDING', (0, 0), (-1, -1), 6),  # Reduzido
            ('BACKGROUND', (0, 1), (-1, -1), colors.white),
            ('GRID', (0, 0), (-1, -1), 1, colors.HexColor('#bdc3c7')),
            ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.HexColor('#f8f9fa'), colors.white]),
            ('VALIGN', (0, 0), (-1, -1), 'TOP'),
        ]))
        
        self.story.append(table)
        self.story.append(Spacer(1, 0.3 * cm))  # Reduzido

        # **MELHORIA: Considerações mais concisas**
        consideracoes_text = """
        <b>9.2 Responsabilidade Solidária (Art. 1.4 NR-1)</b><br/>
        Configura-se quando: contratação sem verificação, acesso sem proteção, 
        compartilhamento sem coordenação, subcontratação sem controle.<br/><br/>
        
        <b>9.3 Documentação (20 anos)</b><br/>
        Laudos, treinamentos, atas CIPA, programas, comunicações, relatórios.<br/><br/>
        
        <b>Penalidades:</b> Multas, embargos, interdições, ações cíveis/criminais.
        """
        
        self.story.append(Paragraph(consideracoes_text, self.styles['CustomNormal']))

    def adicionar_plano_acao(self):
        """Adiciona seção de plano de ação - OTIMIZADA"""
        self.story.append(Paragraph("10. PLANO DE AÇÃO E RECOMENDAÇÕES", self.styles['CustomHeading1']))

        total_riscos = len(self.setores_riscos)
        riscos_criticos = len([sr for sr in self.setores_riscos if sr.nivel_risco > 16])
        riscos_altos = len([sr for sr in self.setores_riscos if 12 < sr.nivel_risco <= 16])
        riscos_medios = len([sr for sr in self.setores_riscos if 6 < sr.nivel_risco <= 12])
        riscos_baixos = len([sr for sr in self.setores_riscos if sr.nivel_risco <= 6])

        # **MELHORIA: Análise mais concisa**
        analise_text = f"""
        <b>10.1 Análise Consolidada</b><br/>
        <b>Estatísticas:</b> Total: {total_riscos} | Críticos: {riscos_criticos} | 
        Altos: {riscos_altos} | Médios: {riscos_medios} | Baixos: {riscos_baixos}<br/><br/>

        <b>10.2 Estratégias de Tratamento</b><br/>
        <b>Críticos/Altos ({riscos_criticos + riscos_altos}):</b> Medidas imediatas, prazos 0-30 dias, acompanhamento semanal.<br/>
        <b>Médios ({riscos_medios}):</b> Planos detalhados, prazos 30-90 dias, monitoramento quinzenal.<br/>
        <b>Baixos ({riscos_baixos}):</b> Manutenção, revisão trimestral, ações oportunistas.<br/><br/>

        <b>10.3 Recomendações Gerais</b><br/>
        • Comitê de gerenciamento • Monitoramento contínuo • KPIs • Treinamentos • Revisão anual
        """

        self.story.append(Paragraph(analise_text, self.styles['CustomNormal']))
        self.story.append(Spacer(1, 0.3 * cm))  # Reduzido

    def adicionar_consideracoes_finais(self):
        """Adiciona seção de considerações finais - OTIMIZADA"""
        self.story.append(Paragraph("11. CONSIDERAÇÕES FINAIS", self.styles['CustomHeading1']))

        # **MELHORIA: Texto mais conciso**
        consideracoes_text = """
         <b>11.1 Conclusão</b><br/>
         Este PGR representa o compromisso da organização com segurança, saúde e 
         bem-estar dos colaboradores, proteção de ativos e continuidade dos negócios. 
         Ele consolida todas as análises de riscos, medidas de controle implementadas e 
         estratégias de mitigação, garantindo que cada área da empresa esteja alinhada 
         às Normas Regulamentadoras e boas práticas de SST.<br/><br/>

         <b>11.2 Próximos Passos</b><br/>
         • Implementar ações prioritárias identificadas na avaliação de riscos;<br/>
         • Monitorar a eficácia das medidas de controle existentes;<br/>
         • Atualizar periodicamente a análise de riscos e o inventário de EPIs;<br/>
         • Promover a cultura de gestão de riscos em todos os níveis hierárquicos;<br/>
         • Realizar treinamentos contínuos para capacitação dos colaboradores;<br/>
         • Revisar e atualizar procedimentos operacionais padrão (POPs) conforme necessário;<br/>
         • Estabelecer metas de redução de acidentes e incidentes, com acompanhamento trimestral.<br/><br/>

         <b>11.3 Compromisso da Direção</b><br/>
         A alta direção se compromete a:<br/>
         • Alocar recursos financeiros, humanos e materiais necessários para o PGR;<br/>
         • Garantir suporte irrestrito à implementação das ações de prevenção;<br/>
         • Incentivar a comunicação aberta sobre riscos e melhorias;<br/>
         • Monitorar indicadores de SST e cobrar resultados nas reuniões de gestão;<br/>
         • Garantir que todos os colaboradores entendam suas responsabilidades e direitos relacionados à segurança e saúde no trabalho.
         • Revisar periodicamente o PGR e adaptar estratégias conforme mudanças organizacionais ou legais;<br/>
         • Promover a integração entre áreas para a eficácia das medidas de controle;<br/>
         • Avaliar resultados das ações preventivas e reconhecer boas práticas;<br/>
         • Estimular a cultura de segurança e responsabilidade compartilhada entre todos os colaboradores
         <b>11.4 Recomendações Finais</b><br/>
         • Revisar continuamente todos os processos de SST e atualizar o PGR sempre que necessário;<br/>
         • Incentivar o reporte de riscos e quase-acidentes por todos os colaboradores;<br/>
         • Implementar campanhas de conscientização sobre segurança e ergonomia;<br/>
         • Fortalecer a comunicação entre áreas para prevenção de incidentes;<br/>
         • Realizar auditorias internas periódicas para verificar conformidade;<br/>
         • Garantir a manutenção preventiva de equipamentos e EPIs;<br/>
         • Promover a saúde mental e qualidade de vida no trabalho;<br/>
         • Avaliar e ajustar políticas de trabalho remoto ou híbrido quando aplicável;<br/>
          • Estabelecer indicadores de desempenho de segurança mensuráveis e periódicos;<br/>
         • Registrar e divulgar boas práticas de SST entre todas as unidades da organização.

        """


        self.story.append(Paragraph(consideracoes_text, self.styles['CustomNormal']))
        self.story.append(Spacer(1, 0.5 * cm))  # Reduzido

        # Assinatura final
        self.story.append(Paragraph("___________________________________", 
                                  ParagraphStyle('', alignment=1)))
        self.story.append(Paragraph("<b>Diretor Responsável</b>", 
                                  ParagraphStyle('', alignment=1, spaceBefore=8)))  # Reduzido

    def criar_rodape_cabecalho_primeira_pagina(self, canvas, doc):
        """Apenas rodapé na primeira página (capa)"""
        self.criar_rodape(canvas, doc)

    def criar_cabecalho_rodape_later(self, canvas, doc):
        """Cabeçalho e rodapé nas demais páginas"""
        self.criar_cabecalho(canvas, doc)
        self.criar_rodape(canvas, doc)

    def gerar_pdf(self):
        """Gera o PDF completo"""
        try:
            self.doc.build(
                self.story,
                onFirstPage=self.criar_rodape_cabecalho_primeira_pagina,
                onLaterPages=self.criar_cabecalho_rodape_later
            )
            return True
        except Exception as e:
            print(f"Erro ao gerar PDF (Arquivo: {self.filename}): {e}")
            return False

    def gerar_relatorio_completo(self):
        """Gera o relatório completo do PGR com todas as seções OTIMIZADAS"""
        # Página de título
        self.adicionar_pagina_titulo()
        
        # Sumário executivo
        self.adicionar_sumario()
        self.story.append(PageBreak())
        
        # Seção NR-1
        self.adicionar_secao_nr1()
        self.story.append(PageBreak())
        
        # Dados da empresa
        self.adicionar_dados_empresa()
        self.story.append(Spacer(1, 0.5 * cm))  # Reduzido

        # Análise estatística
        self.adicionar_analise_estatistica()
        self.story.append(PageBreak())

        # Inventário de riscos
        self.adicionar_inventario_riscos()
        self.story.append(Spacer(1, 0.5 * cm))  # Reduzido

        # Avaliação psicossocial básica
        self.adicionar_avaliacao_psicossocial()
        self.story.append(Spacer(1, 0.5 * cm))  # Reduzido
        
        # Seção NR-17
        self.adicionar_secao_nr17_psicossocial()
        self.story.append(PageBreak())
        
        # Análise psicossocial avançada
        self.adicionar_analise_psicossocial_avancada()
        self.story.append(PageBreak())
        
        # Quadro de responsabilidades
        self.adicionar_quadro_responsabilidades()
        self.story.append(PageBreak())

        # Plano de ação
        self.adicionar_plano_acao()
        self.story.append(Spacer(1, 0.5 * cm))  # Reduzido
        
        # Considerações finais
        self.adicionar_consideracoes_finais()

        return self.gerar_pdf()


def gerar_relatorio_pgr(empresa_id):
    """Função principal para gerar relatório PGR"""
    try:
        empresa = Empresa.query.get(empresa_id)
        if not empresa:
            return False, "Empresa não encontrada"

        setores_riscos = SetorRisco.query.order_by(SetorRisco.nivel_risco.desc()).all()
        psicossocial = Psicossocial.query.order_by(Psicossocial.data_avaliacao.desc()).all()

        safe_name = "".join(c for c in empresa.razao_social if c.isalnum() or c in (' ', '_')).rstrip()
        filename = f"PGR_{safe_name.replace(' ', '_')}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.pdf"

        generator = PGRPDFGenerator(filename, empresa, setores_riscos, psicossocial)
        success = generator.gerar_relatorio_completo()

        if success:
            return True, filename
        else:
            return False, f"Erro interno ao gerar o arquivo PDF: {filename}"

    except Exception as e:
        print(f"Erro crítico ao gerar relatório PGR: {e}")
        return False, f"Erro crítico: {str(e)}"