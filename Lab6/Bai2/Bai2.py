import csv
import math
import random
import re
import string
import time
from collections import defaultdict

# --- 1. Hằng số & Khởi tạo ---

ALPHABET = string.ascii_lowercase  # 'abcdefghijklmnopqrstuvwxyz'
CIPHERTEXT_FILE = 'Bai2_ciphertext_input.txt'
OUTPUT_FILE = 'Bai2_plaintext_output.txt'
BIGRAM_FILE = '2grams_english_chars.csv' # Dùng bigram ký tự (nhỏ nhưng phù hợp)
UNIGRAM_FILE = '1grams_english_chars.csv' # Dùng unigram ký tự
TRIGRAM_FILE = 'english_trigrams.csv' # Dùng trigram để tăng độ chính xác

# Tham số Simulated Annealing (Cân bằng tốc độ và chất lượng)
TEMP_INITIAL = 20.0 # Nhiệt độ ban đầu (tăng để khám phá tốt hơn)
COOLING_RATE = 0.995 # Tỷ lệ giảm nhiệt độ (chậm hơn để tìm kiếm kỹ hơn)
ITERATIONS_PER_TEMP = 1000 # Số lần hoán đổi tại mỗi mức nhiệt độ
MIN_TEMP = 0.1 # Nhiệt độ tối thiểu để dừng

# --- 2. Hàm Xử lý Dữ liệu N-gram ---

def load_and_process_ngrams(filename, n):
    """
    Đọc file CSV (ngram, freq), áp dụng Laplace Smoothing và chuyển thành Log-Likelihood.
    """
    ngram_counts = defaultdict(int)
    total_count = 0
    
    # 1. Đọc tần suất thô
    try:
        with open(filename, 'r') as f:
            reader = csv.reader(f)
            # Giả định header là 'ngram', 'freq' hoặc 'ngram,freq,cumshare'
            next(reader, None)  
            for row in reader:
                try:
                    if len(row) >= 2:
                        ngram = row[0].lower()
                        freq = int(row[1])
                        if len(ngram) == n:
                            ngram_counts[ngram] = freq
                            total_count += freq
                except (IndexError, ValueError):
                    continue
    except FileNotFoundError:
        print(f"Lỗi: Không tìm thấy file {filename}. Đang trả về từ điển rỗng.")
        return {}

    # 2. Tính Log-Likelihood với Laplace Smoothing
    ngram_log_likelihoods = {}
    V_n = len(ALPHABET) ** n  # Kích thước không gian N-gram (ví dụ: 26^2 = 676)
    ALPHA = 1  # Giá trị Laplace Smoothing
    
    # Tổng count sau khi Smoothing
    smoothed_total_count = total_count + (ALPHA * V_n)
    
    # Lặp qua tất cả N-gram có thể có (để tính cả N-gram có Count = 0)
    import itertools
    for chars in itertools.product(ALPHABET, repeat=n):
        ngram = "".join(chars)
        
        count = ngram_counts[ngram] 
        smoothed_count = count + ALPHA 
        
        probability = smoothed_count / smoothed_total_count
        log_likelihood = math.log(probability)
        
        ngram_log_likelihoods[ngram] = log_likelihood

    print(f"Đã tải và xử lý {len(ngram_log_likelihoods)} {n}-grams.")
    return ngram_log_likelihoods

# --- 3. Hàm Tiền xử lý Ciphertext ---

def preprocess_ciphertext(ciphertext):
    """
    Chuyển tất cả chữ cái thành chữ thường. Giữ nguyên các ký tự khác.
    """
    # Chỉ chuyển đổi chữ cái thành chữ thường
    return ciphertext.lower()

# --- 4. Hàm Tạo Ánh xạ Ban đầu (Seeding) - Đã Sửa Đổi ---

