# PBO Tugas Akhir: Rental Kendaraan

Capstone Project Pemrograman Berorientasi Objek (CSP2171), Opsi D.
Membutuhkan Python 3.12.

## Anggota Kelompok
    
    1. Samuel Pangau (250211060126)
    2. Made Kirana Dwi Arsita (250211060009)
    3. Dennise Sumenda (250211060021)
    4. Joseph Jevon Tulungen (250211060063)

## Struktur Pembagian Jobdesk Anggota:
    1. Samuel Pangau (Anggota 1)
    models/__init__.py   penanda package
    models/base.py       Vehicle, ElectricVehicle, FuelVehicle
    coba.py              file tes

    2. Made Kirana Dwi Arsita (Anggota 2)
    models/domain.py     Customer, Driver, Rental Booking

    3. Dennise Sumenda (Anggota 3)
    models/services.py   fitur-fitur seperti menambahkan booking, list customer, list vehicle, dll

    4. Joseph Jevon Tulungen (Anggota 4)
    exceptions/custom_exceptions    hierarki kelas custom exception (RentalSystemError, dll.)
    storage/persistence.py          penyimpanan dan pemuatan data JSON
    main.py                         antarmuka menu utama dan penanganan eksepsi
