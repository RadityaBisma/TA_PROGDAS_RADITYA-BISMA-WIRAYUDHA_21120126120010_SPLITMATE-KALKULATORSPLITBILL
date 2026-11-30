import os
import tkinter as tk
from tkinter import ttk, messagebox
from PIL import Image, ImageTk

# Otomatis mencari file foto di folder yang sama dengan script ini
FOLDER_SCRIPT = os.path.dirname(os.path.abspath(__file__))
FOTO_BACKGROUND = os.path.join(FOLDER_SCRIPT, "bg.jpg")

# Palet Warna: Navy, Cream, Coral
NAVY = "#14213D"
NAVY_SOFT = "#223359"
CREAM = "#F4EDE0"
CREAM_INPUT = "#FBF8F3"
CORAL = "#FF6B5B"
MUTED = "#6C757D"


# ==============================================================================
# MODUL: FUNCTION & METHOD
# ==============================================================================
def format_rupiah(nominal):
    return f"Rp{nominal:,.0f}".replace(",", ".")


def hitung_total_akhir(subtotal, pajak_persen, diskon):
    return max(0.0, subtotal + (subtotal * pajak_persen / 100.0) - diskon)


# ==============================================================================
# MODUL: OOP I (Encapsulation)
# ==============================================================================
class Peserta:
    def __init__(self, nama):
        self.__nama = nama
        self.__saldo = 0.0

    def get_nama(self): return self.__nama
    def get_saldo(self): return self.__saldo
    def set_saldo(self, nilai): self.__saldo = nilai
    def tambah_saldo(self, jumlah): self.__saldo += jumlah


# ==============================================================================
# MODUL: OOP II (Inheritance & Polymorphism)
# ==============================================================================
class Pengeluaran:
    def __init__(self, ket, subtotal, pembayar, penanggung, pajak=0.0, diskon=0.0):
        self._ket = ket
        self._subtotal = float(subtotal)
        self._total = hitung_total_akhir(self._subtotal, pajak, diskon)
        self._pembayar = pembayar
        self._penanggung = penanggung

    def get_ket(self): return self._ket
    def get_total(self): return self._total
    def get_pembayar(self): return self._pembayar
    def get_tipe(self): return "Umum"
    def hitung_beban_semua(self): return {}


class PengeluaranRata(Pengeluaran):
    def get_tipe(self): return "Bagi Rata"

    def hitung_beban_semua(self):
        beban = self._total / len(self._penanggung)
        return {nama: beban for nama in self._penanggung}


class PengeluaranKhusus(Pengeluaran):
    def get_tipe(self): return f"Khusus ({len(self._penanggung)} org)"

    def hitung_beban_semua(self):
        beban = self._total / len(self._penanggung)
        return {nama: beban for nama in self._penanggung}


class PengeluaranNominal(Pengeluaran):
    def __init__(self, ket, rincian, pembayar, pajak=0.0, diskon=0.0):
        subtotal = sum(rincian.values())
        super().__init__(ket, subtotal, pembayar, list(rincian.keys()), pajak, diskon)
        self.__rincian = rincian

    def get_tipe(self):
        aktif = sum(1 for v in self.__rincian.values() if v > 0)
        return f"Nominal ({aktif} org)"

    def hitung_beban_semua(self):
        return {
            nama: (harga / self._subtotal) * self._total
            for nama, harga in self.__rincian.items()
        }


# ==============================================================================
# MODUL: STRUKTUR DATA STACK (LIFO untuk Undo)
# ==============================================================================
class StackTransaksi:
    def __init__(self): self.__items = []
    def push(self, item): self.__items.append(item)
    def pop(self): return self.__items.pop() if self.__items else None
    def is_empty(self): return len(self.__items) == 0
    def get_all(self): return list(self.__items)
    def clear(self): self.__items.clear()


