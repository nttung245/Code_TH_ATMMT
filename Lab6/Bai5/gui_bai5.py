import tkinter as tk
from tkinter import ttk, scrolledtext, messagebox
import sys
import os

# Import AES functions từ Bai5.py
from Bai5 import encrypt, decrypt

class AESEncryptionGUI:
    def __init__(self, root):
        self.root = root
        self.root.title("AES Encryption/Decryption Tool")
        self.root.geometry("800x700")
        self.root.resizable(True, True)
        
        # Thiết lập style
        style = ttk.Style()
        style.theme_use('clam')
        
        self.setup_ui()
        
    def setup_ui(self):
        # Main container
        main_frame = ttk.Frame(self.root, padding="10")
        main_frame.grid(row=0, column=0, sticky=tk.W+tk.E+tk.N+tk.S)
        
        # Configure grid weights
        self.root.columnconfigure(0, weight=1)
        self.root.rowconfigure(0, weight=1)
        main_frame.columnconfigure(0, weight=1)
        
        # Title
        title_label = ttk.Label(main_frame, text="AES Encryption/Decryption", 
                               font=('Arial', 16, 'bold'))
        title_label.grid(row=0, column=0, pady=10)
        
        # Mode selection frame
        mode_frame = ttk.LabelFrame(main_frame, text="Cấu hình", padding="10")
        mode_frame.grid(row=1, column=0, sticky=(tk.W+tk.E), pady=5)
        mode_frame.columnconfigure(1, weight=1)
        
        # Mode selection (ECB/CBC)
        ttk.Label(mode_frame, text="Chế độ mã hóa:").grid(row=0, column=0, sticky=tk.W, padx=5)
        self.mode_var = tk.StringVar(value="CBC")
        mode_combo = ttk.Combobox(mode_frame, textvariable=self.mode_var, 
                                  values=["ECB", "CBC"], state="readonly", width=10)
        mode_combo.grid(row=0, column=1, sticky=tk.W, padx=5)
        mode_combo.bind('<<ComboboxSelected>>', self.on_mode_change)
        
        # Key input
        ttk.Label(mode_frame, text="Khóa (Key):").grid(row=1, column=0, sticky=tk.W, padx=5, pady=5)
        self.key_entry = ttk.Entry(mode_frame, width=50)
        self.key_entry.grid(row=1, column=1, sticky=(tk.W+tk.E), padx=5, pady=5)
        self.key_entry.insert(0, "Yellow Submarine")  # Default key
        
        ttk.Label(mode_frame, text="(16, 24, hoặc 32 ký tự)", font=('Arial', 8, 'italic')).grid(
            row=2, column=1, sticky=tk.W, padx=5)
        
        # IV input (chỉ hiện khi CBC mode)
        ttk.Label(mode_frame, text="IV (Base64):").grid(row=3, column=0, sticky=tk.W, padx=5, pady=5)
        self.iv_entry = ttk.Entry(mode_frame, width=50)
        self.iv_entry.grid(row=3, column=1, sticky=(tk.W+tk.E), padx=5, pady=5)
        
        self.iv_label = ttk.Label(mode_frame, text="(Để trống để tự động tạo IV)", 
                                 font=('Arial', 8, 'italic'))
        self.iv_label.grid(row=4, column=1, sticky=tk.W, padx=5)
        
        # Input text frame
        input_frame = ttk.LabelFrame(main_frame, text="Văn bản đầu vào", padding="10")
        input_frame.grid(row=2, column=0, sticky=(tk.W+tk.E+tk.N+tk.S), pady=5)
        input_frame.columnconfigure(0, weight=1)
        input_frame.rowconfigure(0, weight=1)
        main_frame.rowconfigure(2, weight=1)
        
        self.input_text = scrolledtext.ScrolledText(input_frame, height=8, width=70, wrap=tk.WORD)
        self.input_text.grid(row=0, column=0, sticky=(tk.W+tk.E+tk.N+tk.S))
        self.input_text.insert(1.0, "Giao su X: Toi dang nghien cuu mat ma hoc!")
        
        # Buttons frame
        button_frame = ttk.Frame(main_frame)
        button_frame.grid(row=3, column=0, pady=10)
        
        encrypt_btn = ttk.Button(button_frame, text="🔒 Mã hóa", command=self.perform_encryption)
        encrypt_btn.grid(row=0, column=0, padx=5)
        
        decrypt_btn = ttk.Button(button_frame, text="🔓 Giải mã", command=self.perform_decryption)
        decrypt_btn.grid(row=0, column=1, padx=5)
        
        clear_btn = ttk.Button(button_frame, text="🗑️ Xóa", command=self.clear_all)
        clear_btn.grid(row=0, column=2, padx=5)
        
        # Output text frame
        output_frame = ttk.LabelFrame(main_frame, text="Kết quả", padding="10")
        output_frame.grid(row=4, column=0, sticky=(tk.W+tk.E+tk.N+tk.S), pady=5)
        output_frame.columnconfigure(0, weight=1)
        output_frame.rowconfigure(0, weight=1)
        main_frame.rowconfigure(4, weight=1)
        
        self.output_text = scrolledtext.ScrolledText(output_frame, height=8, width=70, wrap=tk.WORD)
        self.output_text.grid(row=0, column=0, sticky=(tk.W+tk.E+tk.N+tk.S))
        
        # Status bar
        self.status_var = tk.StringVar(value="Sẵn sàng")
        status_bar = ttk.Label(main_frame, textvariable=self.status_var, relief=tk.SUNKEN, anchor=tk.W)
        status_bar.grid(row=5, column=0, sticky=(tk.W+tk.E), pady=5)
        
        # Update IV visibility based on initial mode
        self.on_mode_change()
        
    def on_mode_change(self, event=None):
        """Hiển thị/ẩn IV field tùy theo mode"""
        mode = self.mode_var.get()
        if mode == "ECB":
            # Disable IV for ECB
            self.iv_entry.config(state='disabled')
            self.iv_label.config(text="(ECB mode không sử dụng IV)")
        else:
            # Enable IV for CBC
            self.iv_entry.config(state='normal')
            self.iv_label.config(text="(Để trống để tự động tạo IV)")
    
    def validate_key(self, key):
        """Kiểm tra độ dài key hợp lệ"""
        key_len = len(key)
        if key_len not in [16, 24, 32]:
            messagebox.showerror("Lỗi Key", 
                               f"Key phải có độ dài 16, 24 hoặc 32 ký tự.\nĐộ dài hiện tại: {key_len}")
            return False
        return True
    
    def perform_encryption(self):
        """Thực hiện mã hóa"""
        try:
            # Lấy input
            plaintext = self.input_text.get(1.0, tk.END).strip()
            if not plaintext:
                messagebox.showwarning("Cảnh báo", "Vui lòng nhập văn bản cần mã hóa!")
                return
            
            key = self.key_entry.get().strip()
            if not self.validate_key(key):
                return
            
            mode = self.mode_var.get()
            
            # Xử lý IV cho CBC
            iv_b64 = None
            if mode == "CBC":
                iv_input = self.iv_entry.get().strip()
                if iv_input:
                    iv_b64 = iv_input
            
            # Thực hiện mã hóa
            self.status_var.set("Đang mã hóa...")
            self.root.update()
            
            result = encrypt(plaintext.encode('utf-8'), key.encode('utf-8'), mode, 
                           iv=None if not iv_b64 else None)  # Let encrypt generate IV if needed
            
            # Hiển thị kết quả
            output = f"=== KẾT QUẢ MÃ HÓA ({mode}) ===\n\n"
            output += f"Ciphertext (Base64):\n{result['ciphertext']}\n\n"
            
            if result['iv']:
                output += f"IV (Base64):\n{result['iv']}\n\n"
                # Tự động điền IV vào field để dùng cho giải mã
                self.iv_entry.delete(0, tk.END)
                self.iv_entry.insert(0, result['iv'])
            
            self.output_text.delete(1.0, tk.END)
            self.output_text.insert(1.0, output)
            
            self.status_var.set(f"Mã hóa thành công với {mode} mode")
            
        except Exception as e:
            messagebox.showerror("Lỗi mã hóa", f"Đã xảy ra lỗi:\n{str(e)}")
            self.status_var.set("Lỗi mã hóa")
    
    def perform_decryption(self):
        """Thực hiện giải mã"""
        try:
            # Lấy input
            ciphertext_b64 = self.input_text.get(1.0, tk.END).strip()
            if not ciphertext_b64:
                messagebox.showwarning("Cảnh báo", "Vui lòng nhập ciphertext (Base64) cần giải mã!")
                return
            
            key = self.key_entry.get().strip()
            if not self.validate_key(key):
                return
            
            mode = self.mode_var.get()
            
            # Xử lý IV cho CBC
            iv_b64 = None
            if mode == "CBC":
                iv_b64 = self.iv_entry.get().strip()
                if not iv_b64:
                    messagebox.showerror("Lỗi", "CBC mode yêu cầu IV!")
                    return
            
            # Thực hiện giải mã
            self.status_var.set("Đang giải mã...")
            self.root.update()
            
            result = decrypt(ciphertext_b64, key.encode('utf-8'), mode, iv_b64)
            
            # Hiển thị kết quả
            output = f"=== KẾT QUẢ GIẢI MÃ ({mode}) ===\n\n"
            try:
                plaintext_str = result.decode('utf-8')
                output += f"Plaintext:\n{plaintext_str}"
            except:
                output += f"Plaintext (bytes):\n{result}"
            
            self.output_text.delete(1.0, tk.END)
            self.output_text.insert(1.0, output)
            
            self.status_var.set(f"Giải mã thành công với {mode} mode")
            
        except Exception as e:
            messagebox.showerror("Lỗi giải mã", f"Đã xảy ra lỗi:\n{str(e)}")
            self.status_var.set("Lỗi giải mã")
    
    def clear_all(self):
        """Xóa tất cả các trường"""
        self.input_text.delete(1.0, tk.END)
        self.output_text.delete(1.0, tk.END)
        self.iv_entry.delete(0, tk.END)
        self.status_var.set("Đã xóa")

def main():
    root = tk.Tk()
    app = AESEncryptionGUI(root)
    root.mainloop()

if __name__ == "__main__":
    main()
