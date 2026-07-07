"""
=====================================================================
TUGAS: KAMUS BAHASA DAERAH + ALGORITMA GENETIKA (GENETIC ALGORITHM)
Bahasa Daerah  : Tolaki (Sulawesi Tenggara)
Dibuat oleh    : Fahmi Muhammad Akmal
NIM            : 105841105624
=====================================================================

Konsep:
- Kamus Bahasa Tolaki-Indonesia berisi minimal 10 data kata.
- Algoritma Genetika digunakan untuk "menemukan" sebuah kata target
  (kata Tolaki yang dipilih pengguna dari kamus) melalui proses
  evolusi populasi string acak, dengan tahapan:
      1. Populasi awal (kromosom = untai karakter acak)
      2. Perhitungan nilai Fitness (kecocokan karakter dgn kata target)
      3. Seleksi Roulette Wheel (proporsional terhadap fitness)
      4. Cross Over (pindah silang satu titik)
      5. Mutasi (perubahan gen secara acak)
      6. Generasi baru & evaluasi ulang
=====================================================================
"""

import random
import string

random.seed()  # gunakan random.seed(42) jika ingin hasil selalu sama

# ---------------------------------------------------------------
# 1. DATABASE KAMUS BAHASA TOLAKI (minimal 10 data kata)
#    Sumber acuan: kosakata dasar bahasa Tolaki - Indonesia
# ---------------------------------------------------------------
kamus_tolaki = [
    {"tolaki": "oleo",    "indonesia": "hari"},
    {"tolaki": "ate",     "indonesia": "hati"},
    {"tolaki": "manu",    "indonesia": "ayam"},
    {"tolaki": "beke",    "indonesia": "babi"},
    {"tolaki": "basa",    "indonesia": "baca"},
    {"tolaki": "ato",     "indonesia": "atap"},
    {"tolaki": "bara",    "indonesia": "atau"},
    {"tolaki": "gawu",    "indonesia": "awan"},
    {"tolaki": "oli",     "indonesia": "harga"},
    {"tolaki": "opu",     "indonesia": "habis"},
    {"tolaki": "engge",   "indonesia": "hidung"},
    {"tolaki": "ambo",    "indonesia": "bagus"},
]

