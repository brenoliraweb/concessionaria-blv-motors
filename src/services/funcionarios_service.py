import psycopg

from src.repositories import funcionarios_repository as rep
from src.utils.auth.password import hash_password, verify_password
from src.utils.validators import validate_cpf, validate_id, validate_phone, validate_text

def _validar_dados(nome, cpf, telefone, cargo):
    """
        Valida os dados comuns ao cadastro e à atualização de funcionários.
    """

    nome = validate_text(nome, 250)
    cpf = validate_cpf(cpf)
    telefone = validate_phone(telefone)
    cargo = validate_text(cargo, 10).lower()

    if cargo not in ('admin', 'vendedor'):
        raise ValueError('O perfil de acesso deve ser admin ou vendedor.')

    return nome, cpf, telefone, cargo

def _validar_login(login):
    """
        Padroniza o login em minúsculas, sem espaços internos.
    """

    login = validate_text(login, 50).lower()

    if any(caractere.isspace() for caractere in login):
        raise ValueError('O login não deve conter espaços.')

    return login

def _buscar_funcionario(id_funcionario, conexao):
    funcionario = rep.buscar_funcionario_por_id(id_funcionario, conexao)

    if funcionario is None:
        raise ValueError('Funcionário não encontrado.')

    return funcionario

def _proteger_ultimo_administrador(funcionario, conexao):
    """
        Impede retirar o último administrador ativo durante a mesma transação.
    """

    if (funcionario['ativo'] and funcionario['cargo'] == 'admin'
            and rep.contar_administradores_ativos(conexao) <= 1):
        raise ValueError('Não é possível remover o acesso do último administrador ativo.')

def cadastrar_funcionario(nome, cpf, telefone, cargo, login, senha):
    """
        Valida os dados e cadastra o funcionário com senha protegida por hash.
    """

    dados = _validar_dados(nome, cpf, telefone, cargo)
    login = _validar_login(login)
    senha_hash = hash_password(senha)

    try:
        with rep.transacao_funcionarios() as conexao:
            return rep.inserir_funcionario(*dados, login, senha_hash, conexao)

    except psycopg.errors.UniqueViolation:
        raise ValueError('CPF ou login já cadastrado.') from None

def cadastrar_primeiro_administrador(nome, cpf, telefone, login, senha):
    """
        Permite a configuração inicial somente enquanto não há funcionários.
    """

    dados = _validar_dados(nome, cpf, telefone, 'admin')
    login = _validar_login(login)
    senha_hash = hash_password(senha)

    try:
        with rep.transacao_funcionarios() as conexao:
            if rep.contar_funcionarios(conexao) != 0:
                raise ValueError('O cadastro inicial já foi realizado. Entre com um administrador.')

            return rep.inserir_funcionario(*dados, login, senha_hash, conexao)

    except psycopg.errors.UniqueViolation:
        raise ValueError('CPF ou login já cadastrado.') from None

def listar_funcionarios():
    """
        Lista os funcionários para consulta administrativa.
    """

    return rep.listar_funcionarios()

def buscar_funcionario_por_id(id_funcionario):
    """
        Consulta um funcionário sem expor sua senha.
    """

    return _buscar_funcionario(validate_id(id_funcionario), None)

def atualizar_funcionario(id_funcionario, nome, cpf, telefone, cargo, id_funcionario_logado):
    """
        Atualiza cadastro e perfil, preservando ao menos um administrador ativo.
    """

    id_funcionario = validate_id(id_funcionario)
    dados = _validar_dados(nome, cpf, telefone, cargo)

    try:
        with rep.transacao_funcionarios() as conexao:
            funcionario = _buscar_funcionario(id_funcionario, conexao)

            if dados[3] != funcionario['cargo']:
                _proteger_ultimo_administrador(funcionario, conexao)

                if id_funcionario == validate_id(id_funcionario_logado):
                    raise ValueError('Solicite a outro administrador a alteração do seu perfil de acesso.')

            atualizado = rep.atualizar_funcionario(id_funcionario, *dados, conexao)

    except psycopg.errors.UniqueViolation:
        raise ValueError('CPF já cadastrado.') from None

    return atualizado

