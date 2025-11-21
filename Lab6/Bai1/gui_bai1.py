import tkinter as tk
from tkinter import ttk, scrolledtext, filedialog, messagebox
import os
from pathlib import Path
from Bai1 import (
    prepare_ciphertext, caesar_decrypt, calculate_chi_squared,
    get_current_folder_path
)


class CaesarCipherCrackerGUI:
    def __init__(self, root):
        self.root = root
        self.root.title("Caesar Cipher Cracker - Bài 1")
        self.root.geometry("900x700")
        
        # Biến lưu trữ
        self.ciphertext = ""
        self.plaintext = ""
        self.best_key = 0
        self.all_results = []
        
        self.setup_ui()
        
    def setup_ui(self):
        # Frame chính
        main_frame = ttk.Frame(self.root, padding="10")
        main_frame.grid(row=0, column=0, sticky="nsew")
        
        # Cấu hình grid
        self.root.columnconfigure(0, weight=1)
        self.root.rowconfigure(0, weight=1)
        main_frame.columnconfigure(0, weight=1)
        main_frame.rowconfigure(2, weight=1)
        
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
        
        # === PHẦN 2: NÚT PHÂN TÍCH ===
        btn_analyze_frame = ttk.Frame(main_frame)
        btn_analyze_frame.grid(row=1, column=0, pady=10)
        
        self.btn_analyze = ttk.Button(btn_analyze_frame, text="Phá Mã Caesar", 
                                      command=self.crack_cipher, style="Accent.TButton")
        self.btn_analyze.pack(side=tk.LEFT, padx=10)
        
        ttk.Button(btn_analyze_frame, text="Lưu Kết Quả", command=self.save_result).pack(side=tk.LEFT, padx=10)
        
        # === PHẦN 3: KẾT QUẢ ===
        result_frame = ttk.LabelFrame(main_frame, text="Kết quả Phân tích", padding="10")
        result_frame.grid(row=2, column=0, sticky=(tk.W+tk.E+tk.N+tk.S), pady=5)
        result_frame.columnconfigure(0, weight=1)
        result_frame.rowconfigure(1, weight=1)
        
        # Thông tin khóa
        info_frame = ttk.Frame(result_frame)
        info_frame.grid(row=0, column=0, sticky=(tk.W+tk.E), pady=5)
        
        ttk.Label(info_frame, text="Khóa tìm được:").pack(side=tk.LEFT, padx=5)
        self.key_label = ttk.Label(info_frame, text="", font=("Courier", 14, "bold"), 
                                   foreground="blue")
        self.key_label.pack(side=tk.LEFT, padx=5)
        
        ttk.Label(info_frame, text="Chi-squared:").pack(side=tk.LEFT, padx=15)
        self.score_label = ttk.Label(info_frame, text="", font=("Courier", 12), 
                                     foreground="green")
        self.score_label.pack(side=tk.LEFT, padx=5)
        
        # Tabs cho kết quả
        result_notebook = ttk.Notebook(result_frame)
        result_notebook.grid(row=1, column=0, sticky=(tk.W+tk.E+tk.N+tk.S), pady=5)
        
        # Tab 1: Plaintext
        plaintext_tab = ttk.Frame(result_notebook)
        result_notebook.add(plaintext_tab, text="Plaintext (Best)")
        
        self.plaintext_output = scrolledtext.ScrolledText(plaintext_tab, wrap=tk.WORD)
        self.plaintext_output.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)
        
        # Tab 2: Tất cả kết quả
        all_results_tab = ttk.Frame(result_notebook)
        result_notebook.add(all_results_tab, text="Tất cả kết quả (26 khóa)")
        
        # Frame chứa listbox và scrollbar
        list_frame = ttk.Frame(all_results_tab)
        list_frame.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)
        
        # Scrollbar
        scrollbar = ttk.Scrollbar(list_frame)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        
        # Listbox
        self.results_listbox = tk.Listbox(list_frame, font=("Consolas", 10), 
                                          yscrollcommand=scrollbar.set)
        self.results_listbox.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.config(command=self.results_listbox.yview)
        
        # Bind double-click để xem chi tiết
        self.results_listbox.bind('<Double-Button-1>', self.show_result_detail)
        
        # Label hướng dẫn
        ttk.Label(all_results_tab, text="Double-click vào một dòng để xem chi tiết plaintext", 
                 font=("Arial", 9, "italic")).pack(pady=5)
        
        # Status bar
        self.status_bar = ttk.Label(main_frame, text="Sẵn sàng", relief=tk.SUNKEN, anchor=tk.W)
        self.status_bar.grid(row=3, column=0, sticky=(tk.W+tk.E), pady=5)
        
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
        self.results_listbox.delete(0, tk.END)
        self.key_label.config(text="")
        self.score_label.config(text="")
        self.ciphertext = ""
        self.plaintext = ""
        self.best_key = 0
        self.all_results = []
        self.update_status("Đã xóa")
        
    def crack_cipher(self):
        """Phá mã Caesar cipher"""
        # Lấy ciphertext
        self.ciphertext = self.ciphertext_input.get(1.0, tk.END).strip()
        
        if not self.ciphertext:
            messagebox.showwarning("Cảnh báo", "Vui lòng nhập ciphertext!")
            return
            
        # Xóa kết quả cũ
        self.plaintext_output.delete(1.0, tk.END)
        self.results_listbox.delete(0, tk.END)
        self.key_label.config(text="")
        self.score_label.config(text="")
        
        try:
            self.update_status("Đang phân tích...")
            self.btn_analyze.config(state=tk.DISABLED)
            
            # Chuẩn hóa
            ciphertext = prepare_ciphertext(self.ciphertext)
            
            best_score = float('inf')
            best_key = -1
            best_plaintext = ""
            
            self.all_results = []
            
            # Thử tất cả 26 khóa
            for key in range(26):
                # Giải mã
                current_plaintext = caesar_decrypt(ciphertext, key)
                
                # Tính điểm
                current_score = calculate_chi_squared(current_plaintext)
                
                # Lưu kết quả
                self.all_results.append((key, current_score, current_plaintext))
                
                # Cập nhật best
                if current_score < best_score:
                    best_score = current_score
                    best_key = key
                    best_plaintext = current_plaintext
            
            # Sắp xếp theo điểm
            self.all_results.sort(key=lambda x: x[1])
            
            # Hiển thị kết quả tốt nhất
            self.best_key = best_key
            self.plaintext = best_plaintext
            
            self.key_label.config(text=f"k = {best_key}")
            self.score_label.config(text=f"{best_score:.2f}")
            self.plaintext_output.insert(1.0, best_plaintext)
            
            # Hiển thị tất cả kết quả trong listbox
            for i, (key, score, text) in enumerate(self.all_results, 1):
                preview = text[:60].replace('\n', ' ') + "..." if len(text) > 60 else text.replace('\n', ' ')
                rank_marker = "★" if key == best_key else " "
                self.results_listbox.insert(tk.END, 
                    f"{rank_marker} #{i:2d} | k={key:2d} | χ²={score:7.2f} | {preview}")
                
                # Highlight kết quả tốt nhất
                if key == best_key:
                    self.results_listbox.itemconfig(i-1, bg='lightblue')
            
            self.update_status(f"Hoàn tất! Khóa tốt nhất: k = {best_key}")
            
        except Exception as e:
            messagebox.showerror("Lỗi", f"Đã xảy ra lỗi: {e}")
            self.update_status("Lỗi")
        finally:
            self.btn_analyze.config(state=tk.NORMAL)
            
    def show_result_detail(self, event):
        """Hiển thị chi tiết kết quả khi double-click"""
        selection = self.results_listbox.curselection()
        if not selection:
            return
            
        index = selection[0]
        if index >= len(self.all_results):
            return
            
        key, score, plaintext = self.all_results[index]
        
        # Tạo cửa sổ mới
        detail_window = tk.Toplevel(self.root)
        detail_window.title(f"Chi tiết - Khóa k = {key}")
        detail_window.geometry("700x500")
        
        # Frame chính
        frame = ttk.Frame(detail_window, padding="10")
        frame.pack(fill=tk.BOTH, expand=True)
        
        # Thông tin
        info_frame = ttk.Frame(frame)
        info_frame.pack(fill=tk.X, pady=5)
        
        ttk.Label(info_frame, text=f"Khóa: k = {key}", 
                 font=("Arial", 12, "bold")).pack(side=tk.LEFT, padx=10)
        ttk.Label(info_frame, text=f"Chi-squared: {score:.2f}", 
                 font=("Arial", 12)).pack(side=tk.LEFT, padx=10)
        
        # Plaintext
        ttk.Label(frame, text="Plaintext:", font=("Arial", 10, "bold")).pack(anchor=tk.W, pady=5)
        
        text_widget = scrolledtext.ScrolledText(frame, wrap=tk.WORD)
        text_widget.pack(fill=tk.BOTH, expand=True, pady=5)
        text_widget.insert(1.0, plaintext)
        text_widget.config(state=tk.DISABLED)
        
        # Nút đóng
        ttk.Button(frame, text="Đóng", command=detail_window.destroy).pack(pady=5)
        
    def save_result(self):
        """Lưu kết quả vào file"""
        if not self.plaintext or self.best_key is None:
            messagebox.showwarning("Cảnh báo", "Chưa có kết quả để lưu!")
            return
            
        filename = filedialog.asksaveasfilename(
            title="Lưu kết quả",
            defaultextension=".txt",
            filetypes=[("Text files", "*.txt"), ("All files", "*.*")],
            initialfile="Bai1_plaintext_output.txt"
        )
        
        if filename:
            try:
                with open(filename, 'w', encoding='utf-8') as f:
                    f.write(f"Khóa k: {self.best_key}\n")
                    f.write(self.plaintext)
                messagebox.showinfo("Thành công", f"Đã lưu vào {os.path.basename(filename)}")
                self.update_status(f"Đã lưu vào {os.path.basename(filename)}")
            except Exception as e:
                messagebox.showerror("Lỗi", f"Không thể lưu file: {e}")


def main():
    root = tk.Tk()
    app = CaesarCipherCrackerGUI(root)
    root.mainloop()


if __name__ == "__main__":
    main()