def get_initial_mapping(ciphertext, unigram_scores):
    """
    Tạo ánh xạ ban đầu dựa trên phân tích tần suất 1-gram (Unigram).
    Đảm bảo việc sắp xếp minh bạch và đáng tin cậy.
    """
    # 1. Tần suất ký tự trong Ciphertext
    cipher_freq = defaultdict(int)
    for char in ciphertext:
        if 'a' <= char <= 'z':
            cipher_freq[char] += 1
    
    # CHỈNH SỬA Ở ĐÂY: Sắp xếp các ký tự Ciphertext theo tần suất giảm dần
    # Chuyển defaultdict thành list of tuples [(char, freq)] và sắp xếp theo freq (index 1)
    sorted_cipher_list = sorted(cipher_freq.items(), key=lambda item: item[1], reverse=True)
    
    # Lấy danh sách các ký tự Cipher đã sắp xếp
    sorted_cipher = [item[0] for item in sorted_cipher_list]
    
    # 2. Tần suất ký tự trong Plaintext (dựa trên file 1gram)
    
    # Sắp xếp các ký tự Plaintext (a-z) dựa trên log-likelihood giảm dần
    sorted_plaintext = sorted(unigram_scores, key=unigram_scores.get, reverse=True)

    # 3. Tạo Ánh xạ (Mapping)
    mapping = {}
    
    # Ánh xạ theo tần suất (Chỉ ánh xạ số lượng ký tự có trong ciphertext)
    for c, p in zip(sorted_cipher, sorted_plaintext):
        mapping[c] = p
        
    # --- Xử lý các ký tự Ciphertext KHÔNG xuất hiện trong văn bản ---
    
    # Các ký tự Ciphertext KHÔNG có mặt trong ciphertext (ví dụ: 'j', 'q', 'x', 'z')
    # cần được ánh xạ ngẫu nhiên đến các ký tự Plaintext còn lại.
    remaining_cipher = set(ALPHABET) - set(sorted_cipher)
    
    # Các ký tự Plaintext chưa được ánh xạ
    remaining_plaintext = [p for p in ALPHABET if p not in mapping.values()]
    random.shuffle(remaining_plaintext)
    
    # Ánh xạ ngẫu nhiên
    for c in remaining_cipher:
        if remaining_plaintext:
            mapping[c] = remaining_plaintext.pop()
        else:
             # Trường hợp lỗi/khó xảy ra: Gán ngẫu nhiên nếu thiếu PT char
             mapping[c] = random.choice(ALPHABET) 
    
    return mapping

# --- 5. Hàm Dịch Ciphertext ---

def decrypt(ciphertext, mapping):
    """
    Dịch ciphertext sang plaintext dựa trên mapping hiện tại.
    """
    plaintext = []
    for char in ciphertext:
        if 'a' <= char <= 'z':
            plaintext.append(mapping.get(char, char)) # Sử dụng mapping, nếu không có thì giữ nguyên
        else:
            plaintext.append(char) # Giữ nguyên các ký tự không phải chữ cái
    return "".join(plaintext)

# --- 6. Hàm Điểm số (Scoring Function) ---

def score_plaintext(plaintext, bigram_scores, trigram_scores=None):
    """
    Tính tổng Log-Likelihood của các Bigram và Trigram trong plaintext với cải thiện.
    """
    score = 0.0
    
    # 1. Loại bỏ các ký tự không phải chữ cái
    clean_chars = [c for c in plaintext if 'a' <= c <= 'z']
    
    if len(clean_chars) < 2:
        return -1000000.0 # Điểm rất thấp nếu văn bản quá ngắn

    # 2. Tính score từ Bigrams
    bigram_score = 0.0
    for i in range(len(clean_chars) - 1):
        bigram = clean_chars[i] + clean_chars[i+1]
        if bigram in bigram_scores:
            bigram_score += bigram_scores[bigram]
        else:
            bigram_score -= 8.0  # Penalty cho bigram không tồn tại
    
    # 3. Tính score từ Trigrams (nếu có)
    trigram_score = 0.0
    if trigram_scores and len(clean_chars) >= 3:
        for i in range(len(clean_chars) - 2):
            trigram = clean_chars[i] + clean_chars[i+1] + clean_chars[i+2]
            if trigram in trigram_scores:
                trigram_score += trigram_scores[trigram]
            else:
                trigram_score -= 5.0  # Penalty nhỏ hơn cho trigram không tồn tại
    
    # 4. Kết hợp điểm số (weight trigram cao hơn vì có thông tin ngữ cảnh tốt hơn)
    bigram_count = max(1, len(clean_chars) - 1)
    trigram_count = max(1, len(clean_chars) - 2) if len(clean_chars) >= 3 else 1
    
    # Normalize scores
    normalized_bigram = (bigram_score / bigram_count) * 100
    normalized_trigram = (trigram_score / trigram_count) * 200 if trigram_scores else 0
    
    # Kết hợp với weight: 40% bigram + 60% trigram
    score = 0.4 * normalized_bigram + 0.6 * normalized_trigram
        
    return score

