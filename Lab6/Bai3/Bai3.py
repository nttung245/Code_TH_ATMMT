import string
from collections import Counter
import os
from pathlib import Path
import re
import math

# Bảng tần suất chữ cái chuẩn của Tiếng Anh (A-Z)
ENGLISH_FREQUENCIES = [
    0.08167, 0.01492, 0.02782, 0.04253, 0.12702, 0.02228, 0.02015,
    0.06094, 0.06966, 0.00153, 0.00772, 0.04025, 0.02406, 0.06749,
    0.07507, 0.01929, 0.00095, 0.05987, 0.06327, 0.09056, 0.02758,
    0.00978, 0.02360, 0.00150, 0.01974, 0.00074
]

def prepare_ciphertext(ciphertext: str) -> str:
    """Chuẩn hóa ciphertext bằng cách chuyển thành chữ hoa và giữ nguyên format."""
    return ciphertext.upper()

def extract_letters_only(text: str) -> str:
    """Trích xuất chỉ các chữ cái từ văn bản để phân tích."""
    return ''.join(filter(str.isalpha, text)).upper()

def extract_letters_lowercase(text: str) -> str:
    """Trích xuất chỉ các chữ cái từ văn bản để phân tích (lowercase cho n-gram)."""
    return ''.join(filter(str.isalpha, text)).lower()

def calculate_index_of_coincidence(text: str) -> float:
    """
    Tính Index of Coincidence (IC) cho một đoạn văn bản.
    IC = sum(ni * (ni - 1)) / (N * (N - 1))
    Với ni là số lần xuất hiện của chữ cái i, N là tổng số chữ cái.
    
    IC tiếng Anh ~ 0.067
    IC ngẫu nhiên ~ 0.038
    """
    # Chỉ lấy các chữ cái
    letters_only = extract_letters_only(text)
    n = len(letters_only)
    
    if n <= 1:
        return 0.0
    
    # Đếm tần suất các chữ cái
    letter_counts = Counter(letters_only)
    
    # Tính IC
    ic_sum = sum(count * (count - 1) for count in letter_counts.values())
    ic = ic_sum / (n * (n - 1))
    
    return ic

