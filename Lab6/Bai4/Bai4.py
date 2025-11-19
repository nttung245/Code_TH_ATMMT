import struct
import random
import base64

# --- CÁC HẰNG SỐ VÀ BẢNG DES CHUẨN (Standard FIPS 46-3) ---
# Lưu ý: Các bảng này thường đánh số từ 1-64. Khi code ta sẽ trừ đi 1 để về index 0-63.

# Hoán vị khởi tạo (Initial Permutation)
IP_TABLE = [
    58, 50, 42, 34, 26, 18, 10, 2, 60, 52, 44, 36, 28, 20, 12, 4,
    62, 54, 46, 38, 30, 22, 14, 6, 64, 56, 48, 40, 32, 24, 16, 8,
    57, 49, 41, 33, 25, 17, 9, 1, 59, 51, 43, 35, 27, 19, 11, 3,
    61, 53, 45, 37, 29, 21, 13, 5, 63, 55, 47, 39, 31, 23, 15, 7
]

# Hoán vị kết thúc (Final Permutation / IP Inverse)
FP_TABLE = [
    40, 8, 48, 16, 56, 24, 64, 32, 39, 7, 47, 15, 55, 23, 63, 31,
    38, 6, 46, 14, 54, 22, 62, 30, 37, 5, 45, 13, 53, 21, 61, 29,
    36, 4, 44, 12, 52, 20, 60, 28, 35, 3, 43, 11, 51, 19, 59, 27,
    34, 2, 42, 10, 50, 18, 58, 26, 33, 1, 41, 9, 49, 17, 57, 25
]

# Bảng mở rộng (Expansion E - 32 bit lên 48 bit)
E_TABLE = [
    32, 1, 2, 3, 4, 5, 4, 5, 6, 7, 8, 9,
    8, 9, 10, 11, 12, 13, 12, 13, 14, 15, 16, 17,
    16, 17, 18, 19, 20, 21, 20, 21, 22, 23, 24, 25,
    24, 25, 26, 27, 28, 29, 28, 29, 30, 31, 32, 1
]

# Bảng hoán vị P (Permutation P - sau S-box)
P_TABLE = [
    16, 7, 20, 21, 29, 12, 28, 17, 1, 15, 23, 26, 5, 18, 31, 10,
    2, 8, 24, 14, 32, 27, 3, 9, 19, 13, 30, 6, 22, 11, 4, 25
]

