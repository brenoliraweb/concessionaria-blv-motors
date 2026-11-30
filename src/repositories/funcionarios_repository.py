from contextlib import contextmanager, nullcontext

from src.config.database import connection_database

@contextmanager
def transacao_funcionarios():
    """
        Serializa alterações para proteger o cadastro inicial e o último admin.
    """

    with connection_database() as conexao:
        with conexao.cursor() as cursor:
            cursor.execute('LOCK TABLE funcionarios IN SHARE ROW EXCLUSIVE MODE')

        yield conexao

def inserir_funcionario(nome, cpf, telefone, cargo, login, senha_hash, conexao):
    """
        Insere o funcionário e retorna o ID gerado pelo banco.
    """

    sql = """
        INSERT INTO funcionarios (nome, cpf, telefone, cargo, login, senha_hash)
        VALUES (%s, %s, %s, %s, %s, %s)
        RETURNING id_funcionario
    """

    with conexao.cursor() as cursor:
        cursor.execute(sql, (nome, cpf, telefone, cargo, login, senha_hash))
        return cursor.fetchone()['id_funcionario']

def listar_funcionarios():
    """
        Retorna funcionários ativos e inativos em ordem alfabética.
    """

    sql = """
        SELECT id_funcionario, nome, cpf, telefone, cargo, ativo
        FROM funcionarios
        ORDER BY nome
    """

    with connection_database() as conexao:
        with conexao.cursor() as cursor:
            cursor.execute(sql)
            return cursor.fetchall()

def buscar_funcionario_por_id(id_funcionario, conexao=None):
    """
        Retorna o cadastro sem o hash da senha ou None quando não existe.
    """

    sql = """
        SELECT id_funcionario, nome, cpf, telefone, cargo, login, ativo
        FROM funcionarios
        WHERE id_funcionario = %s
    """

    contexto = nullcontext(conexao) if conexao is not None else connection_database()

    with contexto as conn:
        with conn.cursor() as cur:
            cur.execute(sql, (id_funcionario,))
            return cur.fetchone()

def buscar_funcionario_por_login(login, conexao=None):
    """
        Consulta credenciais pelo login sem diferenciar maiúsculas e minúsculas.
    """

    sql = """
        SELECT id_funcionario, nome, cargo, login, senha_hash, ativo
        FROM funcionarios
        WHERE lower(btrim(login)) = lower(%s)
    """

    contexto = nullcontext(conexao) if conexao is not None else connection_database()

    with contexto as conn:
        with conn.cursor() as cur:
            cur.execute(sql, (login,))
            return cur.fetchone()

def contar_funcionarios(conexao):
    """
        Conta todos os cadastros durante a configuração inicial.
    """

    sql = 'SELECT count(*) AS quantidade FROM funcionarios'

    with conexao.cursor() as cursor:
        cursor.execute(sql)
        return cursor.fetchone()['quantidade']

def contar_administradores_ativos(conexao):
    """
        Conta administradores ativos na transação de alteração de funcionários.
    """

    sql = "SELECT count(*) AS quantidade FROM funcionarios WHERE cargo = 'admin' AND ativo"

    with conexao.cursor() as cursor:
        cursor.execute(sql)
        return cursor.fetchone()['quantidade']

def atualizar_funcionario(id_funcionario, nome, cpf, telefone, cargo, conexao):
    """
        Atualiza os dados cadastrais e o perfil de acesso.
    """

    sql = """
        UPDATE funcionarios
        SET nome = %s,
            cpf = %s,
            telefone = %s,
            cargo = %s
        WHERE id_funcionario = %s
    """

    with conexao.cursor() as cursor:
        cursor.execute(sql, (nome, cpf, telefone, cargo, id_funcionario))
        return cursor.rowcount > 0

def atualizar_login_funcionario(id_funcionario, login, conexao):
    """
        Atualiza somente o login, preservando a senha.
    """

    sql = """
        UPDATE funcionarios
        SET login = %s
        WHERE id_funcionario = %s
    """

    with conexao.cursor() as cursor:
        cursor.execute(sql, (login, id_funcionario))
        return cursor.rowcount > 0

def atualizar_senha_funcionario(id_funcionario, senha_hash, conexao):
    """
        Atualiza somente o hash da senha.
    """

    sql = """
        UPDATE funcionarios
        SET senha_hash = %s
        WHERE id_funcionario = %s
    """

    with conexao.cursor() as cursor:
        cursor.execute(sql, (senha_hash, id_funcionario))
        return cursor.rowcount > 0

def atualizar_status_funcionario(id_funcionario, ativo, conexao):
    """
        Ativa ou desativa o acesso preservando o cadastro e o histórico.
    """

    sql = """
        UPDATE funcionarios
        SET ativo = %s
        WHERE id_funcionario = %s
    """

    with conexao.cursor() as cursor:
        cursor.execute(sql, (ativo, id_funcionario))
        return cursor.rowcount > 0

def excluir_funcionario(id_funcionario, conexao):
    """
        Exclui um cadastro sem vínculos e retorna se ele foi encontrado.
    """

    sql = 'DELETE FROM funcionarios WHERE id_funcionario = %s'

    with conexao.cursor() as cursor:
        cursor.execute(sql, (id_funcionario,))
        return cursor.rowcount > 0
