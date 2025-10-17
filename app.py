from flask import Flask, render_template, request, jsonify, send_file
import os
from datetime import datetime
from database import db, init_db, Empresa, SetorRisco, Psicossocial
from pdf_generator import gerar_relatorio_pgr

# ===============================================
# CORREÇÃO CRÍTICA PARA AMBIENTES SEM GUI (FLASK)
# Força Matplotlib a usar o backend Agg (sem GUI)
import matplotlib

matplotlib.use('Agg')
# ===============================================

app = Flask(__name__)
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///pgr_database.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

# Inicializar banco de dados
init_db(app)


@app.route('/')
def index():
    return render_template('index.html')


# API Routes
@app.route('/api/empresa', methods=['GET', 'POST'])
def empresa():
    if request.method == 'POST':
        data = request.json
        try:
            # Tenta encontrar a primeira empresa (PGR geralmente é para 1 empresa)
            empresa_existente = Empresa.query.first()

            # Dados a serem salvos/atualizados
            razao_social = data.get('razaoSocial', '')
            cnpj = data.get('cnpj', '')
            endereco = data.get('endereco', '')

            if empresa_existente:
                # Atualizar
                empresa_existente.razao_social = razao_social
                empresa_existente.cnpj = cnpj
                empresa_existente.endereco = endereco
            else:
                # Inserir
                nova_empresa = Empresa(
                    razao_social=razao_social,
                    cnpj=cnpj,
                    endereco=endereco
                )
                db.session.add(nova_empresa)

            db.session.commit()
            return jsonify({"status": "success", "message": "Empresa salva com sucesso"})

        except Exception as e:
            db.session.rollback()
            return jsonify({"status": "error", "message": f"Erro ao salvar empresa: {str(e)}"}), 500

    else:  # GET
        empresa = Empresa.query.first()
        if empresa:
            return jsonify({
                "empresa": {
                    "razaoSocial": empresa.razao_social,
                    "cnpj": empresa.cnpj,
                    "endereco": empresa.endereco
                }
            })
        # Retorna objeto vazio se não houver empresa, para consistência no frontend
        return jsonify({"empresa": {
            "razaoSocial": "",
            "cnpj": "",
            "endereco": ""
        }})


@app.route('/api/setor', methods=['POST'])
def salvar_setor():
    data = request.json
    try:
        # Garante que os valores são inteiros, usando 0 como fallback se não for válido
        probabilidade = int(data.get('riscoProbabilidade') or 0)
        impacto = int(data.get('riscoImpacto') or 0)
        nivel_risco = probabilidade * impacto

        novo_setor = SetorRisco(
            nome_setor=data.get('nomeSetor', ''),
            funcoes_setor=data.get('funcaoSetor', ''),
            risco_descricao=data.get('riscoDescricao', ''),
            probabilidade=probabilidade,
            impacto=impacto,
            nivel_risco=nivel_risco
        )

        db.session.add(novo_setor)
        db.session.commit()

        return jsonify({"status": "success", "message": "Setor e risco cadastrados com sucesso"})

    except ValueError:
        db.session.rollback()
        return jsonify({"status": "error", "message": "Probabilidade ou Impacto devem ser números inteiros."}), 400

    except Exception as e:
        db.session.rollback()
        return jsonify({"status": "error", "message": f"Erro ao salvar setor: {str(e)}"}), 500


@app.route('/api/setores', methods=['GET'])
def obter_setores():
    try:
        # O uso de .desc() está correto, listando os mais recentes primeiro
        setores = SetorRisco.query.order_by(SetorRisco.data_registro.desc()).all()
        setores_data = []
        for setor in setores:
            setores_data.append({
                'nome': setor.nome_setor,
                'funcoes': setor.funcoes_setor,
                'risco': {
                    'descricao': setor.risco_descricao,
                    'probabilidade': setor.probabilidade,
                    'impacto': setor.impacto,
                    'nivel': setor.nivel_risco
                }
            })

        return jsonify({"setores": setores_data})

    except Exception as e:
        return jsonify({"status": "error", "message": f"Erro ao carregar setores: {str(e)}"}), 500


@app.route('/api/psicossocial', methods=['POST'])
def salvar_psicossocial():
    data = request.json
    try:
        nova_avaliacao = Psicossocial(
            setor=data.get('setorPsico', ''),
            demanda=data.get('demandaPsico', ''),
            autonomia=data.get('autonomiaPsico', ''),
            suporte=data.get('suportePsico', '')
        )

        db.session.add(nova_avaliacao)
        db.session.commit()

        return jsonify({"status": "success", "message": "Avaliação psicossocial registrada com sucesso"})

    except Exception as e:
        db.session.rollback()
        return jsonify({"status": "error", "message": f"Erro ao salvar avaliação: {str(e)}"}), 500


@app.route('/api/psicossocial', methods=['GET'])
def obter_psicossocial():
    try:
        avaliacoes = Psicossocial.query.order_by(Psicossocial.data_avaliacao.desc()).all()
        avaliacoes_data = []
        for av in avaliacoes:
            avaliacoes_data.append({
                'setor': av.setor,
                'demanda': av.demanda,
                'autonomia': av.autonomia,
                'suporte': av.suporte
            })

        return jsonify({"avaliacoes": avaliacoes_data})

    except Exception as e:
        return jsonify({"status": "error", "message": f"Erro ao carregar avaliações: {str(e)}"}), 500


