// Tipe data mengikuti Dokument/02-Backend/openapi.json.
export type Jenjang = "D3" | "D4" | "S1" | "S2" | "S3";
export type Kategori = "memenuhi" | "hampir_memenuhi" | "belum_memenuhi";

export type TokenOut = { token_akses: string; token_penyegar: string; kedaluwarsa_detik: number };
export type Peran = "mahasiswa" | "dosen" | "admin_instansi" | "admin";

export type Pengguna = {
  id: string;
  email: string;
  peran: Peran | string;
  /** Waktu foto profil terakhir diganti; kosong bila belum ada foto. */
  foto_pada?: string | null;
  /** Kosong bila pemilik belum membuktikan alamat emailnya lewat kode atau tautan. */
  email_terverifikasi_pada?: string | null;
  instansi_id?: string | null;
  nama: string;
  tanggal_lahir?: string | null;
  negara_domisili?: string | null;
  provinsi_domisili?: string | null;
  kota_domisili?: string | null;
  kampus?: string | null;
  jenis_kampus?: string | null;
  program_studi?: string | null;
  jenjang?: string | null;
  semester?: number | null;
  ipk?: string | null;
  ips_terakhir?: string | null;
  minat?: string[] | null;
  penghasilan_orang_tua?: number | null;
  skor_bahasa?: Record<string, number> | null;
  kewarganegaraan?: string | null;
  kondisi_khusus?: string[] | null;
  catatan_tambahan?: string | null;
  profil_lanjutan?: ProfilLanjutan | null;
  preferensi_notifikasi: { email?: boolean; push?: boolean };
};
export type ReferensiWilayah = { negara: string[]; provinsi: string[]; negara_asal: string };
export type ProfilLanjutan = {
  provinsi_asal?: string | null;
  kota_asal?: string | null;
  sekolah_asal?: string | null;
  jenis_sekolah?: "SMA" | "SMK" | "MA" | "Pesantren" | "Lainnya" | null;
  jurusan_sekolah?: string | null;
  tahun_lulus?: number | null;
  fakultas?: string | null;
  organisasi?: Record<string, string | number>[];
  prestasi?: Record<string, string | number>[];
  sertifikat?: Record<string, string | number>[];
  pengalaman?: Record<string, string | number>[];
  keahlian?: string[];
  target_studi?: { jenjang: string[]; negara: string[]; bidang: string[] } | null;
};
export type HasilDaftar = TokenOut & { pengguna: Pengguna };

export type BeasiswaRingkas = {
  id: string;
  nama: string;
  penyelenggara?: string | null;
  negara?: string | null;
  jenjang?: string[] | null;
  tenggat?: string | null;
  tautan_resmi: string;
  /** Ke mana tautannya mengarah: laman beasiswanya, artikel portal informasi, atau situs penyelenggara saja. */
  jenis_tautan?: "beasiswa" | "informasi" | "situs";
  /** Penilaian untuk pengguna; ada di daftar Jelajah dan Detail. */
  kategori?: string | null;
  skor_kelayakan?: number | null;
  /** Estimasi peluang diterima (2 sampai 90), perkiraan dari kecocokan syarat, kekuatan profil, dan persaingan umum. */
  estimasi_peluang?: number | null;
  syarat_terpenuhi?: number;
  syarat_total?: number;
  luar_negeri?: boolean;
  /** Domain resmi penyelenggara untuk logo; kosong bila belum dikenali. */
  situs_penyelenggara?: string | null;
};
export type NegaraTujuan = { negara: string; jumlah: number; luar_negeri: boolean };
/** Hasil pemeriksaan satu syarat terhadap profil; hanya ada bila API mengirimnya. */
export type StatusSyarat = "terpenuhi" | "dalam_toleransi" | "gagal" | "tidak_diketahui";
export type Persyaratan = {
  jenis: string;
  nilai_batas?: Record<string, unknown> | null;
  dapat_dikejar: boolean;
  status?: StatusSyarat | string | null;
  catatan?: string | null;
};
export type BerkasWajib = { id: string; nama_berkas: string };
export type StatistikSeleksi = {
  program: string;
  periode: string;
  kuota?: number | null;
  pendaftar?: number | null;
  diterima?: number | null;
  rasio?: number | null;
  keandalan?: string;
  catatan?: string | null;
  sumber: string;
  url: string;
};
/** Isi laman resmi beasiswa. bahasa "id", "en", atau "lain"; isi dari pengurai aturan memakai bahasa lamannya. */
export type RincianBeasiswa = {
  manfaat: string[];
  syarat: { judul: string; teks: string }[];
  berkas: string[];
  cara_daftar: string[];
  jadwal: { waktu: string; teks: string }[];
  kuota?: string | null;
  kontak: string[];
  catatan: string[];
  lainnya: { judul: string; butir: string[] }[];
  sumber: string[];
  bahasa?: string | null;
  dibaca_pada?: string | null;
};
export type BeasiswaDetail = BeasiswaRingkas & {
  manfaat?: string | null;
  rincian?: RincianBeasiswa | null;
  tanggal_diperiksa?: string | null;
  persyaratan?: Persyaratan[];
  berkas_wajib?: BerkasWajib[];
  /** Penilaian kelayakan untuk pengguna; ada bila profil cukup lengkap. */
  kategori?: Kategori | string | null;
  alasan?: string[];
  catatan_kekurangan?: string[];
  alasan_peluang?: string[];
  dasar_peluang?: "statistik" | "perkiraan" | null;
  tingkat_persaingan?: "sangat_ketat" | "ketat" | "sedang" | "longgar" | null;
  statistik_seleksi?: StatistikSeleksi[];
};
export type DetailAdmin = BeasiswaDetail & { status: string; alasan_ditandai?: string | null };
export type AntreanItem = BeasiswaRingkas & { status: string; alasan_ditandai?: string | null; nama_sumber: string };