# Các bảng S-Boxes (S1 đến S8)
S_BOXES = [
    # S1
    [[14, 4, 13, 1, 2, 15, 11, 8, 3, 10, 6, 12, 5, 9, 0, 7],
     [0, 15, 7, 4, 14, 2, 13, 1, 10, 6, 12, 11, 9, 5, 3, 8],
     [4, 1, 14, 8, 13, 6, 2, 11, 15, 12, 9, 7, 3, 10, 5, 0],
     [15, 12, 8, 2, 4, 9, 1, 7, 5, 11, 3, 14, 10, 0, 6, 13]],
    # S2
    [[15, 1, 8, 14, 6, 11, 3, 4, 9, 7, 2, 13, 12, 0, 5, 10],
     [3, 13, 4, 7, 15, 2, 8, 14, 12, 0, 1, 10, 6, 9, 11, 5],
     [0, 14, 7, 11, 10, 4, 13, 1, 5, 8, 12, 6, 9, 3, 2, 15],
     [13, 8, 10, 1, 3, 15, 4, 2, 11, 6, 7, 12, 0, 5, 14, 9]],
    # S3
    [[10, 0, 9, 14, 6, 3, 15, 5, 1, 13, 12, 7, 11, 4, 2, 8],
     [13, 7, 0, 9, 3, 4, 6, 10, 2, 8, 5, 14, 12, 11, 15, 1],
     [13, 6, 4, 9, 8, 15, 3, 0, 11, 1, 2, 12, 5, 10, 14, 7],
     [1, 10, 13, 0, 6, 9, 8, 7, 4, 15, 14, 3, 11, 5, 2, 12]],
    # S4
    [[7, 13, 14, 3, 0, 6, 9, 10, 1, 2, 8, 5, 11, 12, 4, 15],
     [13, 8, 11, 5, 6, 15, 0, 3, 4, 7, 2, 12, 1, 10, 14, 9],
     [10, 6, 9, 0, 12, 11, 7, 13, 15, 1, 3, 14, 5, 2, 8, 4],
     [3, 15, 0, 6, 10, 1, 13, 8, 9, 4, 5, 11, 12, 7, 2, 14]],
    # S5
    [[2, 12, 4, 1, 7, 10, 11, 6, 8, 5, 3, 15, 13, 0, 14, 9],
     [14, 11, 2, 12, 4, 7, 13, 1, 5, 0, 15, 10, 3, 9, 8, 6],
     [4, 2, 1, 11, 10, 13, 7, 8, 15, 9, 12, 5, 6, 3, 0, 14],
     [11, 8, 12, 7, 1, 14, 2, 13, 6, 15, 0, 9, 10, 4, 5, 3]],
    # S6
    [[12, 1, 10, 15, 9, 2, 6, 8, 0, 13, 3, 4, 14, 7, 5, 11],
     [10, 15, 4, 2, 7, 12, 9, 5, 6, 1, 13, 14, 0, 11, 3, 8],
     [9, 14, 15, 5, 2, 8, 12, 3, 7, 0, 4, 10, 1, 13, 11, 6],
     [4, 3, 2, 12, 9, 5, 15, 10, 11, 14, 1, 7, 6, 0, 8, 13]],
    # S7
    [[4, 11, 2, 14, 15, 0, 8, 13, 3, 12, 9, 7, 5, 10, 6, 1],
     [13, 0, 11, 7, 4, 9, 1, 10, 14, 3, 5, 12, 2, 15, 8, 6],
     [1, 4, 11, 13, 12, 3, 7, 14, 10, 15, 6, 8, 0, 5, 9, 2],
     [6, 11, 13, 8, 1, 4, 10, 7, 9, 5, 0, 15, 14, 2, 3, 12]],
    # S8
    [[13, 2, 8, 4, 6, 15, 11, 1, 10, 9, 3, 14, 5, 0, 12, 7],
     [1, 15, 13, 8, 10, 3, 7, 4, 12, 5, 6, 11, 0, 14, 9, 2],
     [7, 11, 4, 1, 9, 12, 14, 2, 0, 6, 10, 13, 15, 3, 5, 8],
     [2, 1, 14, 7, 4, 10, 8, 13, 15, 12, 9, 0, 3, 5, 6, 11]]
]

# Bảng hoán vị chọn khóa 1 (PC-1) - 64 bit xuống 56 bit
PC1_TABLE = [
    57, 49, 41, 33, 25, 17, 9, 1, 58, 50, 42, 34, 26, 18, 10, 2,
    59, 51, 43, 35, 27, 19, 11, 3, 60, 52, 44, 36, 63, 55, 47, 39,
    31, 23, 15, 7, 62, 54, 46, 38, 30, 22, 14, 6, 61, 53, 45, 37,
    29, 21, 13, 5, 28, 20, 12, 4
]

# Bảng hoán vị chọn khóa 2 (PC-2) - 56 bit xuống 48 bit
PC2_TABLE = [
    14, 17, 11, 24, 1, 5, 3, 28, 15, 6, 21, 10, 23, 19, 12, 4,
    26, 8, 16, 7, 27, 20, 13, 2, 41, 52, 31, 37, 47, 55, 30, 40,
    51, 45, 33, 48, 44, 49, 39, 56, 34, 53, 46, 42, 50, 36, 29, 32
]

# Lịch dịch bit cho khóa (Left Shifts)
SHIFT_SCHEDULE = [1, 1, 2, 2, 2, 2, 2, 2, 1, 2, 2, 2, 2, 2, 2, 1]

# --- CÁC HÀM HỖ TRỢ BITWISE ---

def permute(value, table, n_bits_input):
    """Hoán vị các bit của `value` dựa trên `table`."""
    result = 0
    for i, pos in enumerate(table):
        # Lấy bit ở vị trí `pos` (lưu ý: table tính từ 1, code tính từ 0)
        # DES standard: bit 1 is MSB.
        bit = (value >> (n_bits_input - pos)) & 1
        # Đặt bit vào vị trí mới
        result |= (bit << (len(table) - 1 - i))
    return result

def left_shift_rot(value, n_shifts, n_bits=28):
    """Dịch vòng trái n_shifts bit."""
    mask = (1 << n_bits) - 1
    return ((value << n_shifts) & mask) | (value >> (n_bits - n_shifts))

# --- LỚP DES CORE ---

