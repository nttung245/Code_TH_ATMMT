import numpy as np

alphabet = ['A', 'B', 'C', 'D', 'E', 'F', 'G', 'H', 'I', 'J', 'K', 'L', 'M', 'N', 'O', 'P', 'Q', 'R', 'S', 'T', 'U', 'V', 'W', 'X', 'Y', 'Z']

def create_matrix():
    matrix = np.full((26, 26), '', dtype='U1')
    local_alphabet = alphabet.copy()  # Use local copy
    for i in range(26):
        for j in range(26):
            matrix[i][j] = local_alphabet[j]
        local_alphabet.append(local_alphabet[0])
        local_alphabet.remove(local_alphabet[0])
    
    return matrix

def prepare_key(text, key):
    key_after = ""
    for i in range(len(text)):
        key_after += key[i % len(key)]  # Use modulo to repeat key
    return key_after

def prepare_text(text, key):
    text_after = ""
    for i in range(len(key)):
        text_after += text[i % len(text)]  # Use modulo to repeat text
    return text_after

def find_pos(alphabet, char):
    for i in range(len(alphabet)):
        if alphabet[i] == char:
            return i
    return -1 

def encrypt(text, key):
    matrix = create_matrix()
    if len(key) < len(text):
        key = prepare_key(text, key)
    else:
        text = prepare_text(text, key)
    
    encrypted = []
    for i in range(len(text)):
        text_pos = find_pos(alphabet, text[i])
        key_pos = find_pos(alphabet, key[i])
        
        if text_pos == -1 or key_pos == -1:
            encrypted.append('?')  # Handle invalid characters
            continue
            
        encrypted_char = matrix[key_pos][text_pos]  # Correct Vigenère lookup
        encrypted.append(encrypted_char)
    
    print(f'Key: {key}\nText: {text}')
    result = ''.join(encrypted)
    print(f'Encrypted: {result}')
    return result

def decrypt(cipher_text, key):
    matrix = create_matrix()
    if len(key) < len(cipher_text):
        key = prepare_key(cipher_text, key)
    else:
        cipher_text = prepare_text(cipher_text, key)
    
    decrypted = []
    for i in range(len(cipher_text)):
        cipher_pos = find_pos(alphabet, cipher_text[i])
        key_pos = find_pos(alphabet, key[i])
        
        if cipher_pos == -1 or key_pos == -1:
            decrypted.append('?')  # Handle invalid characters
            continue
        
        # Find the original character by searching in the key's row
        for j in range(26):
            if matrix[key_pos][j] == cipher_text[i]:
                decrypted.append(alphabet[j])
                break
    
    print(f'Key: {key}\nCipher: {cipher_text}')
    result = ''.join(decrypted)
    print(f'Decrypted: {result}')
    return result

if __name__ == "__main__":
    choice = input('Choose (E)ncrypt or (D)ecrypt: ').upper()
    
    if choice == 'E':
        key = input('Enter your key: ').upper().replace(' ','')
        text = input('Enter your text: ').upper().replace(' ', '')
        result = encrypt(text, key)
    elif choice == 'D':
        key = input('Enter your key: ').upper().replace(' ','')
        cipher_text = input('Enter your cipher text: ').upper().replace(' ', '')
        result = decrypt(cipher_text, key)
    else:
        print('Invalid choice! Please choose E or D.')