import base64
import tkinter as tk
from tkinter import ttk, messagebox

# Import DES functions from Bai4.py in the same folder
import Bai4 as desmod


def to_bytes_key(s: str) -> bytes:
    # Use latin-1 to map 1:1 characters to bytes; require exactly 8 bytes
    b = s.encode('latin-1', errors='strict')
    if len(b) != 8:
        raise ValueError("Key must be exactly 8 bytes (8 characters in latin-1)")
    return b


class DESApp(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Simple DES UI (ECB/CBC)")
        self.geometry("860x600")
        self._build_widgets()

    def _build_widgets(self):
        main = ttk.Frame(self, padding=12)
        main.pack(fill=tk.BOTH, expand=True)

        # Key + Mode + IV
        top = ttk.Frame(main)
        top.pack(fill=tk.X, pady=(0, 8))

        ttk.Label(top, text="Key (8 bytes):").grid(row=0, column=0, sticky=tk.W)
        self.entry_key = ttk.Entry(top, width=32)
        self.entry_key.grid(row=0, column=1, sticky=tk.W, padx=(6, 18))
        self.entry_key.insert(0, "HARDCODE")

        ttk.Label(top, text="Mode:").grid(row=0, column=2, sticky=tk.W)
        self.mode_var = tk.StringVar(value="ECB")
        ttk.Radiobutton(top, text="ECB", value="ECB", variable=self.mode_var).grid(row=0, column=3, sticky=tk.W)
        ttk.Radiobutton(top, text="CBC", value="CBC", variable=self.mode_var).grid(row=0, column=4, sticky=tk.W)

        ttk.Label(top, text="IV (Base64 for CBC):").grid(row=1, column=0, sticky=tk.W, pady=(8, 0))
        self.entry_iv = ttk.Entry(top, width=48)
        self.entry_iv.grid(row=1, column=1, columnspan=4, sticky=tk.W, padx=(6, 0), pady=(8, 0))

        # Plaintext and Ciphertext
        io = ttk.Frame(main)
        io.pack(fill=tk.BOTH, expand=True)

        # Plaintext
        ttk.Label(io, text="Plaintext:").grid(row=0, column=0, sticky=tk.W)
        self.txt_plain = tk.Text(io, height=10, width=60)
        self.txt_plain.grid(row=1, column=0, padx=(0, 8), pady=(4, 8), sticky="nsew")

        # Ciphertext
        ttk.Label(io, text="Ciphertext (Base64):").grid(row=0, column=1, sticky=tk.W)
        self.txt_cipher = tk.Text(io, height=10, width=60)
        self.txt_cipher.grid(row=1, column=1, pady=(4, 8), sticky="nsew")

        io.grid_columnconfigure(0, weight=1)
        io.grid_columnconfigure(1, weight=1)
        io.grid_rowconfigure(1, weight=1)

        # Buttons
        btns = ttk.Frame(main)
        btns.pack(fill=tk.X, pady=(6, 0))

        ttk.Button(btns, text="Encrypt →", command=self.encrypt_action).pack(side=tk.LEFT)
        ttk.Button(btns, text="← Decrypt", command=self.decrypt_action).pack(side=tk.LEFT, padx=(8, 0))
        ttk.Button(btns, text="Clear", command=self.clear_action).pack(side=tk.LEFT, padx=(8, 0))

        # Status
        self.status_var = tk.StringVar(value="Ready")
        ttk.Label(main, textvariable=self.status_var, relief=tk.SUNKEN).pack(fill=tk.X, pady=(8, 0))

    def encrypt_action(self):
        try:
            key = to_bytes_key(self.entry_key.get())
            mode = self.mode_var.get()
            plaintext = self.txt_plain.get("1.0", tk.END).rstrip("\n")
            pt_bytes = plaintext.encode('utf-8')

            iv_text = self.entry_iv.get().strip()
            iv_bytes = None
            if mode == 'CBC' and iv_text:
                try:
                    iv_bytes = base64.b64decode(iv_text)
                except Exception:
                    raise ValueError("IV must be Base64-encoded (8 bytes after decode)")
                if len(iv_bytes) != 8:
                    raise ValueError("IV must be exactly 8 bytes")

            cipher_b64, iv_b64 = desmod.encrypt(pt_bytes, key, mode, iv_bytes)

            # Show outputs
            self.txt_cipher.delete("1.0", tk.END)
            self.txt_cipher.insert(tk.END, cipher_b64)
            # Update IV box if CBC and iv auto-generated
            if mode == 'CBC':
                if iv_b64:
                    self.entry_iv.delete(0, tk.END)
                    self.entry_iv.insert(0, iv_b64)
            self.status_var.set("Encrypted successfully")
        except Exception as e:
            messagebox.showerror("Encrypt Error", str(e))
            self.status_var.set("Encrypt failed")

    def decrypt_action(self):
        try:
            key = to_bytes_key(self.entry_key.get())
            mode = self.mode_var.get()
            cipher_b64 = self.txt_cipher.get("1.0", tk.END).strip()
            if not cipher_b64:
                raise ValueError("Ciphertext (Base64) is empty")

            if mode == 'ECB':
                pt = desmod.decrypt(cipher_b64, key, mode)
            else:
                iv_text = self.entry_iv.get().strip()
                if not iv_text:
                    raise ValueError("IV (Base64) is required for CBC decryption")
                pt = desmod.decrypt(cipher_b64, key, mode, iv_text)

            # Display plaintext (try UTF-8)
            try:
                pt_str = pt.decode('utf-8')
            except UnicodeDecodeError:
                # Fallback: latin-1 to show bytes
                pt_str = pt.decode('latin-1', errors='replace')
            self.txt_plain.delete("1.0", tk.END)
            self.txt_plain.insert(tk.END, pt_str)
            self.status_var.set("Decrypted successfully")
        except Exception as e:
            messagebox.showerror("Decrypt Error", str(e))
            self.status_var.set("Decrypt failed")

    def clear_action(self):
        self.txt_plain.delete("1.0", tk.END)
        self.txt_cipher.delete("1.0", tk.END)
        # keep key/mode; clear IV
        self.entry_iv.delete(0, tk.END)
        self.status_var.set("Cleared")


if __name__ == "__main__":
    app = DESApp()
    app.mainloop()
