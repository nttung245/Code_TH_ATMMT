import numpy as np

class char_location():
    def __init__(self, x, y):
        self.x = x
        self.y = y

def create_key_matrix(key):
    """Create the 5x5 Playfair key matrix"""
    key = key.upper().replace(' ', '').replace('J', 'I')  # J = I in Playfair
    alphabet = ['A', 'B', 'C', 'D', 'E', 'F', 'G', 'H', 'I', 'K', 'L', 'M', 'N', 'O', 'P', 'Q', 'R', 'S', 'T', 'U', 'V', 'W', 'X', 'Y', 'Z']
    
    # Remove duplicates from key
    key_after = []
    for char in key:
        if char not in key_after:
            key_after.append(char)
    
    # Add remaining alphabet letters
    for char in alphabet:
        if char not in key_after:
            key_after.append(char)
    
    # Create 5x5 matrix
    matrix = np.full((5, 5), '', dtype='U1')
    key_index = 0
    for i in range(5):
        for j in range(5):
            if key_index < len(key_after):
                matrix[i][j] = key_after[key_index]
                key_index += 1
    
    return matrix

def prepare_text(text):
    """Prepare text for Playfair cipher (pairs with padding)"""
    text = text.upper().replace(' ', '').replace('J', 'I')
    pairs = [text[i:i+2] for i in range(0, len(text), 2)]
    
    # Add X to single characters
    for i in range(len(pairs)):
        if len(pairs[i]) == 1:
            pairs[i] = pairs[i] + 'X'
    
    return pairs

def find_char_position(matrix, char):
    """Find position of character in matrix"""
    for i in range(5):
        for j in range(5):
            if matrix[i][j] == char:
                return char_location(i, j)
    return None

def encrypt_playfair(text, key):
    """Encrypt text using Playfair cipher"""
    matrix = create_key_matrix(key)
    pairs = prepare_text(text)
    
    encrypted = []
    for pair in pairs:
        pos1 = find_char_position(matrix, pair[0])
        pos2 = find_char_position(matrix, pair[1])
        
        # Check if characters are found in matrix
        if pos1 is None or pos2 is None:
            print(f"Warning: Character not found in matrix for pair '{pair}'")
            continue
        
        if pos1.x == pos2.x:  # Same row - move right
            new_pos1 = char_location(pos1.x, (pos1.y + 1) % 5)
            new_pos2 = char_location(pos2.x, (pos2.y + 1) % 5)
        elif pos1.y == pos2.y:  # Same column - move down
            new_pos1 = char_location((pos1.x + 1) % 5, pos1.y)
            new_pos2 = char_location((pos2.x + 1) % 5, pos2.y)
        else:  # Rectangle - swap columns
            new_pos1 = char_location(pos1.x, pos2.y)
            new_pos2 = char_location(pos2.x, pos1.y)
        
        encrypted.append(matrix[new_pos1.x][new_pos1.y] + matrix[new_pos2.x][new_pos2.y])
    
    return ''.join(encrypted)

def decrypt_playfair(text, key):
    """Decrypt text using Playfair cipher"""
    matrix = create_key_matrix(key)
    pairs = [text[i:i+2] for i in range(0, len(text), 2)]
    
    decrypted = []
    for pair in pairs:
        pos1 = find_char_position(matrix, pair[0])
        pos2 = find_char_position(matrix, pair[1])
        
        # Check if characters are found in matrix
        if pos1 is None or pos2 is None:
            print(f"Warning: Character not found in matrix for pair '{pair}'")
            continue
        
        if pos1.x == pos2.x:  # Same row - move left
            new_pos1 = char_location(pos1.x, (pos1.y - 1) % 5)
            new_pos2 = char_location(pos2.x, (pos2.y - 1) % 5)
        elif pos1.y == pos2.y:  # Same column - move up
            new_pos1 = char_location((pos1.x - 1) % 5, pos1.y)
            new_pos2 = char_location((pos2.x - 1) % 5, pos2.y)
        else:  # Rectangle - swap columns
            new_pos1 = char_location(pos1.x, pos2.y)
            new_pos2 = char_location(pos2.x, pos1.y)
        
        decrypted.append(matrix[new_pos1.x][new_pos1.y] + matrix[new_pos2.x][new_pos2.y])
    
    return ''.join(decrypted)


if __name__ == "__main__":
    key = input("Enter your key: ")
    
    choice = input("Enter 'E' for encrypt or 'D' for decrypt: ").upper()
    
    if choice == 'E':
        plaintext = input("Enter your plain text: ")
        encrypted = encrypt_playfair(plaintext, key)
        print(f"Encrypted text: {encrypted}")
    elif choice == 'D':
        ciphertext = input("Enter your cipher text: ")
        decrypted = decrypt_playfair(ciphertext, key)
        print(f"Decrypted text: {decrypted}")
    else:
        print("Invalid choice!")
        
    # Display key matrix
    matrix = create_key_matrix(key)
    print("\nKey Matrix:")
    for row in matrix:
        print(' '.join(row))
                
            


