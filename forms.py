# Arquivo: forms.py (COMPLETO E FINAL)

from flask_wtf import FlaskForm
from wtforms import (
    StringField, SubmitField, TextAreaField, SelectField, 
    DateField, FloatField, IntegerField, PasswordField, BooleanField
)
from wtforms.validators import DataRequired, InputRequired, Length, NumberRange, EqualTo, ValidationError, Optional
from wtforms_sqlalchemy.fields import QuerySelectField
from datetime import date

from models import Categoria, Cliente, Produto, db, Funcionario


# --- FORMULÁRIOS DE AUTENTICAÇÃO ---

class RegisterForm(FlaskForm):
    """Formulário para registrar novos funcionários (adaptado do)"""
    username = StringField('Nome de Usuário (Funcionário)', 
                           validators=[DataRequired(), Length(min=4, max=80)])
    password = PasswordField('Senha', 
                             validators=[DataRequired(), Length(min=6)])
    confirm_password = PasswordField('Confirmar Senha', 
                                     validators=[DataRequired(), EqualTo('password', message='As senhas devem ser iguais.')])
    role = SelectField('Privilégio', 
                       choices=[('Funcionario', 'Funcionário(a)'), ('Dona', 'Dona')], 
                       validators=[DataRequired()], default='Funcionario')
    submit = SubmitField('Registrar Novo Funcionário')

    def validate_username(self, username):
        user = Funcionario.query.filter_by(username=username.data).first()
        if user:
            raise ValidationError('Este nome de usuário já existe. Por favor, escolha outro.')

class LoginForm(FlaskForm):
    """Formulário de login (adaptado do)"""
    username = StringField('Nome de Usuário', validators=[DataRequired()])
    password = PasswordField('Senha', validators=[DataRequired()])
    remember = BooleanField('Lembrar-me')
    submit = SubmitField('Entrar')


class ChangePasswordForm(FlaskForm):
    """Formulário para o próprio usuário alterar sua senha"""
    senha_antiga = PasswordField('Senha Antiga', 
                                 validators=[DataRequired()])
    nova_senha = PasswordField('Nova Senha', 
                               validators=[DataRequired(), Length(min=6)])
    confirmar_nova_senha = PasswordField('Confirmar Nova Senha', 
                                         validators=[DataRequired(), EqualTo('nova_senha', message='As novas senhas devem ser iguais.')])
    submit = SubmitField('Alterar Minha Senha')


# --- FUNÇÕES QUERY (Para os formulários) ---
def categorias_query():
    return Categoria.query.order_by(Categoria.nome).all()

def funcionarios_query():
    return Funcionario.query.order_by(Funcionario.username).all()


# --- FORMULÁRIOS DE GESTÃO ---

class CategoriaForm(FlaskForm):
    nome = StringField('Nome da Categoria', validators=[DataRequired(), Length(max=100)])
    submit = SubmitField('Salvar Categoria')

class ClienteForm(FlaskForm):
    nome = StringField('Nome do Cliente', validators=[DataRequired(), Length(max=100)])
    cpf = StringField('CPF', validators=[Optional(), Length(max=14)])
    telefone = StringField('Telefone / WhatsApp', validators=[Optional(), Length(max=20)])
    tipo = SelectField('Tipo de Cliente', 
                       choices=[('Comum', 'Comum'), ('VIP', 'VIP')], 
                       validators=[DataRequired()], default='Comum')
    submit = SubmitField('Salvar Cliente')

class ProdutoForm(FlaskForm):
    nome = StringField('Nome do Produto', validators=[DataRequired(), Length(max=200)])
    sku = StringField('SKU (Código)', validators=[Optional(), Length(max=100)])
    descricao = TextAreaField('Descrição')
    categoria = QuerySelectField(
        'Categoria', 
        query_factory=categorias_query,
        get_label='nome',
        allow_blank=True,
        blank_text='-- Nenhuma Categoria --',
        validators=[Optional()]
    )
    preco_venda = FloatField('Preço de Venda (R$)', 
                             validators=[InputRequired(message="Preço obrigatório."), NumberRange(min=0.0)])
    preco_custo = FloatField('Preço de Custo (R$) (Opcional)', 
                             validators=[Optional(), NumberRange(min=0.0)])
    estoque = IntegerField('Estoque Atual', 
                           validators=[InputRequired(message="Estoque obrigatório."), NumberRange(min=0)], 
                           default=0)
    submit = SubmitField('Salvar Produto')


