import os
import copy
import base64

# =============================================================================
# PHẦN 1: CÁC HẰNG SỐ VÀ BẢNG TRA (S-BOX, RCON)
# =============================================================================

# S-Box (Substitution Box)
S_BOX = (
    0x63, 0x7C, 0x77, 0x7B, 0xF2, 0x6B, 0x6F, 0xC5, 0x30, 0x01, 0x67, 0x2B, 0xFE, 0xD7, 0xAB, 0x76,
    0xCA, 0x82, 0xC9, 0x7D, 0xFA, 0x59, 0x47, 0xF0, 0xAD, 0xD4, 0xA2, 0xAF, 0x9C, 0xA4, 0x72, 0xC0,
    0xB7, 0xFD, 0x93, 0x26, 0x36, 0x3F, 0xF7, 0xCC, 0x34, 0xA5, 0xE5, 0xF1, 0x71, 0xD8, 0x31, 0x15,
    0x04, 0xC7, 0x23, 0xC3, 0x18, 0x96, 0x05, 0x9A, 0x07, 0x12, 0x80, 0xE2, 0xEB, 0x27, 0xB2, 0x75,
    0x09, 0x83, 0x2C, 0x1A, 0x1B, 0x6E, 0x5A, 0xA0, 0x52, 0x3B, 0xD6, 0xB3, 0x29, 0xE3, 0x2F, 0x84,
    0x53, 0xD1, 0x00, 0xED, 0x20, 0xFC, 0xB1, 0x5B, 0x6A, 0xCB, 0xBE, 0x39, 0x4A, 0x4C, 0x58, 0xCF,
    0xD0, 0xEF, 0xAA, 0xFB, 0x43, 0x4D, 0x33, 0x85, 0x45, 0xF9, 0x02, 0x7F, 0x50, 0x3C, 0x9F, 0xA8,
    0x51, 0xA3, 0x40, 0x8F, 0x92, 0x9D, 0x38, 0xF5, 0xBC, 0xB6, 0xDA, 0x21, 0x10, 0xFF, 0xF3, 0xD2,
    0xCD, 0x0C, 0x13, 0xEC, 0x5F, 0x97, 0x44, 0x17, 0xC4, 0xA7, 0x7E, 0x3D, 0x64, 0x5D, 0x19, 0x73,
    0x60, 0x81, 0x4F, 0xDC, 0x22, 0x2A, 0x90, 0x88, 0x46, 0xEE, 0xB8, 0x14, 0xDE, 0x5E, 0x0B, 0xDB,
    0xE0, 0x32, 0x3A, 0x0A, 0x49, 0x06, 0x24, 0x5C, 0xC2, 0xD3, 0xAC, 0x62, 0x91, 0x95, 0xE4, 0x79,
    0xE7, 0xC8, 0x37, 0x6D, 0x8D, 0xD5, 0x4E, 0xA9, 0x6C, 0x56, 0xF4, 0xEA, 0x65, 0x7A, 0xAE, 0x08,
    0xBA, 0x78, 0x25, 0x2E, 0x1C, 0xA6, 0xB4, 0xC6, 0xE8, 0xDD, 0x74, 0x1F, 0x4B, 0xBD, 0x8B, 0x8A,
    0x70, 0x3E, 0xB5, 0x66, 0x48, 0x03, 0xF6, 0x0E, 0x61, 0x35, 0x57, 0xB9, 0x86, 0xC1, 0x1D, 0x9E,
    0xE1, 0xF8, 0x98, 0x11, 0x69, 0xD9, 0x8E, 0x94, 0x9B, 0x1E, 0x87, 0xE9, 0xCE, 0x55, 0x28, 0xDF,
    0x8C, 0xA1, 0x89, 0x0D, 0xBF, 0xE6, 0x42, 0x68, 0x41, 0x99, 0x2D, 0x0F, 0xB0, 0x54, 0xBB, 0x16,
)

