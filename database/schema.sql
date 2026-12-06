-- ============================================================================
-- FLORIA ERP - SCHEMA POSTGRESQL (SUPABASE)
-- ============================================================================

-- Limpa estrutura anterior (Luderia ou versão anterior do Floria)
DROP TABLE IF EXISTS 
    lancamentos_financeiros, 
    locacoes_jogos, 
    movimentacoes_estoque, 
    itens_encomenda,
    encomendas,
    itens_venda,
    vendas,
    itens_comanda, 
    comandas, 
    itens_compra, 
    compras, 
    jogos_acervo, 
    produtos, 
    fornecedores, 
    clientes, 
    usuarios 
CASCADE;

DROP FUNCTION IF EXISTS fn_sincronizar_status_jogo() CASCADE;

-- 1. USUÁRIOS (Autenticação Google e Rastreabilidade)
CREATE TABLE usuarios (
    id INTEGER GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    nome VARCHAR(120) NOT NULL,
    email VARCHAR(150) UNIQUE NOT NULL,
    perfil VARCHAR(20) NOT NULL DEFAULT 'ATENDENTE' CHECK (perfil IN ('ADMIN', 'ATENDENTE')),
    ativo BOOLEAN NOT NULL DEFAULT TRUE,
    criado_em TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP
);

-- 2. CLIENTES
CREATE TABLE clientes (
    id INTEGER GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    nome VARCHAR(120) NOT NULL,
    telefone VARCHAR(20) NOT NULL,
    email VARCHAR(150),
    endereco VARCHAR(250),
    criado_em TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP
);

-- 3. FORNECEDORES
CREATE TABLE fornecedores (
    id INTEGER GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    nome VARCHAR(120) NOT NULL,
    cnpj_cpf VARCHAR(18) UNIQUE,
    telefone VARCHAR(20),
    email VARCHAR(150),
    criado_em TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP
);

-- 4. PRODUTOS (Separação estrita: Balcão vs. Insumo de Buquê)
CREATE TABLE produtos (
    id INTEGER GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    nome VARCHAR(120) NOT NULL,
    categoria VARCHAR(50) NOT NULL, -- Ex: Flores, Folhagens, Vasos, Mudas, Embalagens
    tipo VARCHAR(20) NOT NULL CHECK (tipo IN ('BALCAO', 'INSUMO_BUQUE')),
    preco_custo NUMERIC(10, 2) NOT NULL DEFAULT 0 CHECK (preco_custo >= 0),
    preco_venda NUMERIC(10, 2) NOT NULL CHECK (preco_venda >= 0),
    estoque_atual INTEGER NOT NULL DEFAULT 0 CHECK (estoque_atual >= 0),
    estoque_minimo INTEGER NOT NULL DEFAULT 5 CHECK (estoque_minimo >= 0),
    ativo BOOLEAN NOT NULL DEFAULT TRUE,
    criado_em TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP
);

-- 5. COMPRAS (Reposição de Balcão e Insumos)
CREATE TABLE compras (
    id INTEGER GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    id_fornecedor INTEGER NOT NULL REFERENCES fornecedores(id),
    id_usuario INTEGER NOT NULL REFERENCES usuarios(id),
    valor_total NUMERIC(10, 2) NOT NULL CHECK (valor_total >= 0),
    status VARCHAR(20) NOT NULL DEFAULT 'CONCLUIDA' CHECK (status IN ('CONCLUIDA', 'CANCELADA')),
    data_compra TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP
);

-- 6. ITENS DA COMPRA
CREATE TABLE itens_compra (
    id INTEGER GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    id_compra INTEGER NOT NULL REFERENCES compras(id) ON DELETE CASCADE,
    id_produto INTEGER NOT NULL REFERENCES produtos(id),
    quantidade INTEGER NOT NULL CHECK (quantidade > 0),
    preco_unitario NUMERIC(10, 2) NOT NULL CHECK (preco_unitario >= 0)
);

