"""
Модуль для шифрования и дешифрования шифром Цезаря.
"""


def encrypt_caesar(plaintext: str, shift: int = 3) -> str:
    """Encrypts plaintext using a Caesar cipher.

    >>> encrypt_caesar("PYTHON")
    'SBWKRQ'
    >>> encrypt_caesar("python")
    'sbwkrq'
    >>> encrypt_caesar("Python3.6")
    'Sbwkrq3.6'
    >>> encrypt_caesar("")
    ''
    """
    ciphertext = ""
    for char in plaintext:
        code = ord(char)
        # Проверяем заглавные буквы (A-Z)
        if 65 <= code <= 90:
            shifted_code = (code - 65 + shift) % 26 + 65
            ciphertext += chr(shifted_code)
        # Проверяем строчные буквы (a-z)
        elif 97 <= code <= 122:
            shifted_code = (code - 97 + shift) % 26 + 97
            ciphertext += chr(shifted_code)
        else:
            # Знаки препинания, цифры и пробелы остаются без изменений
            ciphertext += char
    return ciphertext


def decrypt_caesar(ciphertext: str, shift: int = 3) -> str:
    """Decrypts a ciphertext using a Caesar cipher.

    >>> decrypt_caesar("SBWKRQ")
    'PYTHON'
    >>> decrypt_caesar("sbwkrq")
    'python'
    >>> decrypt_caesar("Sbwkrq3.6")
    'Python3.6'
    >>> decrypt_caesar("")
    ''
    """
    plaintext = ""
    for char in ciphertext:
        code = ord(char)
        # Проверяем заглавные буквы (A-Z)
        if 65 <= code <= 90:
            shifted_code = (code - 65 - shift) % 26 + 65
            plaintext += chr(shifted_code)
        # Проверяем строчные буквы (a-z)
        elif 97 <= code <= 122:
            shifted_code = (code - 97 - shift) % 26 + 97
            plaintext += chr(shifted_code)
        else:
            plaintext += char
    return plaintext