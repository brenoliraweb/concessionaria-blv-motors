import os
import sys
from getpass import getpass

def ler_senha(mensagem='Senha: '):
    """
        Lê a senha sem exibir os caracteres no terminal.
    """

    return getpass(mensagem)

def ler_nova_senha():
    """
        Solicita a nova senha e sua confirmação antes de enviá-la ao serviço.
    """

    senha = ler_senha('Nova senha: ')
    confirmacao = ler_senha('Confirme a nova senha: ')

    if senha != confirmacao:
        raise ValueError('As senhas não coincidem.')

    return senha

def limpar_terminal():
    """
        Limpa a tela do terminal conforme o sistema operacional quando a saída é
        interativa.
    """

    if sys.stdout.isatty():
        os.system('cls' if os.name == 'nt' else 'clear')

def pausar_terminal():
    """
        Aguarda Enter para manter as mensagens visíveis antes de trocar de tela.
    """

    input('\nPressione Enter para continuar...')
