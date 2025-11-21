import tkinter as tk
from tkinter import ttk, scrolledtext, filedialog, messagebox
import os
from pathlib import Path
from Bai3 import (
    prepare_ciphertext, extract_letters_only, calculate_index_of_coincidence,
    kasiski_examination, find_key_length_with_ic, crack_vigenere_key,
    vigenere_decrypt, load_ngram_scores, score_plaintext_with_ngrams,
    calculate_chi_squared, get_current_folder_path
)


class VigenereCrackerGUI:
    def __init__(self, root):
        self.root = root
        self.root.title("Vigenère Cipher Cracker - Bài 3")
        self.root.geometry("1000x700")
        
        # Biến lưu trữ
        self.ciphertext = ""
        self.plaintext = ""
        self.recovered_key = ""
        self.unigram_log = {}
        self.bigram_log = {}
        self.trigram_log = {}
        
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
        self.ciphertext_input = scrolledtext.ScrolledText(input_frame, height=8, wrap=tk.WORD)
        self.ciphertext_input.grid(row=1, column=0, sticky=(tk.W+tk.E+tk.N+tk.S), pady=5)
        input_frame.rowconfigure(1, weight=1)
        
        # === PHẦN 2: CÀI ĐẶT ===
        settings_frame = ttk.LabelFrame(main_frame, text="Cài đặt", padding="10")
        settings_frame.grid(row=1, column=0, sticky=(tk.W+tk.E), pady=5)
        
        ttk.Label(settings_frame, text="Độ dài khóa tối đa:").grid(row=0, column=0, padx=5, sticky=tk.W)
        self.max_key_length = tk.StringVar(value="20")
        ttk.Entry(settings_frame, textvariable=self.max_key_length, width=10).grid(row=0, column=1, padx=5, sticky=tk.W)
        
        # === PHẦN 3: NÚT PHÂN TÍCH ===
        btn_analyze_frame = ttk.Frame(main_frame)
        btn_analyze_frame.grid(row=2, column=0, pady=10)
        
        self.btn_analyze = ttk.Button(btn_analyze_frame, text="Phân Tích và Phá Mã", 
                                      command=self.analyze_cipher, style="Accent.TButton")
        self.btn_analyze.pack(side=tk.LEFT, padx=10)
        
        ttk.Button(btn_analyze_frame, text="Lưu Kết Quả", command=self.save_result).pack(side=tk.LEFT, padx=10)
        
        # === PHẦN 4: KẾT QUẢ ===
        result_frame = ttk.LabelFrame(main_frame, text="Kết quả Phân tích", padding="10")
        result_frame.grid(row=3, column=0, sticky=(tk.W+tk.E+tk.N+tk.S), pady=5)
        result_frame.columnconfigure(0, weight=1)
        result_frame.rowconfigure(1, weight=1)
        
        # Thông tin khóa
        info_frame = ttk.Frame(result_frame)
        info_frame.grid(row=0, column=0, sticky=(tk.W+tk.E), pady=5)
        
        ttk.Label(info_frame, text="Khóa tìm được:").pack(side=tk.LEFT, padx=5)
        self.key_label = ttk.Label(info_frame, text="", font=("Courier", 12, "bold"), 
                                   foreground="blue")
        self.key_label.pack(side=tk.LEFT, padx=5)
        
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
        result_notebook.add(log_tab, text="Log Phân tích")
        
        self.log_output = scrolledtext.ScrolledText(log_tab, wrap=tk.WORD)
        self.log_output.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)
        
        # Status bar
        self.status_bar = ttk.Label(main_frame, text="Sẵn sàng", relief=tk.SUNKEN, anchor=tk.W)
        self.status_bar.grid(row=4, column=0, sticky=(tk.W+tk.E), pady=5)
        
    def load_ngram_models(self):
        """Tải các mô hình n-gram"""
        self.log_message("=== TẢI CÁC MÔ HÌNH N-GRAM ===")
        
        self.unigram_log = load_ngram_scores('1grams_english_chars.csv', 1)
        self.bigram_log = load_ngram_scores('2grams_english_chars.csv', 2)
        self.trigram_log = load_ngram_scores('english_trigrams.csv', 3)
        
        if not self.unigram_log and not self.bigram_log and not self.trigram_log:
            self.log_message("⚠ Không tìm thấy file n-gram. Sẽ sử dụng phân tích tần suất cơ bản.")
        else:
            self.log_message("✓ Đã tải xong các mô hình n-gram\n")
    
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
        """Xóa input"""
        self.ciphertext_input.delete(1.0, tk.END)
        self.plaintext_output.delete(1.0, tk.END)
        self.log_output.delete(1.0, tk.END)
        self.key_label.config(text="")
        self.ciphertext = ""
        self.plaintext = ""
        self.recovered_key = ""
        self.update_status("Đã xóa")
        
    def analyze_cipher(self):
        """Phân tích và phá mã Vigenère cipher"""
        # Lấy ciphertext
        self.ciphertext = self.ciphertext_input.get(1.0, tk.END).strip()
        
        if not self.ciphertext:
            messagebox.showwarning("Cảnh báo", "Vui lòng nhập ciphertext!")
            return
            
        # Xóa log cũ
        self.log_output.delete(1.0, tk.END)
        self.plaintext_output.delete(1.0, tk.END)
        self.key_label.config(text="")
        
        try:
            # Lấy max key length
            max_key_length = int(self.max_key_length.get())
            
            self.update_status("Đang phân tích...")
            self.btn_analyze.config(state=tk.DISABLED)
            
            # Chuẩn hóa ciphertext
            ciphertext = prepare_ciphertext(self.ciphertext)
            
            self.log_message("=== PHÂN TÍCH VIGENÈRE CIPHER ===")
            self.log_message(f"Độ dài ciphertext: {len(ciphertext)} ký tự")
            self.log_message(f"Số chữ cái: {len(extract_letters_only(ciphertext))} ký tự\n")
            
            # Bước 1: Kasiski examination
            self.log_message("=== BƯỚC 1: KASISKI EXAMINATION ===")
            kasiski_candidates = self.kasiski_examination_gui(ciphertext)
            
            # Bước 2: Tìm độ dài khóa bằng IC
            self.log_message("\n=== BƯỚC 2: PHÂN TÍCH INDEX OF COINCIDENCE ===")
            key_length = self.find_key_length_gui(ciphertext, max_key_length, kasiski_candidates)
            
            # Bước 3: Thử nhiều độ dài khóa và chọn kết quả tốt nhất
            self.log_message("\n=== BƯỚC 3: THỬ NGHIỆM NHIỀU ĐỘ DÀI KHÓA ===")
            best_result = self.test_multiple_key_lengths(ciphertext, max_key_length, kasiski_candidates)
            
            if best_result:
                self.recovered_key = best_result['key']
                self.plaintext = best_result['plaintext']
                
                # Hiển thị kết quả
                self.key_label.config(text=self.recovered_key)
                self.plaintext_output.insert(1.0, self.plaintext)
                
                # Log kết quả cuối cùng
                self.log_message("\n=== KẾT QUẢ CUỐI CÙNG ===")
                self.log_message(f"Khóa tìm được: '{self.recovered_key}'")
                self.log_message(f"Độ dài khóa: {len(self.recovered_key)}")
                self.log_message(f"N-gram score: {best_result['ngram_score']:.4f}")
                self.log_message(f"Chi-squared: {best_result['chi_squared']:.2f}")
                
                plaintext_letters = extract_letters_only(self.plaintext)
                final_ic = calculate_index_of_coincidence(plaintext_letters)
                self.log_message(f"IC của plaintext: {final_ic:.4f} (Tiếng Anh ~ 0.067)")
                
                self.update_status("Phân tích hoàn tất!")
            else:
                messagebox.showerror("Lỗi", "Không thể tìm được khóa phù hợp!")
                self.update_status("Phân tích thất bại")
                
        except ValueError:
            messagebox.showerror("Lỗi", "Độ dài khóa tối đa phải là số!")
        except Exception as e:
            messagebox.showerror("Lỗi", f"Đã xảy ra lỗi: {e}")
            self.update_status("Lỗi")
        finally:
            self.btn_analyze.config(state=tk.NORMAL)
            
    def kasiski_examination_gui(self, ciphertext):
        """Kasiski examination với logging"""
        from collections import defaultdict
        from math import gcd
        from functools import reduce
        
        # Tìm chuỗi lặp lại
        letters_only = extract_letters_only(ciphertext)
        sequences = defaultdict(list)
        
        for length in range(3, min(20, len(letters_only) // 10)):
            for i in range(len(letters_only) - length + 1):
                seq = letters_only[i:i+length]
                sequences[seq].append(i)
        
        # Chỉ giữ chuỗi lặp lại ít nhất 2 lần
        repeating_sequences = {seq: positions for seq, positions in sequences.items() 
                              if len(positions) >= 2}
        
        distances = []
        
        if repeating_sequences:
            self.log_message("Các chuỗi lặp lại tìm thấy (hiển thị 10 chuỗi đầu):")
            
            for seq, positions in list(repeating_sequences.items())[:10]:
                self.log_message(f"  Chuỗi '{seq}' tại vị trí: {positions}")
                for i in range(len(positions) - 1):
                    distance = positions[i + 1] - positions[i]
                    distances.append(distance)
                    
            if distances:
                overall_gcd = reduce(gcd, distances)
                self.log_message(f"\nGCD của tất cả khoảng cách: {overall_gcd}")
                
                factors = [i for i in range(2, min(overall_gcd + 1, 21)) if overall_gcd % i == 0]
                self.log_message(f"Các độ dài khóa khả năng (ước số): {factors}")
                return factors
        else:
            self.log_message("Không tìm thấy chuỗi lặp lại đủ dài")
            
        return []
        
    def find_key_length_gui(self, ciphertext, max_key_length, kasiski_candidates):
        """Tìm độ dài khóa bằng IC với logging"""
        letters_only = extract_letters_only(ciphertext)
        
        best_key_length = 1
        best_average_ic = 0.0
        ic_results = []
        
        # Danh sách candidates để test
        candidates_to_test = list(range(1, max_key_length + 1))
        if kasiski_candidates:
            candidates_to_test = [k for k in kasiski_candidates if k <= max_key_length] + \
                               [k for k in candidates_to_test if k not in kasiski_candidates]
        
        for key_length in candidates_to_test[:20]:  # Giới hạn để tránh quá lâu
            groups = [''] * key_length
            
            for i, char in enumerate(letters_only):
                groups[i % key_length] += char
            
            ic_values = [calculate_index_of_coincidence(group) for group in groups if len(group) > 1]
            
            if ic_values:
                average_ic = sum(ic_values) / len(ic_values)
            else:
                average_ic = 0.0
            
            ic_results.append((key_length, average_ic))
            
            kasiski_marker = " (Kasiski)" if kasiski_candidates and key_length in kasiski_candidates else ""
            self.log_message(f"Độ dài khóa {key_length:2d}: IC = {average_ic:.4f}{kasiski_marker}")
            
            if average_ic > best_average_ic:
                best_average_ic = average_ic
                best_key_length = key_length
        
        self.log_message(f"\n=> Độ dài khóa khả năng cao nhất: {best_key_length} (IC = {best_average_ic:.4f})")
        
        # Top 5
        ic_results.sort(key=lambda x: x[1], reverse=True)
        self.log_message("\nTop 5 độ dài khóa tốt nhất:")
        for i, (length, ic) in enumerate(ic_results[:5], 1):
            kasiski_marker = " (Kasiski)" if kasiski_candidates and length in kasiski_candidates else ""
            self.log_message(f"  {i}. Độ dài {length}: IC = {ic:.4f}{kasiski_marker}")
        
        return best_key_length
        
    def test_multiple_key_lengths(self, ciphertext, max_key_length, kasiski_candidates):
        """Thử nhiều độ dài khóa và chọn kết quả tốt nhất"""
        letters_only = extract_letters_only(ciphertext)
        
        # Tính IC cho tất cả key lengths
        ic_all_lengths = []
        for test_length in range(1, min(max_key_length + 1, 31)):
            groups = [''] * test_length
            for i, char in enumerate(letters_only):
                groups[i % test_length] += char
            
            ic_values = [calculate_index_of_coincidence(group) for group in groups if len(group) > 1]
            if ic_values:
                avg_ic = sum(ic_values) / len(ic_values)
                ic_all_lengths.append((test_length, avg_ic))
        
        # Sắp xếp theo IC
        ic_all_lengths.sort(key=lambda x: x[1], reverse=True)
        
        # Top candidates
        top_ic_candidates = [x[0] for x in ic_all_lengths[:10]]
        
        if kasiski_candidates:
            combined_candidates = list(kasiski_candidates) + [k for k in top_ic_candidates if k not in kasiski_candidates]
            ic_results_for_testing = [(k, dict(ic_all_lengths).get(k, 0)) for k in combined_candidates[:10]]
        else:
            ic_results_for_testing = ic_all_lengths[:10]
        
        best_result = None
        best_score_value = -float('inf')
        
        for test_length, test_ic in ic_results_for_testing:
            self.log_message(f"\nThử độ dài khóa: {test_length} (IC = {test_ic:.4f})")
            
            # Tìm khóa
            recovered_key = crack_vigenere_key(ciphertext, test_length, self.unigram_log, self.bigram_log)
            
            # Giải mã
            test_plaintext = vigenere_decrypt(ciphertext, recovered_key)
            
            # Đánh giá
            ngram_score = score_plaintext_with_ngrams(test_plaintext, self.unigram_log, 
                                                     self.bigram_log, self.trigram_log)
            chi_squared = calculate_chi_squared(test_plaintext)
            
            self.log_message(f"  Khóa: {recovered_key}")
            self.log_message(f"  N-gram score: {ngram_score:.4f}, Chi-squared: {chi_squared:.2f}")
            
            # Preview
            preview = test_plaintext[:100] + "..." if len(test_plaintext) > 100 else test_plaintext
            self.log_message(f"  Preview: {preview}")
            
            if ngram_score > best_score_value:
                best_score_value = ngram_score
                best_result = {
                    'key_length': test_length,
                    'key': recovered_key,
                    'plaintext': test_plaintext,
                    'ngram_score': ngram_score,
                    'chi_squared': chi_squared
                }
        
        return best_result
        
    def save_result(self):
        """Lưu kết quả vào file"""
        if not self.plaintext or not self.recovered_key:
            messagebox.showwarning("Cảnh báo", "Chưa có kết quả để lưu!")
            return
            
        filename = filedialog.asksaveasfilename(
            title="Lưu kết quả",
            defaultextension=".txt",
            filetypes=[("Text files", "*.txt"), ("All files", "*.*")],
            initialfile="Bai3_plaintext_output.txt"
        )
        
        if filename:
            try:
                with open(filename, 'w', encoding='utf-8') as f:
                    f.write(f"Khóa k: {self.recovered_key}\n")
                    f.write(self.plaintext)
                messagebox.showinfo("Thành công", f"Đã lưu vào {os.path.basename(filename)}")
                self.update_status(f"Đã lưu vào {os.path.basename(filename)}")
            except Exception as e:
                messagebox.showerror("Lỗi", f"Không thể lưu file: {e}")


def main():
    root = tk.Tk()
    app = VigenereCrackerGUI(root)
    root.mainloop()


if __name__ == "__main__":
    main()
