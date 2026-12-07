# Floria - ERP Floricultura

Sistema de gestão (ERP) para uma floricultura, desenvolvido em **Python +
Streamlit + PostgreSQL (Supabase)**, com login via **Google OAuth**.

O projeto cobre o ciclo operacional completo de uma floricultura: cadastro
de clientes/fornecedores/produtos, controle de estoque com rastreabilidade,
compras de reposição, vendas de balcão, encomendas de buquês sob medida e o
financeiro integrado (contas a pagar e a receber).

## Visão geral e arquitetura

| Camada | Tecnologia | Responsabilidade |
|---|---|---|
| Interface | **Streamlit** | Páginas, formulários, navegação (sidebar) e autenticação nativa (`st.login` / `st.user`) |
| Autenticação | **Google OAuth** (via Authlib, usado internamente pelo Streamlit) | Login único com a conta Google; o usuário é sincronizado automaticamente com a tabela `usuarios` no primeiro acesso |
| Banco de dados | **PostgreSQL** hospedado no **Supabase** | Armazena todas as entidades de negócio (ver `database/schema.sql`) |
| Acesso a dados | **SQLAlchemy** (`create_engine` + SQL puro via `text()`) | Camada de conexão e execução de queries/transações |
| Dados tabulares | **pandas** | DataFrames para listagens, filtros e indicadores |

A aplicação segue uma arquitetura em camadas, de cima para baixo:

```
ui/pages/*.py   → tela (formulários, tabelas, botões)
      ↓
services/*.py   → regras de negócio e transações (validações, cálculos,
                  orquestração de múltiplas tabelas em uma única transação)
      ↓
database/*.py   → repositórios (uma função = uma query/instrução SQL)
      ↓
PostgreSQL (Supabase)
```

Nenhuma página (`ui/pages`) acessa o banco diretamente: toda regra de
negócio passa por um `service`, que por sua vez chama um ou mais
`repositórios` (`database/*_repo.py`) dentro de uma única transação
(`engine.begin()`), garantindo que cabeçalho, itens, estoque e financeiro
sejam sempre gravados (ou revertidos) juntos.

## Módulos (7 abas) e principais regras de negócio

1. **Visão Geral** — dashboard com indicadores do dia/mês (vendas,
   encomendas, financeiro) e alertas de estoque baixo.
2. **Encomendas** — pedidos de buquês e arranjos sob encomenda. Uma
   encomenda grava, numa única transação: o cabeçalho, os itens (sempre
   produtos `INSUMO_BUQUE`), a saída em `movimentacoes_estoque` (origem
   `ENCOMENDA`) e uma receita `PENDENTE` em `lancamentos_financeiros`.
   Segue o fluxo de status `AGENDADA → EM_MONTAGEM → ENTREGUE`, podendo ser
   `CANCELADA` a qualquer momento antes da entrega — o cancelamento
   estorna os insumos ao estoque e marca o lançamento financeiro como
   `CANCELADO`.
3. **Vendas** — vendas rápidas de balcão (sempre produtos `BALCAO`). Grava
   cabeçalho, itens, saída de estoque e já lança a receita como `PAGO`
   (pagamento imediato).
4. **Estoque** — listagem por tipo, alerta de estoque baixo (`estoque_atual
   <= estoque_minimo`), registro de **Perda/Descarte** (exige observação
   obrigatória) e de **Ajuste manual** (contagem física), além do
   histórico completo de movimentações.
5. **Compras** — reposição de produtos de balcão e insumos de buquê junto a
   fornecedores. Grava cabeçalho, itens, entrada de estoque, atualiza o
   `preco_custo` do produto (última compra) e gera a despesa correspondente
   em `lancamentos_financeiros` (`PAGO` ou `PENDENTE`, conforme informado).
6. **Financeiro** — consulta unificada de receitas e despesas (`PAGO` /
   `PENDENTE` / `CANCELADO`), KPIs (saldo, a receber, receitas/despesas do
   mês), baixa manual de um lançamento pendente e lançamento de despesas
   fixas manuais (aluguel, energia, etc.).
7. **Cadastros** — CRUD completo de Clientes, Fornecedores e Produtos.
   Produtos nunca são excluídos fisicamente (para preservar o histórico de
   movimentações e vendas): apenas inativados.

### Regras de negócio centrais

- **Separação estrita entre `BALCAO` e `INSUMO_BUQUE`**: todo produto tem um
  `tipo` único. Vendas de balcão só aceitam produtos `BALCAO`; encomendas de
  buquê só aceitam produtos `INSUMO_BUQUE`. Essa regra é validada tanto na
  camada de serviço quanto, estruturalmente, pela separação das tabelas de
  itens (`itens_venda` vs. `itens_encomenda`).
- **Rastreabilidade imutável em `movimentacoes_estoque`**: toda alteração de
  `estoque_atual` é *sempre* acompanhada, na mesma transação, de um
  registro de movimentação (`ENTRADA`/`SAIDA`) com uma `origem` explícita
  (`COMPRA`, `VENDA`, `ENCOMENDA`, `PERDA` ou `AJUSTE`). O histórico nunca é
  alterado ou apagado — apenas novos lançamentos são inseridos — o que
  mantém o saldo do produto e o histórico sempre sincronizados e serve de
  base para qualquer análise futura (BI).
