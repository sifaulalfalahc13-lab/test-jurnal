# TODO - esefelFX v2.0 Responsif & Fleksibel

## Rencana Perubahan (sesuai persetujuan user)
1. Modifikasi layout shell utama agar lebih responsif: hindari pembungkus/constraint lebar kaku.
2. Ubah breakpoint navigasi:
   - Bottom navigation: tampil di mobile (md:hidden)
   - Sidebar desktop: tampil mulai md (hidden md:flex / hidden md:block)
   - Grid layout: gunakan md breakpoint (bukan lg).
3. View "Riwayat": rombak `renderRows()` agar multi-device:
   - Desktop/tablet: tampilkan tabel (tanpa `min-w-[920px]`).
   - Mobile: sembunyikan tabel dan render card-style glassmorphism yang bisa di-scroll.
4. Pastikan area sentuh tombol cukup padding (p-3/p-4) pada komponen yang diubah.
5. Periksa z-index overlay/modal/FAB agar tidak menutup navigasi utama.

## Langkah Eksekusi
- [x] Step 1: Update layout container + sidebar/bottom nav + grid breakpoint di `index.html`.
- [ ] Step 2: Update section `riwayat` markup tabel (hapus `min-w-[920px]`, tambahkan container mobile card).
- [ ] Step 3: Ganti full fungsi `renderRows()` di view `riwayat`.
- [ ] Step 4: Tambahkan/rapikan z-index class bila perlu (modal detail jika ada).
- [ ] Step 5: Smoke test cepat (desktop vs mobile) untuk memastikan tidak ada overlap/tertutup dan klik tombol bekerja.


