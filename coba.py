"""File tes untuk models/base.py."""

from models.base import ElectricVehicle, FuelVehicle, Vehicle

# Membuat kendaraan
avanza = FuelVehicle("DB 1234 AB", "Toyota", "Avanza", 350_000, 1496, 14)
ioniq = ElectricVehicle("DB 5678 CD", "Hyundai", "Ioniq 5", 700_000, 72.6)

# Menghitung biaya sewa 3 hari
for kendaraan in (avanza, ioniq):
    print(kendaraan)
    print("Biaya 3 hari:", kendaraan.calculate_rental_fee(3))
    print("Efisiensi:", kendaraan.calculate_energy_efficiency())

# Getter dan setter mileage
avanza.mileage = 1500
print("Jarak tempuh:", avanza.mileage)

# Simulasi error
try:
    avanza.mileage = -10
except ValueError as error:
    print("Error:", error)

# Static method
print(Vehicle.validate_license_plate("DB 1234 AB"))  # True
print(Vehicle.validate_license_plate("12345"))  # False

# Class method
for kendaraan in Vehicle.create_luxury_fleet():
    print(kendaraan)
