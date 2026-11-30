from utils import hitung_total_akhir


class Peserta:
    def __init__(self, nama):
        self.__nama = nama
        self.__saldo = 0.0

    def get_nama(self):
        return self.__nama

    def get_saldo(self):
        return self.__saldo

    def set_saldo(self, nilai):
        self.__saldo = nilai

    def tambah_saldo(self, jumlah):
        self.__saldo += jumlah


class Pengeluaran:
    def __init__(self, ket, subtotal, pembayar, penanggung, pajak=0.0, diskon=0.0):
        self._ket = ket
        self._subtotal = float(subtotal)
        self._total = hitung_total_akhir(self._subtotal, pajak, diskon)
        self._pembayar = pembayar
        self._penanggung = penanggung

    def get_ket(self):
        return self._ket

    def get_total(self):
        return self._total

    def get_pembayar(self):
        return self._pembayar

    def get_tipe(self):
        return "Umum"

    def hitung_beban_semua(self):
        return {}


class PengeluaranRata(Pengeluaran):
    def get_tipe(self):
        return "Bagi Rata"

    def hitung_beban_semua(self):
        beban = self._total / len(self._penanggung)
        return {nama: beban for nama in self._penanggung}


class PengeluaranKhusus(Pengeluaran):
    def get_tipe(self):
        return f"Khusus ({len(self._penanggung)} org)"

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


class StackTransaksi:
    def __init__(self):
        self.__items = []

    def push(self, item):
        self.__items.append(item)

    def pop(self):
        return self.__items.pop() if self.__items else None

    def is_empty(self):
        return len(self.__items) == 0

    def get_all(self):
        return list(self.__items)

    def clear(self):
        self.__items.clear()