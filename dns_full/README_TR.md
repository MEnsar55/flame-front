# BLASTNet φ=0,5: tam arşiv doğrulaması ve orta kesitler
Kaynak: https://www.kaggle.com/datasets/blastnet/premixed-flame-slot-burner-dns-h2air-phi05
Bilimsel metadata: https://blastnet.github.io/premixed_slot_flame_h2air
Tam orijinal ZIP çalışma sırasında indirilip doğrulanmıştır; bu pakette küçük çalışma çıktıları vardır. Orijinal ZIP'i doğrudan Kaggle'dan almak için Windows PowerShell örneği:
```powershell
curl.exe -fL --retry 3 -C - --output blastnet_phi05.zip "https://api.kaggle.com/v1/datasets/download/blastnet/premixed-flame-slot-burner-dns-h2air-phi05?datasetVersionNumber=1"
Get-FileHash .\blastnet_phi05.zip -Algorithm SHA256
```
`full_manifest.json` arşiv SHA-256'sını, resmî depolama kaynağından alınan ve karşılaştırılan MD5'i, her dosyanın SHA-256 ve ZIP CRC değerlerini içerir. `verify_full.py` programı, aynı klasörde ZIP ve Kaggle envanteri ile Python 3.11+ üzerinde çalıştırılabilir.
`BLASTNet_phi05_15_alan_merkez_kesitler.npz` doğrudan ZIP'ten alınmış, beş zamana ait 15 alanın tüm orta z düzlemlerini içerir. Her alan float32 ve eksenler (zaman, x, y) = (5,651,401), z indeksi 100 (z=0 m). Koordinatlar `x_m`, `y_m`, `z_m` ve `time_s`; diğer anahtar adları resmî metadata ile aynıdır. T_K kelvin, P_Pa pascal, RHO_kgm-3 kg/m³, U bileşenleri m/s, Y ile başlayanlar boyutsuz kütle kesirleridir. Ham negatif değerler korunmuştur. C sıralaması kullanılmıştır; faz 1'de C/F giriş düzlemi komşuluk farklarıyla sınanmıştır. `all_fields_qc.json` ham ve kesit aralıklarını verir. `make_full_slices.py` NumPy gerektirir.
