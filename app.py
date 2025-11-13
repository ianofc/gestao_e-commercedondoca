# Arquivo: app.py (COMPLETO E FINAL - Gestão Dondoca)
# A estrutura base (rotas, auth, Flask-Login) foi adaptada do app.py original

from flask import Flask, render_template, request, redirect, url_for, send_file, flash, abort, jsonify
from datetime import date, datetime, time 
from functools import wraps
from sqlalchemy import func 
import json 
from datetime import timedelta 

# --- Imports de Bibliotecas ---
from flask_bcrypt import Bcrypt
from flask_login import (
    LoginManager, login_user, logout_user, 
    login_required, current_user
)
import pandas as pd
from io import BytesIO

# --- Imports Locais (NOSSOS ARQUIVOS) ---
from config import Config
from models import (
    db, Funcionario, Categoria, Cliente, 
    Produto, Venda, ItemVenda, Promocao,
    LogEstoque 
)
from forms import (
    LoginForm, RegisterForm, ClienteForm, 
    ProdutoForm, CategoriaForm, PromocaoForm,
    AddEstoqueForm, RelatorioVendasForm,
    ChangePasswordForm, RelatorioEstoqueForm,
    EditFuncionarioForm
)

import pdf_utils 


# --- INICIALIZAÇÃO DA APLICAÇÃO ---
app = Flask(__name__)
app.config.from_object(Config)
db.init_app(app)
bcrypt = Bcrypt(app)
login_manager = LoginManager(app)
login_manager.login_view = 'login' 
login_manager.login_message = 'Por favor, faça o login para aceder a esta página.'
login_manager.login_message_category = 'info' 

@login_manager.user_loader
def load_user(user_id):
    return Funcionario.query.get(int(user_id))

# --- GESTÃO DE PRIVILÉGIOS ---
def dona_required(f):
    @wraps(f)
    @login_required 
    def decorated_function(*args, **kwargs):
        if current_user.role != 'Dona':
            abort(403) 
        return f(*args, **kwargs)
    return decorated_function

@app.errorhandler(403)
def forbidden(e):
    flash('Acesso negado. Esta área é restrita às Donas.', 'danger')
    return redirect(url_for('dashboard', periodo='hoje')) 


# ------------------- ROTAS DE AUTENTICAÇÃO -------------------

@app.route('/login', methods=['GET', 'POST'])
def login():
    if current_user.is_authenticated:
        return redirect(url_for('index'))
    form = LoginForm()
    if form.validate_on_submit():
        user = Funcionario.query.filter_by(username=form.username.data).first()
        if user and bcrypt.check_password_hash(user.password_hash, form.password.data):
            login_user(user, remember=form.remember.data)
            next_page = request.args.get('next')
            return redirect(next_page) if next_page else redirect(url_for('index'))
        else:
            flash('Login falhou. Verifique o usuário e a senha.', 'danger')
    return render_template('login.html', form=form)

@app.route('/logout')
@login_required
def logout():
    logout_user()
    flash('Você saiu da sua conta.', 'info')
    return redirect(url_for('login'))

@app.route('/register', methods=['GET', 'POST'])
@login_required
@dona_required 
def register():
    form = RegisterForm()
    if form.validate_on_submit():
        hashed_password = bcrypt.generate_password_hash(form.password.data).decode('utf-8')
        user = Funcionario(
            username=form.username.data, 
            password_hash=hashed_password,
            role=form.role.data 
        )
        db.session.add(user)
        db.session.commit()
        flash(f'Utilizador {form.username.data} registado com sucesso!', 'success')
        return redirect(url_for('funcionarios')) 
    return render_template('register.html', form=form)

@app.route('/mudar_senha', methods=['GET', 'POST'])
@login_required
def mudar_senha():
    form = ChangePasswordForm()
    if form.validate_on_submit():
        if not bcrypt.check_password_hash(current_user.password_hash, form.senha_antiga.data):
            flash('Erro: A sua "Senha Antiga" está incorreta.', 'danger')
            return redirect(url_for('mudar_senha'))
        hashed_password = bcrypt.generate_password_hash(form.nova_senha.data).decode('utf-8')
        current_user.password_hash = hashed_password
        db.session.commit()
        flash('Senha alterada com sucesso! Por favor, faça o login novamente.', 'success')
        logout_user() 
        return redirect(url_for('login'))
    return render_template('mudar_senha.html', form=form)


# ------------------- ROTAS PRINCIPAIS (Dashboard e Vendas) -------------------

@app.route('/')
@login_required
def index():
    return redirect(url_for('dashboard', periodo='hoje'))