# --- 7. Thuật toán Tối ưu hóa chính: Simulated Annealing ---

def simulated_annealing(ciphertext, bigram_scores, initial_mapping, trigram_scores=None):
    """
    Tìm kiếm ánh xạ tối ưu bằng thuật toán Simulated Annealing với hỗ trợ trigram.
    """
    print("Bắt đầu Simulated Annealing...")
    
    M_current = initial_mapping
    P_current = decrypt(ciphertext, M_current)
    S_current = score_plaintext(P_current, bigram_scores, trigram_scores)
    
    M_best = M_current
    S_best = S_current
    
    T = TEMP_INITIAL
    
    start_time = time.time()
    total_iterations = 0
    no_improvement_count = 0
    last_best_score = S_best

    temp_count = 0
    
    while T > MIN_TEMP:
        for _ in range(ITERATIONS_PER_TEMP):
            total_iterations += 1
            
            # 1. Tạo Ánh xạ Lân cận (Swap 2 ký tự ngẫu nhiên)
            M_neighbor = M_current.copy()
            
            # Chọn 2 ký tự ciphertext ngẫu nhiên để hoán đổi ánh xạ plaintext của chúng
            c1, c2 = random.sample(ALPHABET, 2)
            
            # Hoán đổi ánh xạ
            M_neighbor[c1], M_neighbor[c2] = M_neighbor[c2], M_neighbor[c1]
            
            # 2. Tính điểm lân cận
            P_neighbor = decrypt(ciphertext, M_neighbor)
            S_neighbor = score_plaintext(P_neighbor, bigram_scores, trigram_scores)
            
            # 3. Quyết định chấp nhận
            delta_S = S_neighbor - S_current
            
            if delta_S > 0:
                # Nếu tốt hơn, chấp nhận ngay
                M_current = M_neighbor
                S_current = S_neighbor
            else:
                # Nếu kém hơn, chấp nhận với xác suất e^(delta_S / T)
                try:
                    p = math.exp(delta_S / T)
                    if random.random() < p:
                        M_current = M_neighbor
                        S_current = S_neighbor
                except OverflowError:
                    # Tránh lỗi khi T rất nhỏ
                    pass 
            
            # 4. Cập nhật kết quả tốt nhất
            if S_current > S_best:
                M_best = M_current
                S_best = S_current
                no_improvement_count = 0  # Reset early stopping counter khi có cải thiện
                last_best_score = S_best
                print(f"✓ Cải thiện: Score = {S_best:.2f} tại T={T:.4f}")
        
        # Giảm nhiệt độ (Cooling Schedule)
        T *= COOLING_RATE
        temp_count += 1
        
        # Progress report mỗi 10 temperature steps
        if temp_count % 10 == 0:
            elapsed = time.time() - start_time
            print(f"Progress: T={T:.4f}, Best={S_best:.2f}, Time={elapsed:.1f}s")
            
            # Early stopping nếu không cải thiện trong 150 temp steps
            if S_best == last_best_score:
                no_improvement_count += 10
            else:
                no_improvement_count = 0
                last_best_score = S_best
                
            if no_improvement_count >= 150:
                print("Early stopping: Không có cải thiện đáng kể!")
                break
        
    end_time = time.time()
    print(f"Simulated Annealing hoàn tất sau {total_iterations} iterations và {end_time - start_time:.2f}s.")
    return M_best, S_best