-- 7. VENDAS (Apenas produtos do tipo BALCAO)
CREATE TABLE vendas (
    id INTEGER GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    id_cliente INTEGER REFERENCES clientes(id), -- Opcional para venda rápida de balcão
    id_usuario INTEGER NOT NULL REFERENCES usuarios(id),
    valor_total NUMERIC(10, 2) NOT NULL CHECK (valor_total >= 0),
    forma_pagamento VARCHAR(20) NOT NULL CHECK (forma_pagamento IN ('PIX', 'CREDITO', 'DEBITO', 'DINHEIRO')),
    status VARCHAR(20) NOT NULL DEFAULT 'CONCLUIDA' CHECK (status IN ('CONCLUIDA', 'CANCELADA')),
    data_venda TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP
);

-- 8. ITENS DA VENDA
CREATE TABLE itens_venda (
    id INTEGER GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    id_venda INTEGER NOT NULL REFERENCES vendas(id) ON DELETE CASCADE,
    id_produto INTEGER NOT NULL REFERENCES produtos(id),
    quantidade INTEGER NOT NULL CHECK (quantidade > 0),
    preco_unitario NUMERIC(10, 2) NOT NULL CHECK (preco_unitario >= 0),
    subtotal NUMERIC(10, 2) NOT NULL CHECK (subtotal >= 0)
);

-- 9. ENCOMENDAS DE BUQUÊS (Módulo Operacional)
CREATE TABLE encomendas (
    id INTEGER GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    id_cliente INTEGER NOT NULL REFERENCES clientes(id),
    id_usuario INTEGER NOT NULL REFERENCES usuarios(id),
    descricao_arranjo VARCHAR(250) NOT NULL,
    mensagem_cartao TEXT,
    tipo_entrega VARCHAR(20) NOT NULL DEFAULT 'RETIRADA' CHECK (tipo_entrega IN ('RETIRADA', 'ENTREGA')),
    endereco_entrega VARCHAR(250),
    data_pedido TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP,
    data_entrega TIMESTAMPTZ NOT NULL,
    taxa_montagem NUMERIC(10, 2) NOT NULL DEFAULT 0 CHECK (taxa_montagem >= 0),
    taxa_entrega NUMERIC(10, 2) NOT NULL DEFAULT 0 CHECK (taxa_entrega >= 0),
    valor_total NUMERIC(10, 2) NOT NULL CHECK (valor_total >= 0),
    status VARCHAR(20) NOT NULL DEFAULT 'AGENDADA' 
        CHECK (status IN ('AGENDADA', 'EM_MONTAGEM', 'ENTREGUE', 'CANCELADA')),
    CONSTRAINT chk_encomendas_entrega CHECK (
        (tipo_entrega = 'RETIRADA' AND taxa_entrega = 0) OR 
        (tipo_entrega = 'ENTREGA' AND endereco_entrega IS NOT NULL AND length(trim(endereco_entrega)) > 0)
    )
);

-- 10. ITENS DA ENCOMENDA (Apenas produtos do tipo INSUMO_BUQUE)
CREATE TABLE itens_encomenda (
    id INTEGER GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    id_encomenda INTEGER NOT NULL REFERENCES encomendas(id) ON DELETE CASCADE,
    id_produto INTEGER NOT NULL REFERENCES produtos(id),
    quantidade INTEGER NOT NULL CHECK (quantidade > 0),
    preco_unitario NUMERIC(10, 2) NOT NULL CHECK (preco_unitario >= 0),
    subtotal NUMERIC(10, 2) NOT NULL CHECK (subtotal >= 0)
);