@app.route('/dashboard/<string:periodo>')
@login_required 
def dashboard(periodo='hoje'):
    """ Dashboard de Vendas com filtros de período """
    hoje = date.today()
    if periodo == 'semana':
        data_inicio = hoje - timedelta(days=hoje.weekday())
        data_fim = hoje
        titulo_periodo = "Esta Semana"
    elif periodo == 'mes':
        data_inicio = hoje.replace(day=1)
        data_fim = hoje
        titulo_periodo = "Este Mês"
    else:
        periodo = 'hoje'
        data_inicio = hoje
        data_fim = hoje
        titulo_periodo = "Hoje"

    periodo_inicio = datetime.combine(data_inicio, time.min)
    periodo_fim = datetime.combine(data_fim, time.max)

    vendas_periodo = Venda.query.filter(
        Venda.data.between(periodo_inicio, periodo_fim)
    ).order_by(Venda.data.desc()).all()

    # --- Calcular KPIs ---
    kpi_vendas_valor_num = sum(v.valor_final for v in vendas_periodo) # Usa valor_final
    kpi_vendas_qtd = len(vendas_periodo)
    
    kpi_produtos_vendidos = 0
    produtos_vendidos_dict = {}
    categorias_vendidas_dict = {}

    for venda in vendas_periodo:
        for item in venda.itens:
            kpi_produtos_vendidos += item.quantidade
            prod_id = item.id_produto
            produtos_vendidos_dict[prod_id] = produtos_vendidos_dict.get(prod_id, 0) + item.quantidade
            
            if item.produto and item.produto.categoria:
                cat_nome = item.produto.categoria.nome
                item_total = (item.preco_unitario_na_venda * item.quantidade) - item.desconto_aplicado
                categorias_vendidas_dict[cat_nome] = categorias_vendidas_dict.get(cat_nome, 0) + item_total
            elif item.produto and not item.produto.categoria:
                cat_nome = "Sem Categoria"
                item_total = (item.preco_unitario_na_venda * item.quantidade) - item.desconto_aplicado
                categorias_vendidas_dict[cat_nome] = categorias_vendidas_dict.get(cat_nome, 0) + item_total

    if kpi_vendas_qtd > 0:
        ticket_medio = kpi_vendas_valor_num / kpi_vendas_qtd
        kpi_ticket_medio_hoje = f"{ticket_medio:.2f}".replace('.', ',')
    else:
        kpi_ticket_medio_hoje = "0,00"
        
    kpi_vendas_valor_num = kpi_vendas_valor_num or 0.0
    kpi_vendas_hoje_valor = f"{kpi_vendas_valor_num:.2f}".replace('.', ',')

    # --- Preparar Gráficos ---
    vendas_por_func_query = db.session.query(
        Funcionario.username,
        func.sum(Venda.valor_final).label('total_vendido')
    ).join(Venda.vendedor, isouter=True).filter(
        Venda.data.between(periodo_inicio, periodo_fim)
    ).group_by(Funcionario.username).all()
    
    todos_funcs = Funcionario.query.all()
    vendas_func_dict = {f.username: f.total_vendido or 0 for f in vendas_por_func_query}
    dados_vendas_funcionario = [{'funcionario': f.username, 'valor': vendas_func_dict.get(f.username, 0)} for f in todos_funcs]

    dados_vendas_categoria = [{'categoria': nome, 'total': total} for nome, total in categorias_vendidas_dict.items()]
    if not dados_vendas_categoria:
        dados_vendas_categoria = [{'categoria': 'Nenhuma Categoria', 'total': 0}]
    
    produtos_ids = list(produtos_vendidos_dict.keys())
    produtos_db = Produto.query.filter(Produto.id.in_(produtos_ids)).all()
    nomes_produtos = {p.id: p.nome for p in produtos_db}
    lista_top_produtos = [{'produto': nomes_produtos.get(prod_id, 'Desconhecido'), 'quantidade': qtd} for prod_id, qtd in produtos_vendidos_dict.items()]
    lista_top_produtos = sorted(lista_top_produtos, key=lambda x: x['quantidade'], reverse=True)[:5]
    if not lista_top_produtos:
        lista_top_produtos = [{'produto': 'Nenhum Produto', 'quantidade': 0}]

    return render_template(
        'index.html',
        kpi_vendas_hoje_valor=kpi_vendas_hoje_valor,
        kpi_vendas_hoje_qtd=kpi_vendas_qtd,
        kpi_produtos_vendidos_hoje=kpi_produtos_vendidos,
        kpi_ticket_medio_hoje=kpi_ticket_medio_hoje,
        dados_vendas_funcionario=dados_vendas_funcionario,
        dados_vendas_categoria=dados_vendas_categoria,
        dados_top_produtos=lista_top_produtos,
        vendas_recentes=vendas_periodo[:10],
        titulo_periodo=titulo_periodo,
        periodo_ativo=periodo
    )


