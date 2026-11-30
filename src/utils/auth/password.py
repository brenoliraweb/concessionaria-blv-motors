import bcrypt

def validate_password(password):
    """
        Exige uma senha preenchida e respeita o limite de 72 bytes do bcrypt.
    """

    if not isinstance(password, str) or not password.strip():
        raise ValueError('A senha é obrigatória.')

    if len(password.encode('utf-8')) > 72:
        raise ValueError('A senha deve ter no máximo 72 bytes em UTF-8.')

    return password

def hash_password(password):
    """
        Gera e retorna o hash da senha usando bcrypt.
    """

    password = validate_password(password).encode('utf-8')
    password_hash = bcrypt.hashpw(password, bcrypt.gensalt())

    return password_hash.decode('utf-8')

def verify_password(password, password_hash):
    """
        Verifica se a senha informada corresponde ao hash armazenado.
    """

    try:
        password = validate_password(password).encode('utf-8')
        password_hash = password_hash.encode('utf-8')
        return bcrypt.checkpw(password, password_hash)

    except (ValueError, AttributeError):
        return False
