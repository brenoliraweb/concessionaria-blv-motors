import psycopg

from src.utils.terminal import ler_nova_senha, ler_senha, limpar_terminal, pausar_terminal
from src.services.funcionarios_service import (
    alterar_minha_senha,
    atualizar_funcionario,
    atualizar_status_funcionario,
    cadastrar_primeiro_administrador,
    redefinir_senha_funcionario,
    atualizar_login_funcionario,
    cadastrar_funcionario,
    excluir_funcionario,
    buscar_funcionario_por_id,
    listar_funcionarios,
)

def _exibir_funcionario(funcionario):
    """
        Mostra os dados públicos e a situação do acesso do funcionário.
    """

    print(f"\nID: {funcionario['id_funcionario']}")
    print(f"Nome: {funcionario['nome']}")
    print(f"CPF: {funcionario['cpf']}")
    print(f"Telefone: {funcionario['telefone']}")
    print(f"Perfil de acesso: {funcionario['cargo']}")
    print(f"Situação: {'Ativo' if funcionario['ativo'] else 'Inativo'}")

def tela_cadastrar_funcionario():
    """
        Solicita os dados e apresenta o resultado do cadastro do funcionário.
    """

    limpar_terminal()
    print('\n--- Cadastrar funcionário ---')

    try:
        nome = input('Digite o nome: ')
        cpf = input('Digite o CPF: ')
        telefone = input('Digite o telefone: ')
        cargo = input('Perfil de acesso (admin/vendedor): ')
        login = input('Digite o login: ')
        senha = ler_nova_senha()

        cadastrar_funcionario(nome, cpf, telefone, cargo, login, senha)
        print('Funcionário cadastrado com sucesso!')

    except ValueError as erro:
        print(erro)

    except psycopg.Error:
        print('Não foi possível cadastrar o funcionário.')

def tela_listar_funcionarios():
    """
        Consulta e exibe os funcionários cadastrados no sistema.
    """

    limpar_terminal()
    print('\n--- Funcionários cadastrados ---')

    try:
        funcionarios = listar_funcionarios()

        if not funcionarios:
            print('Nenhum funcionário cadastrado.')
            return

        for funcionario in funcionarios:
            _exibir_funcionario(funcionario)

    except psycopg.Error:
        print('Não foi possível listar os funcionários.')

def tela_buscar_funcionario_por_id():
    """
        Solicita o ID e mostra os dados do funcionário, sem expor a senha.
    """

    limpar_terminal()
    print('\n--- Buscar funcionário por ID ---')

    try:
        id_funcionario = input('ID do funcionário: ')
        funcionario = buscar_funcionario_por_id(id_funcionario)

        _exibir_funcionario(funcionario)
        print(f"Login: {funcionario['login']}")

    except ValueError as erro:
        print(erro)

    except psycopg.Error:
        print('Não foi possível buscar o funcionário.')

def tela_atualizar_funcionario(id_funcionario_logado):
    """
        Permite atualizar um campo ou todos os dados pessoais e o cargo.
    """

    limpar_terminal()
    print('\n--- Atualizar funcionário ---')

    try:
        id_funcionario = input('ID do funcionário: ')
        funcionario = buscar_funcionario_por_id(id_funcionario)

        nome = funcionario['nome']
        cpf = funcionario['cpf']
        telefone = funcionario['telefone']
        cargo = funcionario['cargo']

        print(f'\nFuncionário: {nome}')
        print('\nO que deseja atualizar?')
        print('1 - Nome')
        print('2 - CPF')
        print('3 - Telefone')
        print('4 - Perfil de acesso')
        print('5 - Todos os dados')
        print('0 - Voltar')

        opcao = input('Opção: ').strip()

        if opcao == '0':
            return

        if opcao not in ('1', '2', '3', '4', '5'):
            print('Opção inválida.')
            return

        print('\nPressione Enter para manter o valor atual.')

        if opcao in ('1', '5'):
            nome = input('Nome: ').strip() or nome

        if opcao in ('2', '5'):
            cpf = input('CPF: ').strip() or cpf

        if opcao in ('3', '5'):
            telefone = input('Telefone: ').strip() or telefone

        if opcao in ('4', '5'):
            cargo = input('Perfil de acesso (admin/vendedor): ').strip() or cargo

        if cargo.strip().lower() != funcionario['cargo']:
            confirmacao = input('Confirma a alteração do perfil de acesso? (s/n): ').strip().lower()

            if confirmacao != 's':
                print('Alteração cancelada.')
                return

        atualizar_funcionario(id_funcionario, nome, cpf, telefone, cargo, id_funcionario_logado)
        print('Funcionário atualizado com sucesso!')

    except ValueError as erro:
        print(erro)

    except psycopg.Error:
        print('Não foi possível atualizar o funcionário.')

def tela_atualizar_login_funcionario():
    """
        Solicita um novo login sem modificar a senha atual.
    """

    limpar_terminal()
    print('\n--- Alterar login ---')

    try:
        id_funcionario = input('ID do funcionário: ')
        funcionario = buscar_funcionario_por_id(id_funcionario)

        print(f"\nFuncionário: {funcionario['nome']}")
        print(f"Login atual: {funcionario['login']}")
        login = input('Novo login (Enter para manter o atual): ').strip()
        login = login or funcionario['login']

        atualizado = atualizar_login_funcionario(id_funcionario, login)
        print('Login atualizado com sucesso!' if atualizado else 'Nenhuma alteração realizada.')

    except ValueError as erro:
        print(erro)

    except psycopg.Error:
        print('Não foi possível atualizar o login do funcionário.')

