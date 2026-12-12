"""Entry point utama aplikasi Smart Transportation & Fleet Rental Management System."""

from exceptions.custom_exceptions import (
    DuplicateEntityError,
    EntityInUseError,
    EntityNotFoundError,
    RentalSystemError,
    StorageError,
    ValidationError,
    VehicleUnavailableError,
)
from models.base import ElectricVehicle, FuelVehicle, Vehicle
from models.domain import Customer, Driver
from models.services import RentalService
from storage.persistence import JsonStorageManager


def seed_initial_data(service: RentalService) -> None:
    """Isi data awal menggunakan factory method dan entitas contoh jika JSON belum ada."""
    for vehicle in Vehicle.create_luxury_fleet():
        service.add_vehicle(vehicle)

    customer = Customer("CUST-01", "Andi Pratama", "081234567890", "Manado")
    customer.deposit_balance = 1_500_000.0
    service.register_customer(customer)

    driver = Driver("DRV-01", "Budi Santoso", "SIM-A-998877", "085211223344")
    service.register_driver(driver)


def translate_and_raise(err: Exception) -> None:
    """Memetakan exception bawaan dari service/domain ke Custom Exception."""
    msg = str(err)
    if isinstance(err, KeyError):
        raise EntityNotFoundError(msg.strip("'\"")) from err
    if isinstance(err, (ValueError, TypeError)):
        if "sudah terdaftar" in msg:
            raise DuplicateEntityError(msg) from err
        if "sedang disewa" in msg:
            raise VehicleUnavailableError(msg) from err
        if "masih memiliki booking" in msg:
            raise EntityInUseError(msg) from err
        raise ValidationError(msg) from err
    raise RentalSystemError(msg) from err


def print_menu() -> None:
    print("\n==============================================")
    print(" SMART FLEET & RENTAL MANAGEMENT SYSTEM (OPSI D)")
    print("==============================================")
    print("1.  Lihat Daftar Armada Kendaraan")
    print("2.  Lihat Daftar Customer")
    print("3.  Lihat Daftar Driver")
    print("4.  Tambah Kendaraan Baru (EV / BBM)")
    print("5.  Registrasi Customer Baru")
    print("6.  Registrasi Driver Baru")
    print("7.  Buat Pemesanan Rental (Booking)")
    print("8.  Lihat Daftar Pemesanan & Total Biaya")
    print("9.  Batalkan Pemesanan (Cancel Booking)")
    print("10. Hapus Kendaraan / Customer / Driver")
    print("11. Simulasi Uji Eksepsi (Edge Cases)")
    print("0.  Simpan & Keluar")


def handle_add_vehicle(service: RentalService) -> None:
    jenis = input("Jenis kendaraan (1 = Listrik/EV, 2 = BBM): ").strip()
    plat = input("Plat nomor (contoh: DB 1234 AB): ").strip()
    brand = input("Merek: ").strip()
    model = input("Model: ").strip()
    rate = float(input("Tarif harian (Rp): ").strip())
    mileage = float(input("Jarak tempuh awal (km): ").strip() or 0)

    if jenis == "1":
        kwh = float(input("Kapasitas baterai (kWh): ").strip())
        vehicle: Vehicle = ElectricVehicle(
            plat, brand, model, rate, kwh, mileage
        )
    elif jenis == "2":
        cc = int(input("Kapasitas mesin (cc): ").strip())
        kml = float(input("Konsumsi BBM (km/liter): ").strip())
        vehicle = FuelVehicle(plat, brand, model, rate, cc, kml, mileage)
    else:
        raise ValidationError("Pilihan jenis kendaraan harus 1 atau 2.")

    service.add_vehicle(vehicle)


def handle_register_customer(service: RentalService) -> None:
    cid = input("ID Customer (contoh: CUST-02): ").strip()
    name = input("Nama lengkap: ").strip()
    phone = input("No. Telepon: ").strip()
    address = input("Alamat: ").strip()
    deposit = float(input("Deposit awal (Rp): ").strip() or 0)

    customer = Customer(cid, name, phone, address)
    customer.deposit_balance = deposit
    service.register_customer(customer)


def handle_register_driver(service: RentalService) -> None:
    did = input("ID Driver (contoh: DRV-02): ").strip()
    name = input("Nama lengkap: ").strip()
    sim = input("Nomor SIM: ").strip()
    phone = input("No. Telepon: ").strip()

    driver = Driver(did, name, sim, phone)
    service.register_driver(driver)


def handle_create_booking(service: RentalService) -> None:
    bid = input("ID Booking (contoh: BKG-01): ").strip()
    cid = input("ID Customer: ").strip()
    did = input("ID Driver: ").strip()
    plat = input("Plat Nomor Kendaraan: ").strip()
    days = int(input("Durasi sewa (hari): ").strip())

    booking = service.create_booking(bid, cid, did, plat, days)
    booking.show_booking()
    total = service.calculate_booking_total(booking.booking_id)
    print(f"Estimasi Total Biaya: Rp {total:,.0f}")


def handle_delete_entity(service: RentalService) -> str:
    print("\n--- HAPUS DATA MASTER ---")
    print("1. Hapus Kendaraan (berdasarkan Plat Nomor)")
    print("2. Hapus Customer (berdasarkan ID Customer)")
    print("3. Hapus Driver (berdasarkan ID Driver)")
    sub = input("Pilih data yang akan dihapus (1-3): ").strip()

    if sub == "1":
        plat = input("Masukkan Plat Nomor kendaraan: ").strip()
        removed_v = service.remove_vehicle(plat)
        return f"Kendaraan {removed_v} berhasil dihapus."
    if sub == "2":
        cid = input("Masukkan ID Customer: ").strip()
        removed_c = service.remove_customer(cid)
        return f"Customer '{removed_c.name}' ({removed_c.customer_id}) berhasil dihapus."
    if sub == "3":
        did = input("Masukkan ID Driver: ").strip()
        removed_d = service.remove_driver(did)
        return f"Driver '{removed_d.name}' ({removed_d.driver_id}) berhasil dihapus."

    raise ValidationError("Pilihan sub-menu hapus harus 1, 2, atau 3.")


