"""Mesin Fuzzy Tsukamoto untuk estimasi harga rumah.
Mengikuti 3 input, 18 rule, dan domain yang dibaca dari jurnal Widiyantoro et al. (2024)
serta penyesuaian/implementasi pada Modul 2 praktikum.
"""
from collections.abc import Iterable

Rule = tuple[str, str, str, str, str]
MIN_BUILDING_AREA = 30
MAX_BUILDING_AREA = 300
MIN_LAND_AREA = 30
MAX_LAND_AREA = 1000

# 18 aturan dari jurnal: (kamar, bangunan, lahan, konsekuen harga)
RULES = [
    ("R1", "sedikit", "sempit", "sempit", "murah"),
    ("R2", "sedikit", "sempit", "sedang", "murah"),
    ("R3", "sedikit", "sempit", "luas", "murah"),
    ("R4", "sedikit", "sedang", "sempit", "murah"),
    ("R5", "sedikit", "sedang", "sedang", "mahal"),
    ("R6", "sedikit", "sedang", "luas", "mahal"),
    ("R7", "sedikit", "luas", "sempit", "murah"),
    ("R8", "sedikit", "luas", "sedang", "mahal"),
    ("R9", "sedikit", "luas", "luas", "mahal"),
    ("R10", "banyak", "sempit", "sempit", "murah"),
    ("R11", "banyak", "sempit", "sedang", "mahal"),
    ("R12", "banyak", "sempit", "luas", "mahal"),
    ("R13", "banyak", "sedang", "sempit", "mahal"),
    ("R14", "banyak", "sedang", "sedang", "mahal"),
    ("R15", "banyak", "sedang", "luas", "mahal"),
    ("R16", "banyak", "luas", "sempit", "mahal"),
    ("R17", "banyak", "luas", "sedang", "mahal"),
    ("R18", "banyak", "luas", "luas", "mahal"),
]


def linear_naik(x, a, b):
    if x <= a: return 0.0
    if x >= b: return 1.0
    return (x - a) / (b - a)


def linear_turun(x, a, b):
    if x <= a: return 1.0
    if x >= b: return 0.0
    return (b - x) / (b - a)


def segitiga(x, a, b, c):
    """Fungsi segitiga dasar dari Modul 1."""
    if x <= a or x >= c: return 0.0
    if x == b: return 1.0
    if x < b: return (x - a) / (b - a)
    return (c - x) / (c - b)


def trapesium(x, a, b, c, d):
    """Fungsi trapesium dasar dari Modul 1."""
    if x <= a or x >= d: return 0.0
    if b <= x <= c: return 1.0
    if x < b: return (x - a) / (b - a) if b != a else 1.0
    return (d - x) / (d - c) if d != c else 1.0


def fuzzifikasi(kamar, bangunan, lahan):
    # Bentuk kurva dan titik batas mengikuti grafik pada jurnal (hlm. 64–65)
    return {
        "kamar": {
            "sedikit": linear_turun(kamar, 2, 5),
            "banyak": linear_naik(kamar, 2, 5),
        },
        "bangunan": {
            "sempit": linear_turun(bangunan, 50, 60),
            "sedang": min(linear_naik(bangunan, 50, 60), linear_turun(bangunan, 70, 80)),
            "luas": linear_naik(bangunan, 70, 80),
        },
        "lahan": {
            "sempit": linear_turun(lahan, 50, 60),
            "sedang": min(linear_naik(lahan, 50, 60), linear_turun(lahan, 70, 80)),
            "luas": linear_naik(lahan, 70, 80),
        },
    }


def evaluasi_tsukamoto(kamar, bangunan, lahan, rules: Iterable[Rule] | None = None):
    if not (1 <= kamar <= 7):
        raise ValueError("Jumlah kamar harus berada pada rentang 1–7.")
    if not (MIN_BUILDING_AREA <= bangunan <= MAX_BUILDING_AREA):
        raise ValueError(f"Luas bangunan harus berada pada rentang {MIN_BUILDING_AREA}–{MAX_BUILDING_AREA} m².")
    if not (MIN_LAND_AREA <= lahan <= MAX_LAND_AREA):
        raise ValueError(f"Luas lahan harus berada pada rentang {MIN_LAND_AREA}–{MAX_LAND_AREA} m².")
    if bangunan > lahan:
        raise ValueError("Luas bangunan tidak boleh melebihi luas lahan.")

    derajat = fuzzifikasi(kamar, bangunan, lahan)
    rincian = []
    rule_set = list(RULES if rules is None else rules)
    if not rule_set:
        raise ValueError("Basis aturan fuzzy belum tersedia di database.")

    for kode, k, b, l, output in rule_set:
        if (k not in derajat["kamar"] or b not in derajat["bangunan"]
                or l not in derajat["lahan"] or output not in ("murah", "mahal")):
            raise ValueError(f"Konfigurasi {kode} memiliki himpunan fuzzy yang tidak dikenal.")
        alpha = min(derajat["kamar"][k], derajat["bangunan"][b], derajat["lahan"][l])
        # Konsekuen Tsukamoto monoton pada domain Rp400–500 juta.
        # Murah = monoton turun; Mahal = monoton naik.
        z = 500_000_000 - alpha * 100_000_000 if output == "murah" else 400_000_000 + alpha * 100_000_000
        rincian.append({"rule": kode, "kamar": k, "bangunan": b, "lahan": l,
                        "output": output, "alpha": alpha, "z": z, "aktif": alpha > 0})

    total_alpha = sum(r["alpha"] for r in rincian)
    if total_alpha <= 0:
        raise ValueError("Tidak ada aturan fuzzy yang aktif. Periksa nilai input.")
    harga = sum(r["alpha"] * r["z"] for r in rincian) / total_alpha
    return {"harga_prediksi": harga, "derajat": derajat, "rules": rincian,
            "total_alpha": total_alpha,
            "rules_aktif": sum(1 for r in rincian if r["aktif"])}


def rupiah(value):
    return "Rp " + f"{int(round(value)):,.0f}".replace(",", ".")
