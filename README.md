# 🛍️ Gestão Dondoca - Sistema de Ponto de Venda (POS)

> Sistema de gestão completo para a Loja Dondoca, focado em Ponto de Venda (POS), controlo de inventário, gestão de clientes e relatórios financeiros. Este projeto é uma adaptação e expansão completa do sistema "Gestão de Alunos".

Este sistema é desenhado para ser uma ferramenta interna, operada pelas "Donas" (com privilégios de administrador) e "Funcionários" (com privilégios de venda), permitindo um controlo total sobre a operação da loja.

---

## 🚀 Funcionalidades Principais

O sistema está dividido em módulos de gestão:

### 1. Ponto de Venda (POS)
* Interface de venda rápida (`/ponto_de_venda`).
* Busca de produtos por Nome ou SKU.
* Busca de clientes por Nome ou CPF, com a opção de "Consumidor Final".
* Carrinho de compras dinâmico (Adicionar, remover, alterar quantidade).
* **Módulo de Promoções Ativas:** Aplica descontos (percentuais ou fixos) automaticamente com base em promoções criadas.
* **Desconto Manual:** Donas podem aplicar um desconto manual em R$ diretamente no carrinho.
* Seleção de Forma de Pagamento (PIX, Dinheiro, Cartão) para o fecho de caixa.

### 2. Gestão de Inventário (Logística)
* CRUD completo de **Produtos** (com `preco_custo` e `preco_venda`).
* CRUD completo de **Categorias** para organizar os produtos.
* **Entrada de Estoque:** Ferramenta dedicada para adicionar (+50) ou remover (-10) itens do estoque (Rota: `/add_estoque`).
* **Saída de Estoque:** O estoque é abatido (diminuído) automaticamente a cada venda finalizada no POS.
* **Auditoria de Estoque:** Cada produto possui um **Histórico de Log** (`/produto/<id>/historico`) que mostra quem (funcionário), quando, e porquê o estoque foi alterado (ex: "Venda #101", "Entrada Manual NF-123", "Ajuste Manual").

### 3. Gestão de Clientes (CRM)
* CRUD completo de **Clientes**.
* Diferenciação entre clientes "Comuns" e "**VIPs**".
* **Perfil do Cliente:** Cada cliente possui uma página de perfil (`/cliente/<id>`) que mostra:
    * O **Total Gasto** histórico.
    * O **Total de Itens** já comprados.
    * A sua **Categoria Favorita**.
    * Um histórico completo de todas as suas compras.

### 4. Relatórios e Contabilidade
* Uma "Central de Relatórios" (`/relatorios`) com 4 abas:
    1.  **Relatório de Vendas:** Filtra vendas por período (data) e por funcionário.
    2.  **Fecho de Caixa:** (O mais importante) Filtra por período e agrupa os totais vendidos por forma de pagamento (PIX, Dinheiro, Cartão).
    3.  **Relatório de Inventário:** Mostra o estado atual de todo o estoque, com filtros por categoria. Calcula o valor total do estoque (a preço de custo e de venda).
    4.  **Relatório de Lucratividade:** Calcula o lucro líquido (`Venda - Custo`) de todos os itens vendidos num período.
* **Exportação de PDF:** Todos os relatórios podem ser exportados para PDF.
* **Exportação de Excel:** Um relatório mestre de todas as vendas pode ser gerado em Excel.

### 5. Gestão de Equipa e Segurança
* **Sistema de Privilégios:** 2 níveis de acesso:
    * **Dona (Admin):** Acesso total. Vê relatórios, gere estoque, gere equipa, cria promoções.
    * **Funcionário:** Acesso limitado ao POS e à gestão de clientes.
* **Gestão de Equipa:** Donas podem Adicionar, Editar (mudar privilégio) e Deletar funcionárias.
* **Mudança de Senha:** Cada utilizador pode alterar a sua própria senha (requer a senha antiga).

---

## 🛠️ Tecnologias Utilizadas

* **Backend:**
    * Python 3
    * Flask (Framework Web)
    * Flask-SQLAlchemy (Base de Dados ORM)
    * Flask-Login (Gestão de Sessões)
    * Flask-Bcrypt (Hashing de Senhas)
    * Flask-WTForms (Formulários)
* **Base de Dados:**
    * SQLite (Ficheiro `dondoca.db`)
* **Frontend:**
    * Tailwind CSS (Framework CSS)
    * JavaScript (para o POS e Gráficos do Dashboard)
    * Chart.js (Gráficos)
    * Font Awesome (Ícones)
* **Relatórios:**
    * Pandas & OpenPyXL (Exportação para Excel)
    * ReportLab (Exportação para PDF)

---

## 📦 Instalação e Execução

**Nota:** Este sistema foi configurado para não conflitar com o `gestao_alunos`, rodando na porta `5001`.

### 1. Pré-requisitos
* Python 3.10 ou superior.
* `pip` (gestor de pacotes Python).

### 2. Instalação
1.  Clone este repositório ou descarregue os ficheiros para uma pasta.
2.  Abra um terminal nessa pasta.
3.  (Opcional mas recomendado) Crie um ambiente virtual:
    ```bash
    python -m venv venv
    venv\Scripts\activate  (Windows)
    source venv/bin/activate  (Mac/Linux)
    ```
4.  Instale todas as dependências:
    ```bash
    pip install -r requirements.txt
    ```

### 3. Configuração Inicial (Obrigatório)
Este passo cria a base de dados (`dondoca.db`) com todas as tabelas mais recentes e regista as contas das administradoras ("Donas").

**Só precisa de fazer isto uma vez:**

1.  (Se já existirem) Apague quaisquer ficheiros `.db` antigos (ex: `dondoca.db`).
2.  Execute o script de criação de administradores:
    ```bash
    python create_admins.py
    ```
    (Isto irá criar as tabelas e adicionar as utilizadoras **Isla** e **Marilia** com a senha padrão `dondoca123`).

### 4. Executar o Servidor

**Modo de Desenvolvimento (Recomendado):**
```bash
python app.py