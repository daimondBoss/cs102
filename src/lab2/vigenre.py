"""
Модуль для шифрования и дешифрования шифром Виженера.
"""


def encrypt_vigenere(plaintext: str, keyword: str) -> str:
    """Encrypts plaintext using a Vigenere cipher.

    >>> encrypt_vigenere("PYTHON", "A")
    'PYTHON'
    >>> encrypt_vigenere("python", "a")
    'python'
    >>> encrypt_vigenere("ATTACKATDAWN", "LEMON")
    'LXFOPVEFRNHR'
    """
    ciphertext = ""
    keyword_length = len(keyword)
    
    for i, char in enumerate(plaintext):
        code = ord(char)
        # Получаем сдвиг на основе текущей буквы ключа (с цикличным повторением)
        key_char = keyword[i % keyword_length]
        
        # Определяем величину сдвига (0 для 'a' или 'A')
        if 65 <= ord(key_char) <= 90:
            shift = ord(key_char) - 65
        elif 97 <= ord(key_char) <= 122:
            shift = ord(key_char) - 97
        else:
            shift = 0

        # Заглавные буквы (A-Z)
        if 65 <= code <= 90:
            shifted_code = (code - 65 + shift) % 26 + 65
            ciphertext += chr(shifted_code)
        # Строчные буквы (a-z)
        elif 97 <= code <= 122:
            shifted_code = (code - 97 + shift) % 26 + 97
            ciphertext += chr(shifted_code)
        else:
            ciphertext += char
            
    return ciphertext


def decrypt_vigenere(ciphertext: str, keyword: str) -> str:
    """Decrypts a ciphertext using a Vigenere cipher.

    >>> decrypt_vigenere("PYTHON", "A")
    'PYTHON'
    >>> decrypt_vigenere("python", "a")
    'python'
    >>> decrypt_vigenere("LXFOPVEFRNHR", "LEMON")
    'ATTACKATDAWN'
    """
    plaintext = ""
    keyword_length = len(keyword)
    
    for i, char in enumerate(ciphertext):
        code = ord(char)
        # Получаем сдвиг на основе ключа
        key_char = keyword[i % keyword_length]
        
        if 65 <= ord(key_char) <= 90:
            shift = ord(key_char) - 65
        elif 97 <= ord(key_char) <= 122:
            shift = ord(key_char) - 97
        else:
            shift = 0

        # Заглавные буквы (A-Z) — вычитаем сдвиг
        if 65 <= code <= 90:
            shifted_code = (code - 65 - shift) % 26 + 65
            plaintext += chr(shifted_code)
        # Строчные буквы (a-z)
        elif 97 <= code <= 122:
            shifted_code = (code - 97 - shift) % 26 + 97
            plaintext += chr(shifted_code)
        else:
            plaintext += char
            
    return plaintext