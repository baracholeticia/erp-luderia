-- FLORIA ERP - SEED DE DADOS

DO $$
DECLARE
    v_usuario_id        INTEGER;

    v_cliente_mariana    INTEGER;
    v_cliente_carlos     INTEGER;
    v_cliente_beatriz    INTEGER;
    v_cliente_joao       INTEGER;
    v_cliente_studio     INTEGER;

    v_fornecedor_flora   INTEGER;
    v_fornecedor_vasos   INTEGER;
    v_fornecedor_sitio   INTEGER;

    v_p_vaso             INTEGER; -- BALCAO
    v_p_suculenta        INTEGER; -- BALCAO
    v_p_orquidea         INTEGER; -- BALCAO
    v_p_vela             INTEGER; -- BALCAO (estoque baixo)
    v_p_adubo            INTEGER; -- BALCAO
    v_p_rosa_vermelha    INTEGER; -- INSUMO_BUQUE
    v_p_rosa_branca      INTEGER; -- INSUMO_BUQUE
    v_p_astromelia       INTEGER; -- INSUMO_BUQUE (estoque baixo)
    v_p_samambaia        INTEGER; -- INSUMO_BUQUE
    v_p_papel_kraft      INTEGER; -- INSUMO_BUQUE
    v_p_fita_cetim       INTEGER; -- INSUMO_BUQUE (estoque baixo)

    v_compra_1           INTEGER;
    v_compra_2           INTEGER;
    v_compra_3           INTEGER;

    v_venda_1            INTEGER;
    v_venda_2            INTEGER;
    v_venda_3            INTEGER;
    v_venda_4            INTEGER;
    v_venda_5            INTEGER;
    v_venda_6            INTEGER;
    v_venda_7            INTEGER;
    v_venda_8            INTEGER;
    v_venda_9            INTEGER;

    v_encomenda_1        INTEGER; -- AGENDADA (retirada futura)
    v_encomenda_2        INTEGER; -- EM_MONTAGEM (entrega hoje)
    v_encomenda_3        INTEGER; -- ENTREGUE e paga
    v_encomenda_4        INTEGER; -- ENTREGUE e paga
    v_encomenda_5        INTEGER; -- AGENDADA (retirada futura)