# ---------------------------------------------------------------
# 2. KELAS ALGORITMA GENETIKA
# ---------------------------------------------------------------
class AlgoritmaGenetika:
    GEN_POOL = string.ascii_lowercase  # kumpulan gen (huruf a-z)

    def __init__(self, target, ukuran_populasi=6, laju_mutasi=0.1):
        self.target = target.lower()
        self.panjang = len(self.target)
        self.ukuran_populasi = ukuran_populasi
        self.laju_mutasi = laju_mutasi

        self.populasi = []          # daftar kromosom (str)
        self.fitness = []           # daftar nilai fitness tiap individu
        self.probabilitas = []      # probabilitas seleksi (roulette)
        self.mating_pool = []       # individu terpilih hasil roulette
        self.hasil_crossover = []   # individu hasil pindah silang
        self.hasil_mutasi = []      # individu hasil mutasi
        self.populasi_baru = []     # generasi berikutnya
        self.generasi = 0

    # ---------- langkah 1: populasi awal ----------
    def buat_populasi_awal(self):
        self.populasi = [
            "".join(random.choice(self.GEN_POOL) for _ in range(self.panjang))
            for _ in range(self.ukuran_populasi)
        ]
        self.generasi = 1
        return self.populasi

    # ---------- langkah 2: fitness ----------
    def hitung_fitness(self):
        self.fitness = []
        for kromosom in self.populasi:
            nilai = sum(1 for a, b in zip(kromosom, self.target) if a == b)
            self.fitness.append(nilai)
        total = sum(self.fitness)
        if total == 0:
            self.probabilitas = [1 / len(self.fitness)] * len(self.fitness)
        else:
            self.probabilitas = [f / total for f in self.fitness]
        return self.fitness

    # ---------- langkah 3: seleksi roulette wheel ----------
    def seleksi_roulette(self):
        if not self.fitness:
            self.hitung_fitness()
        kumulatif = []
        total = 0
        for p in self.probabilitas:
            total += p
            kumulatif.append(total)

        self.mating_pool = []
        for _ in range(self.ukuran_populasi):
            r = random.random()
            for i, batas in enumerate(kumulatif):
                if r <= batas:
                    self.mating_pool.append(self.populasi[i])
                    break
            else:
                self.mating_pool.append(self.populasi[-1])
        return self.mating_pool

    # ---------- langkah 4: cross over (satu titik potong) ----------
    def crossover(self):
        if not self.mating_pool:
            self.seleksi_roulette()

        anak = []
        pasangan = self.mating_pool[:]
        random.shuffle(pasangan)
        for i in range(0, len(pasangan) - 1, 2):
            induk1, induk2 = pasangan[i], pasangan[i + 1]
            if self.panjang > 1:
                titik = random.randint(1, self.panjang - 1)
            else:
                titik = 1
            anak1 = induk1[:titik] + induk2[titik:]
            anak2 = induk2[:titik] + induk1[titik:]
            anak.extend([anak1, anak2])

        if len(pasangan) % 2 == 1:
            anak.append(pasangan[-1])

        self.hasil_crossover = anak
        return self.hasil_crossover

    # ---------- langkah 5: mutasi ----------
    def mutasi(self):
        if not self.hasil_crossover:
            self.crossover()

        hasil = []
        for kromosom in self.hasil_crossover:
            gen = list(kromosom)
            for i in range(len(gen)):
                if random.random() < self.laju_mutasi:
                    gen[i] = random.choice(self.GEN_POOL)
            hasil.append("".join(gen))

        self.hasil_mutasi = hasil
        return self.hasil_mutasi

    # ---------- langkah 6: generasi baru ----------
    def generasi_baru(self):
        if not self.hasil_mutasi:
            self.mutasi()
        self.populasi_baru = self.hasil_mutasi
        self.populasi = self.populasi_baru
        self.generasi += 1
        # reset agar bisa dihitung ulang utk generasi berikutnya
        self.fitness = []
        self.mating_pool = []
        self.hasil_crossover = []
        self.hasil_mutasi = []
        return self.populasi

    # ---------- jalankan proses lengkap 1 generasi ----------
    def jalankan_satu_generasi(self):
        if not self.populasi:
            self.buat_populasi_awal()
        self.hitung_fitness()
        self.seleksi_roulette()
        self.crossover()
        self.mutasi()
        self.generasi_baru()
        self.hitung_fitness()  # evaluasi populasi baru
        return {
            "populasi_baru": self.populasi,
            "fitness_baru": self.fitness,
        }


# ---------------------------------------------------------------
# 3. FUNGSI-FUNGSI MENU
# ---------------------------------------------------------------
def tampilkan_kamus():
    print("\n=== KAMUS BAHASA DAERAH TOLAKI ===")
    print(f"{'No':<4}{'Tolaki':<12}{'Indonesia':<12}")
    print("-" * 28)
    for i, kata in enumerate(kamus_tolaki, 1):
        print(f"{i:<4}{kata['tolaki']:<12}{kata['indonesia']:<12}")


def cari_kata():
    kunci = input("Masukkan kata (Tolaki/Indonesia) yang dicari: ").strip().lower()
    ditemukan = False
    for kata in kamus_tolaki:
        if kunci == kata["tolaki"].lower():
            print(f"'{kata['tolaki']}' (Tolaki) -> '{kata['indonesia']}' (Indonesia)")
            ditemukan = True
        elif kunci == kata["indonesia"].lower():
            print(f"'{kata['indonesia']}' (Indonesia) -> '{kata['tolaki']}' (Tolaki)")
            ditemukan = True
    if not ditemukan:
        print("Kata tidak ditemukan dalam kamus.")