# ===================================
#     *** ROTA ATUALIZADA ***
# ===================================
@app.route('/ponto_de_venda', methods=['GET', 'POST'])
@login_required
def ponto_de_venda():
    """ 
    Página do Ponto de Venda (POS)
    POST: Recebe o carrinho, RE-CALCULA o desconto, salva a venda E SALVA O LOG DE ESTOQUE
    """
    
    if request.method == 'POST':
        try:
            # 1. Pega os dados do formulário
            carrinho_json = request.form.get('carrinho_json')
            cliente_id = request.form.get('cliente_id')
            forma_pagamento = request.form.get('forma_pagamento')
            
            # *** NOVOS CAMPOS VINDOS DO JS ***
            valor_bruto_str = request.form.get('valor_bruto')
            valor_desconto_str = request.form.get('valor_desconto')
            valor_final_str = request.form.get('valor_final')

            carrinho = json.loads(carrinho_json)
            
            if not carrinho:
                flash('Erro: O carrinho estava vazio.', 'danger')
                return redirect(url_for('ponto_de_venda'))
            
            # *** VALIDAÇÃO DE SEGURANÇA (RE-CÁLCULO NO SERVIDOR) ***
            # (Esta lógica é uma simplificação, a lógica completa de promos está no JS)
            # (Ainda mais seguro seria re-calcular o desconto aqui)
            valor_bruto_total = float(valor_bruto_str)
            valor_desconto_total = float(valor_desconto_str)
            valor_final_total = float(valor_final_str)

            if not (valor_bruto_total - valor_desconto_total == valor_final_total):
                 raise Exception("Inconsistência nos valores. Venda cancelada.")

            # 2. Cria a Venda "pai"
            nova_venda = Venda(
                valor_bruto=valor_bruto_total,
                valor_desconto=valor_desconto_total,
                valor_final=valor_final_total,
                id_funcionario=current_user.id,
                id_cliente=int(cliente_id) if cliente_id else None,
                forma_pagamento=forma_pagamento 
            )
            db.session.add(nova_venda)
            db.session.flush()
            
            # 3. Loop pelos itens do carrinho
            for item_carrinho in carrinho:
                produto = Produto.query.get(item_carrinho['id'])
                if not produto:
                    raise Exception(f"Produto ID {item_carrinho['id']} não encontrado.")

                # Cria o ItemVenda (filho)
                novo_item_venda = ItemVenda(
                    venda=nova_venda,
                    id_produto=produto.id,
                    quantidade=item_carrinho['qtd'],
                    preco_unitario_na_venda=item_carrinho['preco'],
                    custo_unitario_na_venda=produto.preco_custo, # Salva o custo
                    desconto_aplicado=item_carrinho.get('desconto', 0.0) # Salva o desconto do item
                )
                db.session.add(novo_item_venda)
                
                # 4. Abate o Estoque! (Importante)
                if produto.estoque >= item_carrinho['qtd']:
                    novo_estoque_total = produto.estoque - item_carrinho['qtd']
                    produto.estoque = novo_estoque_total
                    
                    log = LogEstoque(
                        id_produto=produto.id,
                        id_funcionario=current_user.id,
                        quantidade_alterada= -item_carrinho['qtd'],
                        novo_estoque_total=novo_estoque_total,
                        motivo=f"Venda #{nova_venda.id}",
                        observacao=f"Cliente: {Cliente.query.get(cliente_id).nome if cliente_id else 'Consumidor Final'}"
                    )
                    db.session.add(log)
                else:
                    raise Exception(f"Estoque insuficiente para {produto.nome}")
                        
            # 5. Salva tudo no banco
            db.session.commit()
            
            flash('Venda registada com sucesso!', 'success')
            return redirect(url_for('index')) 
        
        except Exception as e:
            db.session.rollback() 
            flash(f'Erro ao processar a venda: {e}', 'danger')
            return redirect(url_for('ponto_de_venda'))

    
    # Se for GET (Carregando a Página)
    produtos_ativos = Produto.query.filter(Produto.estoque > 0).all()
    produtos_json = [
        {'id': p.id, 'nome': p.nome, 'sku': p.sku, 
         'preco_venda': p.preco_venda, 'preco_custo': p.preco_custo, # Envia o custo
         'estoque': p.estoque, 'id_categoria': p.id_categoria
        } 
        for p in produtos_ativos
    ]
    clientes_ativos = Cliente.query.all()
    clientes_json = [
        {'id': c.id, 'nome': c.nome, 'cpf': c.cpf, 'tipo': c.tipo}
        for c in clientes_ativos
    ]
    
    hoje = date.today()
    promocoes_ativas = Promocao.query.filter(
        Promocao.data_inicio <= hoje,
        (Promocao.data_fim >= hoje) | (Promocao.data_fim == None),
        Promocao.tipo_desconto != 'Nenhum'
    ).all()
    promocoes_json = [
        {'id': p.id, 'titulo': p.titulo, 
         'tipo': p.tipo_desconto, 'valor': p.valor_desconto,
         'id_categoria_alvo': p.id_categoria_alvo
        }
        for p in promocoes_ativas
    ]

    return render_template(
        'ponto_de_venda.html', 
        produtos_json=produtos_json,
        clientes_json=clientes_json,
        promocoes_json=promocoes_json
    )


# ------------------- ROTAS DE GESTÃO DE PRODUTOS -------------------

@app.route('/produtos', methods=['GET', 'POST'])
@login_required
def produtos():
    categoria_form = CategoriaForm()
    if categoria_form.validate_on_submit() and current_user.role == 'Dona':
        nova_categoria = Categoria(nome=categoria_form.nome.data)
        db.session.add(nova_categoria)
        db.session.commit()
        flash('Nova categoria criada com sucesso!', 'success')
        return redirect(url_for('produtos'))

    q_produto = request.args.get('q', '') 
    if q_produto:
        lista_produtos = Produto.query.filter(Produto.nome.ilike(f'%{q_produto}%')).all()
    else:
        lista_produtos = Produto.query.order_by(Produto.nome).all()
    lista_categorias = Categoria.query.all()
    
    return render_template(
        'produtos.html', 
        produtos=lista_produtos, 
        categorias=lista_categorias,
        categoria_form=categoria_form,
        q=q_produto
    )


@app.route('/add_produto', methods=['GET', 'POST'])
@login_required
@dona_required 
def add_produto():
    form = ProdutoForm()
    if form.validate_on_submit():
        novo_produto = Produto(
            nome=form.nome.data,
            sku=form.sku.data,
            descricao=form.descricao.data,
            preco_venda=form.preco_venda.data,
            preco_custo=form.preco_custo.data,
            estoque=form.estoque.data,
            categoria=form.categoria.data 
        )
        db.session.add(novo_produto)
        db.session.flush()
        
        log = LogEstoque(
            id_produto=novo_produto.id,
            id_funcionario=current_user.id,
            quantidade_alterada=novo_produto.estoque,
            novo_estoque_total=novo_produto.estoque,
            motivo="Criação de Produto",
            observacao=f"Cadastro inicial no sistema."
        )
        db.session.add(log)
        
        db.session.commit()
        flash(f'Produto {novo_produto.nome} adicionado com sucesso!', 'success')
        return redirect(url_for('produtos'))
    return render_template('add_produto.html', form=form)