export type Rekomendasi = {
  beasiswa: BeasiswaRingkas;
  kategori: Kategori;
  alasan: string[];
  catatan_kekurangan: string[];
  tenggat?: string | null;
  skor_kelayakan?: number | null;
  estimasi_peluang?: number | null;
  syarat_terpenuhi?: number;
  syarat_total?: number;
  luar_negeri?: boolean;
};
export type Ringkasan = { memenuhi: number; hampir_memenuhi: number; belum_memenuhi: number };

export type Dokumen = {
  id: string;
  jenis: string;
  nama_berkas: string;
  status_baca: string;
  hasil_baca?: Record<string, unknown> | null;
  tanggal_unggah: string;
  ada_berkas?: boolean;
};

export type Tersimpan = { beasiswa: BeasiswaRingkas; status_rencana?: string | null };
export type ChecklistBeasiswa = {
  beasiswa: BeasiswaRingkas;
  berkas: { id: string; nama_berkas: string; selesai: boolean }[];
};
export type Acara = { jenis: "tenggat" | "tugas" | "rekomendasi"; kategori?: string | null; tanggal: string; judul: string; ref_id: string; selesai: boolean };
export type Tugas = { id: string; judul: string; tanggal: string; selesai: boolean };
export type Notifikasi = {
  id: string;
  jenis: string;
  dibaca: boolean;
  tanggal_acuan: string;
  judul: string;
  pesan: string;
  beasiswa_id: string;
};
export type SesiChat = { id: string; judul: string; dibuat_pada: string; diubah_pada: string; jumlah: number };
export type Chat = {
  id: string;
  sesi_id?: string | null;
  pesan: string;
  jawaban?: string | null;
  waktu: string;
  rujukan: { id: string; nama: string; tautan_resmi: string }[];
};
export type Sumber = {
  id: string;
  nama: string;
  url: string;
  jenis: "pantau_otomatis" | "tautan_keluar" | "input_manual" | "rujukan" | string;
  negara?: string | null;
  jadwal?: string | null;
  status_terakhir: string;
  gagal_beruntun?: number;
  aktif: boolean;
};
export type Laporan = {
  beasiswa_per_status: Record<string, number>;
  sumber_per_status: Record<string, number>;
  jumlah_sumber: number;
  jumlah_mahasiswa: number;
  divalidasi_ai?: number;
  jumlah_dosen?: number;
  pengajuan_menunggu?: number;
  lupa_sandi_menunggu?: number;
};
export type PengaturanAdmin = { auto_validasi_ai: boolean };

export type ButirMemori = { id: string; jenis: string; isi: string; sumber?: string | null; aktif: boolean; dibuat_pada: string };
export type StatistikMemori = { memori_aktif: boolean; jumlah: number; jumlah_dipakai: number; perkiraan_token: number; per_jenis: Record<string, number> };
export type StatistikChat = {
  jumlah: number;
  tujuh_hari: number;
  pertama: string | null;
  terakhir: string | null;
  rata_panjang_jawaban: number;
  beasiswa_teratas: { id: string; nama: string; jumlah: number }[];
  jumlah_sesi?: number;
  token_masuk?: number;
  token_keluar?: number;
  dijawab_server?: number;
  dijawab_ponsel?: number;
  per_hari?: { tanggal: string; jumlah: number }[];
  topik?: { kata: string; jumlah: number }[];
  per_sesi?: { judul: string; pertanyaan: number; token_masuk: number; token_keluar: number }[];
};

/** Profil akademik dosen dari GET /me/dosen. */
export type ProfilDosen = {
  id: string;
  jenis_identitas: "nidn" | "nuptk" | string;
  nomor_identitas: string;
  jabatan_fungsional?: string | null;
  pendidikan_terakhir?: string | null;
  bidang_ilmu?: string | null;
  minat_riset?: string[] | null;
  jenjang_target?: string | null;
  orcid?: string | null;
  asal: string;
  tanggal_lahir?: string | null;
  status_kepegawaian?: string | null;
  jenis_kampus?: string | null;
  ipk_terakhir?: string | number | null;
  skor_bahasa?: Record<string, number> | null;
  tujuan_studi?: string | null;
  negara_tujuan?: string[] | null;
  tahun_mulai_mengabdi?: number | null;
  openalex_id?: string | null;
  tautan_scopus?: string | null;
  tautan_scholar?: string | null;
  tautan_sinta?: string | null;
  publikasi?: RingkasanPublikasi | null;
  publikasi_diperbarui?: string | null;
};

/** Ringkasan publikasi dosen dari OpenAlex, disimpan di profil_dosen.publikasi. */
export type RingkasanPublikasi = {
  sumber: string;
  openalex_id?: string | null;
  nama?: string | null;
  jumlah_karya: number;
  jumlah_sitasi: number;
  h_index?: number | null;
  i10_index?: number | null;
  topik: { nama: string; bidang?: string | null; subbidang?: string | null }[];
  kata_kunci: string[];
  afiliasi_terakhir: { nama: string; negara?: string | null }[];
  negara_mitra: string[];
  karya_kolaborasi_internasional: number;
  karya_dibaca: number;
  karya_terbaru: { judul: string; tahun?: number | null; sitasi: number }[];
};
