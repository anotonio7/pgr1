class Empresa:
    def __init__(self):
        self.razao_social = ""
        self.nome_fantasia = ""
        self.cnpj = ""
        self.cnae_principal = ""
        self.cnae_descricao = ""
        self.cep = ""
        self.endereco = ""
        self.numero = ""
        self.bairro = ""
        self.cidade = ""
        self.estado = ""
        self.telefone = ""
        self.email = ""
        self.grau_risco = ""
        self.numero_funcionarios = ""
        self.atividade_principal = ""
        self.setores = []
        self.data_constituicao = ""

class Profissional:
    def __init__(self):
        self.nome = ""
        self.registro = ""
        self.formacao = ""
        self.cargo = ""
        self.assinatura_path = ""