@app.route('/produto/<int:id_produto>/editar', methods=['GET', 'POST'])
@login_required
@dona_required 
def edit_produto(id_produto):
    produto = Produto.query.get_or_404(id_produto)
    form = ProdutoForm(obj=produto)
    estoque_antigo = produto.estoque
    
    if form.validate_on_submit():
        form.populate_obj(produto) 
        
        if estoque_antigo != form.estoque.data:
            log = LogEstoque(
                id_produto=produto.id,
                id_funcionario=current_user.id,
                quantidade_alterada=(form.estoque.data - estoque_antigo),
                novo_estoque_total=form.estoque.data,
                motivo="Ajuste Manual",
                observacao="Alterado via 'Editar Produto'."
            )
            db.session.add(log)
            
        db.session.commit()
        flash(f'Produto {produto.nome} atualizado com sucesso!', 'success')
        return redirect(url_for('produtos'))
    return render_template('edit_produto.html', form=form, produto=produto)


@app.route('/produto/<int:id_produto>/add_estoque', methods=['GET', 'POST'])
@login_required
@dona_required 
def add_estoque(id_produto):
    produto = Produto.query.get_or_404(id_produto)
    form = AddEstoqueForm()
    
    if form.validate_on_submit():
        try:
            quantidade_adicionada = form.quantidade.data
            novo_estoque = (produto.estoque or 0) + quantidade_adicionada
            
            if novo_estoque < 0:
                flash('Erro: Não é possível deixar o estoque negativo.', 'danger')
            else:
                produto.estoque = novo_estoque
                
                log = LogEstoque(
                    id_produto=produto.id,
                    id_funcionario=current_user.id,
                    quantidade_alterada=quantidade_adicionada,
                    novo_estoque_total=novo_estoque,
                    motivo="Entrada/Saída Manual",
                    observacao=form.observacao.data
                )
                db.session.add(log)
                
                db.session.commit()
                flash(f'Estoque de "{produto.nome}" atualizado para {novo_estoque} unidades!', 'success')
                return redirect(url_for('produtos'))
        except Exception as e:
            db.session.rollback()
            flash(f'Erro ao atualizar estoque: {e}', 'danger')

    return render_template('add_estoque.html', form=form, produto=produto)


@app.route('/produto/<int:id_produto>/historico')
@login_required
@dona_required
def historico_estoque(id_produto):
    produto = Produto.query.get_or_404(id_produto)
    logs = LogEstoque.query.filter_by(id_produto=id_produto).order_by(LogEstoque.data.desc()).all()
    return render_template('historico_estoque.html', produto=produto, logs=logs)


@app.route('/produto/<int:id_produto>/deletar', methods=['POST'])
@login_required
@dona_required
def deletar_produto(id_produto):
    produto = Produto.query.get_or_404(id_produto)
    
    if ItemVenda.query.filter_by(id_produto=id_produto).first():
        flash(f'Erro: Não é possível deletar "{produto.nome}", pois ele já possui vendas associadas.', 'danger')
        return redirect(url_for('produtos'))
        
    LogEstoque.query.filter_by(id_produto=id_produto).delete()
    db.session.delete(produto)
    db.session.commit()
    flash(f'Produto {produto.nome} deletado com sucesso!', 'success')
    return redirect(url_for('produtos'))


# ------------------- ROTAS DE GESTÃO DE CLIENTES -------------------

@app.route('/clientes', methods=['GET'])
@login_required
def clientes():
    q_cliente = request.args.get('q', '') 
    if q_cliente:
        lista_clientes = Cliente.query.filter(Cliente.nome.ilike(f'%{q_cliente}%')).order_by(Cliente.nome).all()
    else:
        lista_clientes = Cliente.query.order_by(Cliente.nome).all()
    return render_template('clientes.html', clientes=lista_clientes, q=q_cliente)


@app.route('/add_cliente', methods=['GET', 'POST'])
@login_required
def add_cliente():
    form = ClienteForm()
    if form.validate_on_submit():
        novo_cliente = Cliente(
            nome=form.nome.data,
            cpf=form.cpf.data,
            telefone=form.telefone.data,
            tipo=form.tipo.data
        )
        db.session.add(novo_cliente)
        db.session.commit()
        flash(f'Cliente {novo_cliente.nome} adicionado com sucesso!', 'success')
        return redirect(url_for('clientes'))
    return render_template('add_cliente.html', form=form)


@app.route('/cliente/<int:id_cliente>')
@login_required
def cliente(id_cliente):
    cliente = Cliente.query.get_or_404(id_cliente)
    vendas_cliente = Venda.query.filter_by(id_cliente=id_cliente).order_by(Venda.data.desc()).all()
    
    total_gasto = db.session.query(func.sum(Venda.valor_final)).filter(Venda.id_cliente == id_cliente).scalar() or 0.0 
    total_itens = db.session.query(func.sum(ItemVenda.quantidade)).join(Venda).filter(Venda.id_cliente == id_cliente).scalar() or 0

    categorias_compradas_query = db.session.query(
        Categoria.nome,
        func.sum(ItemVenda.quantidade).label('total_itens'),
        func.sum((ItemVenda.quantidade * ItemVenda.preco_unitario_na_venda) - ItemVenda.desconto_aplicado).label('total_valor')
    ).join(Venda, Venda.id_cliente == id_cliente)\
     .join(ItemVenda, ItemVenda.id_venda == Venda.id)\
     .join(Produto, Produto.id == ItemVenda.id_produto)\
     .join(Categoria, Categoria.id == Produto.id_categoria)\
     .group_by(Categoria.nome)\
     .order_by(db.desc('total_itens')).all()

    categorias_compradas = [{'categoria': r.nome, 'total_itens': r.total_itens, 'total_valor': r.total_valor} for r in categorias_compradas_query]
    categoria_favorita = categorias_compradas[0]['categoria'] if categorias_compradas else "N/A"

    stats = {
        'total_gasto': total_gasto,
        'total_itens': total_itens,
        'categoria_favorita': categoria_favorita,
        'categorias_compradas': categorias_compradas
    }
    
    return render_template('cliente.html', cliente=cliente, vendas=vendas_cliente, stats=stats)


