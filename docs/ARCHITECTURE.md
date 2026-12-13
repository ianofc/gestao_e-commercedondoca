# Arquitetura Técnica — gestao_e-commercedondoca

> **Versão:** `1.0.0` | **Stack Principal:** `Python`

## 1. Visão Topológica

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

## 2. Responsabilidade dos Módulos

### `static/`
- **Arquivos mapeados:** 3
- **Container próprio (Dockerfile):** Não
- **Propósito identificado:** Módulo `static`

### `templates/`
- **Arquivos mapeados:** 20
- **Container próprio (Dockerfile):** Não
- **Propósito identificado:** Módulo `templates`

## 3. Superfícies de Integração

- **Rotas HTTP mapeadas:** 0
- **Subcomandos CLI mapeados:** 0
- **Variáveis de ambiente detectadas:** 0

*Mantido pelo Agente CLIO (`Pantheon IO · penta-spec-cli`).*
