from src.config.database import connection_database


def inserir_venda(id_cliente, id_funcionario, id_veiculo, valor_venda, forma_pagamento):
   
    """Registra uma venda no banco de dados."""
    sql = """
        INSERT INTO vendas (id_cliente, id_funcionario, id_veiculo, valor_venda, forma_pagamento)
        VALUES (%s, %s, %s, %s, %s)
    """

    with connection_database() as conn:
        with conn.cursor() as cur:
            cur.execute(sql,(id_cliente,id_funcionario,id_veiculo,valor_venda,forma_pagamento))

def listar_vendas():
    sql = """
        SELECT v.id_venda, c.nome AS cliente, f.nome AS funcionario,
               ma.nome AS marca, m.nome AS modelo, ve.chassi,
               v.data_venda, v.valor_venda, v.forma_pagamento
        FROM vendas v
        JOIN clientes c ON c.id_cliente = v.id_cliente
        JOIN funcionarios f ON f.id_funcionario = v.id_funcionario
        JOIN veiculos ve ON ve.id_veiculo = v.id_veiculo
        JOIN modelos m ON m.id_modelo = ve.id_modelo
        JOIN marcas ma ON ma.id_marca = m.id_marca
        ORDER BY v.id_venda
    """

    with connection_database() as conn:
        with conn.cursor() as cur:
            cur.execute(sql)
            return cur.fetchall()

def buscar_venda_por_id(id_venda):
    sql = """
        SELECT v.id_venda, v.id_cliente, v.id_veiculo,
               c.nome AS cliente, f.nome AS funcionario,
               ma.nome AS marca, m.nome AS modelo, ve.chassi,
               v.data_venda, v.valor_venda, v.forma_pagamento
        FROM vendas v
        JOIN clientes c ON c.id_cliente = v.id_cliente
        JOIN funcionarios f ON f.id_funcionario = v.id_funcionario
        JOIN veiculos ve ON ve.id_veiculo = v.id_veiculo
        JOIN modelos m ON m.id_modelo = ve.id_modelo
        JOIN marcas ma ON ma.id_marca = m.id_marca
        WHERE v.id_venda = %s
    """

    with connection_database() as conn:
        with conn.cursor() as cur:
            cur.execute(sql, (id_venda,))
            return cur.fetchone()

def atualizar_venda(id_venda, id_cliente, id_veiculo, valor_venda, forma_pagamento):
    sql = """
        UPDATE vendas
        SET id_cliente = %s,
            id_veiculo = %s,
            valor_venda = %s,
            forma_pagamento = %s
        WHERE id_venda = %s
    """

    with connection_database() as conn:
        with conn.cursor() as cur:
            cur.execute(sql, (id_cliente, id_veiculo, valor_venda, forma_pagamento, id_venda))
            return cur.rowcount > 0

def excluir_venda(id_venda):
    sql = """
        DELETE FROM vendas
        WHERE id_venda = %s
    """
    
    with connection_database() as conn:
        with conn.cursor() as cur:
            cur.execute(sql, (id_venda,))
            return cur.rowcount > 0