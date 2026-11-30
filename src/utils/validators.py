import re
from datetime import date
from decimal import Decimal, InvalidOperation


def validate_cpf(cpf):
    """
        Remove a formatação e valida os dígitos verificadores do CPF.
    """

    if type(cpf) is not str:
        raise ValueError('CPF inválido.')

    cpf = cpf.strip().replace('.', '').replace('-', '')

    if not re.fullmatch(r'[0-9]{11}', cpf):
        raise ValueError('O CPF deve conter exatamente 11 números.')

    if len(set(cpf)) == 1:
        raise ValueError('CPF inválido.')

    for tamanho in (9, 10):
        soma = sum(int(cpf[indice]) * (tamanho + 1 - indice) for indice in range(tamanho))
        digito = (soma * 10 % 11) % 10

        if digito != int(cpf[tamanho]):
            raise ValueError('CPF inválido.')

    return cpf

def validate_phone(phone):
    """
        Aceita telefone com DDD, com 10 ou 11 dígitos, e DDI 55 opcional.
    """

    if type(phone) is not str:
        raise ValueError('Telefone inválido.')

    # +55 (82) 99143-7312
    phone = phone.strip().replace('+', '')
    phone = phone.replace('(', '').replace(')', '')
    phone = phone.replace('-', '').replace(' ', '')
    # 5582991437312

    phone_regex = r'(?:[0-9]{10,11}|55[0-9]{10,11})'

    if not re.fullmatch(phone_regex, phone):
        raise ValueError('Informe o telefone com DDD: 10 ou 11 números, com DDI 55 opcional.')

    return phone

def validate_email(email):
    """
        Valida o formato e o tamanho do e-mail, permitindo um valor não informado.
    """

    if email is None:
        return None

    if type(email) is not str:
        raise ValueError('E-mail inválido.')

    email = email.strip()

    if len(email) > 150:
        raise ValueError('O e-mail deve ter no máximo 150 caracteres.')

    email_regex = r'[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}'

    if not re.fullmatch(email_regex, email):
        raise ValueError('O formato do e-mail é inválido.')

    return email

def validate_chassis(chassis):
    """
        Padroniza o chassi em letras maiúsculas e valida seus 17 caracteres.
    """

    if type(chassis) is not str:
        raise ValueError('Chassis inválido.')

    chassis = chassis.strip().upper()

    chassis_regex = r'[A-HJ-NPR-Z0-9]{17}'

    if not re.fullmatch(chassis_regex, chassis):
        raise ValueError('O chassi deve conter 17 caracteres válidos.')

    return chassis

def validate_plate(plate):
    """
        Padroniza e valida a placa nos formatos antigo ou Mercosul, permitindo um
        valor não informado.
    """

    if plate is None:
        return None

    if type(plate) is not str:
        raise ValueError('Placa inválido.')

    plate = plate.strip().upper().replace('-', '')

    if plate == '':
        return None

    old_plate_regex = r'[A-Z]{3}[0-9]{4}'
    mercosul_plate_regex = r'[A-Z]{3}[0-9][A-Z][0-9]{2}'

    if (not re.fullmatch(old_plate_regex, plate) and not re.fullmatch(mercosul_plate_regex, plate)):
        raise ValueError('O formato da placa é inválido.')

    return plate

def validate_text(value, max_length):
    """
        Remove espaços das extremidades e valida o preenchimento e o tamanho máximo
        do texto.
    """

    if not isinstance(value, str):
        raise ValueError('Informe um texto válido.')

    value = ' '.join(value.split())

    if not value:
        raise ValueError('Preencha este campo.')

    if len(value) > max_length:
        raise ValueError('O texto está muito longo.')

    return value

def validate_id(value):
    """
        Converte o ID para inteiro e exige um valor maior que zero.
    """

    if type(value) is int:
        numero = value

    elif isinstance(value, str) and re.fullmatch(r'[0-9]+', value.strip()):
        numero = int(value.strip())

    else:
        raise ValueError('Informe um ID válido.')

    if numero <= 0 or numero > 2147483647:
        raise ValueError('Informe um ID válido.')

    return numero

def validate_year(value):
    """
        Exige um ano inteiro entre 1900 e o ano atual.
    """

    try:
        value = validate_id(value)

    except ValueError:
        raise ValueError('Informe um ano válido.') from None

    if not 1900 <= value <= date.today().year:
        raise ValueError(f'O ano deve estar entre 1900 e {date.today().year}.')

    return value

def validate_money(value):
    """
        Valida texto, inteiro ou Decimal com até duas casas e retorna Decimal.
    """

    try:
        if isinstance(value, str):
            texto = value.strip()

            if not re.fullmatch(r'[0-9]+(?:[.,][0-9]+)?', texto):
                raise ValueError('Informe um valor válido, sem separador de milhar.')

            value = Decimal(texto.replace(',', '.'))

        elif type(value) is int or isinstance(value, Decimal):
            value = Decimal(value)

        else:
            raise ValueError('Informe um valor válido.')

    except (InvalidOperation, ValueError):
        raise ValueError('Informe um valor válido.')

    if not value.is_finite() or value <= 0:
        raise ValueError('O valor deve ser maior que zero.')

    if value > Decimal('99999999.99'):
        raise ValueError('O valor informado está muito alto.')

    if value != value.quantize(Decimal('0.01')):
        raise ValueError('Use no máximo duas casas decimais.')

    return value
