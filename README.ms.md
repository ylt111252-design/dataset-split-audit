[English](README.md) · [中文](README.zh-CN.md) · **Bahasa Melayu**

# Semakan pertindihan set data

Imej latihan mungkin muncul dalam set pengesahan dengan nama berbeza. Alat Python ini membandingkan kandungan fail pada komputer sendiri. Gunakan Python 3.10 atau versi lebih baharu.

```sh
python audit.py --demo
python audit.py ./train ./validation.zip --fail-on-overlap
python -m unittest -v
```

Demo menjana tiga imej satu piksel. Set latihan mengandungi merah dan hijau. Set pengesahan mengandungi hijau dengan nama baharu serta dua salinan biru. Daripada dua imej unik dalam set pengesahan, satu muncul dalam set latihan. Pertindihannya ialah **50%**.

Arahan kedua menerima folder atau ZIP yang dipercayai. Laporan hanya memaparkan ringkasan. Pilihan semakan memberikan kod keluar 1 jika terdapat pertindihan dan 2 jika input kosong atau tidak sah. Arahan ketiga menjalankan ujian.

Contoh portfolio ini dihasilkan selepas semakan projek pengelasan imej. Semua contoh dijana oleh program. Imej yang dipotong, dikodkan semula atau berasal daripada sumber sama masih perlu disemak secara berasingan.