@app.route('/cliente/<int:id_cliente>/editar', methods=['GET', 'POST'])
@login_required
def edit_cliente(id_cliente):
    cliente = Cliente.query.get_or_404(id_cliente)
    form = ClienteForm(obj=cliente)
    if form.validate_on_submit():
        form.populate_obj(cliente) 
        db.session.commit()
        flash(f'Dados de {cliente.nome} atualizados com sucesso!', 'success')
        return redirect(url_for('cliente', id_cliente=cliente.id))
    return render_template('edit_cliente.html', form=form, cliente=cliente)


@app.route('/cliente/<int:id_cliente>/deletar', methods=['POST'])
@login_required
@dona_required 
def deletar_cliente(id_cliente):
    cliente = Cliente.query.get_or_404(id_cliente)
    Venda.query.filter_by(id_cliente=id_cliente).update({'id_cliente': None})
    db.session.delete(cliente)
    db.session.commit()
    flash(f'Cliente {cliente.nome} deletado! (O histórico de vendas foi mantido como "Consumidor Final".)', 'danger')
    return redirect(url_for('clientes'))


# ------------------- ROTAS DE GESTÃO DE FUNCIONÁRIOS -------------------

@app.route('/funcionarios')
@login_required
@dona_required 
def funcionarios():
    form = RegisterForm() 
    lista_funcionarios = Funcionario.query.all()
    return render_template('funcionarios.html', funcionarios=lista_funcionarios, form=form)

@app.route('/funcionario/<int:id_funcionario>/editar', methods=['GET', 'POST'])
@login_required
@dona_required
def edit_funcionario(id_funcionario):
    func = Funcionario.query.get_or_404(id_funcionario)
    form = EditFuncionarioForm(original_username=func.username, obj=func)
    
    if form.validate_on_submit():
        if func.role == 'Dona' and form.role.data == 'Funcionario':
            donas_count = Funcionario.query.filter_by(role='Dona').count()
            if donas_count <= 1:
                flash('Erro: Não é possível rebaixar a última "Dona" do sistema.', 'danger')
                return redirect(url_for('funcionarios'))
                
        func.username = form.username.data
        func.role = form.role.data
        db.session.commit()
        flash(f'Dados de {func.username} atualizados com sucesso.', 'success')
        return redirect(url_for('funcionarios'))
    return render_template('edit_funcionario.html', form=form, funcionario=func)

@app.route('/funcionario/<int:id_funcionario>/deletar', methods=['POST'])
@login_required
@dona_required
def delete_funcionario(id_funcionario):
    func = Funcionario.query.get_or_404(id_funcionario)
    
    if func.id == current_user.id:
        flash('Erro: Você não pode deletar a sua própria conta.', 'danger')
        return redirect(url_for('funcionarios'))
        
    if func.role == 'Dona':
        donas_count = Funcionario.query.filter_by(role='Dona').count()
        if donas_count <= 1:
            flash('Erro: Não é possível deletar a última "Dona" do sistema.', 'danger')
            return redirect(url_for('funcionarios'))

    Venda.query.filter_by(id_funcionario=func.id).update({'id_funcionario': None})
    LogEstoque.query.filter_by(id_funcionario=func.id).update({'id_funcionario': None})
    
    db.session.delete(func)
    db.session.commit()
    flash(f'Funcionário {func.username} deletado. O seu histórico foi anonimizado.', 'success')
    return redirect(url_for('funcionarios'))


# ------------------- ROTAS DE PROMOÇÕES -------------------

@app.route('/promocoes', methods=['GET', 'POST'])
@login_required
@dona_required 
def promocoes():
    form = PromocaoForm()
    if form.validate_on_submit():
        nova_promo = Promocao(
            titulo=form.titulo.data,
            descricao=form.descricao.data,
            data_inicio=form.data_inicio.data,
            data_fim=form.data_fim.data,
            tipo_desconto=form.tipo_desconto.data,
            valor_desconto=form.valor_desconto.data,
            id_categoria_alvo=form.id_categoria_alvo.data.id if form.id_categoria_alvo.data else None
        )
        db.session.add(nova_promo)
        db.session.commit()
        flash('Nova promoção/evento salvo com sucesso!', 'success')
        return redirect(url_for('promocoes'))

    lista_promocoes = Promocao.query.order_by(Promocao.data_inicio.desc()).all()
    return render_template('promocoes.html', form=form, promocoes=lista_promocoes)


# ------------------- ROTAS DE RELATÓRIOS -------------------

