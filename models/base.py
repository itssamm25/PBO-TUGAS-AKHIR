"""Kelas dasar kendaraan untuk sistem rental (Opsi D)."""

import math
import re
from abc import ABC, abstractmethod


def _validate_number(
    value: float, name: str, allow_zero: bool = True
) -> float:
    """Pastikan value berupa angka yang tidak negatif (atau harus positif)."""
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise TypeError(f"{name} harus berupa angka.")
    if (
        not math.isfinite(value)
        or value < 0
        or (value == 0 and not allow_zero)
    ):
        rule = "tidak boleh negatif" if allow_zero else "harus lebih dari 0"
        raise ValueError(f"{name} {rule}.")
    return float(value)


class BatteryPack:
    """Komponen baterai milik kendaraan listrik (Composition)."""

    def __init__(self, capacity_kwh: float) -> None:
        self.capacity_kwh = _validate_number(
            capacity_kwh, "Kapasitas baterai", allow_zero=False
        )


class EngineSpec:
    """Komponen mesin milik kendaraan BBM (Composition)."""

    def __init__(self, engine_cc: int, km_per_liter: float) -> None:
        _validate_number(engine_cc, "Kapasitas mesin", allow_zero=False)
        self.engine_cc = engine_cc
        self.km_per_liter = _validate_number(
            km_per_liter, "Konsumsi BBM", allow_zero=False
        )


class Vehicle(ABC):
    """Kelas induk abstrak untuk semua kendaraan rental."""

    def __init__(
        self,
        license_plate: str,
        brand: str,
        model: str,
        daily_rate: float,
        mileage: float = 0,
    ) -> None:
        if not self.validate_license_plate(license_plate):
            raise ValueError(
                f"Format plat nomor tidak valid: {license_plate!r}"
            )
        self.license_plate = license_plate.strip().upper()
        self.brand = brand
        self.model = model
        self.daily_rate = _validate_number(
            daily_rate, "Tarif harian", allow_zero=False
        )
        self.mileage = mileage  # divalidasi oleh setter

    @property
    def mileage(self) -> float:
        """Jarak tempuh kendaraan dalam kilometer."""
        return self.__mileage

    @mileage.setter
    def mileage(self, value: float) -> None:
        self.__mileage = _validate_number(value, "Jarak tempuh")

    @abstractmethod
    def calculate_rental_fee(self, days: int) -> float:
        """Hitung biaya sewa untuk sejumlah hari."""

    @abstractmethod
    def calculate_energy_efficiency(self) -> str:
        """Kembalikan keterangan efisiensi energi kendaraan."""

    def _calculate_base_fee(self, days: int) -> float:
        """Biaya dasar (tarif harian x hari), dipakai oleh kelas anak."""
        if isinstance(days, bool) or not isinstance(days, int):
            raise TypeError("Jumlah hari harus bilangan bulat.")
        if days <= 0:
            raise ValueError("Jumlah hari harus lebih dari 0.")
        return self.daily_rate * days

    def to_dict(self) -> dict[str, object]:
        """Ubah objek menjadi dictionary agar bisa disimpan ke JSON."""
        return {
            "type": type(self).__name__,
            "license_plate": self.license_plate,
            "brand": self.brand,
            "model": self.model,
            "daily_rate": self.daily_rate,
            "mileage": self.mileage,
        }

    @classmethod
    def create_luxury_fleet(cls) -> list["Vehicle"]:
        """Buat armada premium.

        Vehicle.create_luxury_fleet() mengembalikan semua kendaraan,
        sedangkan pemanggilan lewat kelas anak hanya jenis kelas tersebut.
        """
        fleet: list[Vehicle] = [
            ElectricVehicle("DB 1001 EV", "Tesla", "Model S", 2_500_000, 100),
            ElectricVehicle("DB 1002 EV", "BMW", "i7", 3_000_000, 100),
            FuelVehicle(
                "DB 2001 LX", "Toyota", "Alphard", 2_000_000, 2496, 10
            ),
            FuelVehicle(
                "DB 2002 LX", "Mercedes-Benz", "S-Class", 3_500_000, 2999, 9
            ),
        ]
        return [vehicle for vehicle in fleet if isinstance(vehicle, cls)]

    @staticmethod
    def validate_license_plate(license_plate: str) -> bool:
        """Cek format plat Indonesia, misalnya 'DB 1234 AB'."""
        if not isinstance(license_plate, str):
            return False
        pattern = r"[A-Z]{1,2} [1-9][0-9]{0,3}( [A-Z]{1,3})?"
        return re.fullmatch(pattern, license_plate.strip().upper()) is not None

    def __str__(self) -> str:
        return f"{self.brand} {self.model} ({self.license_plate})"


class ElectricVehicle(Vehicle):
    """Kendaraan listrik."""

    CHARGING_FEE_PER_DAY = 50_000
    KM_PER_KWH = 6.0

    def __init__(
        self,
        license_plate: str,
        brand: str,
        model: str,
        daily_rate: float,
        battery_capacity_kwh: float,
        mileage: float = 0,
    ) -> None:
        super().__init__(license_plate, brand, model, daily_rate, mileage)
        self.battery_pack = BatteryPack(battery_capacity_kwh)

    def calculate_rental_fee(self, days: int) -> float:
        """Tarif dasar ditambah biaya pengisian daya per hari."""
        return (
            self._calculate_base_fee(days) + self.CHARGING_FEE_PER_DAY * days
        )

    def calculate_energy_efficiency(self) -> str:
        range_km = self.battery_pack.capacity_kwh * self.KM_PER_KWH
        return f"{self.KM_PER_KWH} km/kWh, jangkauan sekitar {range_km:.0f} km"

    def to_dict(self) -> dict[str, object]:
        data = super().to_dict()
        data["battery_capacity_kwh"] = self.battery_pack.capacity_kwh
        return data


class FuelVehicle(Vehicle):
    """Kendaraan berbahan bakar minyak (BBM)."""

    SERVICE_FEE_PER_DAY = 100_000

    def __init__(
        self,
        license_plate: str,
        brand: str,
        model: str,
        daily_rate: float,
        engine_cc: int,
        km_per_liter: float,
        mileage: float = 0,
    ) -> None:
        super().__init__(license_plate, brand, model, daily_rate, mileage)
        self.engine_spec = EngineSpec(engine_cc, km_per_liter)

    def calculate_rental_fee(self, days: int) -> float:
        """Tarif dasar ditambah biaya perawatan mesin per hari."""
        return self._calculate_base_fee(days) + self.SERVICE_FEE_PER_DAY * days

    def calculate_energy_efficiency(self) -> str:
        return f"{self.engine_spec.km_per_liter:g} km/liter"

    def to_dict(self) -> dict[str, object]:
        data = super().to_dict()
        data["engine_cc"] = self.engine_spec.engine_cc
        data["km_per_liter"] = self.engine_spec.km_per_liter
        return data