def pilih_kata_target():
    tampilkan_kamus()
    idx = input("Pilih NOMOR kata Tolaki sebagai target pencarian GA: ").strip()
    try:
        idx = int(idx) - 1
        if 0 <= idx < len(kamus_tolaki):
            return kamus_tolaki[idx]["tolaki"]
    except ValueError:
        pass
    print("Pilihan tidak valid, menggunakan kata pertama sebagai default.")
    return kamus_tolaki[0]["tolaki"]


# ---------------------------------------------------------------
# 4. PROGRAM UTAMA (MENU)
# ---------------------------------------------------------------
def main():
    ga = None

    menu = """
=== Kamus Bahasa Daerah (Tolaki) ===
1. Tampilkan Kamus
2. Cari Kata
3. Jalankan Algoritma Genetika
4. Tampilkan Populasi
5. Hasil Fitness
6. Seleksi Roulette
7. Cross Over
8. Mutasi
9. Generasi Baru
10. Keluar
"""

    while True:
        print(menu)
        pilihan = input("Pilih menu (1-10): ").strip()

        if pilihan == "1":
            tampilkan_kamus()

        elif pilihan == "2":
            cari_kata()

        elif pilihan == "3":
            target = pilih_kata_target()
            ga = AlgoritmaGenetika(target, ukuran_populasi=6, laju_mutasi=0.1)
            print(f"\nTarget pencarian GA: '{target}' (panjang {len(target)} karakter)")
            ga.buat_populasi_awal()
            print("Populasi awal :", ga.populasi)
            ga.hitung_fitness()
            print("Fitness awal  :", ga.fitness)
            ga.seleksi_roulette()
            print("Mating pool   :", ga.mating_pool)
            ga.crossover()
            print("Hasil crossover:", ga.hasil_crossover)
            ga.mutasi()
            print("Hasil mutasi  :", ga.hasil_mutasi)
            ga.generasi_baru()
            ga.hitung_fitness()
            print("Populasi generasi ke-1:", ga.populasi)
            print("Fitness generasi ke-1 :", ga.fitness)
            terbaik = max(ga.fitness)
            print(f"Fitness terbaik generasi ke-1: {terbaik} / {ga.panjang}")

        elif pilihan == "4":
            if ga is None:
                print("Jalankan menu 3 terlebih dahulu.")
            else:
                print("Populasi saat ini:", ga.populasi)

        elif pilihan == "5":
            if ga is None:
                print("Jalankan menu 3 terlebih dahulu.")
            else:
                ga.hitung_fitness()
                for i, (k, f) in enumerate(zip(ga.populasi, ga.fitness), 1):
                    print(f"Individu {i}: {k}  -> fitness = {f}")

        elif pilihan == "6":
            if ga is None:
                print("Jalankan menu 3 terlebih dahulu.")
            else:
                ga.seleksi_roulette()
                print("Probabilitas seleksi:", [round(p, 3) for p in ga.probabilitas])
                print("Mating pool terpilih:", ga.mating_pool)

        elif pilihan == "7":
            if ga is None:
                print("Jalankan menu 3 terlebih dahulu.")
            else:
                ga.crossover()
                print("Hasil crossover:", ga.hasil_crossover)

        elif pilihan == "8":
            if ga is None:
                print("Jalankan menu 3 terlebih dahulu.")
            else:
                ga.mutasi()
                print("Hasil mutasi:", ga.hasil_mutasi)

        elif pilihan == "9":
            if ga is None:
                print("Jalankan menu 3 terlebih dahulu.")
            else:
                ga.generasi_baru()
                ga.hitung_fitness()
                print(f"Populasi generasi ke-{ga.generasi}:", ga.populasi)
                print("Fitness:", ga.fitness)

        elif pilihan == "10":
            print("Terima kasih. Program selesai.")
            break

        else:
            print("Pilihan tidak dikenali, silakan coba lagi.")


if __name__ == "__main__":
    main()