# Inverse S-Box (Dùng cho giải mã)
INV_S_BOX = (
    0x52, 0x09, 0x6A, 0xD5, 0x30, 0x36, 0xA5, 0x38, 0xBF, 0x40, 0xA3, 0x9E, 0x81, 0xF3, 0xD7, 0xFB,
    0x7C, 0xE3, 0x39, 0x82, 0x9B, 0x2F, 0xFF, 0x87, 0x34, 0x8E, 0x43, 0x44, 0xC4, 0xDE, 0xE9, 0xCB,
    0x54, 0x7B, 0x94, 0x32, 0xA6, 0xC2, 0x23, 0x3D, 0xEE, 0x4C, 0x95, 0x0B, 0x42, 0xFA, 0xC3, 0x4E,
    0x08, 0x2E, 0xA1, 0x66, 0x28, 0xD9, 0x24, 0xB2, 0x76, 0x5B, 0xA2, 0x49, 0x6D, 0x8B, 0xD1, 0x25,
    0x72, 0xF8, 0xF6, 0x64, 0x86, 0x68, 0x98, 0x16, 0xD4, 0xA4, 0x5C, 0xCC, 0x5D, 0x65, 0xB6, 0x92,
    0x6C, 0x70, 0x48, 0x50, 0xFD, 0xED, 0xB9, 0xDA, 0x5E, 0x15, 0x46, 0x57, 0xA7, 0x8D, 0x9D, 0x84,
    0x90, 0xD8, 0xAB, 0x00, 0x8C, 0xBC, 0xD3, 0x0A, 0xF7, 0xE4, 0x58, 0x05, 0xB8, 0xB3, 0x45, 0x06,
    0xD0, 0x2C, 0x1E, 0x8F, 0xCA, 0x3F, 0x0F, 0x02, 0xC1, 0xAF, 0xBD, 0x03, 0x01, 0x13, 0x8A, 0x6B,
    0x3A, 0x91, 0x11, 0x41, 0x4F, 0x67, 0xDC, 0xEA, 0x97, 0xF2, 0xCF, 0xCE, 0xF0, 0xB4, 0xE6, 0x73,
    0x96, 0xAC, 0x74, 0x22, 0xE7, 0xAD, 0x35, 0x85, 0xE2, 0xF9, 0x37, 0xE8, 0x1C, 0x75, 0xDF, 0x6E,
    0x47, 0xF1, 0x1A, 0x71, 0x1D, 0x29, 0xC5, 0x89, 0x6F, 0xB7, 0x62, 0x0E, 0xAA, 0x18, 0xBE, 0x1B,
    0xFC, 0x56, 0x3E, 0x4B, 0xC6, 0xD2, 0x79, 0x20, 0x9A, 0xDB, 0xC0, 0xFE, 0x78, 0xCD, 0x5A, 0xF4,
    0x1F, 0xDD, 0xA8, 0x33, 0x88, 0x07, 0xC7, 0x31, 0xB1, 0x12, 0x10, 0x59, 0x27, 0x80, 0xEC, 0x5F,
    0x60, 0x51, 0x7F, 0xA9, 0x19, 0xB5, 0x4A, 0x0D, 0x2D, 0xE5, 0x7A, 0x9F, 0x93, 0xC9, 0x9C, 0xEF,
    0xA0, 0xE0, 0x3B, 0x4D, 0xAE, 0x2A, 0xF5, 0xB0, 0xC8, 0xEB, 0xBB, 0x3C, 0x83, 0x53, 0x99, 0x61,
    0x17, 0x2B, 0x04, 0x7E, 0xBA, 0x77, 0xD6, 0x26, 0xE1, 0x69, 0x14, 0x63, 0x55, 0x21, 0x0C, 0x7D,
)

