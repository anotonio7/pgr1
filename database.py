from flask_sqlalchemy import SQLAlchemy
from datetime import datetime

db = SQLAlchemy()

class Empresa(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    razao_social = db.Column(db.String(200), nullable=False)
    cnpj = db.Column(db.String(20))
    endereco = db.Column(db.Text)
    data_cadastro = db.Column(db.DateTime, default=datetime.utcnow)

    def __repr__(self):
        return f'<Empresa {self.razao_social}>'

class SetorRisco(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    nome_setor = db.Column(db.String(100), nullable=False)
    funcoes_setor = db.Column(db.Text)
    risco_descricao = db.Column(db.String(200), nullable=False)
    probabilidade = db.Column(db.Integer, nullable=False)
    impacto = db.Column(db.Integer, nullable=False)
    nivel_risco = db.Column(db.Integer, nullable=False)
    data_registro = db.Column(db.DateTime, default=datetime.utcnow)

    def __repr__(self):
        return f'<SetorRisco {self.nome_setor} - Nível {self.nivel_risco}>'

class Psicossocial(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    setor = db.Column(db.String(100), nullable=False)
    demanda = db.Column(db.Text, nullable=False)
    autonomia = db.Column(db.String(50), nullable=False)
    suporte = db.Column(db.String(50), nullable=False)
    data_avaliacao = db.Column(db.DateTime, default=datetime.utcnow)

    def __repr__(self):
        return f'<Psicossocial {self.setor}>'

def init_db(app):
    db.init_app(app)
    with app.app_context():
        db.create_all()