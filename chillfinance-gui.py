
import tkinter as tk
from tkinter import ttk, messagebox, filedialog
from datetime import datetime, date
import csv
import webbrowser
import os

# -----------------------
# Configurable Help-Me resources (edit these values in the source code)
# -----------------------
HELP_DOC_URL = "https://docs.google.com/document/d/1T6u0tH3viGCPW5Ws4Z8-H1W399AcydfwG3vFeJg0acI/edit?usp=drivesdk"
# <-- use PNG here (tk.PhotoImage supports PNG)
HELP_COVER_PATH = "sampul_buku.png"
HELP_INFO_TEXT = {
    "title": "Panduan ChillFinance",
    "version": "v1.0",
    "release_date": "2025-11-17",
    "short": "Panduan singkat penggunaan ChillFinance GUI. Klik 'Buka Panduan (GDocs)' untuk membuka dokumentasi online.",
    "notes": "Link GDocs hanya diatur lewat source code (variabel HELP_DOC_URL). Ganti HELP_COVER_PATH untuk mengubah gambar sampul (PNG)."
}

# -----------------------
# Data (in-memory)
# -----------------------
users = {}
current_user = None

# -----------------------
# Styling constants
# -----------------------
BG = "#0a1a33"
SIDEBAR_BG = "#0f2749"
CARD_BG = "#112544"
ACCENT = "#5bbcff"
INPUT_BG = "#14345c"
TEXT = "#ffffff"
PLACEHOLDER_FG = "#7ca8d6"
BTN_BG = "#1e2f4d"
BTN_ACTIVE = "#2a4b73"

FORM_PADX = 12
FORM_PADY = 8
FIELD_IPADY = 8
FIELD_PADY = 8
RADIO_PADY = 4
BUTTON_PADY = 8
LISTBOX_PADY = 8

# -----------------------
# Utilities - format currency
# -----------------------


def format_rp_with_cents(n):
    try:
        n = int(n)
        s = f"{n:,}".replace(",", ".")
        return f"{s},00"
    except:
        return "0,00"


def format_rp_no_dec(n):
    try:
        n = int(n)
        return f"{n:,}".replace(",", ".")
    except:
        return "0"


def parse_digits(s):
    ds = ''.join(ch for ch in s if ch.isdigit())
    return int(ds) if ds else 0

# -----------------------
# Placeholder helper
# -----------------------


def add_placeholder(entry, placeholder, is_password=False):
    entry.placeholder = placeholder
    entry.is_password = is_password
    entry.default_fg = PLACEHOLDER_FG
    entry.user_fg = TEXT

    entry.insert(0, placeholder)
    entry.config(fg=entry.default_fg)
    if is_password:
        entry.config(show="")

    def on_focus_in(event):
        if entry.get() == entry.placeholder:
            entry.delete(0, tk.END)
            entry.config(fg=entry.user_fg)
            if is_password:
                entry.config(show="*")

    def on_focus_out(event):
        if entry.get() == "":
            entry.insert(0, entry.placeholder)
            entry.config(fg=entry.default_fg)
            if is_password:
                entry.config(show="")

    entry.bind("<FocusIn>", on_focus_in)
    entry.bind("<FocusOut>", on_focus_out)

# -----------------------
# Main GUI class
# -----------------------


