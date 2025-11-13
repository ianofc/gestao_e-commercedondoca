# Arquivo: config.py (Novo - Para a Gestão Dondoca)

import os
from pathlib import Path
from dotenv import load_dotenv

# Carrega as variáveis do arquivo .env (como a SECRET_KEY, se lá estiver)
BASE_DIR = Path(__file__).resolve().parent
load_dotenv(BASE_DIR / '.env')

class Config:
    # AQUI ESTÁ A MUDANÇA: O nome do nosso novo banco de dados
    SQLALCHEMY_DATABASE_URI = f"sqlite:///{BASE_DIR}/dondoca.db"
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    
    # Usa a SECRET_KEY do ambiente ou gera uma nova
    SECRET_KEY = os.environ.get('SECRET_KEY') or os.urandom(24)
    
    # Mantemos isso para futuras integrações, se necessário
    GOOGLE_API_KEY = os.environ.get('GOOGLE_API_KEY')