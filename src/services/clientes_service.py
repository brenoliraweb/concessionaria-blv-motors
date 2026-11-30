import psycopg

from src.repositories.clientes_repository import (
    atualizar_cliente as atualizar_cliente_repository,
    buscar_cliente_por_cpf as buscar_cliente_por_cpf_repository,
    excluir_cliente as excluir_cliente_repository,
    inserir_cliente,
    listar_clientes as listar_clientes_repository,
    buscar_cliente_por_id as buscar_cliente_por_id_repository,
)

from src.utils.validators import (
    validate_cpf,
    validate_email,
    validate_id,
    validate_phone,
    validate_text,
)

def _validar_dados(nome, cpf, telefone, email):
    """
        Valida os dados comuns ao cadastro e à atualização de clientes.
    """

    nome = validate_text(nome, 250)
    cpf = validate_cpf(cpf)
    telefone = validate_phone(telefone)

    if isinstance(email, str):
        email = email.strip() or None

    email = validate_email(email)

    return nome, cpf, telefone, email

def cadastrar_cliente(nome, cpf, telefone, email=None):
    """
        Valida os dados do cliente e solicita o cadastro,
        tratando CPF ou e-mail duplicados.
    """

    nome, cpf, telefone, email = _validar_dados(nome, cpf, telefone, email)

    try:
        return inserir_cliente(nome, cpf, telefone, email)

    except psycopg.errors.UniqueViolation:
        raise ValueError("CPF ou email já cadastrado.")

def listar_clientes():
    """
        Retorna os clientes cadastrados consultando o repositório.
    """

    return listar_clientes_repository()

def buscar_cliente_por_id(id_cliente):
    """
        Valida o ID e retorna o cliente, informando quando não existe.
    """

    id_cliente = validate_id(id_cliente)
    cliente = buscar_cliente_por_id_repository(id_cliente)

    if cliente is None:
        raise ValueError('Cliente não encontrado.')

    return cliente

def buscar_cliente_por_cpf(cpf):
    """
        Valida o CPF e retorna o cliente, informando quando não existe.
    """

    cpf = validate_cpf(cpf)

    cliente = buscar_cliente_por_cpf_repository(cpf)

    if cliente is None:
        raise ValueError('Cliente não encontrado.')

    return cliente

def atualizar_cliente(id_cliente, nome, cpf, telefone, email=None):
    """
        Valida a atualização e trata CPF ou e-mail já cadastrados.
    """

    id_cliente = validate_id(id_cliente)
    nome, cpf, telefone, email = _validar_dados(nome, cpf, telefone, email)

    try:
        atualizado = atualizar_cliente_repository(id_cliente, nome, cpf, telefone, email)

    except psycopg.errors.UniqueViolation:
        raise ValueError('CPF ou e-mail já cadastrado.') from None

    if not atualizado:
        raise ValueError('Cliente não encontrado.')

    return atualizado

def excluir_cliente(id_cliente):
    """
        Impede excluir cliente com vendas vinculadas.
    """

    id_cliente = validate_id(id_cliente)

    try:
        excluido = excluir_cliente_repository(id_cliente)

    except psycopg.errors.ForeignKeyViolation:
        raise ValueError('Não é possível excluir: o cliente possui vendas registradas.')

    if not excluido:
        raise ValueError('Cliente não encontrado.')

    return excluido