def atualizar_login_funcionario(id_funcionario, login):
    """
        Altera somente o login, mantendo a senha atual.
    """

    id_funcionario = validate_id(id_funcionario)
    login = _validar_login(login)

    try:
        with rep.transacao_funcionarios() as conexao:
            funcionario = _buscar_funcionario(id_funcionario, conexao)

            if funcionario['login'] == login:
                return False

            atualizado = rep.atualizar_login_funcionario(id_funcionario, login, conexao)

    except psycopg.errors.UniqueViolation:
        raise ValueError('Login já cadastrado.') from None

    return atualizado

def redefinir_senha_funcionario(id_funcionario, senha, id_funcionario_logado):
    """
        Permite ao administrador redefinir a senha de outra conta.
    """

    id_funcionario = validate_id(id_funcionario)

    if validate_id(id_funcionario_logado) == id_funcionario:
        raise ValueError('Para sua própria conta, utilize Alterar minha senha.')

    senha_hash = hash_password(senha)

    with rep.transacao_funcionarios() as conexao:
        _buscar_funcionario(id_funcionario, conexao)
        return rep.atualizar_senha_funcionario(id_funcionario, senha_hash, conexao)

def alterar_minha_senha(id_funcionario, senha_atual, nova_senha):
    """
        Exige a senha atual para trocar a senha do funcionário informado.
    """

    id_funcionario = validate_id(id_funcionario)
    senha_hash = hash_password(nova_senha)

    with rep.transacao_funcionarios() as conexao:
        funcionario = _buscar_funcionario(id_funcionario, conexao)
        credenciais = rep.buscar_funcionario_por_login(funcionario['login'], conexao)

        if not verify_password(senha_atual, credenciais['senha_hash']):
            raise ValueError('Senha atual inválida.')

        return rep.atualizar_senha_funcionario(id_funcionario, senha_hash, conexao)

def atualizar_status_funcionario(id_funcionario, ativo, id_funcionario_logado):
    """
        Ativa ou desativa outra conta sem excluir os registros vinculados.
    """

    id_funcionario = validate_id(id_funcionario)

    if type(ativo) is not bool:
        raise ValueError('Informe uma situação válida para o funcionário.')

    with rep.transacao_funcionarios() as conexao:
        funcionario = _buscar_funcionario(id_funcionario, conexao)

        if funcionario['ativo'] == ativo:
            return False

        if not ativo:
            _proteger_ultimo_administrador(funcionario, conexao)

            if validate_id(id_funcionario_logado) == id_funcionario:
                raise ValueError('Não é permitido desativar a própria conta.')

        return rep.atualizar_status_funcionario(id_funcionario, ativo, conexao)

def excluir_funcionario(id_funcionario, id_funcionario_logado):
    """
        Exclui outra conta sem vendas; contas com histórico devem ser desativadas.
    """

    id_funcionario = validate_id(id_funcionario)

    try:
        with rep.transacao_funcionarios() as conexao:
            funcionario = _buscar_funcionario(id_funcionario, conexao)
            _proteger_ultimo_administrador(funcionario, conexao)

            if validate_id(id_funcionario_logado) == id_funcionario:
                raise ValueError('Não é permitido excluir a própria conta.')

            return rep.excluir_funcionario(id_funcionario, conexao)

    except psycopg.errors.ForeignKeyViolation:
        raise ValueError('O funcionário possui vendas registradas. Desative o acesso para preservar o histórico.') from None

def autenticar_funcionario(login, senha):
    """
        Confere login e senha e retorna os dados para abrir o menu correspondente.
    """

    login = _validar_login(login)
    funcionario = rep.buscar_funcionario_por_login(login)

    if (funcionario is None or not funcionario['ativo']
            or not verify_password(senha, funcionario['senha_hash'])):
        raise ValueError('Login ou senha inválidos.')

    return {
        'id_funcionario': funcionario['id_funcionario'],
        'nome': funcionario['nome'],
        'cargo': funcionario['cargo'],
    }
