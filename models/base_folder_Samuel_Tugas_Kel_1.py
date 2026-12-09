"""Kelas kendaraan untuk Smart Transportation & Fleet Rental Management System.

Penanggung jawab: Anggota 1 - Kendaraan (Vehicle).
"""

import re
from abc import ABC, abstractmethod
from typing import Any, Self


class Vehicle(ABC):
    """Kelas induk abstrak: tidak bisa dibuat objeknya secara langsung."""

    # Pengali tarif untuk kendaraan premium (1.5 = lebih mahal 50%)
    LUXURY_MULTIPLIER: float = 1.5

    def __init__(
        self,
        vehicle_id: str,
        brand: str,
        model: str,
        year: int,
        license_plate: str,
        mileage: float = 0.0,
        is_luxury: bool = False,
    ) -> None:
        # Tolak plat nomor yang formatnya salah sejak objek dibuat
        if not self.validate_license_plate(license_plate):
            raise ValueError(f"Format nomor polisi tidak valid: '{license_plate}'")

        self.vehicle_id: str = vehicle_id
        self.brand: str = brand
        self.model: str = model
        self.year: int = year
        self.license_plate: str = license_plate
        self.is_luxury: bool = is_luxury
        self.__mileage: float = 0.0  # private: hanya diakses di dalam Vehicle
        self.mileage = mileage  # lewat setter agar nilai awal ikut divalidasi

    # ---------- Getter dan Setter ----------
    @property
    def mileage(self) -> float:
        """Getter: jarak tempuh dalam kilometer."""
        return self.__mileage

    @mileage.setter
    def mileage(self, value: float) -> None:
        """Setter: jarak tempuh tidak boleh negatif."""
        if value < 0:
            raise ValueError(f"Mileage tidak boleh negatif (input: {value}).")
        self.__mileage = float(value)

    # ---------- Method abstrak ----------
    @abstractmethod
    def calculate_rental_fee(self, days: int) -> float:
        """Menghitung total biaya sewa (Rupiah). Wajib di-override."""

    # ---------- Method bantu untuk kelas anak ----------
    def _finalize_fee(self, daily_rate: float, days: int) -> float:
        """Memvalidasi lama sewa, lalu menghitung total biaya."""
        if days <= 0:
            raise ValueError(f"Lama sewa harus minimal 1 hari (input: {days}).")
        multiplier = self.LUXURY_MULTIPLIER if self.is_luxury else 1.0
        return float(daily_rate * days * multiplier)

    # ---------- Class method (factory) ----------
    @classmethod
    def create_luxury_fleet(
        cls,
        brand: str,
        model: str,
        year: int,
        license_plates: list[str],
        **specific_attributes: Any,
    ) -> list[Self]:
        """Membuat beberapa unit premium sekaligus, satu unit per plat nomor.

        `cls` adalah kelas yang memanggil (ElectricVehicle atau FuelVehicle).
        `specific_attributes` berisi atribut khusus kelas tersebut,
        misalnya battery_capacity=80.0 atau fuel_type="Diesel".
        """
        return [
            cls(
                vehicle_id=f"LUX-{plate.replace(' ', '')}",
                brand=brand,
                model=model,
                year=year,
                license_plate=plate,
                is_luxury=True,
                **specific_attributes,
            )
            for plate in license_plates
        ]

    # ---------- Static method (fungsi utilitas) ----------
    @staticmethod
    def validate_license_plate(license_plate: str) -> bool:
        """Cek format plat Indonesia, contoh: 'DB 1234 AB'.

        Pola: 1-2 huruf, spasi, 1-4 angka (tidak diawali 0),
        lalu boleh diikuti spasi dan 1-3 huruf. Hanya format yang dicek,
        bukan apakah plat tersebut benar-benar terdaftar.
        """
        pattern = r"[A-Z]{1,2} [1-9][0-9]{0,3}( [A-Z]{1,3})?"
        return re.fullmatch(pattern, license_plate) is not None


class ElectricVehicle(Vehicle):
    """Kendaraan listrik."""

    BASE_DAILY_RATE: float = 400_000.0  # tarif dasar per hari
    RATE_PER_KWH: float = 1_000.0  # tambahan per kWh kapasitas baterai

    def __init__(
        self,
        vehicle_id: str,
        brand: str,
        model: str,
        year: int,
        license_plate: str,
        battery_capacity: float,
        mileage: float = 0.0,
        is_luxury: bool = False,
    ) -> None:
        super().__init__(
            vehicle_id, brand, model, year, license_plate, mileage, is_luxury
        )
        if battery_capacity <= 0:
            raise ValueError("Kapasitas baterai harus lebih dari 0 kWh.")
        self.battery_capacity: float = battery_capacity  # satuan kWh

    def calculate_rental_fee(self, days: int) -> float:
        """(tarif dasar + kWh x tarif per kWh) x hari x pengali luxury."""
        daily_rate = self.BASE_DAILY_RATE + self.battery_capacity * self.RATE_PER_KWH
        return self._finalize_fee(daily_rate, days)


class FuelVehicle(Vehicle):
    """Kendaraan berbahan bakar minyak."""

    BASE_DAILY_RATE: float = 350_000.0
    # Biaya tambahan per hari menurut jenis bahan bakar
    FUEL_SURCHARGES: dict[str, float] = {"Bensin": 50_000.0, "Diesel": 75_000.0}

    def __init__(
        self,
        vehicle_id: str,
        brand: str,
        model: str,
        year: int,
        license_plate: str,
        fuel_type: str,
        mileage: float = 0.0,
        is_luxury: bool = False,
    ) -> None:
        super().__init__(
            vehicle_id, brand, model, year, license_plate, mileage, is_luxury
        )
        if fuel_type not in self.FUEL_SURCHARGES:
            raise ValueError(
                f"Jenis bahan bakar '{fuel_type}' tidak dikenal. "
                f"Pilihan: {', '.join(self.FUEL_SURCHARGES)}."
            )
        self.fuel_type: str = fuel_type

    def calculate_rental_fee(self, days: int) -> float:
        """(tarif dasar + tambahan bahan bakar) x hari x pengali luxury."""
        daily_rate = self.BASE_DAILY_RATE + self.FUEL_SURCHARGES[self.fuel_type]
        return self._finalize_fee(daily_rate, days)