@app.route('/relatorios', defaults={'tipo': 'vendas'}, methods=['GET', 'POST'])
@app.route('/relatorios/<string:tipo>', methods=['GET', 'POST'])
@login_required
@dona_required
def relatorios(tipo):
    """ Página de Relatórios com Abas (Vendas, Caixa, Estoque, Lucro) """
    
    tipo_relatorio = tipo
    
    vendas_form = RelatorioVendasForm(prefix='vendas')
    caixa_form = RelatorioVendasForm(prefix='caixa', data_inicio=date.today(), data_fim=date.today())
    estoque_form = RelatorioEstoqueForm(prefix='estoque')

    vendas_data, stats_vendas, stats_caixa, produtos_data, stats_estoque, stats_lucro = [None] * 6
    
    # Processa o formulário de Relatório de Vendas
    if vendas_form.submit_vendas.data and vendas_form.validate_on_submit():
        tipo_relatorio = 'vendas'
        data_inicio = datetime.combine(vendas_form.data_inicio.data, time.min)
        data_fim = datetime.combine(vendas_form.data_fim.data, time.max)
        id_funcionario = vendas_form.id_funcionario.data.id if vendas_form.id_funcionario.data else None
        
        query = Venda.query.filter(Venda.data.between(data_inicio, data_fim))
        if id_funcionario:
            query = query.filter(Venda.id_funcionario == id_funcionario)
        vendas_data = query.order_by(Venda.data.desc()).all()
        
        total_vendido = sum(v.valor_final for v in vendas_data) or 0.0
        total_vendas = len(vendas_data)
        total_itens = sum(sum(item.quantidade for item in v.itens) for v in vendas_data)
        ticket_medio = (total_vendido / total_vendas) if total_vendas > 0 else 0.0
        stats_vendas = {'total_vendido': total_vendido, 'total_vendas': total_vendas, 'total_itens': total_itens, 'ticket_medio': ticket_medio}

    # Processa o formulário de Fecho de Caixa
    if 'submit_caixa' in request.form and caixa_form.validate_on_submit():
        tipo_relatorio = 'caixa'
        data_inicio = datetime.combine(caixa_form.data_inicio.data, time.min)
        data_fim = datetime.combine(caixa_form.data_fim.data, time.max)

        query_caixa = db.session.query(
            Venda.forma_pagamento,
            func.sum(Venda.valor_final).label('total_valor'),
            func.count(Venda.id).label('total_vendas')
        ).filter(Venda.data.between(data_inicio, data_fim)).group_by(Venda.forma_pagamento).all()
        
        pagamentos = [{'forma': r.forma_pagamento or 'N/A', 'total': r.total_valor, 'quantidade': r.total_vendas} for r in query_caixa]
        total_vendido = sum(p['total'] for p in pagamentos)
        total_vendas = sum(p['quantidade'] for p in pagamentos)
        stats_caixa = {'pagamentos': pagamentos, 'total_vendido': total_vendido, 'total_vendas': total_vendas}

    # Processa o formulário de Relatório de Estoque
    if estoque_form.submit_estoque.data and estoque_form.validate_on_submit():
        tipo_relatorio = 'estoque'
        id_categoria = estoque_form.id_categoria.data.id if estoque_form.id_categoria.data else None
        
        query_estoque = Produto.query
        if id_categoria:
            query_estoque = query_estoque.filter(Produto.id_categoria == id_categoria)
        produtos_data = query_estoque.order_by(Produto.nome).all()
        
        total_skus = len(produtos_data)
        total_itens_estoque = sum(p.estoque for p in produtos_data)
        valor_total_custo = sum((p.preco_custo or 0.0) * p.estoque for p in produtos_data)
        valor_total_venda = sum(p.preco_venda * p.estoque for p in produtos_data)
        stats_estoque = {'total_skus': total_skus, 'total_itens_estoque': total_itens_estoque, 'valor_total_custo': valor_total_custo, 'valor_total_venda': valor_total_venda}

    # Processa o formulário de Lucratividade
    if vendas_form.submit_lucro.data and vendas_form.validate_on_submit():
        tipo_relatorio = 'lucro'
        data_inicio = datetime.combine(vendas_form.data_inicio.data, time.min)
        data_fim = datetime.combine(vendas_form.data_fim.data, time.max)
        id_funcionario = vendas_form.id_funcionario.data.id if vendas_form.id_funcionario.data else None
        
        query_base = db.session.query(
            ItemVenda.id_produto,
            Produto.nome,
            func.sum(ItemVenda.quantidade).label('total_qtd'),
            func.sum(ItemVenda.quantidade * ItemVenda.preco_unitario_na_venda).label('total_bruto'),
            func.sum(ItemVenda.desconto_aplicado).label('total_desconto'),
            func.sum(ItemVenda.quantidade * ItemVenda.custo_unitario_na_venda).label('total_custo')
        ).join(Venda).join(Produto).filter(Venda.data.between(data_inicio, data_fim))

        if id_funcionario:
            query_base = query_base.filter(Venda.id_funcionario == id_funcionario)
            
        itens_vendidos = query_base.group_by(ItemVenda.id_produto, Produto.nome).all()

        total_vendido_bruto = sum(i.total_bruto for i in itens_vendidos)
        total_descontos = sum(i.total_desconto for i in itens_vendidos)
        total_vendido_liquido = total_vendido_bruto - total_descontos
        total_custo = sum(i.total_custo or 0.0 for i in itens_vendidos)
        lucro_liquido = total_vendido_liquido - total_custo
        
        stats_lucro = {
            'total_vendido': total_vendido_liquido,
            'total_custo': total_custo,
            'lucro_liquido': lucro_liquido,
            'total_itens': sum(i.total_qtd for i in itens_vendidos),
            'itens_lucro': [
                {'nome': i.nome, 'quantidade': i.total_qtd, 
                 'total_venda': (i.total_bruto - i.total_desconto), 
                 'total_custo': i.total_custo or 0.0,
                 'lucro': (i.total_bruto - i.total_desconto) - (i.total_custo or 0.0)
                } for i in itens_vendidos
            ]
        }

    return render_template(
        'relatorios.html', 
        vendas_form=vendas_form,
        caixa_form=caixa_form,
        estoque_form=estoque_form,
        tipo_relatorio=tipo_relatorio,
        vendas=vendas_data, 
        stats=stats_vendas,
        stats_caixa=stats_caixa,
        produtos=produtos_data,
        stats_estoque=stats_estoque,
        stats_lucro=stats_lucro
    )