@app.route('/api/limpar', methods=['POST'])
def limpar_dados():
    try:
        # Limpar todas as tabelas: SetorRisco, Psicossocial e EMPRESA
        SetorRisco.query.delete()
        Psicossocial.query.delete()
        Empresa.query.delete()  # <-- Adicionado para limpar também a empresa
        db.session.commit()

        return jsonify({"status": "success", "message": "Dados limpos com sucesso"})

    except Exception as e:
        db.session.rollback()
        return jsonify({"status": "error", "message": f"Erro ao limpar dados: {str(e)}"}), 500


@app.route('/api/gerar-pdf', methods=['POST'])
def gerar_pdf():
    try:
        empresa = Empresa.query.first()
        if not empresa:
            return jsonify({"status": "error", "message": "Cadastre os dados da empresa primeiro"}), 400

        # Assumindo que 'gerar_relatorio_pgr' retorna (True, filename) ou (False, error_message)
        success, result = gerar_relatorio_pgr(empresa.id)

        if success:
            return jsonify({
                "status": "success",
                "message": "PDF gerado com sucesso",
                "filename": result  # 'result' é o nome do arquivo gerado
            })
        else:
            # 'result' é a mensagem de erro neste caso
            return jsonify({"status": "error", "message": result}), 500

    except Exception as e:
        print("❌ Erro ao gerar PDF:", e)
        return jsonify({"status": "error", "message": f"Erro ao gerar PDF: {str(e)}"}), 500


@app.route('/download-pdf/<filename>')
def download_pdf(filename):
    # Certifique-se de que o PDF está salvo no diretório raiz ou em um diretório acessível
    try:
        # send_file é o ideal para servir arquivos. as_attachment=True força o download
        return send_file(filename, as_attachment=True)
    except FileNotFoundError:
        return jsonify({"status": "error", "message": "Arquivo não encontrado."}), 404
    except Exception as e:
        return jsonify({"status": "error", "message": f"Erro ao baixar PDF: {str(e)}"}), 500


# Nova rota para servir o conteúdo técnico NR-1 e NR-17
@app.route('/conteudo-tecnico')
def conteudo_tecnico():
    return """
    <!DOCTYPE html>
    <html lang="pt-BR">
    <head>
        <meta charset="UTF-8">
        <meta name="viewport" content="width=device-width, initial-scale=1.0">
        <title>Conteúdo Técnico - NR-1 e NR-17</title>
        <style>
            body { font-family: Arial, sans-serif; margin: 40px; line-height: 1.6; }
            .nr-article { margin-bottom: 40px; padding: 20px; border-left: 4px solid #3498db; background: #f8f9fa; }
            h1, h2, h3 { color: #2c3e50; }
            .legal-reference { background: #e8f4fc; padding: 15px; margin: 15px 0; border-left: 4px solid #3498db; }
            .compliance-checklist { background: #f0f8f0; padding: 15px; margin: 15px 0; border-left: 4px solid #27ae60; }
        </style>
    </head>
    <body>
        <h1>📚 Conteúdo Técnico - NR-1 e NR-17 (30 Páginas)</h1>

        <div class="nr-article">
            <h2>1. INTRODUÇÃO AO SISTEMA DE NORMAS REGULAMENTADORAS</h2>
            <div class="legal-reference">
                <strong>Referência Legal:</strong> Portaria MTb n.º 3.214, de 08 de junho de 1978
            </div>
            <p>O Sistema de Normas Regulamentadoras (NRs) constitui o principal instrumento normativo do Ministério do Trabalho e Emprego para regulamentar as disposições contidas no Capítulo V, Título II, da Consolidação das Leis do Trabalho (CLT), que trata da Segurança e Medicina do Trabalho.</p>

            <h3>1.1 Contexto Histórico e Evolução</h3>
            <p>As Normas Regulamentadoras foram estabelecidas pela Portaria MTb n.º 3.214/78, representando um marco na evolução da legislação de segurança e saúde no trabalho no Brasil.</p>

            <h3>1.2 Hierarquia e Estrutura do Sistema NR</h3>
            <p>O sistema possui uma estrutura hierárquica bem definida, onde a <strong>NR-1</strong> atua como norma geral, estabelecendo os princípios fundamentais e o campo de aplicação para todas as demais normas.</p>
        </div>

        <!-- Adicione mais 29 páginas de conteúdo seguindo o mesmo padrão -->
        <div class="nr-article">
            <h2>2. NR-1 - DISPOSIÇÕES GERAIS E GESTÃO DE RISCOS OCUPACIONAIS</h2>
            <div class="legal-reference">
                <strong>Atualização:</strong> Portaria SEPRT n.º 6.734, de 09 de março de 2020
            </div>
            <p>Conteúdo completo da NR-1...</p>
        </div>

        <!-- Continue com as demais páginas... -->

        <div style="text-align: center; margin-top: 50px;">
            <a href="/" style="background: #3498db; color: white; padding: 10px 20px; text-decoration: none; border-radius: 5px;">
                ← Voltar para o Sistema PGR
            </a>
        </div>
    </body>
    </html>
    """


if __name__ == '__main__':
    # Criar diretório para templates se não existir
    if not os.path.exists('templates'):
        os.makedirs('templates')

    # debug=True é ótimo para desenvolvimento
    app.run(debug=True, port=5000)