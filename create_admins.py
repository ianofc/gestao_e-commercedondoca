# Arquivo: create_admins.py
# (Use este script UMA VEZ para criar o DB e as contas das Donas)

from app import app, db, bcrypt  # Importa as configs do app.py
from models import Funcionario      # Importa o modelo

# --- DEFINA A SENHA PADRÃO PARA AS DUAS ---
SENHA_PADRAO = 'dondoca123'
# ------------------------------------------

# Lista das donas que queremos criar
DONAS_PARA_CRIAR = [
    'Isla',
    'Marilia'
]

def create_and_seed_db():
    """
    Cria as tabelas (db.create_all()) E
    cria as contas de 'Dona' para Isla e Marilia
    """
    with app.app_context():
        print("A ligar à base de dados...")
        
        # --- PASSO 1: (RE)CRIAR TODAS AS TABELAS ---
        # Isto garante que a 'dondoca.db' tem as colunas mais recentes
        # (como 'valor_bruto', 'LogEstoque', etc.)
        print("A garantir que todas as tabelas e colunas existem (db.create_all())...")
        db.create_all()
        print("Tabelas verificadas/criadas.")

        # --- PASSO 2: INSERIR AS DONAS ---
        print(f"\nA preparar para criar as Donas com a senha padrão: '{SENHA_PADRAO}'")
        
        # Gera o hash da senha UMA VEZ
        hashed_password = bcrypt.generate_password_hash(SENHA_PADRAO).decode('utf-8')
        
        total_criadas = 0
        
        for nome_dona in DONAS_PARA_CRIAR:
            # Verifica se o utilizador já existe
            user_exists = Funcionario.query.filter_by(username=nome_dona).first()
            
            if user_exists:
                print(f"- O utilizador '{nome_dona}' já existe. A saltar.")
                continue

            print(f"- A criar o utilizador '{nome_dona}' com privilégio de 'Dona'...")
            
            # Cria o novo Funcionario
            novo_admin = Funcionario(
                username=nome_dona,
                password_hash=hashed_password,
                role='Dona'  # Define o privilégio
            )
            
            # Salva na base de dados
            db.session.add(novo_admin)
            total_criadas += 1
        
        # Salva todas as alterações no banco
        db.session.commit()
        
        print("="*30)
        if total_criadas > 0:
            print(f"✅ SUCESSO! {total_criadas} conta(s) de 'Dona' foram criadas.")
        else:
            print("ℹ️ Nenhuma conta nova foi criada (já existiam).")
            
        print("Pode agora executar 'python app.py' e fazer o login.")
        print("="*30)

if __name__ == '__main__':
    create_and_seed_db()