# --- 8. Hàm Điều khiển Chính ---

def main():
    print("--- Ứng dụng Giải mã Mật mã Thay thế Đơn bảng ---")
    
    # BƯỚC 1: Chuẩn bị Dữ liệu N-gram
    bigram_scores = load_and_process_ngrams(BIGRAM_FILE, 2)
    unigram_scores = load_and_process_ngrams(UNIGRAM_FILE, 1)
    trigram_scores = load_and_process_ngrams(TRIGRAM_FILE, 3)

    if not bigram_scores or not unigram_scores:
        print("Lỗi: Không đủ dữ liệu N-gram để tiếp tục. Hãy kiểm tra các file CSV.")
        return
    
    print(f"Đã tải: {len(trigram_scores)} trigrams để tăng độ chính xác.")

    # BƯỚC 2: Chuẩn bị Ciphertext
    try:
        with open(CIPHERTEXT_FILE, 'r') as f:
            ciphertext = f.read()
    except FileNotFoundError:
        print(f"Lỗi: Không tìm thấy file Ciphertext '{CIPHERTEXT_FILE}'.")
        return
        
    processed_ciphertext = preprocess_ciphertext(ciphertext)
    
    # BƯỚC 3: Khởi tạo Ánh xạ
    initial_mapping = get_initial_mapping(processed_ciphertext, unigram_scores)
    
    # BƯỚC 4 & 5: Tối ưu hóa bằng Simulated Annealing với Multiple Restarts
    print("\n--- Chạy Multiple Random Restarts để tìm kết quả tốt nhất ---")
    
    best_mapping = initial_mapping
    best_score = float('-inf')
    
    NUM_RESTARTS = 5  # Chạy 5 lần với các initial mapping khác nhau (tăng để tìm kết quả tốt hơn)
    
    for restart in range(NUM_RESTARTS):
        print(f"\n🔄 Restart {restart + 1}/{NUM_RESTARTS}")
        
        if restart == 0:
            # Lần đầu dùng frequency-based mapping
            current_mapping = initial_mapping
        else:
            # Các lần sau dùng random mapping
            current_mapping = dict(zip(ALPHABET, random.sample(ALPHABET, 26)))
        
        mapping, score = simulated_annealing(
            processed_ciphertext, bigram_scores, current_mapping, trigram_scores
        )
        
        if score > best_score:
            best_mapping = mapping
            best_score = score
            print(f"🎯 Restart {restart + 1} đạt kết quả tốt nhất: {score:.2f}")
    
    final_mapping, final_score = best_mapping, best_score
    
    # Dịch bản cuối cùng
    final_plaintext = decrypt(processed_ciphertext, final_mapping)
    
    # BƯỚC 6: Xuất Kết quả
    
    # Định dạng chuỗi Mapping
    mapping_str = ", ".join([f"{c}->{p}" for c, p in sorted(final_mapping.items())])
    
    try:
        with open(OUTPUT_FILE, 'w', encoding='utf-8') as f:
            # Dòng 1: Điểm số / Log-likelihood  
            f.write(f"Score/Log-Likelihood: {final_score:.4f}\n")
            
            # Dòng 2: Bản đồ ánh xạ ký tự
            f.write(f"Mapping (Cipher->Plain): {mapping_str}\n")
            
            # Dòng 3 trở đi: Plaintext
            f.write("\n" + final_plaintext)
            f.flush()  # Đảm bảo ghi ngay
        
        print("-" * 50)
        print(f"Thành công! Kết quả đã được ghi vào file '{OUTPUT_FILE}'.")
        print(f"Điểm số cuối cùng: {final_score:.4f}")
        print("--- Xem Plaintext Dịch Thử ---")
        print(final_plaintext[:300] + "...") # In 300 ký tự đầu tiên
        
    except IOError:
        print(f"Lỗi: Không thể ghi file output '{OUTPUT_FILE}'.")

if __name__ == "__main__":
    main()