class ChillFinanceGUI:
    SIDEBAR_EXPANDED = 230  # <-- Lebar sidebar tetap
    MAX_NOMINAL = 1_000_000_000_000
    WITHDRAW_LOCK_DAYS = 365  # <-- Aturan 1 tahun

    def __init__(self, root):
        self.root = root
        self.root.title("Smartone ChillFinance")
        self.root.geometry("1150x680")
        self.root.configure(bg=BG)
        self.root.minsize(980, 600)

        # layout frames
        self.sidebar = tk.Frame(self.root, bg=SIDEBAR_BG,
                                width=self.SIDEBAR_EXPANDED)
        self.sidebar.pack(side="left", fill="y")
        self.content = tk.Frame(self.root, bg=BG)
        self.content.pack(side="right", expand=True, fill="both")

        self.sidebar_items = []
        self.build_sidebar_menu()
        self.show_auth_menu()

    def clear_content(self):
        for w in self.content.winfo_children():
            w.destroy()

    def build_sidebar_menu(self):
        for w in self.sidebar.winfo_children():
            w.destroy()
        self.sidebar_items.clear()

        if current_user is None:
            items = [
                ("🔑", "Login", self.show_login),
                ("📝", "Register", self.show_register),
                ("❓", "Help Me", self.show_help),
            ]
        else:
            items = [
                ("🏠", "Dashboard", self.show_main_menu),
                ("💰", "Nabung", self.show_nabung),
                ("🧾", "Pengeluaran", self.show_pengeluaran),
                ("🎯", "Target", self.show_target_menu),
                ("📜", "Riwayat", self.show_riwayat),
                ("📈", "Analisis", self.show_analisis),
                ("⚙️", "Backup", self.backup),
                ("🚪", "Logout", self.logout),
                ("❓", "Help Me", self.show_help),
            ]

        tk.Frame(self.sidebar, height=18, bg=SIDEBAR_BG).pack()
        for icon, text, cmd in items:
            item_frame = tk.Frame(self.sidebar, bg=SIDEBAR_BG)
            item_frame.pack(fill="x", pady=6)
            icon_label = tk.Label(item_frame, text=icon,
                                  bg=SIDEBAR_BG, fg=TEXT, font=("Segoe UI", 16))
            icon_label.pack(side="left", padx=16)
            text_label = tk.Label(item_frame, text=text,
                                  bg=SIDEBAR_BG, fg=TEXT, font=("Segoe UI", 12))

            text_label.pack(side="left", padx=10)

            item_frame.bind("<Button-1>", lambda e, c=cmd: c())
            icon_label.bind("<Button-1>", lambda e, c=cmd: c())
            text_label.bind("<Button-1>", lambda e, c=cmd: c())
            self.sidebar_items.append((item_frame, icon_label, text_label))
        tk.Frame(self.sidebar, height=18, bg=SIDEBAR_BG).pack(side="bottom")

    # Auth UI
    def show_auth_menu(self):
        self.clear_content()
        self.build_sidebar_menu()
        card = tk.Frame(self.content, bg=CARD_BG)
        card.place(relx=0.5, rely=0.38, anchor="center", width=560, height=360)

        title = tk.Label(card, text="💸Smartone ChillFinance",
                         bg=CARD_BG, fg=ACCENT, font=("Segoe UI", 28, "bold"))
        title.pack(pady=(24, 6))
        subtitle = tk.Label(card, text="Aplikasi Nabung untuk Gen Z — Login atau Daftar",
                            bg=CARD_BG, fg=TEXT, font=("Segoe UI", 10))
        subtitle.pack(pady=(0, 18))

        btn_login = tk.Button(card, text="Login", bg=BTN_BG, fg=TEXT, activebackground=BTN_ACTIVE,
                              font=("Segoe UI", 11, "bold"), bd=0, padx=28, pady=8, command=self.show_login)
        btn_login.pack(pady=BUTTON_PADY)

        btn_register = tk.Button(card, text="Register", bg=BTN_BG, fg=TEXT, activebackground=BTN_ACTIVE,
                                 font=("Segoe UI", 11, "bold"), bd=0, padx=18, pady=8, command=self.show_register)
        btn_register.pack(pady=4)

        note = tk.Label(card, text="Desain modern • Placeholder non-intrusive • Pilih sumber saldo saat transaksi",
                        bg=CARD_BG, fg=PLACEHOLDER_FG, font=("Segoe UI", 9))
        note.pack(pady=(18, 6))

    def show_login(self):
        self.clear_content()
        self.build_sidebar_menu()
        card = tk.Frame(self.content, bg=CARD_BG)
        card.place(relx=0.5, rely=0.5, anchor="center", width=420, height=400)

        header = tk.Label(card, text="🔑 Login", bg=CARD_BG,
                          fg=ACCENT, font=("Segoe UI", 26, "bold"))
        header.pack(pady=(28, 6))

        form = tk.Frame(card, bg=CARD_BG)
        form.pack(padx=FORM_PADX, pady=FORM_PADY)

        uname = tk.Entry(form, width=36, bg=INPUT_BG, fg=TEXT,
                         relief="flat", insertbackground=TEXT)
        add_placeholder(uname, "Username")
        uname.grid(row=0, column=0, pady=FIELD_PADY,
                   padx=FORM_PADX, ipady=FIELD_IPADY)

        pw = tk.Entry(form, width=36, bg=INPUT_BG, fg=TEXT,
                      relief="flat", insertbackground=TEXT)
        add_placeholder(pw, "Password", is_password=True)
        pw.grid(row=1, column=0, pady=FIELD_PADY,
                padx=FORM_PADX, ipady=FIELD_IPADY)

        def do_login():
            u_raw = uname.get()
            p_raw = pw.get()
            u = "" if u_raw == getattr(
                uname, "placeholder", "") else u_raw.strip()
            p = "" if p_raw == getattr(pw, "placeholder", "") else p_raw
            if not u or not p:
                messagebox.showerror(
                    "Error", "Username dan password tidak boleh kosong.")
                return
            if u.lower() not in users or users[u.lower()]["password"] != p:
                messagebox.showerror("Error", "Username atau password salah.")
                return
            global current_user
            current_user = u.lower()
            messagebox.showinfo(
                "Sukses", f"Selamat datang, {users[current_user]['username']}!")
            self.show_main_menu()

        btn = tk.Button(card, text="Login", bg=ACCENT, fg="black", padx=14,
                        pady=8, bd=0, font=("Segoe UI", 11, "bold"), command=do_login)
        btn.pack(pady=BUTTON_PADY)

        back = tk.Button(card, text="← Kembali", bg=BTN_BG, fg=TEXT,
                         padx=10, pady=6, bd=0, command=self.show_auth_menu)
        back.pack(pady=6)

    def show_register(self):
        self.clear_content()
        self.build_sidebar_menu()
        card = tk.Frame(self.content, bg=CARD_BG)
        card.place(relx=0.5, rely=0.5, anchor="center", width=420, height=480)

        header = tk.Label(card, text="📝 Register", bg=CARD_BG,
                          fg=ACCENT, font=("Segoe UI", 26, "bold"))
        header.pack(pady=(20, 6))

        form = tk.Frame(card, bg=CARD_BG)
        form.pack(padx=FORM_PADX, pady=FORM_PADY)

        uname = tk.Entry(form, width=36, bg=INPUT_BG, fg=TEXT,
                         relief="flat", insertbackground=TEXT)
        add_placeholder(uname, "Username")
        uname.grid(row=0, column=0, pady=FIELD_PADY,
                   padx=FORM_PADX, ipady=FIELD_IPADY)

        pw = tk.Entry(form, width=36, bg=INPUT_BG, fg=TEXT,
                      relief="flat", insertbackground=TEXT)
        add_placeholder(pw, "Password", is_password=True)
        pw.grid(row=1, column=0, pady=FIELD_PADY,
                padx=FORM_PADX, ipady=FIELD_IPADY)

        pw2 = tk.Entry(form, width=36, bg=INPUT_BG, fg=TEXT,
                       relief="flat", insertbackground=TEXT)
        add_placeholder(pw2, "Konfirmasi Password", is_password=True)
        pw2.grid(row=2, column=0, pady=FIELD_PADY,
                 padx=FORM_PADX, ipady=FIELD_IPADY)

        def do_register():
            u_raw = uname.get()
            p_raw = pw.get()
            p2_raw = pw2.get()
            u = "" if u_raw == getattr(
                uname, "placeholder", "") else u_raw.strip()
            p = "" if p_raw == getattr(pw, "placeholder", "") else p_raw
            p2 = "" if p2_raw == getattr(pw2, "placeholder", "") else p2_raw

            if len(u) < 3 or len(u) > 32:
                messagebox.showerror("Error", "Username harus 3–32 karakter.")
                return
            if len(p) < 6:
                messagebox.showerror("Error", "Password minimal 6 karakter.")
                return
            if p != p2:
                messagebox.showerror(
                    "Error", "Password konfirmasi tidak cocok.")
                return
            if u.lower() in users:
                messagebox.showerror("Error", "Username sudah terdaftar.")
                return

            users[u.lower()] = {
                "username": u,
                "password": p,
                "saldo_utama": 0,
                "targets": {},
                "riwayat": [],
                "last_withdraw": None
            }
            messagebox.showinfo(
                "Sukses", "Akun berhasil dibuat. Silakan login.")
            self.show_login()

        btn = tk.Button(card, text="Daftar", bg=ACCENT, fg="black", padx=14,
                        pady=8, bd=0, font=("Segoe UI", 11, "bold"), command=do_register)
        btn.pack(pady=BUTTON_PADY)
        back = tk.Button(card, text="← Kembali", bg=BTN_BG, fg=TEXT,
                         padx=10, pady=6, bd=0, command=self.show_auth_menu)
        back.pack(pady=6)

    # Main dashboard
    def show_main_menu(self):
        if current_user is None:
            messagebox.showwarning("Login", "Silakan login terlebih dahulu.")
            self.show_auth_menu()
            return

        self.clear_content()
        self.build_sidebar_menu()

        u = users[current_user]
        header = tk.Label(self.content, text=f"👋 Halo, {u['username']}!", bg=BG, fg=ACCENT, font=(
            "Segoe UI", 30, "bold"))
        header.pack(pady=(32, 6))
        subtitle = tk.Label(self.content, text="Selamat datang di Dashboard Smartone ChillFinance — Pantau & atur keuanganmu",
                            bg=BG, fg=TEXT, font=("Segoe UI", 12))
        subtitle.pack(pady=(0, 12))

        row = tk.Frame(self.content, bg=BG)
        row.pack(pady=12, padx=16, fill="x")

        card1 = tk.Frame(row, bg=CARD_BG, bd=0, padx=16, pady=12)
        card1.pack(side="left", padx=8, ipadx=12, fill="x", expand=True)
        tk.Label(card1, text="🏦 Saldo Utama", bg=CARD_BG,
                 fg=PLACEHOLDER_FG, font=("Segoe UI", 10)).pack(anchor="w")
        tk.Label(card1, text=f"Rp {format_rp_with_cents(u['saldo_utama'])}", bg=CARD_BG, fg=TEXT, font=(
            "Segoe UI", 16, "bold")).pack(anchor="w", pady=(6, 0))
        
        

        card2 = tk.Frame(row, bg=CARD_BG, bd=0, padx=16, pady=12)
        card2.pack(side="left", padx=8, ipadx=12, fill="x", expand=True)
        tk.Label(card2, text="🎯 Target Aktif", bg=CARD_BG,
                 fg=PLACEHOLDER_FG, font=("Segoe UI", 10)).pack(anchor="w")
        active_targets = [t for t in u["targets"].values() if t.get(
            "status", "aktif") == "aktif"]
        if active_targets:
            t0 = active_targets[0]
            pct = int((t0["saldo"] / t0["target"])
                      * 100) if t0["target"] else 0
            tk.Label(card2, text=f"{pct}% tercapai dari target teratas", bg=CARD_BG, fg=TEXT, font=(
                "Segoe UI", 14, "bold")).pack(anchor="w", pady=(6, 0))
        else:
            tk.Label(card2, text="Belum ada target", bg=CARD_BG, fg=TEXT, font=(
                "Segoe UI", 14, "bold")).pack(anchor="w", pady=(6, 0))

        # === Card Daftar Saldo Target (ditampilkan vertikal, per-target) ===
        targets_frame = tk.Frame(self.content, bg=BG)
        targets_frame.pack(pady=6, padx=16, fill="x")

        if u["targets"]:
            for name, t in u["targets"].items():
                card_t = tk.Frame(targets_frame, bg=CARD_BG, bd=0, padx=16, pady=12)
                card_t.pack(fill="x", pady=6)

                tk.Label(card_t, text=f"🎯 {name}",
                        bg=CARD_BG, fg=PLACEHOLDER_FG,
                        font=("Segoe UI", 10)).pack(anchor="w")

                tk.Label(card_t, text=f"Rp {format_rp_with_cents(t['saldo'])}",
                        bg=CARD_BG, fg=TEXT,
                        font=("Segoe UI", 14, "bold")).pack(anchor="w", pady=(6,0))
        else:
            empty = tk.Frame(targets_frame, bg=CARD_BG, padx=16, pady=12)
            empty.pack(fill="x", pady=6)
            tk.Label(empty, text="Belum ada target.",
                    bg=CARD_BG, fg=PLACEHOLDER_FG,
                    font=("Segoe UI", 11)).pack(anchor="w")




    def _format_nominal_entry(self, event):
        entry = event.widget
        current_text = entry.get()
        if current_text == getattr(entry, "placeholder", ""):
            return
        cursor_idx = entry.index(tk.INSERT)
        digits_before_cursor = 0
        for char in current_text[:cursor_idx]:
            if char.isdigit():
                digits_before_cursor += 1
        val = parse_digits(current_text)
        if val == 0:
            if current_text:
                entry.delete(0, tk.END)
            return
        if val > self.MAX_NOMINAL:
            val = self.MAX_NOMINAL
            val = parse_digits(str(val))
        formatted = f"{val:,}".replace(",", ".")
        entry.delete(0, tk.END)
        entry.insert(0, formatted)
        new_cursor_idx = 0
        digits_seen = 0
        for i, char in enumerate(formatted):
            if char.isdigit():
                digits_seen += 1
            if digits_seen == digits_before_cursor:
                new_cursor_idx = i + 1
                break
        if digits_before_cursor == 0:
            new_cursor_idx = 0
        elif new_cursor_idx == 0:
            new_cursor_idx = tk.END
        entry.icursor(new_cursor_idx)

    # Nabung
    def show_nabung(self):
        if current_user is None:
            messagebox.showwarning("Login", "Silakan login terlebih dahulu.")
            return
        self.clear_content()
        self.build_sidebar_menu()
        header = tk.Label(self.content, text="💰 Nabung", bg=BG,
                          fg=ACCENT, font=("Segoe UI", 26, "bold"))
        header.pack(pady=(20, 8))
        card = tk.Frame(self.content, bg=CARD_BG, padx=18, pady=16)
        card.pack(padx=18, pady=12)
        tk.Label(card, text="Sumber Dana", bg=CARD_BG, fg=PLACEHOLDER_FG,
                 font=("Segoe UI", 10)).pack(anchor="w", pady=(8, 2))
        sumber_lvl1 = tk.StringVar(value="utama")
        ttk.Radiobutton(card, text="Saldo Utama", value="utama",
                        variable=sumber_lvl1).pack(anchor="w", pady=RADIO_PADY)
        ttk.Radiobutton(card, text="Saldo Target", value="target",
                        variable=sumber_lvl1).pack(anchor="w", pady=RADIO_PADY)
        target_box_frame = tk.Frame(card, bg=CARD_BG)
        target_box_frame.pack(fill="x", pady=0)
        target_var = tk.StringVar()
        target_box = ttk.Combobox(
            target_box_frame, textvariable=target_var, state="readonly", width=32)

        def update_target_state(*_):
            if sumber_lvl1.get() == "target":
                tnames = list(users[current_user]["targets"].keys())
                target_box["values"] = tnames
                if tnames:
                    target_box.current(0)
                target_box.pack(pady=FIELD_PADY)
            else:
                target_box.set("")
                target_box.pack_forget()
        sumber_lvl1.trace_add("write", update_target_state)
        tk.Label(card, text="Nominal", bg=CARD_BG, fg=PLACEHOLDER_FG,
                 font=("Segoe UI", 10)).pack(anchor="w", pady=(8, 0))
        nom = tk.Entry(card, width=36, bg=INPUT_BG, fg=TEXT,
                       relief="flat", insertbackground=TEXT)
        add_placeholder(nom, "Masukkan nominal...")
        nom.pack(pady=FIELD_PADY, ipady=FIELD_IPADY, padx=FORM_PADX)
        tk.Label(card, text="Catatan (opsional)", bg=CARD_BG,
                 fg=PLACEHOLDER_FG, font=("Segoe UI", 10)).pack(anchor="w")
        cat = tk.Entry(card, width=36, bg=INPUT_BG, fg=TEXT,
                       relief="flat", insertbackground=TEXT)
        add_placeholder(cat, "Catatan (opsional)")
        cat.pack(pady=FIELD_PADY, ipady=FIELD_IPADY, padx=FORM_PADX)
        nom.bind("<KeyRelease>", self._format_nominal_entry)

        # --- REVISI LOGIKA NABUNG (STRICT/TOLAK) DIMULAI DI SINI ---
        def do_simpan():
            # 1. Validasi input
            raw = nom.get()
            if raw == getattr(nom, "placeholder", "") or not any(ch.isdigit() for ch in raw):
                messagebox.showerror("Error", "Nominal tidak boleh kosong.")
                return
            jumlah = parse_digits(raw)
            if jumlah <= 0:
                messagebox.showerror("Error", "Nominal tidak valid.")
                return
            if jumlah > self.MAX_NOMINAL:
                jumlah = self.MAX_NOMINAL

            note = cat.get()
            if note == getattr(cat, "placeholder", ""):
                note = "-"

            sumber1 = sumber_lvl1.get()
            u = users[current_user]
            now = datetime.now().strftime("%Y-%m-%d %H:%M")

            # 2. Logika Saldo Utama (Normal)
            if sumber1 == "utama":
                u["saldo_utama"] += jumlah
                u["riwayat"].append([now, "nabung", jumlah, note])
                messagebox.showinfo("Sukses", "Transaksi nabung berhasil.")
                self.show_main_menu()  # <-- Refresh jika sukses

            # 3. Logika Saldo Target (STRICT/TOLAK)
            else:
                tname = target_var.get()
                if not tname:
                    messagebox.showerror(
                        "Error", "Pilih target terlebih dahulu.")
                    return
                if tname not in u["targets"]:
                    messagebox.showerror("Error", "Target tidak ditemukan.")
                    return

                t = u["targets"][tname]

                # 3a. Cek jika target sudah selesai
                if t.get("status", "aktif") == "selesai":
                    messagebox.showwarning(
                        "Gagal", f"Target '{tname}' sudah selesai. Anda tidak bisa menabung ke target ini lagi.")
                    return

                saldo_sebelum = t["saldo"]
                target_goal = t["target"]
                saldo_baru_potensial = saldo_sebelum + jumlah

                # 3b. Skenario: Menabung MELEBIHI target (REJECT)
                if saldo_baru_potensial > target_goal:
                    sisa_dibutuhkan = target_goal - saldo_sebelum
                    messagebox.showerror("Gagal",
                                         f"Nominal tabungan (Rp {format_rp_no_dec(jumlah)}) terlalu besar.\n\n"
                                         f"Target '{tname}' hanya membutuhkan Rp {format_rp_no_dec(sisa_dibutuhkan)} lagi.\n\n"
                                         "Transaksi dibatalkan. Silakan masukkan nominal yang pas atau lebih kecil.")
                    return  # <-- Batalkan transaksi, jangan refresh

                # 3c. Skenario: Menabung PAS atau KURANG dari target (ACCEPT)
                else:
                    t["saldo"] = saldo_baru_potensial
                    t["riwayat"].append([now, "nabung", jumlah, note])

                    # Cek apakah PAS tercapai
                    if t["saldo"] == target_goal:
                        t["status"] = "selesai"
                        messagebox.showinfo("🎉", f"Target '{tname}' tercapai!")
                    else:
                        messagebox.showinfo(
                            "Sukses", "Transaksi nabung berhasil.")

                    self.show_main_menu()  # <-- Refresh jika sukses

        # --- REVISI LOGIKA NABUNG SELESAI ---

        tk.Button(card, text="Simpan", bg=ACCENT, fg="black", bd=0,
                  padx=12, pady=8, command=do_simpan).pack(pady=BUTTON_PADY)
        tk.Button(self.content, text="← Kembali", bg=BTN_BG, fg=TEXT,
                  bd=0, padx=10, pady=6, command=self.show_main_menu).pack(pady=6)

    # Pengeluaran
    def show_pengeluaran(self):
        if current_user is None:
            messagebox.showwarning("Login", "Silakan login terlebih dahulu.")
            return
        self.clear_content()
        self.build_sidebar_menu()
        header = tk.Label(self.content, text="🧾 Pengeluaran",
                          bg=BG, fg=ACCENT, font=("Segoe UI", 26, "bold"))
        header.pack(pady=(20, 8))
        card = tk.Frame(self.content, bg=CARD_BG, padx=18, pady=16)
        card.pack(padx=18, pady=12)
        tk.Label(card, text="Sumber Dana", bg=CARD_BG,
                 fg=PLACEHOLDER_FG, font=("Segoe UI", 10)).pack(anchor="w")
        sumber = tk.StringVar(value="utama")
        ttk.Radiobutton(card, text="Saldo Utama", value="utama",
                        variable=sumber).pack(anchor="w", pady=RADIO_PADY)
        ttk.Radiobutton(card, text="Saldo Target", value="target",
                        variable=sumber).pack(anchor="w", pady=RADIO_PADY)
        target_frame = tk.Frame(card, bg=CARD_BG)
        target_frame.pack(fill="x", pady=0)
        target_var = tk.StringVar()
        target_box = ttk.Combobox(
            target_frame, textvariable=target_var, state="readonly", width=32)

        def update_target_box(*_):
            if sumber.get() == "target":
                tnames = list(users[current_user]["targets"].keys())
                target_box["values"] = tnames
                if tnames:
                    target_box.current(0)
                target_box.pack(pady=FIELD_PADY)
            else:
                target_box.set("")
                target_box.pack_forget()
        sumber.trace_add("write", update_target_box)
        tk.Label(card, text="Nominal", bg=CARD_BG, fg=PLACEHOLDER_FG,
                 font=("Segoe UI", 10)).pack(anchor="w")
        nom = tk.Entry(card, width=36, bg=INPUT_BG, fg=TEXT,
                       relief="flat", insertbackground=TEXT)
        add_placeholder(nom, "Masukkan nominal...")
        nom.pack(pady=FIELD_PADY, ipady=FIELD_IPADY, padx=FORM_PADX)
        tk.Label(card, text="Catatan (opsional)", bg=CARD_BG,
                 fg=PLACEHOLDER_FG, font=("Segoe UI", 10)).pack(anchor="w")
        cat = tk.Entry(card, width=36, bg=INPUT_BG, fg=TEXT,
                       relief="flat", insertbackground=TEXT)
        add_placeholder(cat, "Catatan (opsional)")
        cat.pack(pady=FIELD_PADY, ipady=FIELD_IPADY, padx=FORM_PADX)
        nom.bind("<KeyRelease>", self._format_nominal_entry)

        def do_keluar():
            # 1. Validasi nominal
            raw = nom.get()
            if raw == getattr(nom, "placeholder", "") or not any(ch.isdigit() for ch in raw):
                messagebox.showerror("Error", "Nominal tidak boleh kosong.")
                return
            jumlah = parse_digits(raw)
            if jumlah <= 0:
                messagebox.showerror("Error", "Nominal tidak valid.")
                return

            # 2. Ambil catatan
            note = cat.get()
            if note == getattr(cat, "placeholder", ""):
                note = "-"

            # 3. Ambil data user and waktu (butuh object datetime dan string)
            u = users[current_user]
            now = datetime.now()
            now_str = now.strftime("%Y-%m-%d %H:%M")

            # 4. Logika bercabang: Saldo Utama vs Saldo Target
            if sumber.get() == "utama":
                # --- LOGIKA SALDO UTAMA (TETAP SAMA) ---
                if u["saldo_utama"] < jumlah:
                    messagebox.showerror("Error", "Saldo Utama tidak cukup.")
                    return
                u["saldo_utama"] -= jumlah
                u["riwayat"].append([now_str, "keluar", jumlah, note])
                messagebox.showinfo("Sukses", "Pengeluaran tercatat.")
                self.show_main_menu()
            else:
                # --- LOGIKA SALDO TARGET (BARU) ---
                tname = target_var.get()
                if not tname:
                    messagebox.showerror(
                        "Error", "Pilih target untuk pengeluaran.")
                    return

                t = u["targets"].get(tname)
                if not t:
                    messagebox.showerror("Error", "Target tidak ditemukan.")
                    return

                # --- 4a. Cek Aturan Waktu (Rule 2) ---
                last_withdraw_date_obj = t.get(
                    "last_target_withdraw")  # Ini adalah object date
                if last_withdraw_date_obj:
                    days_since_last_withdraw = (
                        now.date() - last_withdraw_date_obj).days
                    if days_since_last_withdraw < self.WITHDRAW_LOCK_DAYS:
                        days_remaining = self.WITHDRAW_LOCK_DAYS - days_since_last_withdraw
                        messagebox.showwarning(
                            "Gagal", f"Anda baru bisa mengambil dari target '{tname}' lagi dalam {days_remaining} hari.")
                        return

                # --- 4b. Cek Aturan Jumlah (Rule 1) ---

                # Cek dasar apakah saldo cukup
                if t["saldo"] < jumlah:
                    messagebox.showerror(
                        "Error", f"Saldo target '{tname}' tidak cukup.")
                    return

                max_withdraw_pct = 0.30
                max_withdraw_allowed = t["saldo"] * max_withdraw_pct

                # Skenario 1: Jumlah <= 30% (Transaksi normal)
                if jumlah <= max_withdraw_allowed:
                    t["saldo"] -= jumlah
                    t["riwayat"].append([now_str, "keluar", jumlah, note])
                    t["last_target_withdraw"] = now.date()  # <-- ATUR TIMESTAMP
                    messagebox.showinfo("Sukses", "Pengeluaran tercatat.")
                    self.show_main_menu()

                # Skenario 2: Jumlah > 30% (Tampilkan pop-up)
                else:
                    max_withdraw_int = int(max_withdraw_allowed)
                    max_withdraw_rp = format_rp_no_dec(max_withdraw_int)

                    # Pastikan 30% itu valid (bukan 0)
                    if max_withdraw_int <= 0:
                        messagebox.showerror(
                            "Error", f"Saldo target (Rp {format_rp_no_dec(t['saldo'])}) terlalu kecil untuk ditarik 30%. Transaksi dibatalkan.")
                        return

                    msg = f"Anda mencoba mengambil Rp {format_rp_no_dec(jumlah)}.\n\n" \
                        f"Anda hanya bisa mengambil maksimal 30% dari saldo target saat ini (Rp {format_rp_no_dec(t['saldo'])}), yaitu sebesar Rp {max_withdraw_rp}.\n\n" \
                        f"Apakah Anda ingin mengambil Rp {max_withdraw_rp}?"

                    if messagebox.askyesno("Konfirmasi Pengambilan 30%", msg):
                        # User setuju ambil 30%
                        t["saldo"] -= max_withdraw_int
                        note_final = f"Pengambilan 30% (dari {note})"
                        t["riwayat"].append(
                            [now_str, "keluar", max_withdraw_int, note_final])
                        # <-- ATUR TIMESTAMP
                        t["last_target_withdraw"] = now.date()
                        messagebox.showinfo(
                            "Sukses", f"Pengeluaran Rp {max_withdraw_rp} tercatat.")
                        self.show_main_menu()
                    else:
                        # User menolak
                        messagebox.showinfo("Batal", "Transaksi dibatalkan.")
                        return

        tk.Button(card, text="Bayar / Kurangi", bg=ACCENT, fg="black",
                  bd=0, padx=12, pady=8, command=do_keluar).pack(pady=BUTTON_PADY)
        tk.Button(self.content, text="← Kembali", bg=BTN_BG, fg=TEXT,
                  bd=0, padx=10, pady=6, command=self.show_main_menu).pack(pady=6)

    # Target menu
    def show_target_menu(self):
        if current_user is None:
            messagebox.showwarning("Login", "Silakan login dahulu.")
            return
        self.clear_content()
        self.build_sidebar_menu()
        header = tk.Label(self.content, text="🎯 Kelola Target",
                          bg=BG, fg=ACCENT, font=("Segoe UI", 26, "bold"))
        header.pack(pady=(20, 8))
        frame = tk.Frame(self.content, bg=BG)
        frame.pack(padx=16, pady=12, fill="both", expand=True)
        left = tk.Frame(frame, bg=BG)
        left.pack(side="left", fill="both", expand=True, padx=(0, 8))
        tk.Label(left, text="Daftar Target", bg=BG, fg=PLACEHOLDER_FG,
                 font=("Segoe UI", 11)).pack(anchor="w")
        lb = tk.Listbox(left, height=14)
        lb.pack(fill="both", expand=True, pady=LISTBOX_PADY, padx=6)
        for name, t in users[current_user]["targets"].items():
            lb.insert(
                tk.END, f"{name} — Rp {format_rp_with_cents(t['saldo'])} / Rp {format_rp_with_cents(t['target'])} ({t.get('status', 'aktif')})")
        right = tk.Frame(frame, bg=BG)
        right.pack(side="left", fill="y", padx=(8, 0))
        tk.Label(right, text="Tambah Target", bg=BG, fg=PLACEHOLDER_FG,
                 font=("Segoe UI", 11)).pack(anchor="w")
        name_e = tk.Entry(right, width=30, bg=INPUT_BG, fg=TEXT,
                          relief="flat", insertbackground=TEXT)
        add_placeholder(name_e, "Nama Target")
        name_e.pack(pady=FIELD_PADY, ipady=FIELD_IPADY, padx=FORM_PADX)
        amt_e = tk.Entry(right, width=30, bg=INPUT_BG, fg=TEXT,
                         relief="flat", insertbackground=TEXT)
        add_placeholder(amt_e, "Nominal Target")
        amt_e.pack(pady=FIELD_PADY, ipady=FIELD_IPADY, padx=FORM_PADX)
        amt_e.bind("<KeyRelease>", self._format_nominal_entry)

        def add_target_action():
            rawn = name_e.get()
            rawm = amt_e.get()
            if rawn == getattr(name_e, "placeholder", ""):
                messagebox.showerror(
                    "Error", "Nama target tidak boleh kosong.")
                return
            n = rawn.strip()
            if len(n) == 0:
                messagebox.showerror(
                    "Error", "Nama target tidak boleh spasi kosong.")
                return
            existing = users[current_user]["targets"]
            if any(k.lower() == n.lower() for k in existing.keys()):
                messagebox.showerror("Error", "Nama target sudah terdaftar.")
                return
            if rawm == getattr(amt_e, "placeholder", "") or not any(ch.isdigit() for ch in rawm):
                messagebox.showerror(
                    "Error", "Nominal target tidak boleh kosong.")
                return
            val = parse_digits(rawm)
            if val <= 0:
                messagebox.showerror(
                    "Error", "Nominal target harus lebih dari 0.")
                return
            if val > self.MAX_NOMINAL:
                val = self.MAX_NOMINAL

            users[current_user]["targets"][n] = {
                "target": val,
                "saldo": 0,
                "status": "aktif",
                "riwayat": [],
                "deskripsi": "-",
                "last_target_withdraw": None  # <-- TAMBAHAN UNTUK ATURAN WAKTU
            }

            messagebox.showinfo(
                "Sukses", f"Target '{n}' berhasil ditambahkan!")
            self.show_target_menu()
        tk.Button(right, text="Tambah", bg=ACCENT, fg="black", bd=0,
                  padx=10, pady=6, command=add_target_action).pack(pady=8)

        def del_action():
            try:
                sel = lb.get(lb.curselection())
            except:
                messagebox.showerror("Error", "Pilih target untuk dihapus.")
                return
            name = sel.split(" — ")[0]
            if messagebox.askyesno("Konfirmasi", f"Yakin hapus target '{name}'?"):
                users[current_user]["targets"].pop(name, None)
                messagebox.showinfo("Sukses", "Target dihapus.")
                self.show_target_menu()
        tk.Button(right, text="Hapus Terpilih", bg=BTN_BG, fg=TEXT,
                  bd=0, padx=10, pady=6, command=del_action).pack(pady=8)
        tk.Button(self.content, text="← Kembali", bg=BTN_BG, fg=TEXT,
                  bd=0, padx=10, pady=6, command=self.show_main_menu).pack(pady=8)

    def show_target_add(self):
        self.show_target_menu()

    def show_target_list(self):
        self.show_target_menu()

    def show_target_detail(self, tname):
        if current_user is None:
            messagebox.showwarning("Login", "Silakan login dahulu.")
            return
        self.clear_content()
        self.build_sidebar_menu()
        u = users[current_user]
        if tname not in u["targets"]:
            messagebox.showerror("Error", "Target tidak ditemukan.")
            return
        t = u["targets"][tname]
        header = tk.Label(self.content, text=f"🎯 Detail Target: {tname}", bg=BG, fg=ACCENT, font=(
            "Segoe UI", 26, "bold"))
        header.pack(pady=(20, 8))
        card = tk.Frame(self.content, bg=CARD_BG, padx=18, pady=16)
        card.pack(padx=18, pady=12)

        # Tampilkan sisa waktu lock jika ada
        lock_info = ""
        last_withdraw = t.get("last_target_withdraw")
        if last_withdraw:
            days_passed = (datetime.now().date() - last_withdraw).days
            if days_passed < self.WITHDRAW_LOCK_DAYS:
                days_left = self.WITHDRAW_LOCK_DAYS - days_passed
                lock_info = f"\n(Terkunci untuk penarikan sisa {days_left} hari)"

        info = (f"Target Total : Rp {format_rp_with_cents(t['target'])}\n"
                f"Pencapaian   : Rp {format_rp_with_cents(t['saldo'])}\n"
                f"Status       : {t['status']}{lock_info}\n\n"
                f"Deskripsi:\n{t.get('deskripsi', '-')}")

        tk.Label(card, text=info, bg=CARD_BG, fg=TEXT,
                 font=("Segoe UI", 11)).pack(anchor="w")
        tk.Label(card, text="\nRiwayat:", bg=CARD_BG, fg=ACCENT,
                 font=("Segoe UI", 12, "bold")).pack(anchor="w")
        if not t["riwayat"]:
            tk.Label(card, text="Belum ada transaksi target.", bg=CARD_BG,
                     fg=PLACEHOLDER_FG, font=("Segoe UI", 10)).pack(anchor="w")
        else:
            for r in t["riwayat"]:
                tk.Label(card, text=f"{r[0]} — {r[1]} Rp {format_rp_no_dec(r[2])} — {r[3]}",
                         bg=CARD_BG, fg=TEXT, font=("Segoe UI", 10)).pack(anchor="w")
        tk.Button(self.content, text="← Kembali", bg=BTN_BG, fg=TEXT, bd=0,
                  padx=10, pady=6, command=lambda: self.show_target_list()).pack(pady=8)

    # Riwayat
    def show_riwayat(self):
        if current_user is None:
            messagebox.showwarning("Login", "Silakan login dahulu.")
            return
        self.clear_content()
        self.build_sidebar_menu()
        header = tk.Label(self.content, text="📜 Riwayat", bg=BG,
                          fg=ACCENT, font=("Segoe UI", 26, "bold"))
        header.pack(pady=(20, 8))
        u = users[current_user]
        nb = ttk.Notebook(self.content)
        nb.pack(expand=True, fill="both", padx=16, pady=16)
        tab1 = tk.Frame(nb, bg=BG)
        tab2 = tk.Frame(nb, bg=BG)
        nb.add(tab1, text="Saldo Utama")
        nb.add(tab2, text="Saldo Target")
        if not u["riwayat"]:
            tk.Label(tab1, text="Belum ada riwayat.", bg=BG,
                     fg=TEXT, font=("Segoe UI", 10)).pack(pady=8)
        else:
            # Tampilkan riwayat utama dari yang terbaru
            for r in reversed(u["riwayat"]):
                tk.Label(tab1, text=f"{r[0]} — {r[1]} Rp {format_rp_no_dec(r[2])} — {r[3]}", bg=BG, fg=TEXT, font=(
                    "Segoe UI", 10)).pack(anchor="w", pady=2)
        if not u["targets"]:
            tk.Label(tab2, text="Belum ada target.",
                     bg=BG, fg=PLACEHOLDER_FG).pack(pady=8)
        else:
            for tname, t in u["targets"].items():
                # Gunakan tname dari perulangan, bukan t.get('nama','-')
                tk.Label(tab2, text=f"\n🎯 {tname}", bg=BG,
                         fg=ACCENT, font=("Segoe UI", 11, "bold")).pack(anchor="w")
                if not t["riwayat"]:
                    tk.Label(tab2, text="  (Belum ada transaksi target.)",
                             bg=BG, fg=PLACEHOLDER_FG).pack(anchor="w")
                else:
                    # Tampilkan riwayat target dari yang terbaru
                    for r in reversed(t["riwayat"]):
                        tk.Label(tab2, text=f"  {r[0]} — {r[1]} Rp {format_rp_no_dec(r[2])} — {r[3]}", bg=BG, fg=TEXT, font=(
                            "Segoe UI", 10)).pack(anchor="w", pady=1)
        tk.Button(self.content, text="← Kembali", bg=BTN_BG, fg=TEXT,
                  bd=0, padx=10, pady=6, command=self.show_main_menu).pack(pady=6)

    # Analisis
    def show_analisis(self):
        if current_user is None:
            messagebox.showwarning("Login", "Silakan login dahulu.")
            return
        self.clear_content()
        self.build_sidebar_menu()
        header = tk.Label(self.content, text="📈 Analisis Keuangan",
                          bg=BG, fg=ACCENT, font=("Segoe UI", 26, "bold"))
        header.pack(pady=(20, 8))
        u = users[current_user]
        total_nabung = sum(r[2] for r in u["riwayat"] if r[1] == "nabung")
        total_keluar = sum(r[2] for r in u["riwayat"] if r[1] == "keluar")
        for t in u["targets"].values():
            total_nabung += sum(r[2] for r in t["riwayat"] if r[1] == "nabung")
            total_keluar += sum(r[2] for r in t["riwayat"] if r[1] == "keluar")
        ratio = (total_keluar / total_nabung) * 100 if total_nabung else 0
        if ratio < 30:
            status = "Dompet Sehat 😎"
        elif ratio <= 60:
            status = "Keuangan Stabil 🙂"
        else:
            status = "Boros Banget 😭"
        card = tk.Frame(self.content, bg=CARD_BG, padx=18, pady=16)
        card.pack(padx=18, pady=12)
        tk.Label(card, text="Ringkasan Keuangan", bg=CARD_BG,
                 fg=ACCENT, font=("Segoe UI", 16, "bold")).pack(anchor="w")
        tk.Label(card, text=f"Total Nabung        : Rp {format_rp_with_cents(total_nabung)}", bg=CARD_BG, fg=TEXT, font=(
            "Segoe UI", 12)).pack(anchor="w", pady=(8, 0))
        tk.Label(card, text=f"Total Pengeluaran   : Rp {format_rp_with_cents(total_keluar)}", bg=CARD_BG, fg=TEXT, font=(
            "Segoe UI", 12)).pack(anchor="w")
        tk.Label(card, text=f"Rasio Pengeluaran   : {ratio:.2f}%", bg=CARD_BG, fg=TEXT, font=(
            "Segoe UI", 12)).pack(anchor="w")
        tk.Label(card, text=f"Status              : {status}", bg=CARD_BG, fg=TEXT, font=(
            "Segoe UI", 12)).pack(anchor="w", pady=(0, 8))
        tk.Button(self.content, text="← Kembali", bg=BTN_BG, fg=TEXT,
                  bd=0, padx=10, pady=6, command=self.show_main_menu).pack(pady=8)

    # Backup
    def backup(self):
        if current_user is None:
            messagebox.showwarning("Login", "Silakan login dahulu.")
            return
        u = users[current_user]
        default_name = f"backup_{u['username']}.csv"
        path = filedialog.asksaveasfilename(defaultextension=".csv", initialfile=default_name, filetypes=[
                                            ("CSV files", "*.csv"), ("All files", "*.*")])
        if not path:
            return
        try:
            with open(path, "w", newline="", encoding="utf-8") as f:
                w = csv.writer(f)
                w.writerow(["Tanggal", "Tipe", "Jumlah", "Catatan", "Sumber"])
                for row in u["riwayat"]:
                    w.writerow([row[0], row[1], row[2], row[3], "utama"])
                for tname, tdata in u["targets"].items():
                    for row in tdata["riwayat"]:
                        w.writerow([row[0], row[1], row[2],
                                   row[3], f"target:{tname}"])
            messagebox.showinfo("Backup", f"Data tersimpan ke {path}")
        except Exception as ex:
            messagebox.showerror("Error", f"Gagal menyimpan backup: {ex}")

    # Help Me (no Pillow)
    def show_help(self):
        self.clear_content()
        self.build_sidebar_menu()

        header = tk.Label(self.content, text="❓ Help Me", bg=BG,
                          fg=ACCENT, font=("Segoe UI", 28, "bold"))
        header.pack(pady=(20, 8))

        main = tk.Frame(self.content, bg=BG)
        main.pack(padx=16, pady=12, fill="both", expand=True)

        left = tk.Frame(main, bg=BG)
        left.pack(side="left", padx=20)

        # Load PNG via tk.PhotoImage (supports PNG)
        if os.path.exists(HELP_COVER_PATH):
            try:
                self.help_cover_img = tk.PhotoImage(file=HELP_COVER_PATH)
                lbl = tk.Label(left, image=self.help_cover_img, bg=BG)
                lbl.pack()
            except Exception as e:
                tk.Label(left, text="[Gagal memuat gambar sampul]", bg=BG, fg=TEXT, font=(
                    "Segoe UI", 11)).pack(pady=6)
                tk.Label(left, text=str(e), bg=BG, fg=ACCENT,
                         font=("Segoe UI", 10)).pack()
                tk.Label(left, text=HELP_COVER_PATH, bg=BG,
                         fg=ACCENT, font=("Segoe UI", 10)).pack()
        else:
            tk.Label(left, text="[Gambar sampul tidak ditemukan]\nPastikan file:",
                     bg=BG, fg=TEXT, font=("Segoe UI", 11)).pack(pady=6)
            tk.Label(left, text=HELP_COVER_PATH, bg=BG,
                     fg=ACCENT, font=("Segoe UI", 10)).pack()

        right = tk.Frame(main, bg=CARD_BG, padx=20, pady=20)
        right.pack(side="right", fill="y")

        tk.Label(right, text=HELP_INFO_TEXT["title"], bg=CARD_BG, fg=ACCENT, font=(
            "Segoe UI", 18, "bold")).pack(anchor="w")
        tk.Label(right, text=f"Versi: {HELP_INFO_TEXT['version']}", bg=CARD_BG, fg=TEXT, font=(
            "Segoe UI", 11)).pack(anchor="w", pady=(6, 0))
        tk.Label(right, text=f"Rilis: {HELP_INFO_TEXT['release_date']}", bg=CARD_BG, fg=TEXT, font=(
            "Segoe UI", 11)).pack(anchor="w", pady=(2, 10))
        tk.Label(right, text=HELP_INFO_TEXT["short"], wraplength=360, justify="left", bg=CARD_BG, fg=TEXT, font=(
            "Segoe UI", 10)).pack(anchor="w")
        tk.Label(right, text="\nCatatan:", bg=CARD_BG, fg=ACCENT,
                 font=("Segoe UI", 12, "bold")).pack(anchor="w")
        tk.Label(right, text=HELP_INFO_TEXT["notes"], wraplength=360, justify="left", bg=CARD_BG, fg=PLACEHOLDER_FG, font=(
            "Segoe UI", 10)).pack(anchor="w", pady=(0, 20))

        tk.Button(right, text="📄 Buka Panduan (GDocs)", bg=ACCENT, fg="black", bd=0,
                  padx=14, pady=8, command=lambda: webbrowser.open(HELP_DOC_URL)).pack(anchor="w")
        tk.Button(self.content, text="← Kembali", bg=BTN_BG, fg=TEXT,
                  bd=0, padx=10, pady=6, command=self._help_back).pack(pady=12)

    def _help_back(self):
        if current_user:
            self.show_main_menu()
        else:
            self.show_auth_menu()

    # Logout
    def logout(self):
        global current_user
        if current_user is None:
            self.show_auth_menu()
            return
        if messagebox.askyesno("Logout", "Yakin ingin logout?"):
            current_user = None
        
            self.show_auth_menu()


# ---------------- MAIN ----------------
if __name__ == "__main__":
    root = tk.Tk()
    app = ChillFinanceGUI(root)
    root.mainloop()
