# 📦 Inventory Management System

Sistema de gestão de inventário com controle de estoque, categorias e fornecedores — construído com Python e SQLAlchemy ORM, com foco em **integridade de dados** e **rastreabilidade completa** de movimentações.

---

## 🎯 Sobre o Projeto

Uma pequena empresa precisa controlar produtos, categorias e fornecedores, garantindo que não haja duplicidade e que o estoque seja atualizado de forma segura e auditável.

Este sistema resolve esse problema com:

- **Dupla proteção de estoque**: validação na camada Python + `CheckConstraint` no banco — o estoque **nunca** fica negativo
- **Log completo de movimentações**: cada entrada ou saída registra o estado antes e depois, permitindo auditoria e reconstrução do histórico
- **ORM com SQLAlchemy 2.0**: código limpo, tipado e desacoplado do banco de dados
- **Arquitetura em camadas**: `models` → `services` → `main`, com separação clara de responsabilidades

---

## 🚀 Funcionalidades

- ✅ Cadastro de produtos com SKU único
- ✅ Categorias e fornecedores vinculados aos produtos
- ✅ Entrada e saída de estoque com validação de saldo
- ✅ Log automático de todas as movimentações (`StockLog`)
- ✅ Consulta de produtos com estoque crítico
- ✅ Histórico completo por produto
- ✅ Suporte a SQLite (local) e PostgreSQL (produção)

---

## 🛠️ Tecnologias

| Tecnologia | Versão | Uso |
|---|---|---|
| Python | 3.11+ | Linguagem principal |
| SQLAlchemy | 2.0 | ORM e mapeamento de banco |
| SQLite | — | Banco de desenvolvimento |
| PostgreSQL | — | Banco de produção (opcional) |
| Alembic | — | Migrations (próximos passos) |

---

## 📁 Estrutura do Projeto

```
inventory_system/
├── models/
│   ├── __init__.py
│   ├── base.py          # Base declarativa + TimestampMixin
│   ├── product.py       # Modelo de produto com CheckConstraint
│   ├── category.py      # Categorias com unicidade garantida
│   ├── supplier.py      # Fornecedores com CNPJ único
│   └── stock_log.py     # Log de movimentações (entrada/saída/ajuste)
├── services/
│   └── inventory_service.py  # Regras de negócio e validações
├── database.py          # Engine, sessão e init_db()
├── seed.py              # Dados de exemplo para desenvolvimento
├── main.py              # Ponto de entrada com demonstração
├── requirements.txt
├── .env.example
└── README.md
```

---

## ⚙️ Como Rodar Localmente

### Pré-requisitos

- Python 3.11+
- pip

### Instalação

```bash
# 1. Clone o repositório
git clone https://github.com/SEU_USUARIO/inventory-management-system.git
cd inventory-management-system

# 2. Crie e ative o ambiente virtual
python -m venv venv
source venv/bin/activate      # Linux/Mac
venv\Scripts\activate         # Windows

# 3. Instale as dependências
pip install -r requirements.txt

# 4. Configure as variáveis de ambiente
cp .env.example .env
# Edite o .env se quiser usar PostgreSQL
```

### Executando

```bash
# 1. Popula o banco com dados de exemplo
python seed.py

# 2. Roda o sistema
python main.py
```

### Rodando os Testes
```bash
# Instalar o pytest (se ainda não tiver)
pip install pytest

# Rodar todos os testes
pytest tests/ -v
```

Os testes usam banco SQLite em memória — não afetam o `inventory.db` local.

### Saída esperada

```
 Banco de dados Inicializado
Produtos com estoque crítico: 0
✓ Venda registrada. Novo estoque: 17

Histórico — Notebook GAMER:
  [entry] 0 → 20 (Estoque inicial)
  [exit]  20 → 17 (Pedido #2024-001)
```

---

## 🔒 Decisões Técnicas

### Por que dupla proteção no estoque?

O estoque nunca pode ficar negativo. Para garantir isso em todos os cenários:

1. **Camada Python** (`InventoryService`): lança `InsufficientStockError` antes de qualquer operação no banco — o erro é capturado cedo, com mensagem clara para o usuário
2. **Camada SQL** (`CheckConstraint`): mesmo que alguém acesse o banco diretamente ou via outra aplicação, o banco rejeita qualquer quantidade negativa

```python
# Validação no serviço
if new_qty < 0:
    raise InsufficientStockError(f"Estoque insuficiente. Atual: {quantity_before}")

# Validação no banco
CheckConstraint("quantity >= 0", name="ck_stock_non_negative")
```

### Por que registrar `quantity_before` e `quantity_after` no StockLog?

Com esses dois campos, é possível:

- **Auditar** qualquer movimentação sem recalcular
- **Reconstruir** o estado do estoque em qualquer ponto no tempo
- **Detectar** inconsistências entre logs (ex: `quantity_after` do log N deve ser igual ao `quantity_before` do log N+1)

### Por que separar `services/` dos `models/`?

Os `models` são apenas o mapeamento das tabelas — sem regras de negócio. Todo o comportamento do sistema vive em `services/inventory_service.py`. Isso facilita testes unitários, manutenção e futura exposição via API REST.

---

## 🔄 Variáveis de Ambiente

Crie um arquivo `.env` baseado no `.env.example`:

```env
# SQLite (padrão, sem instalação)
DATABASE_URL=sqlite:///./inventory.db

# PostgreSQL (produção)
# DATABASE_URL=postgresql://usuario:senha@localhost:5432/inventory
```

---

## 📈 Próximos Passos

- [ ] Migrations com **Alembic** para versionamento do schema
- [ ] API REST com **FastAPI** + documentação automática (Swagger)
- [ ] Testes automatizados com **pytest** + banco SQLite em memória
- [ ] Autenticação de usuários para rastrear quem fez cada movimentação
- [ ] Relatórios: giro de estoque, produtos mais vendidos, valor em estoque
- [ ] Cache com **Redis** para consultas frequentes

---

## 👤 Autor

Feito por **[Seu Nome]** — [LinkedIn](https://linkedin.com/in/seu-perfil) · [GitHub](https://github.com/seu-usuario)
