import string
from collections import Counter
import os
from pathlib import Path

# Bảng tần suất chữ cái chuẩn của Tiếng Anh (A-Z)
# Nguồn: Wikipedia (tính theo phần trăm)
# Đổi thành tần suất (tổng = 1.0)
ENGLISH_FREQUENCIES = [
    0.08167, 0.01492, 0.02782, 0.04253, 0.12702, 0.02228, 0.02015,
    0.06094, 0.06966, 0.00153, 0.00772, 0.04025, 0.02406, 0.06749,
    0.07507, 0.01929, 0.00095, 0.05987, 0.06327, 0.09056, 0.02758,
    0.00978, 0.02360, 0.00150, 0.01974, 0.00074
]

def prepare_ciphertext(ciphertext: str) -> str:
    """Chuẩn hóa ciphertext bằng cách chuyển thành chữ hoa và loại bỏ ký tự không phải chữ cái."""
    # Giữ lại các ký tự không phải chữ cái để hiển thị Plaintext dễ đọc hơn, 
    # nhưng chỉ phân tích 26 chữ cái cho mục đích tần suất.
    return ciphertext.upper()

def caesar_decrypt(ciphertext: str, key: int) -> str:
    """Giải mã Caesar với một khóa (k) cụ thể."""
    plaintext = ""
    for char in ciphertext:
        if 'A' <= char <= 'Z':
            # Xử lý chữ HOA
            decrypted_char_ord = (ord(char) - ord('A') - key) % 26 + ord('A')
            plaintext += chr(decrypted_char_ord)
        elif 'a' <= char <= 'z':
            # Xử lý chữ thường
            decrypted_char_ord = (ord(char) - ord('a') - key) % 26 + ord('a')
            plaintext += chr(decrypted_char_ord)
        else:
            # Giữ nguyên các ký tự đặc biệt, số, khoảng trắng
            plaintext += char
    return plaintext

def calculate_chi_squared(text: str) -> float:
    """
    Tính điểm Chi-Squared Statistic để đo lường mức độ khớp với tần suất Tiếng Anh chuẩn.
    Giá trị Chi-Squared càng THẤP thì văn bản càng giống Tiếng Anh.
    """
    # 1. Chuẩn hóa cho việc đếm tần suất (chỉ 26 chữ cái)
    analyzed_text = ''.join(filter(str.isalpha, text)).upper()
    if not analyzed_text:
        return float('inf')  # Tránh lỗi chia cho 0

    total_letters = len(analyzed_text)
    
    # 2. Đếm tần suất thực tế (Observed Counts - O_i)
    letter_counts = Counter(analyzed_text)
    
    chi_squared = 0.0
    
    # 3. Tính toán Chi-Squared
    for i in range(26):
        # Chữ cái hiện tại ('A' + i)
        char = chr(ord('A') + i)
        
        # Tần suất chữ cái chuẩn dự kiến (Expected - E_i)
        E_i = total_letters * ENGLISH_FREQUENCIES[i]
        
        # Số lần xuất hiện thực tế (Observed - O_i)
        O_i = letter_counts[char]

        # Áp dụng công thức Chi-Squared
        if E_i > 0:
            chi_squared += (O_i - E_i)**2 / E_i
        elif O_i > 0 and E_i == 0:
             # Trường hợp hiếm: chữ cái không nên có nhưng lại xuất hiện
             chi_squared += O_i**2  
            
    return chi_squared

def get_current_folder_path():
    """
    Lấy đường dẫn folder hiện tại của script.
    """
    return Path(__file__).parent.absolute()

def find_input_files(folder_path: Path, extensions: list = ['.txt']):
    """
    Tìm tất cả file có thể dùng làm input trong folder hiện tại.
    """
    input_files = []
    for ext in extensions:
        input_files.extend(folder_path.glob(f'*{ext}'))
    return [f for f in input_files if 'output' not in f.name.lower() and 'plaintext' not in f.name.lower()]