def run_exception_demo(service: RentalService) -> None:
    """Demonstrasi terstruktur blok try-except-else-finally untuk pengujian."""
    print("\n--- Simulasi Pengujian Penanganan Eksepsi ---")
    test_cases = [
        (
            "Plat nomor invalid",
            lambda: FuelVehicle("INVALID", "Honda", "Brio", 300_000, 1200, 18),
        ),
        (
            "Customer tidak ditemukan",
            lambda: service.create_booking(
                "TEST-1", "NO-CUST", "DRV-01", "DB 1001 EV", 2
            ),
        ),
        (
            "Durasi sewa negatif",
            lambda: service.create_booking(
                "TEST-2", "CUST-01", "DRV-01", "DB 1001 EV", -3
            ),
        ),
    ]

    for label, action in test_cases:
        print(f"\n[Uji] {label}:")
        try:
            action()
        except Exception as raw_err:
            try:
                translate_and_raise(raw_err)
            except RentalSystemError as custom_err:
                print(
                    f"  -> Tertangkap [{type(custom_err).__name__}]: {custom_err}"
                )
        else:
            print("  -> Berhasil tanpa error.")
        finally:
            print("  -> Blok finally dieksekusi (pembersihan sesi uji).")


def main() -> None:
    service = RentalService()
    storage = JsonStorageManager("data/app_data.json")

    try:
        loaded = storage.load_state(service)
        if not loaded:
            seed_initial_data(service)
            storage.save_state(service)
            print("Data awal berhasil diinisialisasi ke data/app_data.json.")
        else:
            print("Data berhasil dimuat dari data/app_data.json.")
    except StorageError as err:
        print(f"[PERINGATAN STORAGE] {err}")

    while True:
        print_menu()
        choice = input("Pilih menu (0-11): ").strip()

        if choice == "0":
            try:
                storage.save_state(service)
            except StorageError as err:
                print(f"[ERROR] {err}")
            else:
                print("Seluruh perubahan berhasil disimpan. Sampai jumpa!")
            finally:
                break

        try:
            if choice == "1":
                print("\n--- DAFTAR ARMADA KENDARAAN ---")
                vehicles = service.list_vehicles()
                if not vehicles:
                    print("Belum ada kendaraan terdaftar.")
                for v in vehicles:
                    status = (
                        "Tersedia"
                        if service.is_vehicle_available(v.license_plate)
                        else "Disewa"
                    )
                    print(
                        f"- {v} | Tarif: Rp {v.daily_rate:,.0f}/hari | "
                        f"Efisiensi: {v.calculate_energy_efficiency()} | "
                        f"Odometer: {v.mileage:,.0f} km | Status: {status}"
                    )

            elif choice == "2":
                print("\n--- DAFTAR CUSTOMER TERDAFTAR ---")
                customers = service.list_customers()
                if not customers:
                    print("Belum ada customer terdaftar.")
                for c in customers:
                    print("-" * 35)
                    c.show_customer()
                    print(f"Saldo Deposit: Rp {c.deposit_balance:,.0f}")

            elif choice == "3":
                print("\n--- DAFTAR DRIVER TERDAFTAR ---")
                drivers = service.list_drivers()
                if not drivers:
                    print("Belum ada driver terdaftar.")
                for d in drivers:
                    print("-" * 35)
                    d.show_driver()

            elif choice == "4":
                handle_add_vehicle(service)
                storage.save_state(service)

            elif choice == "5":
                handle_register_customer(service)
                storage.save_state(service)

            elif choice == "6":
                handle_register_driver(service)
                storage.save_state(service)

            elif choice == "7":
                handle_create_booking(service)
                storage.save_state(service)

            elif choice == "8":
                print("\n--- DAFTAR PEMESANAN AKTIF ---")
                bookings = service.list_bookings()
                if not bookings:
                    print("Belum ada pemesanan aktif.")
                for b in bookings:
                    b.show_booking()
                    total = service.calculate_booking_total(b.booking_id)
                    print(f"Total Biaya: Rp {total:,.0f}")

            elif choice == "9":
                bid = input("Masukkan ID Booking yang akan dibatalkan: ").strip()
                canceled = service.cancel_booking(bid)
                storage.save_state(service)
                print(f"Booking {canceled.booking_id} berhasil dibatalkan.")

            elif choice == "10":
                msg = handle_delete_entity(service)
                storage.save_state(service)
                print(msg)

            elif choice == "11":
                run_exception_demo(service)

            else:
                raise ValidationError("Pilihan menu tidak tersedia.")

        except RentalSystemError as err:
            print(f"\n[GAGAL - {type(err).__name__}] {err}")
        except Exception as raw_err:
            try:
                translate_and_raise(raw_err)
            except RentalSystemError as mapped_err:
                print(f"\n[GAGAL - {type(mapped_err).__name__}] {mapped_err}")
        else:
            if choice in {"4", "5", "6", "7", "9", "10"}:
                print("Operasi berhasil dan data telah disimpan ke JSON.")
        finally:
            pass


if __name__ == "__main__":
    main()