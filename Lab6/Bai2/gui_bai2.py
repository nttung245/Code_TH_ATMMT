import tkinter as tk
from tkinter import ttk, scrolledtext, filedialog, messagebox
import os
import time
import threading
from pathlib import Path
from Bai2 import (
    preprocess_ciphertext, get_initial_mapping,
    decrypt, score_plaintext, simulated_annealing, ALPHABET
)
import random
import csv
import math
from collections import defaultdict
import itertools


def load_and_process_ngrams(filename, n):
    """
    Đọc file CSV (ngram, freq), áp dụng Laplace Smoothing và chuyển thành Log-Likelihood.
    Tự động tìm file trong thư mục của script.
    """
    # Lấy thư mục chứa script hiện tại
    script_dir = Path(__file__).parent.absolute()
    filepath = script_dir / filename
    
    ngram_counts = defaultdict(int)
    total_count = 0
    
    # 1. Đọc tần suất thô
    try:
        with open(filepath, 'r', encoding='utf-8') as f:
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
        print(f"Lỗi: Không tìm thấy file {filepath}. Đang trả về từ điển rỗng.")
        return {}

    # 2. Tính Log-Likelihood với Laplace Smoothing
    ngram_log_likelihoods = {}
    V_n = len(ALPHABET) ** n  # Kích thước không gian N-gram
    ALPHA = 1  # Giá trị Laplace Smoothing
    
    # Tổng count sau khi Smoothing
    smoothed_total_count = total_count + (ALPHA * V_n)
    
    # Lặp qua tất cả N-gram có thể có
    for chars in itertools.product(ALPHABET, repeat=n):
        ngram = "".join(chars)
        
        count = ngram_counts[ngram] 
        smoothed_count = count + ALPHA 
        
        probability = smoothed_count / smoothed_total_count
        log_likelihood = math.log(probability)
        
        ngram_log_likelihoods[ngram] = log_likelihood

    print(f"Đã tải và xử lý {len(ngram_log_likelihoods)} {n}-grams từ {filepath.name}.")
    return ngram_log_likelihoods


