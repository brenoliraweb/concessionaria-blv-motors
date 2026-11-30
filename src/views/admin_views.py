from src.views.funcionarios_views import tela_alterar_minha_senha
from src.utils.terminal import limpar_terminal, pausar_terminal
from src.views.clientes_views import menu_clientes
from src.views.funcionarios_views import menu_funcionarios
from src.views.marcas_views import menu_marcas
from src.views.modelos_views import menu_modelos
from src.views.veiculos_views import menu_veiculos
from src.views.vendas_views import menu_vendas

def menu_admin(funcionario):
    """
        Exibe o painel do administrador e direciona para os menus de cadastros.
    """

    while True:
        limpar_terminal()
        if funcionario:
            print(f"Bem-vindo(a), {funcionario['nome']}!")
        
        print('\n--- BLV Motors | Administrador ---')
        print('1 - Clientes')
        print('2 - Funcionários')
        print('3 - Marcas')
        print('4 - Modelos')
        print('5 - Veiculos')
        print('6 - Vendas')
        print('7 - Alterar minha senha')
        print('0 - Sair da conta')

        opcao = input('Opção: ').strip()

        if opcao == '1':
            menu_clientes()

        elif opcao == '2':
            menu_funcionarios(funcionario['id_funcionario'])

        elif opcao == '3':
            menu_marcas()

        elif opcao == '4':
            menu_modelos()
            
        elif opcao == '5':
            menu_veiculos()
            
        elif opcao == '6':
            menu_vendas(funcionario)

        elif opcao == '7':
            tela_alterar_minha_senha(funcionario['id_funcionario'])

        elif opcao == '0':
            return
        
        else:
            print('Opção inválida.')
            pausar_terminal()