def find_repeating_sequences(ciphertext: str, min_length: int = 3) -> dict:
    """
    Tìm các chuỗi lặp lại trong ciphertext để áp dụng Kasiski examination.
    """
    letters_only = extract_letters_only(ciphertext)
    sequences = {}
    
    # Tìm tất cả chuỗi con có độ dài từ min_length trở lên
    for length in range(min_length, min(20, len(letters_only) // 10)):
        for i in range(len(letters_only) - length + 1):
            seq = letters_only[i:i+length]
            if seq not in sequences:
                sequences[seq] = []
            sequences[seq].append(i)
    
    # Chỉ giữ lại các chuỗi xuất hiện ít nhất 2 lần
    repeating_sequences = {seq: positions for seq, positions in sequences.items() 
                          if len(positions) >= 2}
    
    return repeating_sequences

def kasiski_examination(ciphertext: str) -> list:
    """
    Áp dụng Kasiski examination để tìm các độ dài khóa có thể.
    """
    repeating_sequences = find_repeating_sequences(ciphertext)
    
    distances = []
    
    print("\n=== KASISKI EXAMINATION ===")
    print("Các chuỗi lặp lại tìm thấy:")
    
    for seq, positions in list(repeating_sequences.items())[:10]:  # Chỉ hiển thị 10 chuỗi đầu
        if len(positions) >= 2:
            print(f"Chuỗi '{seq}' tại vị trí: {positions}")
            # Tính khoảng cách giữa các lần xuất hiện
            for i in range(len(positions) - 1):
                distance = positions[i + 1] - positions[i]
                distances.append(distance)
                print(f"  Khoảng cách: {distance}")
    
    # Tìm ước số chung của các khoảng cách
    from math import gcd
    from functools import reduce
    
    if distances:
        # Tìm GCD của tất cả khoảng cách
        overall_gcd = reduce(gcd, distances)
        print(f"\nGCD của tất cả khoảng cách: {overall_gcd}")
        
        # Tìm các ước số của GCD
        factors = []
        for i in range(2, min(overall_gcd + 1, 21)):
            if overall_gcd % i == 0:
                factors.append(i)
        
        print(f"Các độ dài khóa khả năng (ước số của GCD): {factors}")
        return factors
    
    return []

def find_key_length_with_ic(ciphertext: str, max_key_length: int = 20, kasiski_candidates = None) -> int:
    """
    Sử dụng Index of Coincidence để tìm độ dài khóa có khả năng cao nhất.
    Ưu tiên các ứng viên từ Kasiski examination.
    """
    letters_only = extract_letters_only(ciphertext)
    
    best_key_length = 1
    best_average_ic = 0.0
    ic_results = []
    
    print("\n=== PHÂN TÍCH ĐỘ DÀI KHÓA BẰNG INDEX OF COINCIDENCE ===")
    
    # Nếu có ứng viên từ Kasiski, thử những cái đó trước
    candidates_to_test = list(range(1, max_key_length + 1))
    if kasiski_candidates:
        # Đưa các ứng viên Kasiski lên đầu
        candidates_to_test = [k for k in kasiski_candidates if k <= max_key_length] + \
                           [k for k in candidates_to_test if k not in kasiski_candidates]
    
    for key_length in candidates_to_test:
        # Chia ciphertext thành các nhóm theo vị trí khóa
        groups = [''] * key_length
        
        for i, char in enumerate(letters_only):
            groups[i % key_length] += char
        
        # Tính IC trung bình cho tất cả các nhóm
        ic_values = []
        for group in groups:
            if len(group) > 1:
                ic = calculate_index_of_coincidence(group)
                ic_values.append(ic)
        
        if ic_values:
            average_ic = sum(ic_values) / len(ic_values)
        else:
            average_ic = 0.0
        
        ic_results.append((key_length, average_ic))
        
        # Đánh dấu nếu là ứng viên từ Kasiski
        kasiski_marker = " (Kasiski)" if kasiski_candidates and key_length in kasiski_candidates else ""
        print(f"Độ dài khóa {key_length:2d}: IC trung bình = {average_ic:.4f}{kasiski_marker}")
        
        # Cập nhật kết quả tốt nhất
        if average_ic > best_average_ic:
            best_average_ic = average_ic
            best_key_length = key_length
    
    print(f"\n=> Độ dài khóa khả năng cao nhất: {best_key_length} (IC = {best_average_ic:.4f})")
    
    # Hiển thị top 5 độ dài khóa tốt nhất
    ic_results.sort(key=lambda x: x[1], reverse=True)
    print("\nTop 5 độ dài khóa tốt nhất:")
    for i, (length, ic) in enumerate(ic_results[:5], 1):
        kasiski_marker = " (Kasiski)" if kasiski_candidates and length in kasiski_candidates else ""
        print(f"{i}. Độ dài {length}: IC = {ic:.4f}{kasiski_marker}")
    
    return best_key_length

def calculate_chi_squared(text: str) -> float:
    """
    Tính điểm Chi-Squared để đo lường mức độ khớp với tần suất Tiếng Anh chuẩn.
    """
    analyzed_text = extract_letters_only(text)
    if not analyzed_text:
        return float('inf')

    total_letters = len(analyzed_text)
    letter_counts = Counter(analyzed_text)
    
    chi_squared = 0.0
    
    for i in range(26):
        char = chr(ord('A') + i)
        E_i = total_letters * ENGLISH_FREQUENCIES[i]
        O_i = letter_counts[char]

        if E_i > 0:
            chi_squared += (O_i - E_i)**2 / E_i
        elif O_i > 0:
            chi_squared += O_i**2
            
    return chi_squared

def load_ngram_scores(filename: str, n: int) -> dict:
    """
    Tải n-gram log-likelihood từ file CSV trong thư mục hiện tại.
    Trả về dict ngram -> log(prob). Nếu không tồn tại file, trả về empty dict.
    """
    current_folder = get_current_folder_path()
    file_path = current_folder / filename
    
    if not file_path.exists():
        print(f"Không tìm thấy file {filename} trong thư mục hiện tại")
        return {}

    ngram_counts = {}
    total = 0
    
    try:
        with open(file_path, 'r', encoding='utf-8') as f:
            # Bỏ qua dòng header nếu có
            first_line = f.readline().strip()
            
            # Kiểm tra xem dòng đầu có phải header không
            if first_line and ',' in first_line:
                parts = first_line.split(',')
                if len(parts) >= 2 and parts[0].lower().replace(' ', '').isalpha():
                    # Dòng đầu là dữ liệu, xử lý nó
                    try:
                        ngram = parts[0].lower().replace(' ', '')
                        if len(ngram) == n:
                            freq = int(float(parts[1]))
                            ngram_counts[ngram] = freq
                            total += freq
                    except (ValueError, IndexError):
                        pass

            # Xử lý các dòng còn lại
            for line in f:
                line = line.strip()
                if not line:
                    continue
                    
                parts = line.split(',')
                if len(parts) < 2:
                    continue
                    
                try:
                    ngram = parts[0].lower().replace(' ', '')
                    if len(ngram) != n:
                        continue
                        
                    freq = int(float(parts[1]))
                    ngram_counts[ngram] = ngram_counts.get(ngram, 0) + freq
                    total += freq
                except (ValueError, IndexError):
                    continue
                    
    except Exception as e:
        print(f"Lỗi khi đọc file {filename}: {e}")
        return {}

    if total == 0:
        return {}

    # Chuyển đổi thành log-probabilities với Laplace smoothing
    V = 26 ** n  # Không gian n-gram
    alpha = 1    # Hệ số Laplace smoothing
    smoothed_total = total + alpha * V
    
    ngram_log = {}
    for ngram, count in ngram_counts.items():
        p = (count + alpha) / smoothed_total
        ngram_log[ngram] = math.log(p)

    print(f"Đã tải {len(ngram_log)} {n}-grams từ {filename}")
    return ngram_log


def score_plaintext_with_ngrams(text: str, unigram_log: dict, bigram_log: dict, trigram_log: dict) -> float:
    """
    Tính điểm số cho plaintext bằng cách kết hợp unigram, bigram và trigram.
    Điểm số cao hơn = plaintext giống tiếng Anh hơn.
    """
    # Sử dụng lowercase để match với n-gram data
    clean = extract_letters_lowercase(text)
    
    if len(clean) < 2:
        return -1000.0  # Quá ngắn để phân tích
    
    total_score = 0.0
    penalty = math.log(1e-9)  # Penalty cho n-gram không tồn tại
    
    # 1. Điểm unigram
    unigram_score = 0.0
    if unigram_log:
        for char in clean:
            unigram_score += unigram_log.get(char, penalty)
        unigram_score /= len(clean)
    
    # 2. Điểm bigram
    bigram_score = 0.0
    if bigram_log and len(clean) >= 2:
        for i in range(len(clean) - 1):
            bigram = clean[i:i+2]
            bigram_score += bigram_log.get(bigram, penalty)
        bigram_score /= (len(clean) - 1)
    
    # 3. Điểm trigram
    trigram_score = 0.0
    if trigram_log and len(clean) >= 3:
        for i in range(len(clean) - 2):
            trigram = clean[i:i+3]
            trigram_score += trigram_log.get(trigram, penalty)
        trigram_score /= (len(clean) - 2)
    
    # Kết hợp điểm số với trọng số
    # Trigram có thông tin ngữ cảnh tốt nhất, nên có trọng số cao nhất
    weights = [0.1, 0.3, 0.6]  # unigram, bigram, trigram
    scores = [unigram_score, bigram_score, trigram_score]
    
    for i, (weight, score) in enumerate(zip(weights, scores)):
        if score != 0.0:  # Chỉ tính nếu có dữ liệu
            total_score += weight * score
    
    return total_score

def caesar_decrypt(ciphertext: str, key: int) -> str:
    """Giải mã Caesar với một khóa cụ thể."""
    plaintext = ""
    for char in ciphertext:
        if 'A' <= char <= 'Z':
            decrypted_char_ord = (ord(char) - ord('A') - key) % 26 + ord('A')
            plaintext += chr(decrypted_char_ord)
        elif 'a' <= char <= 'z':
            decrypted_char_ord = (ord(char) - ord('a') - key) % 26 + ord('a')
            plaintext += chr(decrypted_char_ord)
        else:
            plaintext += char
    return plaintext

def find_caesar_key_for_group(group_text: str, unigram_log = None, bigram_log = None) -> int:
    """
    Tìm khóa Caesar tốt nhất cho một nhóm ký tự bằng phân tích n-gram.
    Nếu không có n-gram data, fallback về frequency analysis.
    """
    if not group_text:
        return 0

    best_key = 0
    best_score = -float('inf')

    # Thử tất cả 26 khóa có thể
    for key in range(26):
        decrypted = caesar_decrypt(group_text, key)
        
        # Tính điểm số bằng n-gram nếu có, ngược lại dùng frequency analysis
        if unigram_log or bigram_log:
            # Sử dụng n-gram scoring (chỉ cần unigram và bigram cho nhóm nhỏ)
            score = score_plaintext_with_ngrams(decrypted, 
                                              unigram_log if unigram_log else {}, 
                                              bigram_log if bigram_log else {}, 
                                              {})  # Không dùng trigram cho nhóm nhỏ
        else:
            # Fallback: frequency analysis với ENGLISH_FREQUENCIES  
            # Chuyển thành lowercase để match với unigram data nếu có
            letters = extract_letters_lowercase(decrypted)
            counts = Counter(letters)
            score = 0.0
            
            for i in range(26):
                ch = chr(ord('a') + i)  # lowercase để consistent
                n_i = counts.get(ch, 0)
                p_i = ENGLISH_FREQUENCIES[i]
                score += n_i * math.log(p_i + 1e-12)

        # Chọn khóa có điểm cao nhất
        if score > best_score:
            best_score = score
            best_key = key

    return best_key

def crack_vigenere_key(ciphertext: str, key_length: int, unigram_log = None, bigram_log = None) -> str:
    """
    Tìm khóa Vigenère bằng cách chia thành các nhóm và phân tích tần suất với n-gram models.
    """
    letters_only = extract_letters_only(ciphertext)
    
    print(f"\n=== PHÂN TÍCH KHÓA VIGENÈRE (Độ dài: {key_length}) ===")
    
    # Chia ciphertext thành các nhóm theo vị trí khóa
    groups = [''] * key_length
    
    for i, char in enumerate(letters_only):
        groups[i % key_length] += char
    
    key_chars = []
    
    # Tìm ký tự khóa cho từng vị trí
    for i, group in enumerate(groups):
        if group:
            caesar_key = find_caesar_key_for_group(group, unigram_log, bigram_log)
            key_char = chr(ord('A') + caesar_key)
            key_chars.append(key_char)
            
            print(f"Vị trí {i+1}: {len(group)} ký tự, khóa Caesar = {caesar_key} => Ký tự khóa = '{key_char}'")
        else:
            key_chars.append('A')  # Mặc định nếu nhóm rỗng
    
    recovered_key = ''.join(key_chars)
    print(f"\n=> Khóa Vigenère tìm được: '{recovered_key}'")
    
    return recovered_key

def vigenere_decrypt(ciphertext: str, key: str) -> str:
    """
    Giải mã Vigenère với khóa đã biết.
    """
    if not key:
        return ciphertext
    
    plaintext = ""
    key_index = 0
    
    for char in ciphertext:
        if 'A' <= char <= 'Z':
            # Chữ hoa
            key_char = key[key_index % len(key)]
            key_shift = ord(key_char) - ord('A')
            decrypted_char_ord = (ord(char) - ord('A') - key_shift) % 26 + ord('A')
            plaintext += chr(decrypted_char_ord)
            key_index += 1
        elif 'a' <= char <= 'z':
            # Chữ thường
            key_char = key[key_index % len(key)]
            key_shift = ord(key_char) - ord('A')
            decrypted_char_ord = (ord(char) - ord('a') - key_shift) % 26 + ord('a')
            plaintext += chr(decrypted_char_ord)
            key_index += 1
        else:
            # Giữ nguyên ký tự đặc biệt
            plaintext += char
    
    return plaintext

def get_current_folder_path():
    """Lấy đường dẫn folder hiện tại của script."""
    return Path(__file__).parent.absolute()

def find_input_files(folder_path: Path, extensions: list = ['.txt']):
    """Tìm tất cả file có thể dùng làm input trong folder hiện tại."""
    input_files = []
    for ext in extensions:
        input_files.extend(folder_path.glob(f'*{ext}'))
    return [f for f in input_files if 'output' not in f.name.lower() and 'plaintext' not in f.name.lower()]

def crack_vigenere_cipher(input_filepath: str, output_filepath: str, max_key_length: int = 20):
    """
    Thực hiện phá mã Vigenère cipher hoàn chỉnh.
    """
    # Chuyển đổi thành đường dẫn tuyệt đối nếu cần
    current_folder = get_current_folder_path()
    
    if not os.path.isabs(input_filepath):
        input_filepath = str(current_folder / input_filepath)
    
    if not os.path.isabs(output_filepath):
        output_filepath = str(current_folder / output_filepath)
    
    print(f"Folder hiện tại: {current_folder}")
    print(f"Đường dẫn file input đầy đủ: {input_filepath}")
    
    # Đọc ciphertext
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

    print(f"\n=== PHÂN TÍCH VIGENÈRE CIPHER ===")
    print(f"Độ dài ciphertext: {len(ciphertext)} ký tự")
    print(f"Số chữ cái: {len(extract_letters_only(ciphertext))} ký tự")
    
    # Bước 1: Tìm độ dài khóa bằng Kasiski examination
    kasiski_candidates = kasiski_examination(ciphertext)
    
    # Bước 2: Tìm độ dài khóa bằng IC (ưu tiên ứng viên từ Kasiski)
    key_length = find_key_length_with_ic(ciphertext, max_key_length, kasiski_candidates)
    
    # Bước 3: Thử nhiều độ dài khóa khác nhau nếu kết quả không tốt
    best_result = None
    best_score_value = -float('inf')
    
    # Lấy top key lengths tốt nhất từ IC analysis đã có
    ic_results_for_testing = []
    letters_only = extract_letters_only(ciphertext)
    
    # Tính IC cho tất cả key lengths trong range
    all_candidates = list(range(1, min(max_key_length + 1, 31)))
    ic_all_lengths = []
    
    for test_length in all_candidates:
        # Tính IC cho độ dài này
        groups = [''] * test_length
        for i, char in enumerate(letters_only):
            groups[i % test_length] += char
        
        ic_values = [calculate_index_of_coincidence(group) for group in groups if len(group) > 1]
        if ic_values:
            avg_ic = sum(ic_values) / len(ic_values)
            ic_all_lengths.append((test_length, avg_ic))
    
    # Sắp xếp theo IC giảm dần và lấy top candidates
    ic_all_lengths.sort(key=lambda x: x[1], reverse=True)
    
    # Ưu tiên Kasiski candidates nếu có, nhưng vẫn test top IC candidates
    top_ic_candidates = [x[0] for x in ic_all_lengths[:10]]  # Top 10 by IC
    
    if kasiski_candidates:
        # Kết hợp Kasiski + top IC, loại bỏ trùng lặp
        combined_candidates = list(kasiski_candidates) + [k for k in top_ic_candidates if k not in kasiski_candidates]
        ic_results_for_testing = [(k, dict(ic_all_lengths)[k]) for k in combined_candidates[:10]]
    else:
        ic_results_for_testing = ic_all_lengths[:10]  # Top 10 by IC
    
    print(f"\n=== THỬ NGHIỆM NHIỀU ĐỘ DÀI KHÓA ===")
    
    # Load n-gram models từ thư mục hiện tại
    print("\n=== TẢI CÁC MÔ HÌNH N-GRAM ===")
    unigram_log = load_ngram_scores('1grams_english_chars.csv', 1)
    bigram_log = load_ngram_scores('2grams_english_chars.csv', 2)
    trigram_log = load_ngram_scores('english_trigrams.csv', 3)

    for test_length, test_ic in ic_results_for_testing[:min(10, len(ic_results_for_testing))]:
        print(f"\nThử độ dài khóa: {test_length} (IC = {test_ic:.4f})")

        # Tìm khóa cho độ dài này
        recovered_key = crack_vigenere_key(ciphertext, test_length, unigram_log, bigram_log)

        # Giải mã
        test_plaintext = vigenere_decrypt(ciphertext, recovered_key)

        # Đánh giá chất lượng bằng n-gram models
        ngram_score = score_plaintext_with_ngrams(test_plaintext, unigram_log, bigram_log, trigram_log)
        final_chi_squared = calculate_chi_squared(test_plaintext)

        print(f"Kết quả - N-gram score: {ngram_score:.4f}, Chi-squared: {final_chi_squared:.2f}")

        # Cập nhật kết quả tốt nhất dựa trên n-gram score
        if ngram_score > best_score_value:
            best_score_value = ngram_score
            best_result = {
                'key_length': test_length,
                'key': recovered_key,
                'plaintext': test_plaintext,
                'ngram_score': ngram_score,
                'chi_squared': final_chi_squared
            }

        # Preview
        preview = test_plaintext[:100] + "..." if len(test_plaintext) > 100 else test_plaintext
        print(f"Preview: {preview}")
    
    # Sử dụng kết quả tốt nhất
    if best_result:
        key_length = best_result['key_length']
        recovered_key = best_result['key']
        plaintext = best_result['plaintext']
    else:
        # Fallback về phương pháp cũ
        recovered_key = crack_vigenere_key(ciphertext, key_length, unigram_log, bigram_log)
        plaintext = vigenere_decrypt(ciphertext, recovered_key)
    
    # Bước 4: Kiểm tra chất lượng kết quả cuối cùng
    plaintext_letters = extract_letters_only(plaintext)
    # IC của plaintext (tính lại từ plaintext thu được)
    final_ic = calculate_index_of_coincidence(plaintext_letters)
    if best_result and 'chi_squared' in best_result:
        final_chi_squared = best_result['chi_squared']
    else:
        final_chi_squared = calculate_chi_squared(plaintext_letters)
    
    print(f"\n=== KẾT QUẢ CUỐI CÙNG ===")
    print(f"Khóa tìm được: '{recovered_key}'")
    print(f"IC của plaintext: {final_ic:.4f} (Tiếng Anh ~ 0.067)")
    print(f"Chi-squared của plaintext: {final_chi_squared:.2f}")
    
    # Preview plaintext
    preview_length = 200
    preview = plaintext[:preview_length]
    if len(plaintext) > preview_length:
        preview += "..."
    print(f"Preview plaintext:\n{preview}")
    
    # Ghi kết quả ra file
    try:
        with open(output_filepath, 'w', encoding='utf-8') as f:
            # Dòng đầu tiên chứa khóa
            f.write(f"Khóa k: {recovered_key}\n")
            # Các dòng tiếp theo chứa plaintext
            f.write(plaintext)
        
        print(f"\nKết quả đã được lưu vào: {output_filepath}")

    except Exception as e:
        print(f"Lỗi khi ghi tệp tin đầu ra: {e}")

def test_known_key(ciphertext: str, key: str) -> str:
    """
    Test giải mã với khóa đã biết để kiểm chứng.
    """
    plaintext = vigenere_decrypt(ciphertext, key.upper())
    return plaintext

# --- THỰC THI CHƯƠNG TRÌNH ---
if __name__ == "__main__":
    import sys
    
    # Kiểm tra tham số dòng lệnh cho test case
    if len(sys.argv) > 1 and sys.argv[1] == "--test":
        print("=== TEST CASE: CHIFFRE -> VIGENERE ===")
        test_ciphertext = "XPOJSVVG"
        test_key = "CHIFFRE"
        result = test_known_key(test_ciphertext, test_key)
        print(f"Ciphertext: {test_ciphertext}")
        print(f"Key: {test_key}")
        print(f"Plaintext: {result}")
        sys.exit(0)
    
    # Lấy thông tin folder hiện tại
    current_folder = get_current_folder_path()
    print(f"=== PHÂN TÍCH VIGENÈRE CIPHER ===")
    print(f"Folder hiện tại: {current_folder}")
    
    # Tìm các file input có thể có
    available_files = find_input_files(current_folder)
    
    if available_files:
        print(f"\nTìm thấy {len(available_files)} file có thể dùng làm input:")
        for i, file_path in enumerate(available_files, 1):
            file_size = file_path.stat().st_size
            print(f"  {i}. {file_path.name} ({file_size} bytes)")
    
    # Đặt tên file đầu vào và đầu ra
    INPUT_FILE = "Bai3_ciphertext_input.txt"  # Thay đổi nếu cần
    OUTPUT_FILE = "Bai3_plaintext_output.txt" # Thay đổi nếu cần
    MAX_KEY_LENGTH = 30  # Tăng lên để test key dài hơn
    
    print(f"\nChương trình bắt đầu phân tích file: {INPUT_FILE}")
    print(f"Độ dài khóa tối đa kiểm tra: {MAX_KEY_LENGTH}")
    print("(Để test ví dụ đã biết, chạy: python Bai3.py --test)")
    
    crack_vigenere_cipher(INPUT_FILE, OUTPUT_FILE, MAX_KEY_LENGTH)