-- 11. MOVIMENTAÇÕES DE ESTOQUE (Histórico Imutável para BI)
CREATE TABLE movimentacoes_estoque (
    id INTEGER GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    id_produto INTEGER NOT NULL REFERENCES produtos(id),
    id_usuario INTEGER NOT NULL REFERENCES usuarios(id),
    tipo VARCHAR(15) NOT NULL CHECK (tipo IN ('ENTRADA', 'SAIDA')),
    quantidade INTEGER NOT NULL CHECK (quantidade > 0),
    origem VARCHAR(20) NOT NULL CHECK (origem IN ('COMPRA', 'VENDA', 'ENCOMENDA', 'PERDA', 'AJUSTE')),
    id_compra INTEGER REFERENCES compras(id),
    id_venda INTEGER REFERENCES vendas(id),
    id_encomenda INTEGER REFERENCES encomendas(id),
    observacao VARCHAR(200),
    data_hora TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP,
    CHECK (num_nonnulls(id_compra, id_venda, id_encomenda) <= 1),
    CHECK (origem <> 'PERDA' OR (tipo = 'SAIDA' AND observacao IS NOT NULL AND length(trim(observacao)) > 0))
);

-- 12. LANÇAMENTOS FINANCEIROS
CREATE TABLE lancamentos_financeiros (
    id INTEGER GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    id_usuario INTEGER NOT NULL REFERENCES usuarios(id),
    tipo VARCHAR(15) NOT NULL CHECK (tipo IN ('RECEITA', 'DESPESA')),
    categoria VARCHAR(40) NOT NULL CHECK (categoria IN ('VENDA_BALCAO', 'ENCOMENDA_BUQUE', 'COMPRA_FORNECEDOR', 'DESPESA_FIXA', 'OUTROS')),
    descricao VARCHAR(200) NOT NULL,
    valor NUMERIC(10, 2) NOT NULL CHECK (valor > 0),
    forma_pagamento VARCHAR(20) CHECK (forma_pagamento IN ('PIX', 'CREDITO', 'DEBITO', 'DINHEIRO', 'TRANSFERENCIA')),
    status VARCHAR(15) NOT NULL DEFAULT 'PENDENTE' CHECK (status IN ('PENDENTE', 'PAGO', 'CANCELADO')),
    origem VARCHAR(20) NOT NULL CHECK (origem IN ('COMPRA', 'VENDA', 'ENCOMENDA', 'MANUAL')),
    id_compra INTEGER REFERENCES compras(id),
    id_venda INTEGER REFERENCES vendas(id),
    id_encomenda INTEGER REFERENCES encomendas(id),
    data_vencimento DATE NOT NULL DEFAULT CURRENT_DATE,
    data_pagamento TIMESTAMPTZ,
    criado_em TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP,
    CHECK (num_nonnulls(id_compra, id_venda, id_encomenda) <= 1),
    CONSTRAINT chk_financeiro_pago CHECK (
        status <> 'PAGO' OR (forma_pagamento IS NOT NULL AND data_pagamento IS NOT NULL)
    )
);

-- ÍNDICES EM FOREIGN KEYS E CONSULTAS FREQUENTES (ERP e BI)
CREATE INDEX idx_itens_compra_compra ON itens_compra(id_compra);
CREATE INDEX idx_itens_venda_venda ON itens_venda(id_venda);
CREATE INDEX idx_itens_encomenda_encomenda ON itens_encomenda(id_encomenda);
CREATE INDEX idx_encomendas_data_entrega ON encomendas(data_entrega);
CREATE INDEX idx_mov_estoque_produto ON movimentacoes_estoque(id_produto);
CREATE INDEX idx_mov_estoque_compra ON movimentacoes_estoque(id_compra);
CREATE INDEX idx_mov_estoque_venda ON movimentacoes_estoque(id_venda);
CREATE INDEX idx_mov_estoque_encomenda ON movimentacoes_estoque(id_encomenda);
CREATE INDEX idx_financeiro_origem ON lancamentos_financeiros(origem, status);
CREATE INDEX idx_financeiro_compra ON lancamentos_financeiros(id_compra);
CREATE INDEX idx_financeiro_venda ON lancamentos_financeiros(id_venda);
CREATE INDEX idx_financeiro_encomenda ON lancamentos_financeiros(id_encomenda);