class SimpleDES:
    def __init__(self, key_bytes):
        if len(key_bytes) != 8:
            raise ValueError("Key must be 8 bytes")
        
        self.key = int.from_bytes(key_bytes, 'big')
        self.subkeys = self._generate_subkeys(self.key)

    def _generate_subkeys(self, key_64):
        """Tạo 16 khóa con (subkeys) từ khóa chính."""
        # PC-1: Giảm 64 bit xuống 56 bit
        k56 = permute(key_64, PC1_TABLE, 64)
        
        # Chia đôi thành C (28 bit trái) và D (28 bit phải)
        c = k56 >> 28
        d = k56 & 0x0FFFFFFF
        
        subkeys = []
        for shifts in SHIFT_SCHEDULE:
            c = left_shift_rot(c, shifts)
            d = left_shift_rot(d, shifts)
            
            # Ghép C và D
            cd = (c << 28) | d
            
            # PC-2: Chọn 48 bit làm khóa con
            k48 = permute(cd, PC2_TABLE, 56)
            subkeys.append(k48)
            
        return subkeys

    def _feistel_function(self, r_block, subkey):
        """Hàm F trong mạng Feistel."""
        # 1. Mở rộng R (32 bit) lên 48 bit bằng E-Table
        expanded_r = permute(r_block, E_TABLE, 32)
        
        # 2. XOR với khóa con (48 bit)
        xored = expanded_r ^ subkey
        
        # 3. Đi qua 8 hộp S-Box
        output_32 = 0
        for i in range(8):
            # Lấy 6 bit cho S-box thứ i
            # Do chúng ta làm việc với integer, ta cần shift để lấy đúng 6 bit
            shift_amount = (7 - i) * 6
            chunk_6 = (xored >> shift_amount) & 0x3F
            
            # Tính hàng (Row) và cột (Col) cho S-box
            # Row = bit đầu và bit cuối (b1 b6)
            row = ((chunk_6 >> 4) & 2) | (chunk_6 & 1)
            # Col = 4 bit giữa (b2 b3 b4 b5)
            col = (chunk_6 >> 1) & 0x0F
            
            # Lấy giá trị từ S-box
            s_val = S_BOXES[i][row][col]
            
            # Ghép vào kết quả (4 bit mỗi box)
            output_32 |= (s_val << ((7 - i) * 4))
            
        # 4. Hoán vị P
        return permute(output_32, P_TABLE, 32)

    def process_block(self, block_bytes, mode_encrypt=True):
        """Mã hóa hoặc giải mã 1 khối 64 bit."""
        block_int = int.from_bytes(block_bytes, 'big')
        
        # 1. Initial Permutation (IP)
        block_int = permute(block_int, IP_TABLE, 64)
        
        # Chia thành L0 và R0 (mỗi bên 32 bit)
        l = block_int >> 32
        r = block_int & 0xFFFFFFFF
        
        # Chọn thứ tự khóa con
        keys = self.subkeys if mode_encrypt else self.subkeys[::-1]
        
        # 2. 16 Vòng Feistel
        for i in range(16):
            l_next = r
            # R[i] = L[i-1] XOR F(R[i-1], K[i])
            f_result = self._feistel_function(r, keys[i])
            r_next = l ^ f_result
            
            l, r = l_next, r_next
            
        # 3. Sau vòng 16, đổi chỗ L và R (RL thay vì LR)
        # (Chuẩn DES yêu cầu đảo ngược lần cuối: R16 L16)
        combined = (r << 32) | l
        
        # 4. Final Permutation (FP)
        ciphertext_int = permute(combined, FP_TABLE, 64)
        
        return ciphertext_int.to_bytes(8, 'big')

# --- CÁC HÀM PADDING VÀ UTILS ---

def pad_pkcs7(data, block_size=8):
    """Thêm đệm PKCS#7."""
    pad_len = block_size - (len(data) % block_size)
    padding = bytes([pad_len] * pad_len)
    return data + padding

def unpad_pkcs7(data):
    """Gỡ đệm PKCS#7."""
    if not data: return data
    pad_len = data[-1]
    if pad_len > 8 or pad_len == 0:
         # Trường hợp padding lỗi hoặc không hợp lệ, trả về nguyên gốc (để an toàn)
         return data
    # Kiểm tra tính toàn vẹn của padding
    for byte in data[-pad_len:]:
        if byte != pad_len:
            raise ValueError("Invalid padding")
    return data[:-pad_len]

def xor_bytes(a, b):
    """XOR hai chuỗi bytes."""
    return bytes(x ^ y for x, y in zip(a, b))