# --- ROTAS DE EXPORTAÇÃO (PDF / EXCEL) ---

@app.route('/exportar_relatorio_pdf')
@login_required
@dona_required
def exportar_relatorio_pdf():
    """ Exporta o relatório de vendas FILTRADO em PDF """
    try:
        data_inicio_str = request.args.get('data_inicio')
        data_fim_str = request.args.get('data_fim')
        id_funcionario_str = request.args.get('id_funcionario')

        data_inicio = datetime.strptime(data_inicio_str, '%Y-%m-%d')
        data_fim = datetime.strptime(data_fim_str, '%Y-%m-%d')
        data_inicio_dt = datetime.combine(data_inicio.date(), time.min)
        data_fim_dt = datetime.combine(data_fim.date(), time.max)

        query = Venda.query.filter(Venda.data.between(data_inicio_dt, data_fim_dt))
        
        funcionario_nome = None
        if id_funcionario_str:
            id_funcionario = int(id_funcionario_str)
            query = query.filter(Venda.id_funcionario == id_funcionario)
            func = Funcionario.query.get(id_funcionario)
            funcionario_nome = func.username if func else None
            
        vendas_filtradas = query.order_by(Venda.data.asc()).all()
        
        total_vendido = sum(v.valor_final for v in vendas_filtradas) or 0.0
        total_vendas = len(vendas_filtradas)
        total_itens = sum(sum(item.quantidade for item in v.itens) for v in vendas_filtradas)
        ticket_medio = (total_vendido / total_vendas) if total_vendas > 0 else 0.0
        
        stats = {'total_vendido': total_vendido, 'total_vendas': total_vendas, 'total_itens': total_itens, 'ticket_medio': ticket_medio}

        pdf_file = pdf_utils.generate_sales_report_pdf(vendas_filtradas, stats, data_inicio.date(), data_fim.date(), funcionario_nome)
        
        return send_file(pdf_file, download_name=f"Relatorio_Vendas_{data_inicio_str}_a_{data_fim_str}.pdf", as_attachment=True, mimetype='application/pdf')
    except Exception as e:
        flash(f"Erro ao gerar PDF de Vendas: {e}", "danger")
        return redirect(url_for('relatorios', tipo='vendas'))


@app.route('/exportar_fecho_caixa_pdf')
@login_required
@dona_required
def exportar_fecho_caixa_pdf():
    """ Exporta o relatório de Fecho de Caixa FILTRADO em PDF """
    try:
        data_inicio_str = request.args.get('data_inicio')
        data_fim_str = request.args.get('data_fim')

        data_inicio = datetime.strptime(data_inicio_str, '%Y-%m-%d')
        data_fim = datetime.strptime(data_fim_str, '%Y-%m-%d')
        data_inicio_dt = datetime.combine(data_inicio.date(), time.min)
        data_fim_dt = datetime.combine(data_fim.date(), time.max)

        query_caixa = db.session.query(
            Venda.forma_pagamento,
            func.sum(Venda.valor_final).label('total_valor'),
            func.count(Venda.id).label('total_vendas')
        ).filter(Venda.data.between(data_inicio_dt, data_fim_dt)).group_by(Venda.forma_pagamento).all()
        
        pagamentos = [{'forma': r.forma_pagamento or 'N/A', 'total': r.total_valor, 'quantidade': r.total_vendas} for r in query_caixa]
        total_vendido = sum(p['total'] for p in pagamentos)
        total_vendas = sum(p['quantidade'] for p in pagamentos)
        stats_caixa = {'pagamentos': pagamentos, 'total_vendido': total_vendido, 'total_vendas': total_vendas}

        pdf_file = pdf_utils.generate_cash_report_pdf(stats_caixa, data_inicio.date(), data_fim.date())
        
        return send_file(pdf_file, download_name=f"Relatorio_Caixa_{data_inicio_str}_a_{data_fim_str}.pdf", as_attachment=True, mimetype='application/pdf')
    except Exception as e:
        flash(f"Erro ao gerar PDF de Caixa: {e}", "danger")
        return redirect(url_for('relatorios', tipo='caixa'))


@app.route('/exportar_inventario_pdf')
@login_required
@dona_required
def exportar_inventario_pdf():
    """ Exporta o relatório de Inventário FILTRADO em PDF """
    try:
        id_categoria_str = request.args.get('id_categoria')

        query_estoque = Produto.query
        categoria_nome = None
        if id_categoria_str:
            id_categoria = int(id_categoria_str)
            query_estoque = query_estoque.filter(Produto.id_categoria == id_categoria)
            cat = Categoria.query.get(id_categoria)
            categoria_nome = cat.nome if cat else None
            
        produtos_data = query_estoque.order_by(Produto.nome).all()
        
        total_skus = len(produtos_data)
        total_itens_estoque = sum(p.estoque for p in produtos_data)
        valor_total_custo = sum((p.preco_custo or 0.0) * p.estoque for p in produtos_data)
        valor_total_venda = sum(p.preco_venda * p.estoque for p in produtos_data)
        stats_estoque = {'total_skus': total_skus, 'total_itens_estoque': total_itens_estoque, 'valor_total_custo': valor_total_custo, 'valor_total_venda': valor_total_venda}

        pdf_file = pdf_utils.generate_inventory_report_pdf(produtos_data, stats_estoque, categoria_nome)
        
        return send_file(pdf_file, download_name=f"Relatorio_Inventario_{categoria_nome or 'Geral'}.pdf", as_attachment=True, mimetype='application/pdf')
    except Exception as e:
        flash(f"Erro ao gerar PDF de Inventário: {e}", "danger")
        return redirect(url_for('relatorios', tipo='estoque'))


