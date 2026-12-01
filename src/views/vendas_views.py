import psycopg

from src.services.clientes_service import listar_cliente_por_id
from src.services.veiculos_service import buscar_veiculo
from src.services.vendas_service import (
    registrar_venda,
    listar_vendas,
    buscar_venda,
    atualizar_venda,
    excluir_venda
)
from src.utils.terminal import limpar_terminal, pausar_terminal

def tela_registrar_venda(funcionario):
    limpar_terminal()
    print('\n--- Registrar venda ---')

    try:
        id_cliente = input('ID do cliente: ')
        cliente = listar_cliente_por_id(id_cliente)
        print(f"Cliente: {cliente['nome']}")

        id_veiculo = input('ID do veículo: ')
        veiculo = buscar_veiculo(id_veiculo)
        print(f"Veículo: {veiculo['marca']} {veiculo['modelo']}")
        print(f"Chassi: {veiculo['chassi']}")
        print(f"Preço anunciado: R$ {veiculo['preco_anunciado']:.2f}")

        valor_venda = input('Valor negociado: ')

        print('\nForma de pagamento')
        print('1 - Dinheiro')
        print('2 - Pix')
        print('3 - Cartão')
        print('4 - Financiamento')

        opcao = input('Opção: ').strip()
        formas_pagamento = {
            '1': 'dinheiro',
            '2': 'pix',
            '3': 'cartao',
            '4': 'financiamento',
        }
        forma_pagamento = formas_pagamento.get(opcao)

        if forma_pagamento is None:
            print('Forma de pagamento inválida.')
            return

        confirmacao = input('\nConfirma o registro da venda? (s/n): ').strip().lower()

        if confirmacao != 's':
            print('Registro cancelado.')
            return

        registrar_venda(id_cliente, funcionario['id_funcionario'], id_veiculo,valor_venda, forma_pagamento)
        print('Venda registrada com sucesso!')

    except ValueError as erro:
        print(erro)

    except psycopg.Error:
        print('Não foi possível registrar a venda.')
          
def tela_listar_vendas():
    limpar_terminal()
    print('\n--- Vendas registradas ---')

    try:
        vendas = listar_vendas()

        if not vendas:
            print('Nenhuma venda registrada.')
            return

        for venda in vendas:
            print(f"\nID: {venda['id_venda']}")
            print(f"Cliente: {venda['cliente']}")
            print(f"Veículo: {venda['marca']} {venda['modelo']}")
            print(f"Chassi: {venda['chassi']}")
            print(f"Registrada por: {venda['funcionario']}")
            print(f"Data: {venda['data_venda']:%d/%m/%Y}")
            print(f"Valor: R$ {venda['valor_venda']:.2f}")
            print(f"Forma de pagamento: {venda['forma_pagamento']}")

    except psycopg.Error:
        print('Não foi possível listar as vendas.')

def tela_buscar_venda():
    limpar_terminal()
    print('\n--- Buscar venda por ID ---')

    try:
        id_venda = input('ID da venda: ')
        venda = buscar_venda(id_venda)

        print(f"\nID: {venda['id_venda']}")
        print(f"Cliente: {venda['cliente']} (ID {venda['id_cliente']})")
        print(f"Veículo: {venda['marca']} {venda['modelo']} (ID {venda['id_veiculo']})")
        print(f"Chassi: {venda['chassi']}")
        print(f"Registrada por: {venda['funcionario']}")
        print(f"Data: {venda['data_venda']:%d/%m/%Y}")
        print(f"Valor: R$ {venda['valor_venda']:.2f}")
        print(f"Forma de pagamento: {venda['forma_pagamento']}")

    except ValueError as erro:
        print(erro)

    except psycopg.Error:
        print('Não foi possível buscar a venda.')