# ==============================================================================
# MODUL: GUI PROGRAMMING (Tkinter) + Pengkondisian & Perulangan
# ==============================================================================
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
            font=("Segoe UI", 9)
        )
        style.configure(
            "Treeview.Heading",
            background=NAVY,
            foreground=CREAM,
            font=("Segoe UI", 9, "bold"),
            relief="flat"
        )
        style.map("Treeview", background=[("selected", CORAL)], foreground=[("selected", "white")])

    def _bangun_gui(self):
        # Header Navy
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

        # Area Utama
        self.main = tk.Frame(self.root, bg=CREAM)
        self.main.pack(fill=tk.BOTH, expand=True)

        # Layer Background Foto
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

        # Panel Daftar Peserta (Kiri Atas)
        f_peserta = tk.LabelFrame(
            self.main, text=" Daftar Peserta ", font=("Segoe UI", 10, "bold"),
            bg=CREAM, fg=NAVY, padx=12, pady=10, bd=1, relief="solid"
        )
        f_peserta.grid(row=0, column=0, sticky="nsew", padx=(15, 8), pady=(15, 8))

        row_p = tk.Frame(f_peserta, bg=CREAM)
        row_p.pack(fill=tk.X)
        self.entry_peserta = tk.Entry(row_p, font=("Segoe UI", 10), bg=CREAM_INPUT, fg=NAVY, relief="flat", highlightthickness=1, highlightbackground=NAVY)
        self.entry_peserta.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=(0, 6), ipady=3)
        self.entry_peserta.bind("<Return>", lambda e: self.tambah_peserta())
        tk.Button(
            row_p, text="+ Tambah", bg=NAVY, fg=CREAM, font=("Segoe UI", 9, "bold"),
            activebackground=NAVY_SOFT, activeforeground=CREAM, relief=tk.FLAT, padx=10, pady=3,
            command=self.tambah_peserta
        ).pack(side=tk.RIGHT)

        self.lbl_peserta = tk.Label(f_peserta, text="Belum ada peserta.", fg=MUTED, bg=CREAM, wraplength=320, justify=tk.LEFT, font=("Segoe UI", 9))
        self.lbl_peserta.pack(anchor="w", pady=(8, 0))

        # Panel Catat Pengeluaran (Kiri Bawah)
        f_trans = tk.LabelFrame(
            self.main, text=" Catat Pengeluaran ", font=("Segoe UI", 10, "bold"),
            bg=CREAM, fg=NAVY, padx=12, pady=10, bd=1, relief="solid"
        )
        f_trans.grid(row=1, column=0, sticky="nsew", padx=(15, 8), pady=(8, 15))

        tk.Label(f_trans, text="Keterangan:", bg=CREAM, fg=NAVY, font=("Segoe UI", 9)).pack(anchor="w")
        self.entry_ket = tk.Entry(f_trans, font=("Segoe UI", 10), bg=CREAM_INPUT, fg=NAVY, relief="flat", highlightthickness=1, highlightbackground="#C9C0B1")
        self.entry_ket.pack(fill=tk.X, pady=(2, 6), ipady=2)

        tk.Label(f_trans, text="Subtotal / Harga Awal (Rp):", bg=CREAM, fg=NAVY, font=("Segoe UI", 9)).pack(anchor="w")
        self.entry_nominal = tk.Entry(f_trans, font=("Segoe UI", 10), bg=CREAM_INPUT, fg=NAVY, relief="flat", highlightthickness=1, highlightbackground="#C9C0B1")
        self.entry_nominal.pack(fill=tk.X, pady=(2, 6), ipady=2)

        row_extra = tk.Frame(f_trans, bg=CREAM)
        row_extra.pack(fill=tk.X, pady=(0, 6))

        col_pajak = tk.Frame(row_extra, bg=CREAM)
        col_pajak.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=(0, 5))
        tk.Label(col_pajak, text="Pajak/Service (%):", bg=CREAM, fg=NAVY, font=("Segoe UI", 8)).pack(anchor="w")
        self.entry_pajak = tk.Entry(col_pajak, font=("Segoe UI", 10), bg=CREAM_INPUT, fg=NAVY, relief="flat", highlightthickness=1, highlightbackground="#C9C0B1")
        self.entry_pajak.insert(0, "0")
        self.entry_pajak.pack(fill=tk.X, ipady=2)

        col_diskon = tk.Frame(row_extra, bg=CREAM)
        col_diskon.pack(side=tk.RIGHT, fill=tk.X, expand=True, padx=(5, 0))
        tk.Label(col_diskon, text="Diskon/Voucher (Rp):", bg=CREAM, fg=NAVY, font=("Segoe UI", 8)).pack(anchor="w")
        self.entry_diskon = tk.Entry(col_diskon, font=("Segoe UI", 10), bg=CREAM_INPUT, fg=NAVY, relief="flat", highlightthickness=1, highlightbackground="#C9C0B1")
        self.entry_diskon.insert(0, "0")
        self.entry_diskon.pack(fill=tk.X, ipady=2)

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

        # Panel Riwayat Pengeluaran (Kanan Atas)
        f_tabel = tk.LabelFrame(
            self.main, text=" Riwayat Pengeluaran ", font=("Segoe UI", 10, "bold"),
            bg=CREAM, fg=NAVY, padx=12, pady=10, bd=1, relief="solid"
        )
        f_tabel.grid(row=0, column=1, sticky="nsew", padx=(8, 15), pady=(15, 8))

        self.tree = ttk.Treeview(f_tabel, columns=("ket", "pembayar", "total", "tipe"), show="headings", height=6)
        for col, teks, w, anc in [("ket", "Keterangan", 180, "w"), ("pembayar", "Pembayar", 100, "w"), ("total", "Total Akhir", 110, "e"), ("tipe", "Pembagian", 120, "center")]:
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

        # Panel Hasil & Instruksi Transfer (Kanan Bawah)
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

    # ==========================================================================
    # LOGIKA PROGRAM
    # ==========================================================================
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
        self.entry_nominal.config(state=tk.DISABLED if metode == "nominal" else tk.NORMAL)
        if metode == "nominal":
            self.entry_nominal.delete(0, tk.END)
            for p in self.daftar_peserta:
                r = tk.Frame(self.frame_opsi, bg=CREAM_INPUT)
                r.pack(fill=tk.X, pady=1)
                tk.Label(r, text=p.get_nama(), width=14, anchor="w", bg=CREAM_INPUT, fg=NAVY).pack(side=tk.LEFT)
                e = tk.Entry(r, font=("Segoe UI", 9), bg="white", fg=NAVY, relief="flat", highlightthickness=1, highlightbackground="#C9C0B1")
                e.pack(side=tk.RIGHT, fill=tk.X, expand=True)
                self.nominal_entries[p.get_nama()] = e
        elif metode == "khusus":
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

        ket, pembayar, metode = self.entry_ket.get().strip(), self.combo_pembayar.get(), self.var_metode.get()
        if not ket or not pembayar:
            messagebox.showwarning("Peringatan", "Lengkapi keterangan dan pembayar!")
            return

        try:
            pajak = float(self.entry_pajak.get().strip() or 0)
            diskon = float(self.entry_diskon.get().strip() or 0)
            if pajak < 0 or diskon < 0: raise ValueError
        except ValueError:
            messagebox.showerror("Error", "Pajak dan Diskon harus angka >= 0!")
            return

        if metode == "nominal":
            rincian = {}
            for nama, e in self.nominal_entries.items():
                try:
                    val = float(e.get().strip() or 0)
                    if val < 0: raise ValueError
                    rincian[nama] = val
                except ValueError:
                    messagebox.showerror("Error", f"Nominal '{nama}' tidak valid!")
                    return
            if sum(rincian.values()) <= 0:
                messagebox.showwarning("Peringatan", "Isi minimal satu nominal > 0!")
                return
            transaksi = PengeluaranNominal(ket, rincian, pembayar, pajak, diskon)
        else:
            try:
                subtotal = float(self.entry_nominal.get().strip())
                if subtotal <= 0: raise ValueError
            except ValueError:
                messagebox.showerror("Error", "Subtotal harus angka > 0!")
                return

            if metode == "rata":
                transaksi = PengeluaranRata(ket, subtotal, pembayar, [p.get_nama() for p in self.daftar_peserta], pajak, diskon)
            else:
                penanggung = [n for n, v in self.checkbox_vars.items() if v.get()]
                if not penanggung:
                    messagebox.showwarning("Peringatan", "Pilih minimal 1 penanggung!")
                    return
                transaksi = PengeluaranKhusus(ket, subtotal, pembayar, penanggung, pajak, diskon)

        self.riwayat_stack.push(transaksi)
        self._perbarui_tabel()

        self.entry_ket.delete(0, tk.END)
        self.entry_nominal.delete(0, tk.END)
        self.entry_pajak.delete(0, tk.END); self.entry_pajak.insert(0, "0")
        self.entry_diskon.delete(0, tk.END); self.entry_diskon.insert(0, "0")
        for e in self.nominal_entries.values(): e.delete(0, tk.END)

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
        self.text_hasil.config(state=tk.NORMAL)
        self.text_hasil.delete("1.0", tk.END)

        if self.riwayat_stack.is_empty():
            self.text_hasil.insert(tk.END, "Belum ada transaksi untuk dihitung.")
            self.text_hasil.config(state=tk.DISABLED)
            return

        peta = {p.get_nama(): p for p in self.daftar_peserta}
        for p in self.daftar_peserta: p.set_saldo(0.0)

        total_semua = 0.0
        for t in self.riwayat_stack.get_all():
            total_semua += t.get_total()
            peta[t.get_pembayar()].tambah_saldo(t.get_total())
            for nama, beban in t.hitung_beban_semua().items():
                peta[nama].tambah_saldo(-beban)

        debitur = [[p.get_nama(), -round(p.get_saldo(), 2)] for p in self.daftar_peserta if round(p.get_saldo(), 2) < -1]
        kreditur = [[p.get_nama(), round(p.get_saldo(), 2)] for p in self.daftar_peserta if round(p.get_saldo(), 2) > 1]

        output = f"Total Pengeluaran : {format_rupiah(total_semua)}\n" + "-" * 50 + "\nINSTRUKSI TRANSFER:\n"
        if not debitur and not kreditur:
            output += "Semua biaya sudah impas.\n"
        else:
            i, j = 0, 0
            while i < len(debitur) and j < len(kreditur):
                tf = min(debitur[i][1], kreditur[j][1])
                output += f" • {debitur[i][0]} transfer {format_rupiah(tf)} ke {kreditur[j][0]}\n"
                debitur[i][1] -= tf
                kreditur[j][1] -= tf
                if debitur[i][1] <= 1: i += 1
                if kreditur[j][1] <= 1: j += 1

        self.text_hasil.insert(tk.END, output)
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


if __name__ == "__main__":
    root = tk.Tk()
    SplitMateApp(root)
    root.mainloop()