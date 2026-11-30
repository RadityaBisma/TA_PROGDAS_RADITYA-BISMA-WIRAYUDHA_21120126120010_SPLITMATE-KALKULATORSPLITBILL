from utils import format_rupiah


def hitung_laporan_settlement(daftar_peserta, daftar_transaksi):
    if not daftar_transaksi:
        return "Belum ada transaksi untuk dihitung."

    peta = {p.get_nama(): p for p in daftar_peserta}
    for p in daftar_peserta:
        p.set_saldo(0.0)

    total_semua = 0.0
    for t in daftar_transaksi:
        total_semua += t.get_total()
        peta[t.get_pembayar()].tambah_saldo(t.get_total())
        for nama, beban in t.hitung_beban_semua().items():
            peta[nama].tambah_saldo(-beban)

    debitur = [
        [p.get_nama(), -round(p.get_saldo(), 2)]
        for p in daftar_peserta
        if round(p.get_saldo(), 2) < -1
    ]
    kreditur = [
        [p.get_nama(), round(p.get_saldo(), 2)]
        for p in daftar_peserta
        if round(p.get_saldo(), 2) > 1
    ]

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
            if debitur[i][1] <= 1:
                i += 1
            if kreditur[j][1] <= 1:
                j += 1

    return output