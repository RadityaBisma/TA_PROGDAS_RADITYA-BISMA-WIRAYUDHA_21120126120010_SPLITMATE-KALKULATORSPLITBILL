import tkinter as tk
from tkinter import ttk, messagebox
from PIL import Image, ImageTk

from config import FOTO_BACKGROUND, NAVY, NAVY_SOFT, CREAM, CREAM_INPUT, CORAL, MUTED
from utils import format_rupiah
from models import (
    Peserta,
    PengeluaranRata,
    PengeluaranKhusus,
    PengeluaranNominal,
    StackTransaksi,
)
from settlement import hitung_laporan_settlement

PLACEHOLDER_RP = "Masukkan dalam Rp"


class SplitMateApp:
    def __init__(self, root):
        self.root = root
        self.root.title("SplitMate")
        self.root.geometry("950x680")
        self.root.configure(bg=CREAM)

        self.daftar_peserta = []
        self.riwayat_stack = StackTransaksi()
        self.checkbox_vars = {}
        self.nominal_entries = {}
        self.bg_photo = None

        self._atur_style_ttk()
        self._bangun_gui()

    def _atur_style_ttk(self):
        style = ttk.Style()
        style.theme_use("clam")
        style.configure(
            "Treeview",
            background=CREAM_INPUT,
            foreground=NAVY,
            fieldbackground=CREAM_INPUT,
            rowheight=26,
            font=("Segoe UI", 9),
        )
        style.configure(
            "Treeview.Heading",
            background=NAVY,
            foreground=CREAM,
            font=("Segoe UI", 9, "bold"),
            relief="flat",
        )
        style.map("Treeview", background=[("selected", CORAL)], foreground=[("selected", "white")])

    def _pasang_format_rupiah(self, entry):
        self._set_placeholder_rupiah(entry)
        entry.bind("<FocusIn>", self._on_focus_in_rupiah)
        entry.bind("<FocusOut>", self._on_focus_out_rupiah)
        entry.bind("<KeyRelease>", self._on_ketik_rupiah)

    def _set_placeholder_rupiah(self, entry):
        entry.delete(0, tk.END)
        entry.insert(0, PLACEHOLDER_RP)
        entry.config(fg=MUTED)
        entry._is_placeholder = True

    def _on_focus_in_rupiah(self, event):
        widget = event.widget
        if getattr(widget, "_is_placeholder", False):
            widget.delete(0, tk.END)
            widget.config(fg=NAVY)
            widget._is_placeholder = False

    def _on_focus_out_rupiah(self, event):
        widget = event.widget
        angka_str = "".join(filter(str.isdigit, widget.get()))
        if not angka_str:
            self._set_placeholder_rupiah(widget)

    def _on_ketik_rupiah(self, event):
        if event.keysym in ("Left", "Right", "Up", "Down", "Tab", "Shift_L", "Shift_R", "Control_L", "Control_R"):
            return
        widget = event.widget
        if getattr(widget, "_is_placeholder", False):
            return
        angka_str = "".join(filter(str.isdigit, widget.get()))
        widget.delete(0, tk.END)
        if angka_str:
            terformat = f"Rp {int(angka_str):,}".replace(",", ".")
            widget.config(fg=NAVY)
            widget._is_placeholder = False
            widget.insert(0, terformat)
            widget.icursor(tk.END)

    def _ambil_nilai_rupiah(self, entry):
        if getattr(entry, "_is_placeholder", False):
            return 0.0
        angka_str = "".join(filter(str.isdigit, entry.get()))
        return float(angka_str) if angka_str else 0.0

    def _bangun_gui(self):
        header = tk.Frame(self.root, bg=NAVY, pady=12, padx=18)
        header.pack(fill=tk.X)
        tk.Label(
            header, text="SplitMate",
            font=("Segoe UI", 16, "bold"), fg=CREAM, bg=NAVY
        ).pack(side=tk.LEFT)
        tk.Label(
            header, text="Patungan & Split Bill",
            font=("Segoe UI", 10), fg=CORAL, bg=NAVY
        ).pack(side=tk.LEFT, padx=(10, 0), pady=(4, 0))

        self.main = tk.Frame(self.root, bg=CREAM)
        self.main.pack(fill=tk.BOTH, expand=True)

        self.bg_label = tk.Label(self.main, bg=CREAM)
        self.bg_label.place(x=0, y=0, relwidth=1, relheight=1)
        try:
            img = Image.open(FOTO_BACKGROUND).resize((950, 630), Image.Resampling.LANCZOS)
            self.bg_photo = ImageTk.PhotoImage(img)
            self.bg_label.config(image=self.bg_photo)
        except FileNotFoundError:
            pass

        self.main.columnconfigure(0, weight=1, minsize=360)
        self.main.columnconfigure(1, weight=2)
        self.main.rowconfigure(0, weight=1)
        self.main.rowconfigure(1, weight=2)

        self._bangun_panel_peserta()
        self._bangun_panel_transaksi()
        self._bangun_panel_riwayat()
        self._bangun_panel_hasil()

    def _bangun_panel_peserta(self):
        f_peserta = tk.LabelFrame(
            self.main, text=" Daftar Peserta ", font=("Segoe UI", 10, "bold"),
            bg=CREAM, fg=NAVY, padx=12, pady=10, bd=1, relief="solid"
        )
        f_peserta.grid(row=0, column=0, sticky="nsew", padx=(15, 8), pady=(15, 8))

        row_p = tk.Frame(f_peserta, bg=CREAM)
        row_p.pack(fill=tk.X)
        self.entry_peserta = tk.Entry(
            row_p, font=("Segoe UI", 10), bg=CREAM_INPUT, fg=NAVY,
            relief="flat", highlightthickness=1, highlightbackground=NAVY
        )
        self.entry_peserta.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=(0, 6), ipady=3)
        self.entry_peserta.bind("<Return>", lambda e: self.tambah_peserta())
        tk.Button(
            row_p, text="+ Tambah", bg=NAVY, fg=CREAM, font=("Segoe UI", 9, "bold"),
            activebackground=NAVY_SOFT, activeforeground=CREAM, relief=tk.FLAT, padx=10, pady=3,
            command=self.tambah_peserta
        ).pack(side=tk.RIGHT)

        self.lbl_peserta = tk.Label(
            f_peserta, text="Belum ada peserta.", fg=MUTED, bg=CREAM,
            wraplength=320, justify=tk.LEFT, font=("Segoe UI", 9)
        )
        self.lbl_peserta.pack(anchor="w", pady=(8, 0))

    def _bangun_panel_transaksi(self):
        f_trans = tk.LabelFrame(
            self.main, text=" Catat Pengeluaran ", font=("Segoe UI", 10, "bold"),
            bg=CREAM, fg=NAVY, padx=12, pady=10, bd=1, relief="solid"
        )
        f_trans.grid(row=1, column=0, sticky="nsew", padx=(15, 8), pady=(8, 15))

        tk.Label(f_trans, text="Keterangan:", bg=CREAM, fg=NAVY, font=("Segoe UI", 9)).pack(anchor="w")
        self.entry_ket = tk.Entry(
            f_trans, font=("Segoe UI", 10), bg=CREAM_INPUT, fg=NAVY,
            relief="flat", highlightthickness=1, highlightbackground="#C9C0B1"
        )
        self.entry_ket.pack(fill=tk.X, pady=(2, 6), ipady=2)

        tk.Label(f_trans, text="Subtotal / Harga Awal (Rp):", bg=CREAM, fg=NAVY, font=("Segoe UI", 9)).pack(anchor="w")
        self.entry_nominal = tk.Entry(
            f_trans, font=("Segoe UI", 10), bg=CREAM_INPUT, fg=NAVY,
            relief="flat", highlightthickness=1, highlightbackground="#C9C0B1"
        )
        self.entry_nominal.pack(fill=tk.X, pady=(2, 6), ipady=2)
        self._pasang_format_rupiah(self.entry_nominal)

        row_extra = tk.Frame(f_trans, bg=CREAM)
        row_extra.pack(fill=tk.X, pady=(0, 6))

        col_pajak = tk.Frame(row_extra, bg=CREAM)
        col_pajak.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=(0, 5))
        tk.Label(col_pajak, text="Pajak/Service (%):", bg=CREAM, fg=NAVY, font=("Segoe UI", 8)).pack(anchor="w")
        self.entry_pajak = tk.Entry(
            col_pajak, font=("Segoe UI", 10), bg=CREAM_INPUT, fg=NAVY,
            relief="flat", highlightthickness=1, highlightbackground="#C9C0B1"
        )
        self.entry_pajak.insert(0, "0")
        self.entry_pajak.pack(fill=tk.X, ipady=2)

        col_diskon = tk.Frame(row_extra, bg=CREAM)
        col_diskon.pack(side=tk.RIGHT, fill=tk.X, expand=True, padx=(5, 0))
        tk.Label(col_diskon, text="Diskon/Voucher (Rp):", bg=CREAM, fg=NAVY, font=("Segoe UI", 8)).pack(anchor="w")
        self.entry_diskon = tk.Entry(
            col_diskon, font=("Segoe UI", 10), bg=CREAM_INPUT, fg=NAVY,
            relief="flat", highlightthickness=1, highlightbackground="#C9C0B1"
        )
        self.entry_diskon.pack(fill=tk.X, ipady=2)
        self._pasang_format_rupiah(self.entry_diskon)

        tk.Label(f_trans, text="Dibayar Oleh:", bg=CREAM, fg=NAVY, font=("Segoe UI", 9)).pack(anchor="w")
        self.combo_pembayar = ttk.Combobox(f_trans, state="readonly", font=("Segoe UI", 10))
        self.combo_pembayar.pack(fill=tk.X, pady=(2, 6))

        tk.Label(f_trans, text="Metode Pembagian:", bg=CREAM, fg=NAVY, font=("Segoe UI", 9)).pack(anchor="w")
        self.var_metode = tk.StringVar(value="rata")
        row_rad = tk.Frame(f_trans, bg=CREAM)
        row_rad.pack(fill=tk.X, pady=(2, 5))
        for teks, val in [("Bagi Rata", "rata"), ("Bagi Khusus", "khusus"), ("Bagi Nominal", "nominal")]:
            tk.Radiobutton(
                row_rad, text=teks, variable=self.var_metode, value=val,
                bg=CREAM, fg=NAVY, activebackground=CREAM, selectcolor=CREAM_INPUT,
                command=self._toggle_opsi
            ).pack(side=tk.LEFT, padx=(0, 6))

        self.frame_opsi = tk.Frame(f_trans, bg=CREAM_INPUT, padx=8, pady=5)
        self.frame_opsi.pack(fill=tk.BOTH, expand=True, pady=(0, 8))

        tk.Button(
            f_trans, text="Simpan Pengeluaran", bg=NAVY, fg=CREAM,
            font=("Segoe UI", 10, "bold"), activebackground=NAVY_SOFT, activeforeground=CREAM,
            relief=tk.FLAT, pady=6, command=self.tambah_pengeluaran
        ).pack(fill=tk.X, side=tk.BOTTOM)

    def _bangun_panel_riwayat(self):
        f_tabel = tk.LabelFrame(
            self.main, text=" Riwayat Pengeluaran ", font=("Segoe UI", 10, "bold"),
            bg=CREAM, fg=NAVY, padx=12, pady=10, bd=1, relief="solid"
        )
        f_tabel.grid(row=0, column=1, sticky="nsew", padx=(8, 15), pady=(15, 8))

        self.tree = ttk.Treeview(f_tabel, columns=("ket", "pembayar", "total", "tipe"), show="headings", height=6)
        kolom_config = [
            ("ket", "Keterangan", 180, "w"),
            ("pembayar", "Pembayar", 100, "w"),
            ("total", "Total Akhir", 110, "e"),
            ("tipe", "Pembagian", 120, "center"),
        ]
        for col, teks, w, anc in kolom_config:
            self.tree.heading(col, text=teks)
            self.tree.column(col, width=w, anchor=anc)
        self.tree.pack(fill=tk.BOTH, expand=True)

        row_btn = tk.Frame(f_tabel, bg=CREAM, pady=8)
        row_btn.pack(fill=tk.X)
        tk.Button(
            row_btn, text="↩ Undo", bg=NAVY_SOFT, fg=CREAM, font=("Segoe UI", 9, "bold"),
            relief=tk.FLAT, padx=12, pady=5, command=self.undo_transaksi
        ).pack(side=tk.LEFT)
        tk.Button(
            row_btn, text="Reset", bg="#D9CFC1", fg=NAVY, font=("Segoe UI", 9, "bold"),
            relief=tk.FLAT, padx=12, pady=5, command=self.reset_semua
        ).pack(side=tk.LEFT, padx=8)
        tk.Button(
            row_btn, text="Hitung Patungan", bg=CORAL, fg="white", font=("Segoe UI", 9, "bold"),
            activebackground="#E85A4B", activeforeground="white",
            relief=tk.FLAT, padx=16, pady=5, command=self.hitung_settlement
        ).pack(side=tk.RIGHT)

    def _bangun_panel_hasil(self):
        f_hasil = tk.LabelFrame(
            self.main, text=" Hasil & Instruksi Transfer ", font=("Segoe UI", 10, "bold"),
            bg=CREAM, fg=NAVY, padx=12, pady=10, bd=1, relief="solid"
        )
        f_hasil.grid(row=1, column=1, sticky="nsew", padx=(8, 15), pady=(8, 15))

        self.text_hasil = tk.Text(
            f_hasil, font=("Consolas", 10), bg=CREAM_INPUT, fg=NAVY,
            relief=tk.FLAT, height=9, padx=8, pady=8, state=tk.DISABLED
        )
        self.text_hasil.pack(fill=tk.BOTH, expand=True)

    def tambah_peserta(self):
        nama = self.entry_peserta.get().strip()
        if not nama or any(p.get_nama().lower() == nama.lower() for p in self.daftar_peserta):
            messagebox.showwarning("Peringatan", "Nama kosong atau sudah terdaftar!")
            return
        self.daftar_peserta.append(Peserta(nama))
        self.entry_peserta.delete(0, tk.END)
        self._perbarui_ui_peserta()

    def _perbarui_ui_peserta(self):
        nama_list = [p.get_nama() for p in self.daftar_peserta]
        self.lbl_peserta.config(
            text="Peserta: " + ", ".join(nama_list) if nama_list else "Belum ada peserta.",
            fg=NAVY if nama_list else MUTED
        )
        self.combo_pembayar["values"] = nama_list
        if nama_list and not self.combo_pembayar.get():
            self.combo_pembayar.current(0)
        elif not nama_list:
            self.combo_pembayar.set("")
        self._toggle_opsi()

    def _toggle_opsi(self):
        for w in self.frame_opsi.winfo_children():
            w.destroy()
        self.checkbox_vars.clear()
        self.nominal_entries.clear()

        metode = self.var_metode.get()
        if metode == "nominal":
            self.entry_nominal.config(state=tk.NORMAL)
            self._set_placeholder_rupiah(self.entry_nominal)
            self.entry_nominal.config(state=tk.DISABLED)
            for p in self.daftar_peserta:
                r = tk.Frame(self.frame_opsi, bg=CREAM_INPUT)
                r.pack(fill=tk.X, pady=1)
                tk.Label(r, text=p.get_nama(), width=14, anchor="w", bg=CREAM_INPUT, fg=NAVY).pack(side=tk.LEFT)
                e = tk.Entry(
                    r, font=("Segoe UI", 9), bg="white", fg=NAVY,
                    relief="flat", highlightthickness=1, highlightbackground="#C9C0B1"
                )
                e.pack(side=tk.RIGHT, fill=tk.X, expand=True)
                self._pasang_format_rupiah(e)
                self.nominal_entries[p.get_nama()] = e
        else:
            self.entry_nominal.config(state=tk.NORMAL)
            if getattr(self.entry_nominal, "_is_placeholder", False) or not self.entry_nominal.get().strip():
                self._set_placeholder_rupiah(self.entry_nominal)
            if metode == "khusus":
                for p in self.daftar_peserta:
                    var = tk.BooleanVar(value=True)
                    self.checkbox_vars[p.get_nama()] = var
                    tk.Checkbutton(
                        self.frame_opsi, text=p.get_nama(), variable=var,
                        bg=CREAM_INPUT, fg=NAVY, activebackground=CREAM_INPUT
                    ).pack(anchor="w")

    def tambah_pengeluaran(self):
        if len(self.daftar_peserta) < 2:
            messagebox.showwarning("Peringatan", "Minimal harus ada 2 peserta!")
            return

        ket = self.entry_ket.get().strip()
        pembayar = self.combo_pembayar.get()
        metode = self.var_metode.get()
        if not ket or not pembayar:
            messagebox.showwarning("Peringatan", "Lengkapi keterangan dan pembayar!")
            return

        try:
            pajak = float(self.entry_pajak.get().strip() or 0)
            diskon = self._ambil_nilai_rupiah(self.entry_diskon)
            if pajak < 0 or diskon < 0:
                raise ValueError
        except ValueError:
            messagebox.showerror("Error", "Pajak dan Diskon harus angka >= 0!")
            return

        if metode == "nominal":
            rincian = {}
            for nama, e in self.nominal_entries.items():
                val = self._ambil_nilai_rupiah(e)
                if val < 0:
                    messagebox.showerror("Error", f"Nominal '{nama}' tidak valid!")
                    return
                rincian[nama] = val
            if sum(rincian.values()) <= 0:
                messagebox.showwarning("Peringatan", "Isi minimal satu nominal > 0!")
                return
            transaksi = PengeluaranNominal(ket, rincian, pembayar, pajak, diskon)
        else:
            subtotal = self._ambil_nilai_rupiah(self.entry_nominal)
            if subtotal <= 0:
                messagebox.showerror("Error", "Subtotal harus angka > 0!")
                return

            if metode == "rata":
                transaksi = PengeluaranRata(
                    ket, subtotal, pembayar, [p.get_nama() for p in self.daftar_peserta], pajak, diskon
                )
            else:
                penanggung = [n for n, v in self.checkbox_vars.items() if v.get()]
                if not penanggung:
                    messagebox.showwarning("Peringatan", "Pilih minimal 1 penanggung!")
                    return
                transaksi = PengeluaranKhusus(ket, subtotal, pembayar, penanggung, pajak, diskon)

        self.riwayat_stack.push(transaksi)
        self._perbarui_tabel()
        self._reset_form_transaksi()

    def _reset_form_transaksi(self):
        self.entry_ket.delete(0, tk.END)
        if self.var_metode.get() != "nominal":
            self._set_placeholder_rupiah(self.entry_nominal)
        self.entry_pajak.delete(0, tk.END)
        self.entry_pajak.insert(0, "0")
        self._set_placeholder_rupiah(self.entry_diskon)
        for e in self.nominal_entries.values():
            self._set_placeholder_rupiah(e)

    def undo_transaksi(self):
        if self.riwayat_stack.is_empty():
            messagebox.showinfo("Info", "Tidak ada transaksi untuk dibatalkan.")
            return
        dibatalkan = self.riwayat_stack.pop()
        self._perbarui_tabel()
        self.hitung_settlement()
        messagebox.showinfo("Undo Berhasil", f"Transaksi '{dibatalkan.get_ket()}' dibatalkan.")

    def _perbarui_tabel(self):
        self.tree.delete(*self.tree.get_children())
        for t in self.riwayat_stack.get_all():
            self.tree.insert("", tk.END, values=(t.get_ket(), t.get_pembayar(), format_rupiah(t.get_total()), t.get_tipe()))

    def hitung_settlement(self):
        laporan = hitung_laporan_settlement(self.daftar_peserta, self.riwayat_stack.get_all())
        self.text_hasil.config(state=tk.NORMAL)
        self.text_hasil.delete("1.0", tk.END)
        self.text_hasil.insert(tk.END, laporan)
        self.text_hasil.config(state=tk.DISABLED)

    def reset_semua(self):
        if messagebox.askyesno("Konfirmasi", "Hapus semua data?"):
            self.daftar_peserta.clear()
            self.riwayat_stack.clear()
            self._perbarui_ui_peserta()
            self._perbarui_tabel()
            self.text_hasil.config(state=tk.NORMAL)
            self.text_hasil.delete("1.0", tk.END)
            self.text_hasil.config(state=tk.DISABLED)