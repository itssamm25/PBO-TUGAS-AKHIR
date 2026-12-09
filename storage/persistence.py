"""Modul persistensi data berbasis JSON dan pathlib."""

import json
from pathlib import Path
from typing import Any

from exceptions.custom_exceptions import StorageError
from models.base import ElectricVehicle, FuelVehicle, Vehicle
from models.domain import Customer, Driver, RentalBooking
from models.services import RentalService


class JsonStorageManager:
    """Mengelola penyimpanan dan pemuatan status RentalService ke berkas JSON."""

    def __init__(self, file_path: str | Path = "data/app_data.json") -> None:
        self.file_path = Path(file_path)

    def save_state(self, service: RentalService) -> None:
        """Simpan seluruh entitas dari RentalService ke berkas JSON."""
        try:
            self.file_path.parent.mkdir(parents=True, exist_ok=True)

            payload: dict[str, Any] = {
                "vehicles": [
                    vehicle.to_dict() for vehicle in service.list_vehicles()
                ],
                "customers": [
                    {
                        "customer_id": c.customer_id,
                        "name": c.name,
                        "phone": c.phone,
                        "address": c.address,
                        "deposit_balance": c.deposit_balance,
                    }
                    for c in service.customers.values()
                ],
                "drivers": [
                    {
                        "driver_id": d.driver_id,
                        "name": d.name,
                        "license_number": d.license_number,
                        "phone": d.phone,
                    }
                    for d in service.drivers.values()
                ],
                "bookings": [
                    {
                        "booking_id": b.booking_id,
                        "customer_id": b.customer.customer_id,
                        "driver_id": b.driver.driver_id,
                        "license_plate": b.vehicle.license_plate,
                        "rental_days": b.rental_days,
                    }
                    for b in service.list_bookings()
                ],
            }

            with self.file_path.open("w", encoding="utf-8") as file:
                json.dump(payload, file, indent=4, ensure_ascii=False)

        except (OSError, TypeError, ValueError) as err:
            raise StorageError(
                f"Gagal menyimpan data ke '{self.file_path}': {err}"
            ) from err

    def load_state(self, service: RentalService) -> bool:
        """Muat data dari berkas JSON ke dalam instance RentalService.

        Mengembalikan True jika data berhasil dimuat, False jika berkas belum ada.
        """
        if not self.file_path.exists():
            return False

        try:
            with self.file_path.open("r", encoding="utf-8") as file:
                payload = json.load(file)

            # Bersihkan state saat ini sebelum memuat ulang
            service.vehicles.clear()
            service.customers.clear()
            service.drivers.clear()
            service.bookings.clear()

            # 1. Rekonstruksi Vehicles
            for v_data in payload.get("vehicles", []):
                vehicle = self._deserialize_vehicle(v_data)
                service.add_vehicle(vehicle)

            # 2. Rekonstruksi Customers
            for c_data in payload.get("customers", []):
                customer = Customer(
                    customer_id=c_data["customer_id"],
                    name=c_data["name"],
                    phone=c_data["phone"],
                    address=c_data["address"],
                )
                customer.deposit_balance = float(
                    c_data.get("deposit_balance", 0.0)
                )
                service.register_customer(customer)

            # 3. Rekonstruksi Drivers
            for d_data in payload.get("drivers", []):
                driver = Driver(
                    driver_id=d_data["driver_id"],
                    name=d_data["name"],
                    license_number=d_data["license_number"],
                    phone=d_data["phone"],
                )
                service.register_driver(driver)

            # 4. Rekonstruksi Bookings (Aggregation)
            for b_data in payload.get("bookings", []):
                service.create_booking(
                    booking_id=b_data["booking_id"],
                    customer_id=b_data["customer_id"],
                    driver_id=b_data["driver_id"],
                    license_plate=b_data["license_plate"],
                    rental_days=int(b_data["rental_days"]),
                )

            return True

        except (OSError, json.JSONDecodeError, KeyError, ValueError, TypeError) as err:
            raise StorageError(
                f"Gagal memuat data dari '{self.file_path}': {err}"
            ) from err

    @staticmethod
    def _deserialize_vehicle(data: dict[str, Any]) -> Vehicle:
        """Ubah dictionary JSON kembali menjadi objek ElectricVehicle atau FuelVehicle."""
        v_type = data.get("type")
        if v_type == "ElectricVehicle":
            return ElectricVehicle(
                license_plate=data["license_plate"],
                brand=data["brand"],
                model=data["model"],
                daily_rate=float(data["daily_rate"]),
                battery_capacity_kwh=float(data["battery_capacity_kwh"]),
                mileage=float(data.get("mileage", 0.0)),
            )
        if v_type == "FuelVehicle":
            return FuelVehicle(
                license_plate=data["license_plate"],
                brand=data["brand"],
                model=data["model"],
                daily_rate=float(data["daily_rate"]),
                engine_cc=int(data["engine_cc"]),
                km_per_liter=float(data["km_per_liter"]),
                mileage=float(data.get("mileage", 0.0)),
            )
        raise StorageError(f"Tipe kendaraan tidak dikenali: {v_type!r}")