BEGIN
    -- ------------------------------------------------------------------
    -- 0. Usuário responsável (primeiro já existente na tabela)
    -- ------------------------------------------------------------------
    SELECT id INTO v_usuario_id FROM usuarios ORDER BY id LIMIT 1;

    IF v_usuario_id IS NULL THEN
        RAISE EXCEPTION 'Nenhum usuário encontrado em "usuarios". Faça login no app com o Google ao menos uma vez antes de rodar o seed.';
    END IF;

    -- ------------------------------------------------------------------
    -- 1. CLIENTES
    -- ------------------------------------------------------------------
    INSERT INTO clientes (nome, telefone, email, endereco) VALUES
        ('Mariana Souza', '(11) 98211-4432', 'mariana.souza@gmail.com', 'Rua das Palmeiras, 120 - Centro')
        RETURNING id INTO v_cliente_mariana;

    INSERT INTO clientes (nome, telefone, email, endereco) VALUES
        ('Carlos Eduardo Lima', '(11) 97733-2210', NULL, 'Av. Brasil, 450 - Jardim América')
        RETURNING id INTO v_cliente_carlos;

    INSERT INTO clientes (nome, telefone, email, endereco) VALUES
        ('Beatriz Fontes', '(11) 96644-7781', 'bia.fontes@hotmail.com', 'Rua Olavo Bilac, 88 - Vila Nova')
        RETURNING id INTO v_cliente_beatriz;

    INSERT INTO clientes (nome, telefone, email, endereco) VALUES
        ('João Pedro Nascimento', '(11) 95521-0099', NULL, NULL)
        RETURNING id INTO v_cliente_joao;

    INSERT INTO clientes (nome, telefone, email, endereco) VALUES
        ('Studio Eventos Flor & Cia', '(11) 3344-5566', 'contato@studiofloricia.com.br', 'Rua dos Jasmins, 500 - Salão de Festas')
        RETURNING id INTO v_cliente_studio;

    -- ------------------------------------------------------------------
    -- 2. FORNECEDORES
    -- ------------------------------------------------------------------
    INSERT INTO fornecedores (nome, cnpj_cpf, telefone, email) VALUES
        ('Flora Atacado Distribuidora Ltda', '12.345.678/0001-90', '(11) 4002-8900', 'vendas@floraatacado.com.br')
        RETURNING id INTO v_fornecedor_flora;

    INSERT INTO fornecedores (nome, cnpj_cpf, telefone, email) VALUES
        ('Vasos & Cia Cerâmica e Embalagens', '23.456.789/0001-11', '(11) 4003-1122', 'comercial@vasosecia.com.br')
        RETURNING id INTO v_fornecedor_vasos;

    INSERT INTO fornecedores (nome, cnpj_cpf, telefone, email) VALUES
        ('Sítio Boas Flores', '345.678.901-22', '(19) 99887-6655', 'sitioboasflores@gmail.com')
        RETURNING id INTO v_fornecedor_sitio;

    -- ------------------------------------------------------------------
    -- 3. PRODUTOS (separação estrita BALCAO x INSUMO_BUQUE)
    --    estoque_atual já reflete o saldo final após todas as
    --    movimentações registradas mais abaixo (compras - vendas -
    --    encomendas - perdas - ajustes). Vela Aromática, Astromélia e
    --    Fita de Cetim terminam abaixo do estoque mínimo de propósito,
    --    para exercitar o alerta de estoque baixo.
    -- ------------------------------------------------------------------
    INSERT INTO produtos (nome, categoria, tipo, preco_custo, preco_venda, estoque_atual, estoque_minimo) VALUES
        ('Vaso de Cerâmica Branco', 'Vasos', 'BALCAO', 15.00, 35.00, 12, 5)
        RETURNING id INTO v_p_vaso;

    INSERT INTO produtos (nome, categoria, tipo, preco_custo, preco_venda, estoque_atual, estoque_minimo) VALUES
        ('Suculenta Mix (vaso pequeno)', 'Mudas', 'BALCAO', 8.00, 18.00, 25, 10)
        RETURNING id INTO v_p_suculenta;

    INSERT INTO produtos (nome, categoria, tipo, preco_custo, preco_venda, estoque_atual, estoque_minimo) VALUES
        ('Orquídea Phalaenopsis', 'Mudas', 'BALCAO', 28.00, 59.90, 9, 4)
        RETURNING id INTO v_p_orquidea;

    INSERT INTO produtos (nome, categoria, tipo, preco_custo, preco_venda, estoque_atual, estoque_minimo) VALUES
        ('Vela Aromática Lavanda', 'Decoração', 'BALCAO', 9.00, 22.00, 3, 8)
        RETURNING id INTO v_p_vela;

    INSERT INTO produtos (nome, categoria, tipo, preco_custo, preco_venda, estoque_atual, estoque_minimo) VALUES
        ('Adubo Orgânico 1kg', 'Jardinagem', 'BALCAO', 5.50, 13.90, 39, 10)
        RETURNING id INTO v_p_adubo;

    INSERT INTO produtos (nome, categoria, tipo, preco_custo, preco_venda, estoque_atual, estoque_minimo) VALUES
        ('Rosa Vermelha (unidade)', 'Flores', 'INSUMO_BUQUE', 3.20, 6.50, 57, 30)
        RETURNING id INTO v_p_rosa_vermelha;

    INSERT INTO produtos (nome, categoria, tipo, preco_custo, preco_venda, estoque_atual, estoque_minimo) VALUES
        ('Rosa Branca (unidade)', 'Flores', 'INSUMO_BUQUE', 3.20, 6.50, 35, 30)
        RETURNING id INTO v_p_rosa_branca;

    INSERT INTO produtos (nome, categoria, tipo, preco_custo, preco_venda, estoque_atual, estoque_minimo) VALUES
        ('Astromélia (unidade)', 'Flores', 'INSUMO_BUQUE', 2.00, 4.50, 5, 20)
        RETURNING id INTO v_p_astromelia;

    INSERT INTO produtos (nome, categoria, tipo, preco_custo, preco_venda, estoque_atual, estoque_minimo) VALUES
        ('Folhagem Samambaia (unidade)', 'Folhagens', 'INSUMO_BUQUE', 1.50, 3.00, 34, 20)
        RETURNING id INTO v_p_samambaia;

    INSERT INTO produtos (nome, categoria, tipo, preco_custo, preco_venda, estoque_atual, estoque_minimo) VALUES
        ('Papel Kraft para Buquê (unidade)', 'Embalagens', 'INSUMO_BUQUE', 1.80, 3.50, 97, 20)
        RETURNING id INTO v_p_papel_kraft;

    INSERT INTO produtos (nome, categoria, tipo, preco_custo, preco_venda, estoque_atual, estoque_minimo) VALUES
        ('Fita de Cetim (rolo)', 'Embalagens', 'INSUMO_BUQUE', 4.00, 7.50, 12, 15)
        RETURNING id INTO v_p_fita_cetim;

    -- ------------------------------------------------------------------
    -- 4. COMPRAS (reposição de insumos e produtos de balcão)
    --    As três ficam como despesa PENDENTE: compradas a prazo junto
    --    aos fornecedores (boleto a 15/30 dias), ainda dentro do prazo
    --    de vencimento — realista para o caixa de uma floricultura.
    -- ------------------------------------------------------------------

    -- Compra #1 - Flora Atacado - flores e folhagens
    INSERT INTO compras (id_fornecedor, id_usuario, valor_total, status, data_compra) VALUES
        (v_fornecedor_flora, v_usuario_id, 721.00, 'CONCLUIDA', '2026-12-01 09:00:00-03')
        RETURNING id INTO v_compra_1;

    INSERT INTO itens_compra (id_compra, id_produto, quantidade, preco_unitario) VALUES
        (v_compra_1, v_p_rosa_vermelha, 100, 3.20),
        (v_compra_1, v_p_rosa_branca, 80, 3.20),
        (v_compra_1, v_p_astromelia, 35, 2.00),
        (v_compra_1, v_p_samambaia, 50, 1.50);

    INSERT INTO movimentacoes_estoque (id_produto, id_usuario, tipo, quantidade, origem, id_compra, data_hora) VALUES
        (v_p_rosa_vermelha, v_usuario_id, 'ENTRADA', 100, 'COMPRA', v_compra_1, '2026-12-01 09:00:00-03'),
        (v_p_rosa_branca, v_usuario_id, 'ENTRADA', 80, 'COMPRA', v_compra_1, '2026-12-01 09:00:00-03'),
        (v_p_astromelia, v_usuario_id, 'ENTRADA', 35, 'COMPRA', v_compra_1, '2026-12-01 09:00:00-03'),
        (v_p_samambaia, v_usuario_id, 'ENTRADA', 50, 'COMPRA', v_compra_1, '2026-12-01 09:00:00-03');

    INSERT INTO lancamentos_financeiros
        (id_usuario, tipo, categoria, descricao, valor, forma_pagamento, status, origem, id_compra, data_vencimento, data_pagamento, criado_em) VALUES
        (v_usuario_id, 'DESPESA', 'COMPRA_FORNECEDOR', 'Compra #' || v_compra_1, 721.00, NULL, 'PENDENTE', 'COMPRA', v_compra_1,
         '2026-12-31', NULL, '2026-12-01 09:00:00-03');

    -- Compra #2 - Vasos & Cia - vasos e embalagens
    INSERT INTO compras (id_fornecedor, id_usuario, valor_total, status, data_compra) VALUES
        (v_fornecedor_vasos, v_usuario_id, 536.00, 'CONCLUIDA', '2026-12-01 10:30:00-03')
        RETURNING id INTO v_compra_2;

    INSERT INTO itens_compra (id_compra, id_produto, quantidade, preco_unitario) VALUES
        (v_compra_2, v_p_vaso, 20, 15.00),
        (v_compra_2, v_p_papel_kraft, 100, 1.80),
        (v_compra_2, v_p_fita_cetim, 14, 4.00);

    INSERT INTO movimentacoes_estoque (id_produto, id_usuario, tipo, quantidade, origem, id_compra, data_hora) VALUES
        (v_p_vaso, v_usuario_id, 'ENTRADA', 20, 'COMPRA', v_compra_2, '2026-12-01 10:30:00-03'),
        (v_p_papel_kraft, v_usuario_id, 'ENTRADA', 100, 'COMPRA', v_compra_2, '2026-12-01 10:30:00-03'),
        (v_p_fita_cetim, v_usuario_id, 'ENTRADA', 14, 'COMPRA', v_compra_2, '2026-12-01 10:30:00-03');

    INSERT INTO lancamentos_financeiros
        (id_usuario, tipo, categoria, descricao, valor, forma_pagamento, status, origem, id_compra, data_vencimento, data_pagamento, criado_em) VALUES
        (v_usuario_id, 'DESPESA', 'COMPRA_FORNECEDOR', 'Compra #' || v_compra_2, 536.00, NULL, 'PENDENTE', 'COMPRA', v_compra_2,
         '2026-12-15', NULL, '2026-12-01 10:30:00-03');

    -- Compra #3 - Sítio Boas Flores - mudas e produtos de jardinagem
    INSERT INTO compras (id_fornecedor, id_usuario, valor_total, status, data_compra) VALUES
        (v_fornecedor_sitio, v_usuario_id, 1141.00, 'CONCLUIDA', '2026-12-02 08:00:00-03')
        RETURNING id INTO v_compra_3;

    INSERT INTO itens_compra (id_compra, id_produto, quantidade, preco_unitario) VALUES
        (v_compra_3, v_p_suculenta, 40, 8.00),
        (v_compra_3, v_p_orquidea, 15, 28.00),
        (v_compra_3, v_p_vela, 14, 9.00),
        (v_compra_3, v_p_adubo, 50, 5.50);

    INSERT INTO movimentacoes_estoque (id_produto, id_usuario, tipo, quantidade, origem, id_compra, data_hora) VALUES
        (v_p_suculenta, v_usuario_id, 'ENTRADA', 40, 'COMPRA', v_compra_3, '2026-12-02 08:00:00-03'),
        (v_p_orquidea, v_usuario_id, 'ENTRADA', 15, 'COMPRA', v_compra_3, '2026-12-02 08:00:00-03'),
        (v_p_vela, v_usuario_id, 'ENTRADA', 14, 'COMPRA', v_compra_3, '2026-12-02 08:00:00-03'),
        (v_p_adubo, v_usuario_id, 'ENTRADA', 50, 'COMPRA', v_compra_3, '2026-12-02 08:00:00-03');

    INSERT INTO lancamentos_financeiros
        (id_usuario, tipo, categoria, descricao, valor, forma_pagamento, status, origem, id_compra, data_vencimento, data_pagamento, criado_em) VALUES
        (v_usuario_id, 'DESPESA', 'COMPRA_FORNECEDOR', 'Compra #' || v_compra_3, 1141.00, NULL, 'PENDENTE', 'COMPRA', v_compra_3,
         '2027-01-01', NULL, '2026-12-02 08:00:00-03');

    -- ------------------------------------------------------------------
    -- 5. VENDAS (balcão - apenas produtos BALCAO, sempre PAGO)
    -- ------------------------------------------------------------------

    -- Venda #1 - João Pedro Nascimento - PIX
    INSERT INTO vendas (id_cliente, id_usuario, valor_total, forma_pagamento, status, data_venda) VALUES
        (v_cliente_joao, v_usuario_id, 136.00, 'PIX', 'CONCLUIDA', '2026-12-03 14:20:00-03')
        RETURNING id INTO v_venda_1;

    INSERT INTO itens_venda (id_venda, id_produto, quantidade, preco_unitario, subtotal) VALUES
        (v_venda_1, v_p_vaso, 2, 35.00, 70.00),
        (v_venda_1, v_p_vela, 3, 22.00, 66.00);

    INSERT INTO movimentacoes_estoque (id_produto, id_usuario, tipo, quantidade, origem, id_venda, data_hora) VALUES
        (v_p_vaso, v_usuario_id, 'SAIDA', 2, 'VENDA', v_venda_1, '2026-12-03 14:20:00-03'),
        (v_p_vela, v_usuario_id, 'SAIDA', 3, 'VENDA', v_venda_1, '2026-12-03 14:20:00-03');

    INSERT INTO lancamentos_financeiros
        (id_usuario, tipo, categoria, descricao, valor, forma_pagamento, status, origem, id_venda, data_vencimento, data_pagamento, criado_em) VALUES
        (v_usuario_id, 'RECEITA', 'VENDA_BALCAO', 'Venda #' || v_venda_1, 136.00, 'PIX', 'PAGO', 'VENDA', v_venda_1,
         '2026-12-03', '2026-12-03 14:20:00-03', '2026-12-03 14:20:00-03');

    -- Venda #2 - venda rápida de balcão, sem cliente identificado - DINHEIRO
    INSERT INTO vendas (id_cliente, id_usuario, valor_total, forma_pagamento, status, data_venda) VALUES
        (NULL, v_usuario_id, 99.80, 'DINHEIRO', 'CONCLUIDA', '2026-12-04 11:05:00-03')
        RETURNING id INTO v_venda_2;

    INSERT INTO itens_venda (id_venda, id_produto, quantidade, preco_unitario, subtotal) VALUES
        (v_venda_2, v_p_suculenta, 4, 18.00, 72.00),
        (v_venda_2, v_p_adubo, 2, 13.90, 27.80);

    INSERT INTO movimentacoes_estoque (id_produto, id_usuario, tipo, quantidade, origem, id_venda, data_hora) VALUES
        (v_p_suculenta, v_usuario_id, 'SAIDA', 4, 'VENDA', v_venda_2, '2026-12-04 11:05:00-03'),
        (v_p_adubo, v_usuario_id, 'SAIDA', 2, 'VENDA', v_venda_2, '2026-12-04 11:05:00-03');

    INSERT INTO lancamentos_financeiros
        (id_usuario, tipo, categoria, descricao, valor, forma_pagamento, status, origem, id_venda, data_vencimento, data_pagamento, criado_em) VALUES
        (v_usuario_id, 'RECEITA', 'VENDA_BALCAO', 'Venda #' || v_venda_2, 99.80, 'DINHEIRO', 'PAGO', 'VENDA', v_venda_2,
         '2026-12-04', '2026-12-04 11:05:00-03', '2026-12-04 11:05:00-03');

    -- Venda #3 - Beatriz Fontes - CREDITO
    INSERT INTO vendas (id_cliente, id_usuario, valor_total, forma_pagamento, status, data_venda) VALUES
        (v_cliente_beatriz, v_usuario_id, 119.80, 'CREDITO', 'CONCLUIDA', '2026-12-05 16:40:00-03')
        RETURNING id INTO v_venda_3;

    INSERT INTO itens_venda (id_venda, id_produto, quantidade, preco_unitario, subtotal) VALUES
        (v_venda_3, v_p_orquidea, 2, 59.90, 119.80);

    INSERT INTO movimentacoes_estoque (id_produto, id_usuario, tipo, quantidade, origem, id_venda, data_hora) VALUES
        (v_p_orquidea, v_usuario_id, 'SAIDA', 2, 'VENDA', v_venda_3, '2026-12-05 16:40:00-03');

    INSERT INTO lancamentos_financeiros
        (id_usuario, tipo, categoria, descricao, valor, forma_pagamento, status, origem, id_venda, data_vencimento, data_pagamento, criado_em) VALUES
        (v_usuario_id, 'RECEITA', 'VENDA_BALCAO', 'Venda #' || v_venda_3, 119.80, 'CREDITO', 'PAGO', 'VENDA', v_venda_3,
         '2026-12-05', '2026-12-05 16:40:00-03', '2026-12-05 16:40:00-03');

    -- Venda #4 - Carlos Eduardo Lima - PIX
    INSERT INTO vendas (id_cliente, id_usuario, valor_total, forma_pagamento, status, data_venda) VALUES
        (v_cliente_carlos, v_usuario_id, 160.60, 'PIX', 'CONCLUIDA', '2026-12-03 10:15:00-03')
        RETURNING id INTO v_venda_4;

    INSERT INTO itens_venda (id_venda, id_produto, quantidade, preco_unitario, subtotal) VALUES
        (v_venda_4, v_p_vaso, 3, 35.00, 105.00),
        (v_venda_4, v_p_adubo, 4, 13.90, 55.60);

    INSERT INTO movimentacoes_estoque (id_produto, id_usuario, tipo, quantidade, origem, id_venda, data_hora) VALUES
        (v_p_vaso, v_usuario_id, 'SAIDA', 3, 'VENDA', v_venda_4, '2026-12-03 10:15:00-03'),
        (v_p_adubo, v_usuario_id, 'SAIDA', 4, 'VENDA', v_venda_4, '2026-12-03 10:15:00-03');

    INSERT INTO lancamentos_financeiros
        (id_usuario, tipo, categoria, descricao, valor, forma_pagamento, status, origem, id_venda, data_vencimento, data_pagamento, criado_em) VALUES
        (v_usuario_id, 'RECEITA', 'VENDA_BALCAO', 'Venda #' || v_venda_4, 160.60, 'PIX', 'PAGO', 'VENDA', v_venda_4,
         '2026-12-03', '2026-12-03 10:15:00-03', '2026-12-03 10:15:00-03');

    -- Venda #5 - sem cliente identificado - DEBITO
    INSERT INTO vendas (id_cliente, id_usuario, valor_total, forma_pagamento, status, data_venda) VALUES
        (NULL, v_usuario_id, 152.00, 'DEBITO', 'CONCLUIDA', '2026-12-04 15:50:00-03')
        RETURNING id INTO v_venda_5;

    INSERT INTO itens_venda (id_venda, id_produto, quantidade, preco_unitario, subtotal) VALUES
        (v_venda_5, v_p_suculenta, 6, 18.00, 108.00),
        (v_venda_5, v_p_vela, 2, 22.00, 44.00);

    INSERT INTO movimentacoes_estoque (id_produto, id_usuario, tipo, quantidade, origem, id_venda, data_hora) VALUES
        (v_p_suculenta, v_usuario_id, 'SAIDA', 6, 'VENDA', v_venda_5, '2026-12-04 15:50:00-03'),
        (v_p_vela, v_usuario_id, 'SAIDA', 2, 'VENDA', v_venda_5, '2026-12-04 15:50:00-03');

    INSERT INTO lancamentos_financeiros
        (id_usuario, tipo, categoria, descricao, valor, forma_pagamento, status, origem, id_venda, data_vencimento, data_pagamento, criado_em) VALUES
        (v_usuario_id, 'RECEITA', 'VENDA_BALCAO', 'Venda #' || v_venda_5, 152.00, 'DEBITO', 'PAGO', 'VENDA', v_venda_5,
         '2026-12-04', '2026-12-04 15:50:00-03', '2026-12-04 15:50:00-03');

    -- Venda #6 - Mariana Souza - CREDITO
    INSERT INTO vendas (id_cliente, id_usuario, valor_total, forma_pagamento, status, data_venda) VALUES
        (v_cliente_mariana, v_usuario_id, 214.70, 'CREDITO', 'CONCLUIDA', '2026-12-05 09:30:00-03')
        RETURNING id INTO v_venda_6;

    INSERT INTO itens_venda (id_venda, id_produto, quantidade, preco_unitario, subtotal) VALUES
        (v_venda_6, v_p_orquidea, 3, 59.90, 179.70),
        (v_venda_6, v_p_vaso, 1, 35.00, 35.00);

    INSERT INTO movimentacoes_estoque (id_produto, id_usuario, tipo, quantidade, origem, id_venda, data_hora) VALUES
        (v_p_orquidea, v_usuario_id, 'SAIDA', 3, 'VENDA', v_venda_6, '2026-12-05 09:30:00-03'),
        (v_p_vaso, v_usuario_id, 'SAIDA', 1, 'VENDA', v_venda_6, '2026-12-05 09:30:00-03');

    INSERT INTO lancamentos_financeiros
        (id_usuario, tipo, categoria, descricao, valor, forma_pagamento, status, origem, id_venda, data_vencimento, data_pagamento, criado_em) VALUES
        (v_usuario_id, 'RECEITA', 'VENDA_BALCAO', 'Venda #' || v_venda_6, 214.70, 'CREDITO', 'PAGO', 'VENDA', v_venda_6,
         '2026-12-05', '2026-12-05 09:30:00-03', '2026-12-05 09:30:00-03');

    -- Venda #7 - João Pedro Nascimento - DINHEIRO
    INSERT INTO vendas (id_cliente, id_usuario, valor_total, forma_pagamento, status, data_venda) VALUES
        (v_cliente_joao, v_usuario_id, 123.50, 'DINHEIRO', 'CONCLUIDA', '2026-12-06 13:10:00-03')
        RETURNING id INTO v_venda_7;

    INSERT INTO itens_venda (id_venda, id_produto, quantidade, preco_unitario, subtotal) VALUES
        (v_venda_7, v_p_adubo, 5, 13.90, 69.50),
        (v_venda_7, v_p_suculenta, 3, 18.00, 54.00);

    INSERT INTO movimentacoes_estoque (id_produto, id_usuario, tipo, quantidade, origem, id_venda, data_hora) VALUES
        (v_p_adubo, v_usuario_id, 'SAIDA', 5, 'VENDA', v_venda_7, '2026-12-06 13:10:00-03'),
        (v_p_suculenta, v_usuario_id, 'SAIDA', 3, 'VENDA', v_venda_7, '2026-12-06 13:10:00-03');

    INSERT INTO lancamentos_financeiros
        (id_usuario, tipo, categoria, descricao, valor, forma_pagamento, status, origem, id_venda, data_vencimento, data_pagamento, criado_em) VALUES
        (v_usuario_id, 'RECEITA', 'VENDA_BALCAO', 'Venda #' || v_venda_7, 123.50, 'DINHEIRO', 'PAGO', 'VENDA', v_venda_7,
         '2026-12-06', '2026-12-06 13:10:00-03', '2026-12-06 13:10:00-03');

    -- Venda #8 - Beatriz Fontes - PIX
    INSERT INTO vendas (id_cliente, id_usuario, valor_total, forma_pagamento, status, data_venda) VALUES
        (v_cliente_beatriz, v_usuario_id, 158.00, 'PIX', 'CONCLUIDA', '2026-12-06 17:45:00-03')
        RETURNING id INTO v_venda_8;

    INSERT INTO itens_venda (id_venda, id_produto, quantidade, preco_unitario, subtotal) VALUES
        (v_venda_8, v_p_vela, 4, 22.00, 88.00),
        (v_venda_8, v_p_vaso, 2, 35.00, 70.00);

    INSERT INTO movimentacoes_estoque (id_produto, id_usuario, tipo, quantidade, origem, id_venda, data_hora) VALUES
        (v_p_vela, v_usuario_id, 'SAIDA', 4, 'VENDA', v_venda_8, '2026-12-06 17:45:00-03'),
        (v_p_vaso, v_usuario_id, 'SAIDA', 2, 'VENDA', v_venda_8, '2026-12-06 17:45:00-03');

    INSERT INTO lancamentos_financeiros
        (id_usuario, tipo, categoria, descricao, valor, forma_pagamento, status, origem, id_venda, data_vencimento, data_pagamento, criado_em) VALUES
        (v_usuario_id, 'RECEITA', 'VENDA_BALCAO', 'Venda #' || v_venda_8, 158.00, 'PIX', 'PAGO', 'VENDA', v_venda_8,
         '2026-12-06', '2026-12-06 17:45:00-03', '2026-12-06 17:45:00-03');

    -- Venda #9 - Studio Eventos Flor & Cia (compra avulsa de balcão) - PIX
    INSERT INTO vendas (id_cliente, id_usuario, valor_total, forma_pagamento, status, data_venda) VALUES
        (v_cliente_studio, v_usuario_id, 117.90, 'PIX', 'CONCLUIDA', '2026-12-07 10:00:00-03')
        RETURNING id INTO v_venda_9;

    INSERT INTO itens_venda (id_venda, id_produto, quantidade, preco_unitario, subtotal) VALUES
        (v_venda_9, v_p_orquidea, 1, 59.90, 59.90),
        (v_venda_9, v_p_suculenta, 2, 18.00, 36.00),
        (v_venda_9, v_p_vela, 1, 22.00, 22.00);

    INSERT INTO movimentacoes_estoque (id_produto, id_usuario, tipo, quantidade, origem, id_venda, data_hora) VALUES
        (v_p_orquidea, v_usuario_id, 'SAIDA', 1, 'VENDA', v_venda_9, '2026-12-07 10:00:00-03'),
        (v_p_suculenta, v_usuario_id, 'SAIDA', 2, 'VENDA', v_venda_9, '2026-12-07 10:00:00-03'),
        (v_p_vela, v_usuario_id, 'SAIDA', 1, 'VENDA', v_venda_9, '2026-12-07 10:00:00-03');

    INSERT INTO lancamentos_financeiros
        (id_usuario, tipo, categoria, descricao, valor, forma_pagamento, status, origem, id_venda, data_vencimento, data_pagamento, criado_em) VALUES
        (v_usuario_id, 'RECEITA', 'VENDA_BALCAO', 'Venda #' || v_venda_9, 117.90, 'PIX', 'PAGO', 'VENDA', v_venda_9,
         '2026-12-07', '2026-12-07 10:00:00-03', '2026-12-07 10:00:00-03');

    -- ------------------------------------------------------------------
    -- 6. ENCOMENDAS (buquês sob encomenda - apenas INSUMO_BUQUE)
    --    Duas ainda AGENDADAS, uma EM_MONTAGEM para hoje (ainda não
    --    pagas — só viram receita PAGA quando entregues) e duas já
    --    ENTREGUES e pagas.
    -- ------------------------------------------------------------------

    -- Encomenda #1 - AGENDADA - retirada no balcão - entrega futura
    INSERT INTO encomendas
        (id_cliente, id_usuario, descricao_arranjo, mensagem_cartao, tipo_entrega, endereco_entrega,
         data_pedido, data_entrega, taxa_montagem, taxa_entrega, valor_total, status) VALUES
        (v_cliente_mariana, v_usuario_id, 'Buquê de 12 rosas vermelhas com folhagem', 'Com carinho, parabéns pelo seu dia!',
         'RETIRADA', NULL, '2026-12-06 09:15:00-03', '2026-12-10 10:00:00-03', 15.00, 0, 105.00, 'AGENDADA')
        RETURNING id INTO v_encomenda_1;

    INSERT INTO itens_encomenda (id_encomenda, id_produto, quantidade, preco_unitario, subtotal) VALUES
        (v_encomenda_1, v_p_rosa_vermelha, 12, 6.50, 78.00),
        (v_encomenda_1, v_p_samambaia, 4, 3.00, 12.00);

    INSERT INTO movimentacoes_estoque (id_produto, id_usuario, tipo, quantidade, origem, id_encomenda, data_hora) VALUES
        (v_p_rosa_vermelha, v_usuario_id, 'SAIDA', 12, 'ENCOMENDA', v_encomenda_1, '2026-12-06 09:15:00-03'),
        (v_p_samambaia, v_usuario_id, 'SAIDA', 4, 'ENCOMENDA', v_encomenda_1, '2026-12-06 09:15:00-03');

    INSERT INTO lancamentos_financeiros
        (id_usuario, tipo, categoria, descricao, valor, forma_pagamento, status, origem, id_encomenda, data_vencimento, data_pagamento, criado_em) VALUES
        (v_usuario_id, 'RECEITA', 'ENCOMENDA_BUQUE', 'Encomenda #' || v_encomenda_1, 105.00, NULL, 'PENDENTE', 'ENCOMENDA', v_encomenda_1,
         '2026-12-10', NULL, '2026-12-06 09:15:00-03');

    -- Encomenda #2 - EM_MONTAGEM - entrega hoje, para evento do Studio
    INSERT INTO encomendas
        (id_cliente, id_usuario, descricao_arranjo, mensagem_cartao, tipo_entrega, endereco_entrega,
         data_pedido, data_entrega, taxa_montagem, taxa_entrega, valor_total, status) VALUES
        (v_cliente_studio, v_usuario_id, 'Arranjos de mesa para evento (rosas brancas e astromélias)', NULL,
         'ENTREGA', 'Rua dos Jasmins, 500 - Salão de Festas', '2026-12-05 10:00:00-03', '2026-12-07 18:00:00-03',
         40.00, 25.00, 395.00, 'EM_MONTAGEM')
        RETURNING id INTO v_encomenda_2;

    INSERT INTO itens_encomenda (id_encomenda, id_produto, quantidade, preco_unitario, subtotal) VALUES
        (v_encomenda_2, v_p_rosa_branca, 30, 6.50, 195.00),
        (v_encomenda_2, v_p_astromelia, 20, 4.50, 90.00),
        (v_encomenda_2, v_p_samambaia, 10, 3.00, 30.00),
        (v_encomenda_2, v_p_fita_cetim, 2, 7.50, 15.00);

    INSERT INTO movimentacoes_estoque (id_produto, id_usuario, tipo, quantidade, origem, id_encomenda, data_hora) VALUES
        (v_p_rosa_branca, v_usuario_id, 'SAIDA', 30, 'ENCOMENDA', v_encomenda_2, '2026-12-05 10:00:00-03'),
        (v_p_astromelia, v_usuario_id, 'SAIDA', 20, 'ENCOMENDA', v_encomenda_2, '2026-12-05 10:00:00-03'),
        (v_p_samambaia, v_usuario_id, 'SAIDA', 10, 'ENCOMENDA', v_encomenda_2, '2026-12-05 10:00:00-03'),
        (v_p_fita_cetim, v_usuario_id, 'SAIDA', 2, 'ENCOMENDA', v_encomenda_2, '2026-12-05 10:00:00-03');

    INSERT INTO lancamentos_financeiros
        (id_usuario, tipo, categoria, descricao, valor, forma_pagamento, status, origem, id_encomenda, data_vencimento, data_pagamento, criado_em) VALUES
        (v_usuario_id, 'RECEITA', 'ENCOMENDA_BUQUE', 'Encomenda #' || v_encomenda_2, 395.00, NULL, 'PENDENTE', 'ENCOMENDA', v_encomenda_2,
         '2026-12-07', NULL, '2026-12-05 10:00:00-03');

    -- Encomenda #3 - ENTREGUE - já concluída e paga na entrega
    INSERT INTO encomendas
        (id_cliente, id_usuario, descricao_arranjo, mensagem_cartao, tipo_entrega, endereco_entrega,
         data_pedido, data_entrega, taxa_montagem, taxa_entrega, valor_total, status) VALUES
        (v_cliente_carlos, v_usuario_id, 'Buquê misto (rosas vermelhas e astromélias) com papel kraft', 'Feliz aniversário, mãe!',
         'ENTREGA', 'Av. Brasil, 450 - Jardim América', '2026-11-28 15:30:00-03', '2026-12-02 14:00:00-03',
         20.00, 15.00, 181.00, 'ENTREGUE')
        RETURNING id INTO v_encomenda_3;

    INSERT INTO itens_encomenda (id_encomenda, id_produto, quantidade, preco_unitario, subtotal) VALUES
        (v_encomenda_3, v_p_rosa_vermelha, 15, 6.50, 97.50),
        (v_encomenda_3, v_p_astromelia, 10, 4.50, 45.00),
        (v_encomenda_3, v_p_papel_kraft, 1, 3.50, 3.50);

    INSERT INTO movimentacoes_estoque (id_produto, id_usuario, tipo, quantidade, origem, id_encomenda, data_hora) VALUES
        (v_p_rosa_vermelha, v_usuario_id, 'SAIDA', 15, 'ENCOMENDA', v_encomenda_3, '2026-12-02 14:00:00-03'),
        (v_p_astromelia, v_usuario_id, 'SAIDA', 10, 'ENCOMENDA', v_encomenda_3, '2026-12-02 14:00:00-03'),
        (v_p_papel_kraft, v_usuario_id, 'SAIDA', 1, 'ENCOMENDA', v_encomenda_3, '2026-12-02 14:00:00-03');

    INSERT INTO lancamentos_financeiros
        (id_usuario, tipo, categoria, descricao, valor, forma_pagamento, status, origem, id_encomenda, data_vencimento, data_pagamento, criado_em) VALUES
        (v_usuario_id, 'RECEITA', 'ENCOMENDA_BUQUE', 'Encomenda #' || v_encomenda_3, 181.00, 'PIX', 'PAGO', 'ENCOMENDA', v_encomenda_3,
         '2026-12-02', '2026-12-02 14:10:00-03', '2026-11-28 15:30:00-03');

    -- Encomenda #4 - ENTREGUE - buquê de retirada já pago na entrega
    INSERT INTO encomendas
        (id_cliente, id_usuario, descricao_arranjo, mensagem_cartao, tipo_entrega, endereco_entrega,
         data_pedido, data_entrega, taxa_montagem, taxa_entrega, valor_total, status) VALUES
        (v_cliente_beatriz, v_usuario_id, 'Buquê duplo de rosas vermelhas e brancas com papel kraft', 'Obrigada por tudo!',
         'RETIRADA', NULL, '2026-12-03 09:00:00-03', '2026-12-04 16:00:00-03', 25.00, 0, 162.00, 'ENTREGUE')
        RETURNING id INTO v_encomenda_4;

    INSERT INTO itens_encomenda (id_encomenda, id_produto, quantidade, preco_unitario, subtotal) VALUES
        (v_encomenda_4, v_p_rosa_vermelha, 10, 6.50, 65.00),
        (v_encomenda_4, v_p_rosa_branca, 10, 6.50, 65.00),
        (v_encomenda_4, v_p_papel_kraft, 2, 3.50, 7.00);

    INSERT INTO movimentacoes_estoque (id_produto, id_usuario, tipo, quantidade, origem, id_encomenda, data_hora) VALUES
        (v_p_rosa_vermelha, v_usuario_id, 'SAIDA', 10, 'ENCOMENDA', v_encomenda_4, '2026-12-04 16:00:00-03'),
        (v_p_rosa_branca, v_usuario_id, 'SAIDA', 10, 'ENCOMENDA', v_encomenda_4, '2026-12-04 16:00:00-03'),
        (v_p_papel_kraft, v_usuario_id, 'SAIDA', 2, 'ENCOMENDA', v_encomenda_4, '2026-12-04 16:00:00-03');

    INSERT INTO lancamentos_financeiros
        (id_usuario, tipo, categoria, descricao, valor, forma_pagamento, status, origem, id_encomenda, data_vencimento, data_pagamento, criado_em) VALUES
        (v_usuario_id, 'RECEITA', 'ENCOMENDA_BUQUE', 'Encomenda #' || v_encomenda_4, 162.00, 'DEBITO', 'PAGO', 'ENCOMENDA', v_encomenda_4,
         '2026-12-04', '2026-12-04 16:10:00-03', '2026-12-03 09:00:00-03');

    -- Encomenda #5 - AGENDADA - retirada futura (ramalhete simples)
    INSERT INTO encomendas
        (id_cliente, id_usuario, descricao_arranjo, mensagem_cartao, tipo_entrega, endereco_entrega,
         data_pedido, data_entrega, taxa_montagem, taxa_entrega, valor_total, status) VALUES
        (v_cliente_joao, v_usuario_id, 'Ramalhete simples de rosas vermelhas para presente', 'Com amor',
         'RETIRADA', NULL, '2026-12-07 11:00:00-03', '2026-12-12 09:00:00-03', 10.00, 0, 55.00, 'AGENDADA')
        RETURNING id INTO v_encomenda_5;

    INSERT INTO itens_encomenda (id_encomenda, id_produto, quantidade, preco_unitario, subtotal) VALUES
        (v_encomenda_5, v_p_rosa_vermelha, 6, 6.50, 39.00),
        (v_encomenda_5, v_p_samambaia, 2, 3.00, 6.00);

    INSERT INTO movimentacoes_estoque (id_produto, id_usuario, tipo, quantidade, origem, id_encomenda, data_hora) VALUES
        (v_p_rosa_vermelha, v_usuario_id, 'SAIDA', 6, 'ENCOMENDA', v_encomenda_5, '2026-12-07 11:00:00-03'),
        (v_p_samambaia, v_usuario_id, 'SAIDA', 2, 'ENCOMENDA', v_encomenda_5, '2026-12-07 11:00:00-03');

    INSERT INTO lancamentos_financeiros
        (id_usuario, tipo, categoria, descricao, valor, forma_pagamento, status, origem, id_encomenda, data_vencimento, data_pagamento, criado_em) VALUES
        (v_usuario_id, 'RECEITA', 'ENCOMENDA_BUQUE', 'Encomenda #' || v_encomenda_5, 55.00, NULL, 'PENDENTE', 'ENCOMENDA', v_encomenda_5,
         '2026-12-12', NULL, '2026-12-07 11:00:00-03');

    -- ------------------------------------------------------------------
    -- 7. PERDA / DESCARTE (origem = 'PERDA' exige observação, por constraint)
    -- ------------------------------------------------------------------
    INSERT INTO movimentacoes_estoque (id_produto, id_usuario, tipo, quantidade, origem, observacao, data_hora) VALUES
        (v_p_rosa_branca, v_usuario_id, 'SAIDA', 5, 'PERDA',
         'Flores murchas identificadas na conferência do estoque - descarte por validade vencida',
         '2026-12-06 18:00:00-03');

    -- ------------------------------------------------------------------
    -- 8. AJUSTE MANUAL DE ESTOQUE (contagem física mensal)
    -- ------------------------------------------------------------------
    INSERT INTO movimentacoes_estoque (id_produto, id_usuario, tipo, quantidade, origem, observacao, data_hora) VALUES
        (v_p_vela, v_usuario_id, 'SAIDA', 1, 'AJUSTE',
         'Ajuste de contagem física - divergência encontrada no inventário mensal de dezembro',
         '2026-12-07 08:30:00-03');

    -- ------------------------------------------------------------------
    -- 9. LANÇAMENTOS FINANCEIROS MANUAIS (despesas fixas)
    --    Aluguel já pago no início do mês; energia ainda pendente.
    -- ------------------------------------------------------------------
    INSERT INTO lancamentos_financeiros
        (id_usuario, tipo, categoria, descricao, valor, forma_pagamento, status, origem, data_vencimento, data_pagamento, criado_em) VALUES
        (v_usuario_id, 'DESPESA', 'DESPESA_FIXA', 'Aluguel do ponto comercial - Dezembro/2026', 1200.00, 'PIX', 'PAGO', 'MANUAL',
         '2026-12-05', '2026-12-05 09:00:00-03', '2026-12-05 09:00:00-03');

    INSERT INTO lancamentos_financeiros
        (id_usuario, tipo, categoria, descricao, valor, forma_pagamento, status, origem, data_vencimento, data_pagamento, criado_em) VALUES
        (v_usuario_id, 'DESPESA', 'DESPESA_FIXA', 'Conta de energia elétrica - referente a Novembro/2026', 310.45, NULL, 'PENDENTE', 'MANUAL',
         '2026-12-15', NULL, '2026-12-06 09:00:00-03');

    RAISE NOTICE 'Seed do Floria aplicado com sucesso (usuário responsável: id %).', v_usuario_id;
END $$;