def crack_caesar_cipher(input_filepath: str, output_filepath: str):
    """
    Thực hiện tấn công vét cạn và chọn plaintext dựa trên Chi-Squared.
    """
    # Chuyển đổi thành đường dẫn tuyệt đối nếu cần
    current_folder = get_current_folder_path()
    
    # Nếu input_filepath chỉ là tên file, thêm đường dẫn folder hiện tại
    if not os.path.isabs(input_filepath):
        input_filepath = str(current_folder / input_filepath)
    
    if not os.path.isabs(output_filepath):
        output_filepath = str(current_folder / output_filepath)
    
    print(f"Folder hiện tại: {current_folder}")
    print(f"Đường dẫn file input đầy đủ: {input_filepath}")
    
    try:
        with open(input_filepath, 'r', encoding='utf-8') as f:
            ciphertext = f.read()
    except FileNotFoundError:
        print(f"Lỗi: Không tìm thấy tệp tin {input_filepath}")
        
        # Tìm các file input có thể có trong folder hiện tại
        available_files = find_input_files(current_folder)
        if available_files:
            print(f"\nCác file có thể sử dụng trong folder hiện tại:")
            for i, file_path in enumerate(available_files, 1):
                print(f"  {i}. {file_path.name}")
        else:
            print("Không tìm thấy file .txt nào trong folder hiện tại.")
        return

    best_score = float('inf')
    best_key = -1
    best_plaintext = ""
    
    # Lưu trữ tất cả kết quả để so sánh
    all_results = []

    # Thử tất cả 25 khóa (khóa 0 là bản gốc)
    for key in range(1, 26):
        # 1. Giải mã
        current_plaintext = caesar_decrypt(ciphertext, key)
        
        # 2. Tính điểm
        current_score = calculate_chi_squared(current_plaintext)
        
        # Lưu kết quả
        all_results.append((key, current_score, current_plaintext))
        
        # 3. So sánh và cập nhật kết quả tốt nhất
        if current_score < best_score:
            best_score = current_score
            best_key = key
            best_plaintext = current_plaintext
    
    # Sắp xếp và hiển thị top 3 kết quả tốt nhất
    all_results.sort(key=lambda x: x[1])
    print(f"\n--- TOP 3 KẾT QUẢ TỐT NHẤT ---")
    for i, (key, score, text) in enumerate(all_results[:3], 1):
        preview = text[:80] + "..." if len(text) > 80 else text
        print(f"{i}. Khóa {key}: Chi-squared = {score:.2f}")
        print(f"   Preview: {preview}")
        print()

    # Ghi kết quả ra file
    try:
        with open(output_filepath, 'w', encoding='utf-8') as f:
            # Dòng đầu tiên chứa khóa k
            f.write(f"Khóa k: {best_key}\n")
            # Dòng tiếp theo chứa plaintext
            f.write(best_plaintext)
        
        print("\n--- PHÂN TÍCH HOÀN TẤT ---")
        print(f"Khóa giải mã duy nhất tìm được: k = {best_key}")
        print(f"Điểm Chi-Squared tốt nhất: {best_score:.2f}")
        print(f"Plaintext đã được lưu vào: {output_filepath}")

    except Exception as e:
        print(f"Lỗi khi ghi tệp tin đầu ra: {e}")

# --- THỰC THI CHƯƠNG TRÌNH ---
if __name__ == "__main__":
    # Lấy thông tin folder hiện tại
    current_folder = get_current_folder_path()
    print(f"=== PHÂN TÍCH CAESAR CIPHER ===")
    print(f"Folder hiện tại: {current_folder}")
    
    # Tìm các file input có thể có
    available_files = find_input_files(current_folder)
    
    if available_files:
        print(f"\nTìm thấy {len(available_files)} file có thể dùng làm input:")
        for i, file_path in enumerate(available_files, 1):
            file_size = file_path.stat().st_size
            print(f"  {i}. {file_path.name} ({file_size} bytes)")
    
    # Đặt tên file đầu vào và đầu ra
    INPUT_FILE = "Bai1_ciphertext_input.txt"  # Thay đổi nếu cần
    OUTPUT_FILE = "Bai1_plaintext_output.txt" # Thay đổi nếu cần
    
    print(f"\nChương trình bắt đầu phân tích file: {INPUT_FILE}")
    crack_caesar_cipher(INPUT_FILE, OUTPUT_FILE)