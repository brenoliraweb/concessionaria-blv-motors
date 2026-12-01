import psycopg

from src.repositories.vendas_repository import (
    inserir_venda,
    listar_vendas as listar_vendas_repository,
    buscar_venda_por_id,
    atualizar_venda as atualizar_venda_repository,
    excluir_venda as excluir_venda_repository
)
from src.utils.validators import validate_id, validate_money

def registrar_venda(id_cliente, id_funcionario, id_veiculo, valor_venda, forma_pagamento):
    id_cliente = validate_id(id_cliente)
    id_funcionario = validate_id(id_funcionario)
    id_veiculo = validate_id(id_veiculo)
    valor_venda = validate_money(valor_venda)
    forma_pagamento = forma_pagamento.strip().lower()

    if forma_pagamento not in ('dinheiro', 'pix', 'cartao', 'financiamento'):
        raise ValueError('Forma de pagamento inválida.')

    try:
        inserir_venda(id_cliente, id_funcionario, id_veiculo, valor_venda, forma_pagamento)

    except psycopg.errors.UniqueViolation:
        raise ValueError('Este veículo já possui uma venda registrada.')

    except psycopg.errors.ForeignKeyViolation:
        raise ValueError('Cliente, funcionário ou veículo não encontrado.')
    
def listar_vendas():
    return listar_vendas_repository()

def buscar_venda(id_venda):
    id_venda = validate_id(id_venda)
    venda = buscar_venda_por_id(id_venda)

    if venda is None:
        raise ValueError('Venda não encontrada.')

    return venda

def atualizar_venda(id_venda, id_cliente, id_veiculo, valor_venda, forma_pagamento):
    id_venda = validate_id(id_venda)
    id_cliente = validate_id(id_cliente)
    id_veiculo = validate_id(id_veiculo)
    valor_venda = validate_money(valor_venda)
    forma_pagamento = forma_pagamento.strip().lower()

    if forma_pagamento not in ('dinheiro', 'pix', 'cartao', 'financiamento'):
        raise ValueError('Forma de pagamento inválida.')

    try:
        atualizada = atualizar_venda_repository(
            id_venda, id_cliente, id_veiculo, valor_venda, forma_pagamento
        )

    except psycopg.errors.UniqueViolation:
        raise ValueError('Este veículo já possui uma venda registrada.')

    except psycopg.errors.ForeignKeyViolation:
        raise ValueError('Cliente ou veículo não encontrado.')

    if not atualizada:
        raise ValueError('Venda não encontrada.')

def excluir_venda(id_venda):
    id_venda = validate_id(id_venda)
    excluida = excluir_venda_repository(id_venda)

    if not excluida:
        raise ValueError('Venda não encontrada.')
    