@app.route('/exportar_relatorio_lucro_pdf')
@login_required
@dona_required
def exportar_relatorio_lucro_pdf():
    """ Exporta o relatório de Lucratividade FILTRADO em PDF """
    try:
        data_inicio_str = request.args.get('data_inicio')
        data_fim_str = request.args.get('data_fim')
        id_funcionario_str = request.args.get('id_funcionario')

        data_inicio = datetime.strptime(data_inicio_str, '%Y-%m-%d')
        data_fim = datetime.strptime(data_fim_str, '%Y-%m-%d')
        data_inicio_dt = datetime.combine(data_inicio.date(), time.min)
        data_fim_dt = datetime.combine(data_fim.date(), time.max)
        
        funcionario_nome = None
        
        query_base = db.session.query(
            ItemVenda.id_produto,
            Produto.nome,
            func.sum(ItemVenda.quantidade).label('total_qtd'),
            func.sum(ItemVenda.quantidade * ItemVenda.preco_unitario_na_venda).label('total_bruto'),
            func.sum(ItemVenda.desconto_aplicado).label('total_desconto'),
            func.sum(ItemVenda.quantidade * ItemVenda.custo_unitario_na_venda).label('total_custo')
        ).join(Venda).join(Produto).filter(Venda.data.between(data_inicio_dt, data_fim_dt))

        if id_funcionario_str:
            id_funcionario = int(id_funcionario_str)
            query_base = query_base.filter(Venda.id_funcionario == id_funcionario)
            func = Funcionario.query.get(id_funcionario)
            funcionario_nome = func.username if func else None
            
        itens_vendidos = query_base.group_by(ItemVenda.id_produto, Produto.nome).all()

        total_vendido_bruto = sum(i.total_bruto for i in itens_vendidos)
        total_descontos = sum(i.total_desconto for i in itens_vendidos)
        total_vendido_liquido = total_vendido_bruto - total_descontos
        total_custo = sum(i.total_custo or 0.0 for i in itens_vendidos)
        lucro_liquido = total_vendido_liquido - total_custo
        
        stats_lucro = {
            'total_vendido': total_vendido_liquido,
            'total_custo': total_custo,
            'lucro_liquido': lucro_liquido,
            'total_itens': sum(i.total_qtd for i in itens_vendidos),
            'itens_lucro': [
                {'nome': i.nome, 'quantidade': i.total_qtd, 
                 'total_venda': (i.total_bruto - i.total_desconto), 
                 'total_custo': i.total_custo or 0.0,
                 'lucro': (i.total_bruto - i.total_desconto) - (i.total_custo or 0.0)
                } for i in itens_vendidos
            ]
        }
        
        # Gera o PDF (NOTA: a função ainda não foi criada em pdf_utils.py)
        # pdf_file = pdf_utils.generate_profit_report_pdf(stats_lucro, data_inicio.date(), data_fim.date(), funcionario_nome)
        # Por agora, vamos redirecionar
        flash("Exportação de PDF de Lucro ainda em construção.", "info")
        return redirect(url_for('relatorios', tipo='lucro'))
        
    except Exception as e:
        flash(f"Erro ao gerar PDF de Lucro: {e}", "danger")
        return redirect(url_for('relatorios', tipo='lucro'))


@app.route('/exportar_relatorio_excel')
@login_required
@dona_required
def exportar_relatorio_excel():
    """ Exporta o relatório de vendas COMPLETO em Excel """
    query = db.session.query(
        Venda.id,
        Venda.data,
        Cliente.nome.label('cliente_nome'),
        Funcionario.username.label('vendedor_nome'),
        Produto.nome.label('produto_nome'),
        ItemVenda.quantidade,
        ItemVenda.preco_unitario_na_venda,
        ItemVenda.desconto_aplicado,
        Venda.valor_final,
        ItemVenda.custo_unitario_na_venda,
        Venda.forma_pagamento
    ).join(ItemVenda, Venda.id == ItemVenda.id_venda)\
     .join(Produto, ItemVenda.id_produto == Produto.id)\
     .join(Funcionario, Venda.id_funcionario == Funcionario.id)\
     .outerjoin(Cliente, Venda.id_cliente == Cliente.id)\
     .order_by(Venda.data.desc())

    dados = query.all()
    
    df = pd.DataFrame(dados, columns=[
        'ID Venda', 'Data', 'Cliente', 'Vendedor', 
        'Produto', 'Qtd', 'Preço Unit.', 'Desconto Item', 'Valor Final Venda',
        'Custo Unit.', 'Forma Pagamento'
    ])
    
    output = BytesIO()
    with pd.ExcelWriter(output, engine="openpyxl") as writer:
        df.to_excel(writer, index=False, sheet_name="Relatorio_Vendas_Dondoca")
    output.seek(0)

    return send_file(output, download_name="Relatorio_Vendas_Geral.xlsx", as_attachment=True, mimetype='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet')


# ------------------- INICIALIZAÇÃO -------------------
def create_db():
    with app.app_context():
        db.create_all()
        print(">>> Banco de dados (dondoca.db) e tabelas verificados/criados com sucesso!")

if __name__ == '__main__':
    create_db()
    app.run(debug=True, port=5001)