- **Controle de perdas**: baixas por perda/descarte exigem `origem =
  'PERDA'` **e** uma observação obrigatória (não vazia), garantido pela
  constraint `CHECK` do schema — nunca é possível registrar uma perda sem
  justificativa.
- **Integração automática com `lancamentos_financeiros`**: toda compra,
  venda ou encomenda gera automaticamente seu lançamento financeiro
  correspondente (despesa ou receita), já vinculado ao registro de origem
  (`id_compra`/`id_venda`/`id_encomenda`). Um lançamento só pode estar
  `PAGO` se tiver forma de pagamento e data de pagamento preenchidas
  (constraint `chk_financeiro_pago`).

## Estrutura de pastas

```
erp-floricultura/
├── app.py                     # Ponto de entrada: configura a página, login e roteia as 7 abas
├── requirements.txt           # Dependências Python
├── database/
│   ├── schema.sql             # DDL completo (tabelas, constraints, índices)
│   ├── seed.sql               # Dados de exemplo para demonstração (ver abaixo)
│   ├── connection.py          # Engine do SQLAlchemy e helpers de execução de SQL
│   ├── usuarios_repo.py
│   ├── clientes_repo.py
│   ├── fornecedores_repo.py
│   ├── produtos_repo.py
│   ├── compras_repo.py
│   ├── vendas_repo.py
│   ├── encomendas_repo.py
│   ├── estoque_repo.py
│   └── financeiro_repo.py
├── services/                  # Regras de negócio e transações (um serviço por módulo)
│   ├── auth_service.py
│   ├── cliente_service.py
│   ├── fornecedor_service.py
│   ├── produto_service.py
│   ├── compra_service.py
│   ├── venda_service.py
│   ├── encomenda_service.py
│   ├── estoque_service.py
│   └── financeiro_service.py
├── ui/
│   ├── sidebar.py              # Navegação entre as 7 abas e perfil do usuário
│   ├── components.py           # Componentes visuais reutilizáveis (cards, badges, tabelas, modais)
│   └── pages/                  # Uma página por módulo
│       ├── visao_geral.py
│       ├── encomendas.py
│       ├── vendas.py
│       ├── estoque.py
│       ├── compras.py
│       ├── financeiro.py
│       └── cadastros.py
├── utils/
│   └── formatters.py           # Formatação de valores/rótulos para exibição
├── assets/                     # Logo, banner, imagens e CSS customizado
└── .streamlit/
    ├── secrets.toml            # Credenciais do Supabase e do Google OAuth (não versionar valores reais)
    └── config.toml             # Tema visual do Streamlit
```

## Rodando o projeto localmente

1. **Clone o repositório e crie um ambiente virtual:**

   ```bash
   python -m venv .venv
   source .venv/bin/activate      # Windows: .venv\Scripts\activate
   ```

2. **Instale as dependências:**

   ```bash
   pip install -r requirements.txt
   ```

3. **Configure `.streamlit/secrets.toml`** com as credenciais do Supabase e
   do Google Cloud Console (não versionar os valores reais):

   ```toml
   [database]
   url = "postgresql+psycopg2://usuario:senha@host:5432/postgres"

   [auth]
   redirect_uri = "http://localhost:8501/oauth2callback"
   cookie_secret = "uma-chave-aleatoria-qualquer"

   [auth.google]
   client_id = "SEU_CLIENT_ID.apps.googleusercontent.com"
   client_secret = "SEU_CLIENT_SECRET"
   server_metadata_url = "https://accounts.google.com/.well-known/openid-configuration"
   ```

4. **Crie as tabelas** executando `database/schema.sql` no banco do
   Supabase (SQL Editor do painel, ou `psql`):

   ```bash
   psql "$DATABASE_URL" -f database/schema.sql
   ```

5. **(Opcional) Popule o banco com dados de exemplo.** Primeiro faça login
   no app com sua conta Google ao menos uma vez (isso cria o seu usuário em
   `usuarios`); em seguida rode:

   ```bash
   psql "$DATABASE_URL" -f database/seed.sql
   ```

   O `seed.sql` usa o **primeiro usuário já cadastrado** como responsável
   por todos os registros de exemplo (clientes, fornecedores, produtos
   `BALCAO`/`INSUMO_BUQUE`, compras, vendas e encomendas nos status
   `AGENDADA`, `EM_MONTAGEM` e `ENTREGUE`, com suas respectivas
   movimentações de estoque e lançamentos financeiros) e respeita
   integralmente as constraints do `schema.sql`.

6. **Rode a aplicação:**

   ```bash
   python -m streamlit run app.py
   ```

   O app abre em `http://localhost:8501`.

## Publicando no Streamlit Community Cloud

1. Suba o repositório (sem o conteúdo real de `secrets.toml`) no GitHub.
2. No painel do Streamlit Community Cloud, configure os **Secrets** do app
   copiando o conteúdo de `.streamlit/secrets.toml`, trocando o
   `redirect_uri` para a URL pública do app
   (`https://SEU-APP.streamlit.app/oauth2callback`).
3. No Google Cloud Console, adicione essa mesma URL como "URI de
   redirecionamento autorizado" nas credenciais OAuth do app.

## Status do projeto (1ª VA)

Os 7 módulos estão implementados e funcionais: Visão Geral, Encomendas,
Vendas, Estoque, Compras, Financeiro e Cadastros (Clientes, Fornecedores e
Produtos).
