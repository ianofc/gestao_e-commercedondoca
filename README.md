# gestao_e-commercedondoca

> *Integrante do ecossistema **MultiVerso IO · IO Santos Group** — documentação técnica mantida pelo **Agente CLIO** (`Pantheon IO · penta-spec-cli`).*

<div align="center">

**Sistema de gestão completo para a Loja Dondoca, focado em Ponto de Venda (POS), controlo de inventário, gestão de clientes e relatórios financeiros. Este projeto é uma adaptação e expansão completa do sistema "Gestão de Alunos".**

![Version](https://img.shields.io/badge/version-1.0.0-4f46e5)
![CSS3](https://img.shields.io/badge/CSS3-1572B6?logo=css3&logoColor=white)
![Flask](https://img.shields.io/badge/Flask-334155?logo=flask&logoColor=white)
![HTML5](https://img.shields.io/badge/HTML5-E34F26?logo=html5&logoColor=white)
![JavaScript](https://img.shields.io/badge/JavaScript-ES2023-F7DF1E?logo=javascript&logoColor=black)
![PostgreSQL](https://img.shields.io/badge/PostgreSQL-4169E1?logo=postgresql&logoColor=white)
![Python](https://img.shields.io/badge/Python-3.11+-3776AB?logo=python&logoColor=white)
![CLIO](https://img.shields.io/badge/CLIO_Docs-Pantheon_IO-059669)

</div>

---

## 📖 Sumário

- [Visão Geral](#-visão-geral)
- [Arquitetura & Fluxo](#-arquitetura--fluxo)
- [Stack & Tecnologias Reais](#-stack--tecnologias-reais)
- [Estrutura de Pastas](#-estrutura-de-pastas)
- [Documentação Completa (`docs/`)](#-documentação-completa-docs)
- [Como Executar Localmente](#-como-executar-localmente)
- [Testes & Qualidade](#-testes--qualidade)

---

## 🌟 Visão Geral

Sistema de gestão completo para a Loja Dondoca, focado em Ponto de Venda (POS), controlo de inventário, gestão de clientes e relatórios financeiros. Este projeto é uma adaptação e expansão completa do sistema "Gestão de Alunos".

| Dimensão | Estado Mapeado no Repositório |
| :--- | :--- |
| **Stack Principal** | `Python` |
| **Versão** | `1.0.0` |
| **Base de Código** | `29` arquivo(s)-fonte · `0` arquivo(s) de teste |
| **Containerização** | Execução local nativa |
| **Endpoints / Scripts** | `0` rota(s) HTTP · `0` script(s) · `0` comando(s) CLI |

---

## 🏗️ Arquitetura & Fluxo

```mermaid
flowchart TB
    USER["Usuário / Cliente / API"]
    subgraph CORE["gestao_e-commercedondoca (Python)"]
        static["static (3 arq.)"]
        templates["templates (20 arq.)"]
    end
    USER --> static
    static --> templates
    subgraph INFRA["Dados, Mensageria & IA"]
        PG["PostgreSQL / pgvector"]
    end
    templates -.-> PG
```

---

## 🛠️ Stack & Tecnologias Reais

| Categoria / Tecnologia | Status no Repositório |
| :--- | :--- |
| **CSS3** | Detectado nos manifestos e código-fonte real |
| **Flask** | Detectado nos manifestos e código-fonte real |
| **HTML5** | Detectado nos manifestos e código-fonte real |
| **JavaScript** | Detectado nos manifestos e código-fonte real |
| **PostgreSQL** | Detectado nos manifestos e código-fonte real |
| **Python** | Detectado nos manifestos e código-fonte real |

---

## 📁 Estrutura de Pastas

| Módulo | Caminho | Arquivos | Docker | Papel Identificado |
| :--- | :--- | :---: | :---: | :--- |
| **static** | `static/` | 3 | Não | Módulo `static` |
| **templates** | `templates/` | 20 | Não | Módulo `templates` |

```text
gestao_e-commercedondoca/
├── static/
│   ├── css/
│   ├── img/
│   └── js/
├── templates/
│   ├── add_cliente.html
│   ├── add_estoque.html
│   ├── add_produto.html
│   ├── base.html
│   ├── cliente.html
│   ├── clientes.html
│   ├── edit_cliente.html
│   ├── edit_funcionarios.html
│   ├── edit_produto.html
│   ├── eventos.html
│   ├── funcionarios.html
│   ├── historico_estoque.html
│   ├── index.html
│   ├── login.html
│   ├── mudar_senha.html
│   ├── ponto_de_venda.html
│   ├── produtos.html
│   ├── promocoes.html
│   ├── register.html
│   └── relatorios.html
├── .env
├── app.py
├── config.py
├── create_admins.py
├── dondoca.db
├── forms.py
├── iniciar_producao.bat
├── models.py
├── pdf_utils.py
├── README.md
└── requirements.txt
```

---

## 📚 Documentação Completa (`docs/`)

| Guia | Descrição |
| :--- | :--- |
| [**docs/ARCHITECTURE.md**](docs/ARCHITECTURE.md) | Topologia do sistema, diagrama Mermaid, responsabilidades dos módulos e superfícies de integração. |
| [**docs/CONTRIBUTING.md**](docs/CONTRIBUTING.md) | Fluxo de contribuição, padrões de commit e checklist de validação Zero-Trust. |

---

## 💻 Como Executar Localmente

### Python

```bash
# 1. Crie e ative o ambiente virtual
python -m venv .venv
# Windows PowerShell: .venv\Scripts\Activate.ps1 | Linux/macOS: source .venv/bin/activate

# 2. Instale as dependências
pip install -r requirements.txt  # ou pip install -e .
```

---

## ✅ Testes & Qualidade

```bash
pytest -v
penta-spec doctor -p .
```

---

<div align="center">
Desenvolvido por <b>IO Santos Group / MultiVerso IO</b> · Documentado pelo <b>Agente CLIO (Pantheon IO)</b> em 2026-12-13 23:19 UTC
</div>