# --- API CHÍNH THEO YÊU CẦU ---

def encrypt(plaintext, key, mode, iv=None):
    des_engine = SimpleDES(key)
    
    # Padding
    padded_text = pad_pkcs7(plaintext)
    blocks = [padded_text[i:i+8] for i in range(0, len(padded_text), 8)]
    
    mode = mode.upper()
    ciphertext_chunks = []
    
    if mode == 'ECB':
        for block in blocks:
            encrypted_block = des_engine.process_block(block, True)
            ciphertext_chunks.append(encrypted_block)
        final_iv = None
        
    elif mode == 'CBC':
        if iv is None:
            iv = bytes([random.randint(0, 255) for _ in range(8)])
        elif len(iv) != 8:
            raise ValueError("IV must be 8 bytes")
            
        prev_block = iv
        for block in blocks:
            # CBC: XOR với khối mã hóa trước đó (hoặc IV) TRƯỚC khi mã hóa
            input_block = xor_bytes(block, prev_block)
            encrypted_block = des_engine.process_block(input_block, True)
            ciphertext_chunks.append(encrypted_block)
            prev_block = encrypted_block
        final_iv = iv
        
    else:
        raise ValueError("Unsupported mode. Use ECB or CBC")
        
    # Kết quả trả về
    cipher_bytes = b''.join(ciphertext_chunks)
    cipher_b64 = base64.b64encode(cipher_bytes).decode('utf-8')
    iv_b64 = base64.b64encode(final_iv).decode('utf-8') if final_iv else None
    
    return cipher_b64, iv_b64

def decrypt(ciphertext_b64, key, mode, iv_b64=None):
    des_engine = SimpleDES(key)
    
    ciphertext = base64.b64decode(ciphertext_b64)
    if len(ciphertext) % 8 != 0:
        raise ValueError("Ciphertext length must be multiple of 8")
        
    blocks = [ciphertext[i:i+8] for i in range(0, len(ciphertext), 8)]
    
    mode = mode.upper()
    plaintext_chunks = []
    
    if mode == 'ECB':
        for block in blocks:
            decrypted_block = des_engine.process_block(block, False)
            plaintext_chunks.append(decrypted_block)
            
    elif mode == 'CBC':
        if iv_b64 is None:
            raise ValueError("IV is required for CBC decryption")
        iv = base64.b64decode(iv_b64)
        
        prev_block = iv
        for block in blocks:
            # CBC: Giải mã TRƯỚC, sau đó XOR với khối mã hóa trước đó (hoặc IV)
            decrypted_output = des_engine.process_block(block, False)
            plaintext_block = xor_bytes(decrypted_output, prev_block)
            plaintext_chunks.append(plaintext_block)
            prev_block = block # Lưu lại ciphertext hiện tại làm prev cho vòng sau
            
    else:
         raise ValueError("Unsupported mode. Use ECB or CBC")
         
    # Ghép và Unpad
    full_padded_plaintext = b''.join(plaintext_chunks)
    return unpad_pkcs7(full_padded_plaintext)

# --- CHƯƠNG TRÌNH CHẠY THỬ ---

if __name__ == "__main__":
    print("=== DEMO TỰ CÀI ĐẶT DES (KHÔNG THƯ VIỆN NGOÀI) ===")
    
    # Dữ liệu test
    secret_key = b'HARDCODE' # 8 bytes
    my_message = b"Hello! This is manual DES implementation."
    
    print(f"Original: {my_message}")
    print(f"Key: {secret_key}")
    print("-" * 40)
    
    # 1. Test ECB
    print(">> Testing ECB Mode:")
    enc_ecb, iv_ecb = encrypt(my_message, secret_key, 'ECB')
    print(f"Encrypted (Base64): {enc_ecb}")
    
    dec_ecb = decrypt(enc_ecb, secret_key, 'ECB')
    print(f"Decrypted: {dec_ecb}")
    print(f"Success: {dec_ecb == my_message}")
    print("-" * 40)
    
    # 2. Test CBC
    print(">> Testing CBC Mode:")
    enc_cbc, iv_cbc = encrypt(my_message, secret_key, 'CBC')
    print(f"Encrypted (Base64): {enc_cbc}")
    print(f"IV (Base64): {iv_cbc}")
    
    dec_cbc = decrypt(enc_cbc, secret_key, 'CBC', iv_cbc)
    print(f"Decrypted: {dec_cbc}")
    print(f"Success: {dec_cbc == my_message}")