def tela_excluir_funcionario(id_funcionario_logado):
    """
        Apresenta o funcionário e confirma a exclusão antes de executá-la.
    """

    limpar_terminal()
    print('\n--- Excluir funcionário ---')

    try:
        id_funcionario = input('ID do funcionário: ')
        funcionario = buscar_funcionario_por_id(id_funcionario)

        print(f"\nNome: {funcionario['nome']}")
        print(f"CPF: {funcionario['cpf']}")
        confirmacao = input('\nDeseja excluir este funcionário? (s/n): ').strip().lower()

        if confirmacao != 's':
            print('Exclusão cancelada.')
            return

        excluir_funcionario(id_funcionario, id_funcionario_logado)
        print('Funcionário excluído com sucesso!')

    except ValueError as erro:
        print(erro)

    except psycopg.Error:
        print('Não foi possível excluir o funcionário.')


def menu_funcionarios(id_funcionario_logado):
    """
        Exibe o menu de funcionários e direciona para as telas disponíveis.
    """

    while True:
        limpar_terminal()
        print('\n--- Funcionários ---')
        print('1 - Cadastrar funcionário')
        print('2 - Listar funcionários')
        print('3 - Buscar funcionário por ID')
        print('4 - Atualizar funcionário')
        print('5 - Alterar login')
        print('6 - Excluir funcionário')
        print('7 - Redefinir senha de outro funcionário')
        print('8 - Ativar ou desativar funcionário')
        print('0 - Voltar')

        opcao = input('Opção: ').strip()

        if opcao == '1':
            tela_cadastrar_funcionario()

        elif opcao == '2':
            tela_listar_funcionarios()

        elif opcao == '3':
            tela_buscar_funcionario_por_id()

        elif opcao == '4':
            tela_atualizar_funcionario(id_funcionario_logado)

        elif opcao == '5':
            tela_atualizar_login_funcionario()

        elif opcao == '6':
            tela_excluir_funcionario(id_funcionario_logado)

        elif opcao == '7':
            tela_redefinir_senha_funcionario(id_funcionario_logado)

        elif opcao == '8':
            tela_atualizar_status_funcionario(id_funcionario_logado)

        elif opcao == '0':
            return
        
        else:
            print('Opção inválida.')

        pausar_terminal()

def primeiro_funcionario():
    """
        Solicita os dados e cadastra um administrador quando chamada manualmente na
        configuração inicial.
    """

    limpar_terminal()
    print('\n--- Cadastro inicial de administrador ---')
    try:
        nome = input('Nome: ')
        cpf = input('CPF: ')
        telefone = input('Telefone: ')
        login = input('Login: ')
        senha = ler_nova_senha()

        cadastrar_primeiro_administrador(nome, cpf, telefone, login, senha)
        print('Funcionário cadastrado com sucesso!')

    except ValueError as erro:
        print(erro)

    except psycopg.Error:
        print('Não foi possível cadastrar o administrador inicial.')

    pausar_terminal()

def tela_redefinir_senha_funcionario(id_funcionario_logado):
    """
        Permite ao administrador redefinir a senha de outra conta.
    """

    limpar_terminal()
    print('\n--- Redefinir senha de funcionário ---')

    try:
        id_funcionario = input('ID do funcionário: ')
        funcionario = buscar_funcionario_por_id(id_funcionario)
        print(f"Funcionário: {funcionario['nome']}")
        senha = ler_nova_senha()
        redefinir_senha_funcionario(id_funcionario, senha, id_funcionario_logado)
        print('Senha redefinida com sucesso!')

    except ValueError as erro:
        print(erro)

    except psycopg.Error:
        print('Não foi possível redefinir a senha.')

def tela_atualizar_status_funcionario(id_funcionario_logado):
    """
        Confirma a ativação ou desativação do acesso sem apagar o histórico.
    """

    limpar_terminal()
    print('\n--- Situação do funcionário ---')

    try:
        id_funcionario = input('ID do funcionário: ')
        funcionario = buscar_funcionario_por_id(id_funcionario)
        _exibir_funcionario(funcionario)
        acao = 'desativar' if funcionario['ativo'] else 'ativar'
        confirmacao = input(f'Deseja {acao} este acesso? (s/n): ').strip().lower()

        if confirmacao != 's':
            print('Alteração cancelada.')
            return

        atualizar_status_funcionario(id_funcionario, not funcionario['ativo'], id_funcionario_logado)
        print('Situação atualizada com sucesso!')

    except ValueError as erro:
        print(erro)

    except psycopg.Error:
        print('Não foi possível atualizar a situação do funcionário.')

def tela_alterar_minha_senha(id_funcionario):
    """
        Solicita a senha atual e a nova senha para alterar a própria conta.
    """

    limpar_terminal()
    print('\n--- Alterar minha senha ---')

    try:
        senha_atual = ler_senha('Senha atual: ')
        nova_senha = ler_nova_senha()
        alterar_minha_senha(id_funcionario, senha_atual, nova_senha)
        print('Senha atualizada com sucesso!')

    except ValueError as erro:
        print(erro)

    except psycopg.Error:
        print('Não foi possível alterar a senha.')

    pausar_terminal()
