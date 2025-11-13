# Arquivo: models.py (COMPLETO E FINAL)

from flask_sqlalchemy import SQLAlchemy
from flask_login import UserMixin 
from datetime import datetime

db = SQLAlchemy() 

class Funcionario(db.Model, UserMixin):
    __tablename__ = 'funcionarios'
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=False)
    password_hash = db.Column(db.String(128), nullable=False) 
    role = db.Column(db.String(50), nullable=False, default='Funcionario') 
    
    vendas = db.relationship('Venda', backref='vendedor', lazy=True)
    logs_estoque = db.relationship('LogEstoque', backref='funcionario', lazy=True)

    def __repr__(self):
        return f'<Funcionario {self.username}>'

class Categoria(db.Model):
    __tablename__ = 'categorias'
    id = db.Column(db.Integer, primary_key=True)
    nome = db.Column(db.String(100), nullable=False, unique=True)
    produtos = db.relationship('Produto', backref='categoria', lazy=True, cascade='all, delete-orphan')

    def __repr__(self):
        return f'<Categoria {self.nome}>'

class Cliente(db.Model):
    __tablename__ = 'clientes'
    id = db.Column(db.Integer, primary_key=True)
    nome = db.Column(db.String(100), nullable=False)
    cpf = db.Column(db.String(14), unique=True, nullable=True)
    telefone = db.Column(db.String(20), nullable=True)
    data_cadastro = db.Column(db.Date, default=datetime.utcnow)
    tipo = db.Column(db.String(20), nullable=False, default='Comum')
    vendas = db.relationship('Venda', backref='cliente', lazy=True)
    
    def __repr__(self):
        return f'<Cliente {self.nome}>'

class Produto(db.Model):
    __tablename__ = 'produtos'
    id = db.Column(db.Integer, primary_key=True)
    sku = db.Column(db.String(100), unique=True, nullable=True)
    nome = db.Column(db.String(200), nullable=False)
    descricao = db.Column(db.Text, nullable=True)
    preco_custo = db.Column(db.Float, nullable=True) # Para calcular lucro
    preco_venda = db.Column(db.Float, nullable=False)
    estoque = db.Column(db.Integer, nullable=False, default=0) 
    
    id_categoria = db.Column(db.Integer, db.ForeignKey('categorias.id'), nullable=True)
    
    itens_vendidos = db.relationship('ItemVenda', backref='produto', lazy=True)
    logs_estoque = db.relationship('LogEstoque', backref='produto', lazy=True)

    def __repr__(self):
        return f'<Produto {self.nome}>'

class Venda(db.Model):
    __tablename__ = 'vendas'
    id = db.Column(db.Integer, primary_key=True)
    data = db.Column(db.DateTime, nullable=False, default=datetime.utcnow)
    
    # --- VALORES ATUALIZADOS ---
    valor_bruto = db.Column(db.Float, nullable=False) # Subtotal (sem descontos)
    valor_desconto = db.Column(db.Float, nullable=True, default=0.0) # Valor do desconto aplicado
    valor_final = db.Column(db.Float, nullable=False) # Valor que o cliente pagou (Bruto - Desconto)
    # 'valor_total' foi substituído por 'valor_final'
    
    forma_pagamento = db.Column(db.String(50), nullable=True)
    
    id_funcionario = db.Column(db.Integer, db.ForeignKey('funcionarios.id'))
    id_cliente = db.Column(db.Integer, db.ForeignKey('clientes.id'), nullable=True)
    
    itens = db.relationship('ItemVenda', backref='venda', lazy=True, cascade='all, delete-orphan')

    def __repr__(self):
        return f'<Venda {self.id} - R$ {self.valor_final}>'


class ItemVenda(db.Model):
    __tablename__ = 'itens_venda'
    id = db.Column(db.Integer, primary_key=True)
    id_venda = db.Column(db.Integer, db.ForeignKey('vendas.id'), nullable=False)
    id_produto = db.Column(db.Integer, db.ForeignKey('produtos.id'), nullable=False)
    
    quantidade = db.Column(db.Integer, nullable=False)
    preco_unitario_na_venda = db.Column(db.Float, nullable=False) # Preço original (sem desconto)
    
    # --- NOVAS COLUNAS PARA LUCRO E PROMOÇÕES ---
    custo_unitario_na_venda = db.Column(db.Float, nullable=True) # Para o relatório de lucro
    desconto_aplicado = db.Column(db.Float, nullable=True, default=0.0) # Valor do desconto neste item

    def __repr__(self):
        return f'<ItemVenda Venda:{self.id_venda} Produto:{self.id_produto}>'


class Promocao(db.Model):
    __tablename__ = 'promocoes'
    id = db.Column(db.Integer, primary_key=True)
    titulo = db.Column(db.String(100), nullable=False)
    descricao = db.Column(db.Text, nullable=True)
    data_inicio = db.Column(db.Date)
    data_fim = db.Column(db.Date)
    
    tipo_desconto = db.Column(db.String(50)) # 'percentual' ou 'valor_fixo'
    valor_desconto = db.Column(db.Float)
    
    # --- NOVA COLUNA PARA DIRECIONAR A PROMOÇÃO ---
    # Se for nulo, aplica-se a TODOS os produtos.
    id_categoria_alvo = db.Column(db.Integer, db.ForeignKey('categorias.id'), nullable=True)
    categoria_alvo = db.relationship('Categoria')

    def __repr__(self):
        return f'<Promocao {self.titulo}>'


class LogEstoque(db.Model):
    """ Tabela para auditar todas as entradas e saídas de estoque """
    __tablename__ = 'logs_estoque'
    id = db.Column(db.Integer, primary_key=True)
    data = db.Column(db.DateTime, nullable=False, default=datetime.utcnow)
    
    id_produto = db.Column(db.Integer, db.ForeignKey('produtos.id'), nullable=False)
    id_funcionario = db.Column(db.Integer, db.ForeignKey('funcionarios.id'), nullable=False)
    
    quantidade_alterada = db.Column(db.Integer, nullable=False) 
    novo_estoque_total = db.Column(db.Integer, nullable=False) 
    
    motivo = db.Column(db.String(100), nullable=False) 
    observacao = db.Column(db.Text, nullable=True) 

    def __repr__(self):
        return f'<LogEstoque Prod:{self.id_produto} Qtd:{self.quantidade_alterada}>'