# Round Constants (Rcon)
RCON = (
    0x00, 0x01, 0x02, 0x04, 0x08, 0x10, 0x20, 0x40,
    0x80, 0x1B, 0x36, 0x6C, 0xD8, 0xAB, 0x4D, 0x9A,
    0x2F, 0x5E, 0xBC, 0x63, 0xC6, 0x97, 0x35, 0x6A,
    0xD4, 0xB3, 0x7D, 0xFA, 0xEF, 0xC5, 0x91, 0x39,
)

# =============================================================================
# PHẦN 2: CLASS CÀI ĐẶT AES THỦ CÔNG
# =============================================================================

class ManualAES:
    def __init__(self, key):
        self.key = key
        self.nb = 4  # Số lượng cột trong State (luôn là 4 cho AES)
        
        # Xác định số vòng lặp (Nr) và độ dài khóa (Nk)
        if len(key) == 16:
            self.nk = 4
            self.nr = 10
        elif len(key) == 24:
            self.nk = 6
            self.nr = 12
        elif len(key) == 32:
            self.nk = 8
            self.nr = 14
        else:
            raise ValueError("Key phải có độ dài 16, 24 hoặc 32 bytes")
            
        # Tạo bảng Key Schedule
        self.round_keys = self._key_expansion(key)

    # --- CÁC HÀM TOÁN HỌC TRONG GF(2^8) ---
    
    def _gmul(self, a, b):
        """Phép nhân trong trường Galois GF(2^8)"""
        p = 0
        for _ in range(8):
            if b & 1:
                p ^= a
            hi_bit_set = a & 0x80
            a <<= 1
            if hi_bit_set:
                a ^= 0x1B
            b >>= 1
        return p & 0xFF

    def _sub_word(self, word):
        """Thay thế từng byte trong word bằng S-Box"""
        return [S_BOX[b] for b in word]

    def _rot_word(self, word):
        """Xoay trái 1 byte"""
        return word[1:] + word[:1]

    # --- KEY EXPANSION ---
    
    def _key_expansion(self, key):
        """Tạo ra các round keys từ key gốc"""
        key_columns = [list(key[i:i+4]) for i in range(0, len(key), 4)]
        
        i = self.nk
        while i < self.nb * (self.nr + 1):
            temp = key_columns[i - 1]
            if i % self.nk == 0:
                temp = [a ^ b for a, b in zip(self._sub_word(self._rot_word(temp)), 
                                              [RCON[i // self.nk], 0, 0, 0])]
            elif self.nk > 6 and i % self.nk == 4:
                temp = self._sub_word(temp)
                
            key_columns.append([a ^ b for a, b in zip(key_columns[i - self.nk], temp)])
            i += 1
            
        # Chuyển đổi thành danh sách các ma trận 4x4 cho mỗi vòng
        flat_keys = [byte for col in key_columns for byte in col]
        return [flat_keys[i:i+16] for i in range(0, len(flat_keys), 16)]

    # --- CÁC PHÉP BIẾN ĐỔI AES (ENCRYPT) ---
    
    def _sub_bytes(self, state):
        for r in range(4):
            for c in range(4):
                state[r][c] = S_BOX[state[r][c]]

    def _shift_rows(self, state):
        state[1] = state[1][1:] + state[1][:1]
        state[2] = state[2][2:] + state[2][:2]
        state[3] = state[3][3:] + state[3][:3]

    def _mix_columns(self, state):
        for c in range(4):
            a = [state[r][c] for r in range(4)]
            # Matrix multiplication in GF(2^8)
            state[0][c] = self._gmul(a[0], 2) ^ self._gmul(a[1], 3) ^ a[2] ^ a[3]
            state[1][c] = a[0] ^ self._gmul(a[1], 2) ^ self._gmul(a[2], 3) ^ a[3]
            state[2][c] = a[0] ^ a[1] ^ self._gmul(a[2], 2) ^ self._gmul(a[3], 3)
            state[3][c] = self._gmul(a[0], 3) ^ a[1] ^ a[2] ^ self._gmul(a[3], 2)

    def _add_round_key(self, state, round_key):
        # round_key is flat 16 bytes, state is 4x4
        for c in range(4):
            for r in range(4):
                state[r][c] ^= round_key[c * 4 + r]

    # --- CÁC PHÉP BIẾN ĐỔI NGƯỢC (DECRYPT) ---
    
    def _inv_sub_bytes(self, state):
        for r in range(4):
            for c in range(4):
                state[r][c] = INV_S_BOX[state[r][c]]

    def _inv_shift_rows(self, state):
        state[1] = state[1][-1:] + state[1][:-1]
        state[2] = state[2][-2:] + state[2][:-2]
        state[3] = state[3][-3:] + state[3][:-3]

    def _inv_mix_columns(self, state):
        for c in range(4):
            a = [state[r][c] for r in range(4)]
            state[0][c] = self._gmul(a[0], 0x0e) ^ self._gmul(a[1], 0x0b) ^ self._gmul(a[2], 0x0d) ^ self._gmul(a[3], 0x09)
            state[1][c] = self._gmul(a[0], 0x09) ^ self._gmul(a[1], 0x0e) ^ self._gmul(a[2], 0x0b) ^ self._gmul(a[3], 0x0d)
            state[2][c] = self._gmul(a[0], 0x0d) ^ self._gmul(a[1], 0x09) ^ self._gmul(a[2], 0x0e) ^ self._gmul(a[3], 0x0b)
            state[3][c] = self._gmul(a[0], 0x0b) ^ self._gmul(a[1], 0x0d) ^ self._gmul(a[2], 0x09) ^ self._gmul(a[3], 0x0e)

    # --- CORE ENCRYPT/DECRYPT BLOCK (16 bytes) ---
    
    def encrypt_block(self, plaintext_block):
        # Chuyển input (16 bytes) thành State matrix 4x4 (column-major)
        state = [[0]*4 for _ in range(4)]
        for i in range(16):
            state[i % 4][i // 4] = plaintext_block[i]

        self._add_round_key(state, self.round_keys[0])

        for round in range(1, self.nr):
            self._sub_bytes(state)
            self._shift_rows(state)
            self._mix_columns(state)
            self._add_round_key(state, self.round_keys[round])

        self._sub_bytes(state)
        self._shift_rows(state)
        self._add_round_key(state, self.round_keys[self.nr])

        # Chuyển State matrix về bytes
        output = []
        for c in range(4):
            for r in range(4):
                output.append(state[r][c])
        return bytes(output)

    def decrypt_block(self, ciphertext_block):
        state = [[0]*4 for _ in range(4)]
        for i in range(16):
            state[i % 4][i // 4] = ciphertext_block[i]

        self._add_round_key(state, self.round_keys[self.nr])

        for round in range(self.nr - 1, 0, -1):
            self._inv_shift_rows(state)
            self._inv_sub_bytes(state)
            self._add_round_key(state, self.round_keys[round])
            self._inv_mix_columns(state)

        self._inv_shift_rows(state)
        self._inv_sub_bytes(state)
        self._add_round_key(state, self.round_keys[0])

        output = []
        for c in range(4):
            for r in range(4):
                output.append(state[r][c])
        return bytes(output)

# =============================================================================
# PHẦN 3: CÁC HÀM HỖ TRỢ VÀ API CHÍNH
# =============================================================================

def pkcs7_pad(data, block_size=16):
    pad_len = block_size - (len(data) % block_size)
    padding = bytes([pad_len] * pad_len)
    return data + padding

def pkcs7_unpad(data):
    pad_len = data[-1]
    if pad_len > 16 or pad_len == 0:
         # Xử lý lỗi cơ bản
         return data 
    return data[:-pad_len]

def xor_bytes(a, b):
    return bytes(x ^ y for x, y in zip(a, b))

def encrypt(plaintext, key, mode, iv=None):
    """
    Hàm mã hóa AES (API chính).
    """
    # Khởi tạo đối tượng AES thủ công
    aes = ManualAES(key)
    
    # Padding dữ liệu
    padded_text = pkcs7_pad(plaintext)
    blocks = [padded_text[i:i+16] for i in range(0, len(padded_text), 16)]
    
    ciphertext_blocks = []
    
    if mode.upper() == 'ECB':
        for block in blocks:
            ciphertext_blocks.append(aes.encrypt_block(block))
            
        final_iv = None
        
    elif mode.upper() == 'CBC':
        if iv is None:
            # Tạo IV ngẫu nhiên bằng os.urandom (thư viện chuẩn)
            iv = os.urandom(16)
        elif len(iv) != 16:
            raise ValueError("IV phải dài 16 bytes")
            
        previous_block = iv
        for block in blocks:
            # CBC: XOR trước khi encrypt
            input_block = xor_bytes(block, previous_block)
            encrypted_block = aes.encrypt_block(input_block)
            ciphertext_blocks.append(encrypted_block)
            previous_block = encrypted_block
            
        final_iv = base64.b64encode(iv).decode('utf-8')
    else:
        raise ValueError("Chế độ không hỗ trợ (chỉ 'ECB', 'CBC')")

    # Kết quả bytes
    full_ciphertext = b"".join(ciphertext_blocks)
    
    return {
        'ciphertext': base64.b64encode(full_ciphertext).decode('utf-8'),
        'iv': final_iv,
        'mode': mode.upper()
    }

def decrypt(ciphertext_b64, key, mode, iv_b64=None):
    """
    Hàm giải mã AES (API chính).
    """
    aes = ManualAES(key)
    
    try:
        ciphertext = base64.b64decode(ciphertext_b64)
    except:
        return b"Error: Invalid Base64"
        
    blocks = [ciphertext[i:i+16] for i in range(0, len(ciphertext), 16)]
    plaintext_blocks = []
    
    if mode.upper() == 'ECB':
        for block in blocks:
            plaintext_blocks.append(aes.decrypt_block(block))
            
    elif mode.upper() == 'CBC':
        if not iv_b64:
            raise ValueError("CBC mode yêu cầu IV")
        
        iv = base64.b64decode(iv_b64)
        previous_block = iv
        
        for block in blocks:
            decrypted_block = aes.decrypt_block(block)
            # CBC: XOR sau khi decrypt
            plaintext_block = xor_bytes(decrypted_block, previous_block)
            plaintext_blocks.append(plaintext_block)
            previous_block = block
    else:
        raise ValueError("Mode không hỗ trợ")
        
    full_padded_plaintext = b"".join(plaintext_blocks)
    return pkcs7_unpad(full_padded_plaintext)

# MAIN DEMO

if __name__ == "__main__":
    print("--- AES MANUAL IMPLEMENTATION (NO LIBRARIES) ---")
    
    # Input dữ liệu
    input_text = b"Giao su X: Toi dang nghien cuu mat ma hoc!"
    my_key = b"Yellow Submarine" # 16 bytes key (128-bit) hoặc 24, 32 bytes
    
    print(f"Plaintext: {input_text}")
    print(f"Key: {my_key}")
    print("-" * 30)
    
    # 1. Thử nghiệm CBC
    print(">> Testing CBC Mode:")
    enc_result = encrypt(input_text, my_key, 'CBC')
    print(f"Ciphertext (B64): {enc_result['ciphertext']}")
    print(f"Auto IV (B64):    {enc_result['iv']}")
    
    dec_result = decrypt(enc_result['ciphertext'], my_key, 'CBC', enc_result['iv'])
    print(f"Decrypted: {dec_result}")
    
    print("-" * 30)
    
    # 2. Thử nghiệm ECB
    print(">> Testing ECB Mode:")
    enc_result_ecb = encrypt(input_text, my_key, 'ECB')
    print(f"Ciphertext (B64): {enc_result_ecb['ciphertext']}")
    
    dec_result_ecb = decrypt(enc_result_ecb['ciphertext'], my_key, 'ECB')
    print(f"Decrypted: {dec_result_ecb}")