class SubstitutionCipherCrackerGUI:
    def __init__(self, root):
        self.root = root
        self.root.title("Substitution Cipher Cracker - Bài 2")
        self.root.geometry("1100x750")
        
        # Biến lưu trữ
        self.ciphertext = ""
        self.plaintext = ""
        self.mapping = {}
        self.bigram_scores = {}
        self.unigram_scores = {}
        self.trigram_scores = {}
        
        # Biến điều khiển
        self.is_running = False
        
        self.setup_ui()
        self.load_ngram_models()
        
    def setup_ui(self):
        # Frame chính
        main_frame = ttk.Frame(self.root, padding="10")
        main_frame.grid(row=0, column=0, sticky=(tk.W+tk.E+tk.N+tk.S))
        
        # Cấu hình grid
        self.root.columnconfigure(0, weight=1)
        self.root.rowconfigure(0, weight=1)
        main_frame.columnconfigure(0, weight=1)
        main_frame.rowconfigure(3, weight=1)
        
        # === PHẦN 1: INPUT ===
        input_frame = ttk.LabelFrame(main_frame, text="Ciphertext Input", padding="10")
        input_frame.grid(row=0, column=0, sticky=(tk.W+tk.E+tk.N+tk.S), pady=5)
        input_frame.columnconfigure(0, weight=1)
        
        # Nút load file
        btn_frame = ttk.Frame(input_frame)
        btn_frame.grid(row=0, column=0, sticky=(tk.W+tk.E), pady=5)
        
        ttk.Button(btn_frame, text="Load từ File", command=self.load_from_file).pack(side=tk.LEFT, padx=5)
        ttk.Button(btn_frame, text="Xóa", command=self.clear_input).pack(side=tk.LEFT, padx=5)
        
        # Text area cho ciphertext
        self.ciphertext_input = scrolledtext.ScrolledText(input_frame, height=6, wrap=tk.WORD)
        self.ciphertext_input.grid(row=1, column=0, sticky=(tk.W+tk.E+tk.N+tk.S), pady=5)
        input_frame.rowconfigure(1, weight=1)
        
        # === PHẦN 2: CÀI ĐẶT ===
        settings_frame = ttk.LabelFrame(main_frame, text="Cài đặt Simulated Annealing", padding="10")
        settings_frame.grid(row=1, column=0, sticky=(tk.W+tk.E), pady=5)
        
        # Row 1
        row1 = ttk.Frame(settings_frame)
        row1.grid(row=0, column=0, sticky=(tk.W+tk.E), pady=2)
        
        ttk.Label(row1, text="Nhiệt độ ban đầu:").pack(side=tk.LEFT, padx=5)
        self.temp_initial = tk.StringVar(value="20.0")
        ttk.Entry(row1, textvariable=self.temp_initial, width=10).pack(side=tk.LEFT, padx=5)
        
        ttk.Label(row1, text="Tỷ lệ giảm nhiệt:").pack(side=tk.LEFT, padx=15)
        self.cooling_rate = tk.StringVar(value="0.995")
        ttk.Entry(row1, textvariable=self.cooling_rate, width=10).pack(side=tk.LEFT, padx=5)
        
        # Row 2
        row2 = ttk.Frame(settings_frame)
        row2.grid(row=1, column=0, sticky=(tk.W+tk.E), pady=2)
        
        ttk.Label(row2, text="Số lần hoán đổi/nhiệt độ:").pack(side=tk.LEFT, padx=5)
        self.iterations_per_temp = tk.StringVar(value="1000")
        ttk.Entry(row2, textvariable=self.iterations_per_temp, width=10).pack(side=tk.LEFT, padx=5)
        
        ttk.Label(row2, text="Số lần restart:").pack(side=tk.LEFT, padx=15)
        self.num_restarts = tk.StringVar(value="3")
        ttk.Entry(row2, textvariable=self.num_restarts, width=10).pack(side=tk.LEFT, padx=5)
        
        # === PHẦN 3: NÚT PHÂN TÍCH ===
        btn_analyze_frame = ttk.Frame(main_frame)
        btn_analyze_frame.grid(row=2, column=0, pady=10)
        
        self.btn_analyze = ttk.Button(btn_analyze_frame, text="Bắt đầu Phá Mã", 
                                      command=self.start_decryption, style="Accent.TButton")
        self.btn_analyze.pack(side=tk.LEFT, padx=10)
        
        self.btn_stop = ttk.Button(btn_analyze_frame, text="Dừng", 
                                   command=self.stop_decryption, state=tk.DISABLED)
        self.btn_stop.pack(side=tk.LEFT, padx=10)
        
        ttk.Button(btn_analyze_frame, text="Lưu Kết Quả", command=self.save_result).pack(side=tk.LEFT, padx=10)
        
        # Progress bar
        self.progress = ttk.Progressbar(btn_analyze_frame, mode='indeterminate', length=200)
        self.progress.pack(side=tk.LEFT, padx=10)
        
        # === PHẦN 4: KẾT QUẢ ===
        result_frame = ttk.LabelFrame(main_frame, text="Kết quả", padding="10")
        result_frame.grid(row=3, column=0, sticky=(tk.W+tk.E+tk.N+tk.S), pady=5)
        result_frame.columnconfigure(0, weight=1)
        result_frame.rowconfigure(1, weight=1)
        
        # Thông tin mapping
        info_frame = ttk.Frame(result_frame)
        info_frame.grid(row=0, column=0, sticky=(tk.W+tk.E), pady=5)
        
        ttk.Label(info_frame, text="Score:").pack(side=tk.LEFT, padx=5)
        self.score_label = ttk.Label(info_frame, text="0.00", font=("Courier", 11, "bold"), 
                                     foreground="blue")
        self.score_label.pack(side=tk.LEFT, padx=5)
        
        ttk.Label(info_frame, text="Mapping:").pack(side=tk.LEFT, padx=15)
        self.mapping_label = ttk.Label(info_frame, text="", font=("Courier", 9))
        self.mapping_label.pack(side=tk.LEFT, padx=5)
        
        # Tabs cho kết quả
        result_notebook = ttk.Notebook(result_frame)
        result_notebook.grid(row=1, column=0, sticky=(tk.W+tk.E+tk.N+tk.S), pady=5)
        
        # Tab 1: Plaintext
        plaintext_tab = ttk.Frame(result_notebook)
        result_notebook.add(plaintext_tab, text="Plaintext")
        
        self.plaintext_output = scrolledtext.ScrolledText(plaintext_tab, wrap=tk.WORD)
        self.plaintext_output.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)
        
        # Tab 2: Log phân tích
        log_tab = ttk.Frame(result_notebook)
        result_notebook.add(log_tab, text="Log")
        
        self.log_output = scrolledtext.ScrolledText(log_tab, wrap=tk.WORD, font=("Consolas", 9))
        self.log_output.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)
        
        # Tab 3: Mapping chi tiết
        mapping_tab = ttk.Frame(result_notebook)
        result_notebook.add(mapping_tab, text="Mapping Chi Tiết")
        
        self.mapping_output = scrolledtext.ScrolledText(mapping_tab, wrap=tk.WORD, font=("Courier", 10))
        self.mapping_output.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)
        
        # Status bar
        self.status_bar = ttk.Label(main_frame, text="Sẵn sàng", relief=tk.SUNKEN, anchor=tk.W)
        self.status_bar.grid(row=4, column=0, sticky=(tk.W+tk.E), pady=5)
        
    def load_ngram_models(self):
        """Tải các mô hình n-gram"""
        self.log_message("=== TẢI CÁC MÔ HÌNH N-GRAM ===")
        
        try:
            self.unigram_scores = load_and_process_ngrams('1grams_english_chars.csv', 1)
            self.bigram_scores = load_and_process_ngrams('2grams_english_chars.csv', 2)
            self.trigram_scores = load_and_process_ngrams('english_trigrams.csv', 3)
            
            if not self.bigram_scores or not self.unigram_scores:
                self.log_message("⚠ Không tìm thấy file n-gram cần thiết!")
                messagebox.showwarning("Cảnh báo", "Không tìm thấy file n-gram. Hãy đảm bảo các file CSV có trong thư mục.")
            else:
                self.log_message(f"✓ Đã tải {len(self.unigram_scores)} unigrams")
                self.log_message(f"✓ Đã tải {len(self.bigram_scores)} bigrams")
                self.log_message(f"✓ Đã tải {len(self.trigram_scores)} trigrams\n")
        except Exception as e:
            self.log_message(f"⚠ Lỗi khi tải n-gram: {e}")
    
    def log_message(self, message):
        """Thêm message vào log"""
        self.log_output.insert(tk.END, message + "\n")
        self.log_output.see(tk.END)
        self.root.update_idletasks()
        
    def update_status(self, message):
        """Cập nhật status bar"""
        self.status_bar.config(text=message)
        self.root.update_idletasks()
        
    def load_from_file(self):
        """Load ciphertext từ file"""
        filename = filedialog.askopenfilename(
            title="Chọn file ciphertext",
            filetypes=[("Text files", "*.txt"), ("All files", "*.*")]
        )
        
        if filename:
            try:
                with open(filename, 'r', encoding='utf-8') as f:
                    content = f.read()
                    self.ciphertext_input.delete(1.0, tk.END)
                    self.ciphertext_input.insert(1.0, content)
                    self.update_status(f"Đã load từ {os.path.basename(filename)}")
            except Exception as e:
                messagebox.showerror("Lỗi", f"Không thể đọc file: {e}")
                
    def clear_input(self):
        """Xóa tất cả"""
        self.ciphertext_input.delete(1.0, tk.END)
        self.plaintext_output.delete(1.0, tk.END)
        self.log_output.delete(1.0, tk.END)
        self.mapping_output.delete(1.0, tk.END)
        self.score_label.config(text="0.00")
        self.mapping_label.config(text="")
        self.ciphertext = ""
        self.plaintext = ""
        self.mapping = {}
        self.update_status("Đã xóa")
        
    def start_decryption(self):
        """Bắt đầu quá trình giải mã"""
        # Lấy ciphertext
        self.ciphertext = self.ciphertext_input.get(1.0, tk.END).strip()
        
        if not self.ciphertext:
            messagebox.showwarning("Cảnh báo", "Vui lòng nhập ciphertext!")
            return
            
        if not self.bigram_scores or not self.unigram_scores:
            messagebox.showerror("Lỗi", "Chưa tải được dữ liệu n-gram!")
            return
            
        # Xóa kết quả cũ
        self.plaintext_output.delete(1.0, tk.END)
        self.mapping_output.delete(1.0, tk.END)
        self.score_label.config(text="0.00")
        self.mapping_label.config(text="")
        
        # Disable nút analyze, enable nút stop
        self.btn_analyze.config(state=tk.DISABLED)
        self.btn_stop.config(state=tk.NORMAL)
        self.progress.start(10)
        
        self.is_running = True
        
        # Chạy trong thread riêng
        thread = threading.Thread(target=self.run_decryption, daemon=True)
        thread.start()
        
    def stop_decryption(self):
        """Dừng quá trình giải mã"""
        self.is_running = False
        self.update_status("Đang dừng...")
        
    def run_decryption(self):
        """Thực hiện giải mã (chạy trong thread riêng)"""
        try:
            # Lấy tham số
            temp_initial = float(self.temp_initial.get())
            cooling_rate = float(self.cooling_rate.get())
            iterations_per_temp = int(self.iterations_per_temp.get())
            num_restarts = int(self.num_restarts.get())
            
            # Import các hằng số từ Bai2
            import Bai2
            old_temp = Bai2.TEMP_INITIAL
            old_cooling = Bai2.COOLING_RATE
            old_iter = Bai2.ITERATIONS_PER_TEMP
            
            # Cập nhật tham số
            Bai2.TEMP_INITIAL = temp_initial
            Bai2.COOLING_RATE = cooling_rate
            Bai2.ITERATIONS_PER_TEMP = iterations_per_temp
            
            self.update_status("Đang xử lý...")
            self.log_message("\n=== BẮT ĐẦU GIẢI MÃ ===")
            
            # Chuẩn hóa ciphertext
            processed_ciphertext = preprocess_ciphertext(self.ciphertext)
            self.log_message(f"Độ dài ciphertext: {len(processed_ciphertext)} ký tự\n")
            
            # Khởi tạo ánh xạ
            initial_mapping = get_initial_mapping(processed_ciphertext, self.unigram_scores)
            self.log_message("✓ Đã tạo ánh xạ ban đầu dựa trên phân tích tần suất\n")
            
            # Multiple random restarts
            self.log_message(f"=== CHẠY {num_restarts} RANDOM RESTARTS ===\n")
            
            best_mapping = initial_mapping
            best_score = float('-inf')
            
            for restart in range(num_restarts):
                if not self.is_running:
                    self.log_message("\n⚠ Đã dừng bởi người dùng")
                    break
                    
                self.log_message(f"🔄 Restart {restart + 1}/{num_restarts}")
                
                if restart == 0:
                    current_mapping = initial_mapping
                else:
                    current_mapping = dict(zip(ALPHABET, random.sample(ALPHABET, 26)))
                
                # Chạy simulated annealing với callback để log
                mapping, score = self.run_simulated_annealing(
                    processed_ciphertext, current_mapping, restart + 1, num_restarts
                )
                
                if score > best_score:
                    best_mapping = mapping
                    best_score = score
                    self.log_message(f"🎯 Restart {restart + 1} đạt kết quả tốt nhất: {score:.2f}\n")
                else:
                    self.log_message(f"Score: {score:.2f}\n")
            
            # Khôi phục tham số cũ
            Bai2.TEMP_INITIAL = old_temp
            Bai2.COOLING_RATE = old_cooling
            Bai2.ITERATIONS_PER_TEMP = old_iter
            
            if self.is_running:
                # Hiển thị kết quả
                self.mapping = best_mapping
                self.plaintext = decrypt(processed_ciphertext, best_mapping)
                
                self.root.after(0, self.display_results, best_score)
                self.update_status("Hoàn tất!")
                self.log_message(f"\n=== HOÀN TẤT ===")
                self.log_message(f"Score cuối cùng: {best_score:.2f}")
            
        except ValueError as e:
            self.root.after(0, messagebox.showerror, "Lỗi", f"Tham số không hợp lệ: {e}")
            self.update_status("Lỗi tham số")
        except Exception as e:
            self.root.after(0, messagebox.showerror, "Lỗi", f"Đã xảy ra lỗi: {e}")
            self.update_status("Lỗi")
        finally:
            self.root.after(0, self.finish_decryption)
            
    def run_simulated_annealing(self, ciphertext, initial_mapping, restart_num, total_restarts):
        """Wrapper cho simulated annealing với logging tùy chỉnh"""
        import Bai2
        
        M_current = initial_mapping
        P_current = decrypt(ciphertext, M_current)
        S_current = score_plaintext(P_current, self.bigram_scores, self.trigram_scores)
        
        M_best = M_current
        S_best = S_current
        
        T = Bai2.TEMP_INITIAL
        
        start_time = time.time()
        total_iterations = 0
        temp_count = 0
        
        while T > Bai2.MIN_TEMP and self.is_running:
            for _ in range(Bai2.ITERATIONS_PER_TEMP):
                if not self.is_running:
                    break
                    
                total_iterations += 1
                
                # Tạo ánh xạ lân cận
                M_neighbor = M_current.copy()
                c1, c2 = random.sample(ALPHABET, 2)
                M_neighbor[c1], M_neighbor[c2] = M_neighbor[c2], M_neighbor[c1]
                
                # Tính điểm
                P_neighbor = decrypt(ciphertext, M_neighbor)
                S_neighbor = score_plaintext(P_neighbor, self.bigram_scores, self.trigram_scores)
                
                # Quyết định chấp nhận
                delta_S = S_neighbor - S_current
                
                if delta_S > 0:
                    M_current = M_neighbor
                    S_current = S_neighbor
                else:
                    try:
                        import math
                        p = math.exp(delta_S / T)
                        if random.random() < p:
                            M_current = M_neighbor
                            S_current = S_neighbor
                    except OverflowError:
                        pass
                
                # Cập nhật best
                if S_current > S_best:
                    M_best = M_current
                    S_best = S_current
                    self.log_message(f"  ✓ Cải thiện: Score = {S_best:.2f} tại T={T:.4f}")
            
            T *= Bai2.COOLING_RATE
            temp_count += 1
            
            # Progress report
            if temp_count % 20 == 0:
                elapsed = time.time() - start_time
                self.log_message(f"  Progress: T={T:.4f}, Best={S_best:.2f}, Time={elapsed:.1f}s")
        
        end_time = time.time()
        self.log_message(f"  Hoàn tất sau {total_iterations} iterations, {end_time - start_time:.1f}s")
        
        return M_best, S_best
        
    def display_results(self, score):
        """Hiển thị kết quả"""
        # Score
        self.score_label.config(text=f"{score:.2f}")
        
        # Mapping ngắn gọn
        mapping_str = "".join([self.mapping.get(c, '?') for c in ALPHABET])
        self.mapping_label.config(text=mapping_str[:30] + "...")
        
        # Plaintext
        self.plaintext_output.insert(1.0, self.plaintext)
        
        # Mapping chi tiết
        self.mapping_output.insert(1.0, "=== ÁNH XẠ CIPHER -> PLAINTEXT ===\n\n")
        self.mapping_output.insert(tk.END, "Cipher:    " + ALPHABET.upper() + "\n")
        self.mapping_output.insert(tk.END, "Plaintext: " + "".join([self.mapping.get(c, '?').upper() for c in ALPHABET]) + "\n\n")
        
        self.mapping_output.insert(tk.END, "Chi tiết:\n")
        for c in ALPHABET:
            p = self.mapping.get(c, '?')
            self.mapping_output.insert(tk.END, f"{c} -> {p}\n")
            
    def finish_decryption(self):
        """Kết thúc quá trình giải mã"""
        self.btn_analyze.config(state=tk.NORMAL)
        self.btn_stop.config(state=tk.DISABLED)
        self.progress.stop()
        self.is_running = False
        
    def save_result(self):
        """Lưu kết quả vào file"""
        if not self.plaintext or not self.mapping:
            messagebox.showwarning("Cảnh báo", "Chưa có kết quả để lưu!")
            return
            
        filename = filedialog.asksaveasfilename(
            title="Lưu kết quả",
            defaultextension=".txt",
            filetypes=[("Text files", "*.txt"), ("All files", "*.*")],
            initialfile="Bai2_plaintext_output.txt"
        )
        
        if filename:
            try:
                score = float(self.score_label.cget("text"))
                mapping_str = ", ".join([f"{c}->{p}" for c, p in sorted(self.mapping.items())])
                
                with open(filename, 'w', encoding='utf-8') as f:
                    f.write(f"Score/Log-Likelihood: {score:.4f}\n")
                    f.write(f"Mapping (Cipher->Plain): {mapping_str}\n")
                    f.write("\n" + self.plaintext)
                    
                messagebox.showinfo("Thành công", f"Đã lưu vào {os.path.basename(filename)}")
                self.update_status(f"Đã lưu vào {os.path.basename(filename)}")
            except Exception as e:
                messagebox.showerror("Lỗi", f"Không thể lưu file: {e}")


def main():
    root = tk.Tk()
    app = SubstitutionCipherCrackerGUI(root)
    root.mainloop()


if __name__ == "__main__":
    main()
