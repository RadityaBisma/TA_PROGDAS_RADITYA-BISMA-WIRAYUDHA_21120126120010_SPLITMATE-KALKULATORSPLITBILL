def format_rupiah(nominal):
    return f"Rp{nominal:,.0f}".replace(",", ".")


def hitung_total_akhir(subtotal, pajak_persen, diskon):
    return max(0.0, subtotal + (subtotal * pajak_persen / 100.0) - diskon)