class PromocaoForm(FlaskForm):
    """Formulário para criar Promoções/Eventos (baseado no PlanoDeAulaForm)"""
    titulo = StringField('Título da Promoção/Evento', validators=[DataRequired(), Length(max=100)])
    descricao = TextAreaField('Descrição')
    data_inicio = DateField('Data de Início', default=date.today, validators=[DataRequired()])
    data_fim = DateField('Data de Fim', validators=[Optional()])
    
    tipo_desconto = SelectField('Tipo de Desconto', 
                                choices=[('Nenhum', 'Nenhum (Apenas Evento)'), 
                                         ('percentual', 'Percentual (%)'), 
                                         ('valor_fixo', 'Valor Fixo (R$)')],
                                default='Nenhum')
    
    valor_desconto = FloatField('Valor do Desconto', 
                                validators=[Optional(), NumberRange(min=0.0)], 
                                default=0.0)
    
    # *** CAMPO ATUALIZADO ***
    id_categoria_alvo = QuerySelectField(
        'Aplicar à Categoria (Opcional)',
        query_factory=categorias_query,
        get_label='nome',
        allow_blank=True,
        blank_text='-- Todas as Categorias --'
    )
    
    submit = SubmitField('Salvar Promoção/Evento')


class AddEstoqueForm(FlaskForm):
    quantidade = IntegerField('Quantidade a Adicionar', 
                              validators=[InputRequired(message="Insira uma quantidade (pode ser negativa para remover).")],
                              default=1)
    observacao = TextAreaField('Observação (Opcional)',
                               validators=[Optional(), Length(max=500)],
                               placeholder="Ex: Recebimento fornecedor X, Nota Fiscal 123...")
    submit = SubmitField('Confirmar Entrada no Estoque')


# --- FORMULÁRIOS DE RELATÓRIOS ---

class RelatorioVendasForm(FlaskForm):
    """Formulário para filtrar os relatórios de vendas E lucratividade"""
    data_inicio = DateField('Data Início', validators=[DataRequired()], default=date.today)
    data_fim = DateField('Data Fim', validators=[DataRequired()], default=date.today)
    id_funcionario = QuerySelectField(
        'Filtrar por Funcionário',
        query_factory=funcionarios_query,
        get_label='username',
        allow_blank=True,
        blank_text='-- Todos os Funcionários --'
    )
    # *** BOTÕES ATUALIZADOS ***
    submit_vendas = SubmitField('Gerar Relatório de Vendas')
    submit_lucro = SubmitField('Gerar Relatório de Lucro')


class RelatorioEstoqueForm(FlaskForm):
    id_categoria = QuerySelectField(
        'Filtrar por Categoria',
        query_factory=categorias_query,
        get_label='nome',
        allow_blank=True,
        blank_text='-- Todas as Categorias --'
    )
    submit_estoque = SubmitField('Gerar Relatório de Estoque')


# ===================================
#     *** NOVA CLASSE ADICIONADA ***
# ===================================
class EditFuncionarioForm(FlaskForm):
    """Formulário para Donas editarem outros funcionários"""
    username = StringField('Nome de Usuário', 
                           validators=[DataRequired(), Length(min=4, max=80)])
    role = SelectField('Privilégio', 
                       choices=[('Funcionario', 'Funcionário(a)'), ('Dona', 'Dona')], 
                       validators=[DataRequired()])
    submit = SubmitField('Salvar Alterações')

    # Validação para garantir que o username não seja duplicado
    def __init__(self, original_username, *args, **kwargs):
        super(EditFuncionarioForm, self).__init__(*args, **kwargs)
        self.original_username = original_username

    def validate_username(self, username):
        if username.data != self.original_username:
            user = Funcionario.query.filter_by(username=self.username.data).first()
            if user:
                raise ValidationError('Este nome de usuário já está em uso.')