def tela_atualizar_venda():
    limpar_terminal()
    print('\n--- Atualizar venda ---')

    try:
        id_venda = input('ID da venda: ')
        venda = buscar_venda(id_venda)

        print(f"\nID: {venda['id_venda']}")
        print(f"Cliente: {venda['cliente']} (ID {venda['id_cliente']})")
        print(f"Veículo: {venda['marca']} {venda['modelo']} (ID {venda['id_veiculo']})")
        print(f"Chassi: {venda['chassi']}")
        print(f"Valor: R$ {venda['valor_venda']:.2f}")
        print(f"Forma de pagamento: {venda['forma_pagamento']}")

        print('\nO que deseja atualizar?')
        print('1 - Cliente')
        print('2 - Veículo')
        print('3 - Valor')
        print('4 - Forma de pagamento')
        print('5 - Todos os dados acima')
        print('0 - Voltar')

        opcao = input('Opção: ').strip()

        if opcao == '0':
            return

        if opcao not in ('1', '2', '3', '4', '5'):
            print('Opção inválida.')
            return

        id_cliente = venda['id_cliente']
        id_veiculo = venda['id_veiculo']
        valor_venda = venda['valor_venda']
        forma_pagamento = venda['forma_pagamento']

        print('\nPressione Enter para manter o valor atual.')

        if opcao in ('1', '5'):
            id_cliente = input('ID do cliente: ').strip() or id_cliente

        if opcao in ('2', '5'):
            id_veiculo = input('ID do veículo: ').strip() or id_veiculo

        if opcao in ('3', '5'):
            valor_venda = input('Valor negociado: ').strip() or valor_venda

        if opcao in ('4', '5'):
            print('\nForma de pagamento')
            print('1 - Dinheiro')
            print('2 - Pix')
            print('3 - Cartão')
            print('4 - Financiamento')

            pagamento = input('Opção: ').strip()
            formas_pagamento = {
                '1': 'dinheiro',
                '2': 'pix',
                '3': 'cartao',
                '4': 'financiamento',
            }

            if pagamento:
                forma_pagamento = formas_pagamento.get(pagamento)

                if forma_pagamento is None:
                    print('Forma de pagamento inválida.')
                    return

        atualizar_venda(id_venda, id_cliente, id_veiculo, valor_venda, forma_pagamento)
        print('Venda atualizada com sucesso!')

    except ValueError as erro:
        print(erro)

    except psycopg.Error:
        print('Não foi possível atualizar a venda.')

def tela_excluir_venda():
    limpar_terminal()
    print('\n--- Excluir venda ---')

    try:
        id_venda = input('ID da venda: ')
        venda = buscar_venda(id_venda)

        print(f"\nID: {venda['id_venda']}")
        print(f"Cliente: {venda['cliente']}")
        print(f"Veículo: {venda['marca']} {venda['modelo']}")
        print(f"Chassi: {venda['chassi']}")
        print(f"Valor: R$ {venda['valor_venda']:.2f}")

        confirmacao = input('\nConfirma a exclusão da venda? (s/n): ').strip().lower()

        if confirmacao != 's':
            print('Exclusão cancelada.')
            return

        excluir_venda(id_venda)
        print('Venda excluída com sucesso!')

    except ValueError as erro:
        print(erro)

    except psycopg.Error:
        print('Não foi possível excluir a venda.')

def menu_vendas(funcionario):
    while True:
        limpar_terminal()
        print('\n--- Vendas ---')
        print('1 - Registrar venda')
        print('2 - Listar vendas')
        print('3 - Buscar venda por ID')
        print('4 - Atualizar venda')
        print('5 - Excluir venda')
        print('0 - Voltar')

        opcao = input('Opção: ').strip()

        if opcao == '1':
            tela_registrar_venda(funcionario)
        elif opcao == '2':
            tela_listar_vendas()
        elif opcao == '3':
            tela_buscar_venda()
        elif opcao == '4':
            tela_atualizar_venda()
        elif opcao == '5':
            tela_excluir_venda()
        elif opcao == '0':
            return
        else:
            print('Opção inválida.')

        pausar_terminal()