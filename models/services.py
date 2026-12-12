from models.base import Vehicle
from models.domain import Customer, Driver, RentalBooking


class RentalService:
    def __init__(self) -> None:
        self.vehicles: dict[str, Vehicle] = {}
        self.customers: dict[str, Customer] = {}
        self.drivers: dict[str, Driver] = {}
        self.bookings: dict[str, RentalBooking] = {}

    @staticmethod
    def _validate_identifier(value: str, name: str) -> str:
        if not isinstance(value, str):
            raise TypeError(f"{name} harus berupa teks.")

        value = value.strip()

        if not value:
            raise ValueError(f"{name} tidak boleh kosong.")

        return value

    @staticmethod
    def _validate_license_plate(license_plate: str) -> str:
        license_plate = RentalService._validate_identifier(
            license_plate, "Plat nomor"
        ).upper()

        if not Vehicle.validate_license_plate(license_plate):
            raise ValueError("Format plat nomor tidak valid.")

        return license_plate

    def add_vehicle(self, vehicle: Vehicle) -> Vehicle:
        if not isinstance(vehicle, Vehicle):
            raise TypeError("Objek harus berupa kendaraan.")

        license_plate = self._validate_license_plate(
            vehicle.license_plate
        )

        if license_plate in self.vehicles:
            raise ValueError(
                f"Kendaraan dengan plat {license_plate} sudah terdaftar."
            )

        self.vehicles[license_plate] = vehicle
        return vehicle

    def register_customer(self, customer: Customer) -> Customer:
        if not isinstance(customer, Customer):
            raise TypeError("Objek harus berupa Customer.")

        customer_id = self._validate_identifier(
            customer.customer_id, "ID Customer"
        )

        if customer_id in self.customers:
            raise ValueError(
                f"Customer dengan ID {customer_id} sudah terdaftar."
            )

        self.customers[customer_id] = customer
        return customer

    def register_driver(self, driver: Driver) -> Driver:
        if not isinstance(driver, Driver):
            raise TypeError("Objek harus berupa Driver.")

        driver_id = self._validate_identifier(
            driver.driver_id, "ID Driver"
        )

        if driver_id in self.drivers:
            raise ValueError(
                f"Driver dengan ID {driver_id} sudah terdaftar."
            )

        self.drivers[driver_id] = driver
        return driver

    def is_vehicle_available(self, license_plate: str) -> bool:
        license_plate = self._validate_license_plate(license_plate)

        if license_plate not in self.vehicles:
            raise KeyError(
                f"Kendaraan dengan plat {license_plate} tidak ditemukan."
            )

        for booking in self.bookings.values():
            if booking.vehicle.license_plate == license_plate:
                return False

        return True

    def create_booking(
        self,
        booking_id: str,
        customer_id: str,
        driver_id: str,
        license_plate: str,
        rental_days: int
    ) -> RentalBooking:

        booking_id = self._validate_identifier(
            booking_id, "ID Booking"
        )
        customer_id = self._validate_identifier(
            customer_id, "ID Customer"
        )
        driver_id = self._validate_identifier(
            driver_id, "ID Driver"
        )
        license_plate = self._validate_license_plate(license_plate)

        if booking_id in self.bookings:
            raise ValueError(
                f"Booking dengan ID {booking_id} sudah terdaftar."
            )

        if customer_id not in self.customers:
            raise KeyError(
                f"Customer dengan ID {customer_id} tidak ditemukan."
            )

        if driver_id not in self.drivers:
            raise KeyError(
                f"Driver dengan ID {driver_id} tidak ditemukan."
            )

        if license_plate not in self.vehicles:
            raise KeyError(
                f"Kendaraan dengan plat {license_plate} tidak ditemukan."
            )

        if not isinstance(rental_days, int) or isinstance(rental_days, bool):
            raise TypeError("Durasi rental harus berupa bilangan bulat.")

        if rental_days <= 0:
            raise ValueError(
                "Durasi rental harus lebih dari 0 hari."
            )

        if not self.is_vehicle_available(license_plate):
            raise ValueError(
                f"Kendaraan dengan plat {license_plate} sedang disewa."
            )

        booking = RentalBooking(
            booking_id,
            self.customers[customer_id],
            self.drivers[driver_id],
            self.vehicles[license_plate],
            rental_days
        )

        self.bookings[booking_id] = booking
        return booking

    def list_vehicles(self) -> list[Vehicle]:
        return list(self.vehicles.values())

    def list_bookings(self) -> list[RentalBooking]:
        return list(self.bookings.values())

    def cancel_booking(self, booking_id: str) -> RentalBooking:
        booking_id = self._validate_identifier(
            booking_id, "ID Booking"
        )

        if booking_id not in self.bookings:
            raise KeyError(
                f"Booking dengan ID {booking_id} tidak ditemukan."
            )

        return self.bookings.pop(booking_id)

    def calculate_booking_total(self, booking_id: str) -> float:
        booking_id = self._validate_identifier(
            booking_id, "ID Booking"
        )

        if booking_id not in self.bookings:
            raise KeyError(
                f"Booking dengan ID {booking_id} tidak ditemukan."
            )

        return self.bookings[booking_id].calculate_total()
    
    def remove_vehicle(self, license_plate: str) -> Vehicle:
        license_plate = self._validate_license_plate(license_plate)

        if license_plate not in self.vehicles:
            raise KeyError(
                f"Kendaraan dengan plat {license_plate} tidak ditemukan."
            )

        vehicle = self.vehicles[license_plate]

        for booking in self.bookings.values():
            if booking.vehicle is vehicle:
                raise ValueError(
                    f"Kendaraan {license_plate} masih memiliki booking. "
                    "Batalkan booking terlebih dahulu."
                )

        return self.vehicles.pop(license_plate)

    def remove_customer(self, customer_id: str) -> Customer:
        customer_id = self._validate_identifier(
            customer_id, "ID Customer"
        )

        if customer_id not in self.customers:
            raise KeyError(
                f"Customer dengan ID {customer_id} tidak ditemukan."
            )

        customer = self.customers[customer_id]

        for booking in self.bookings.values():
            if booking.customer is customer:
                raise ValueError(
                    f"Customer {customer_id} masih memiliki booking. "
                    "Batalkan booking terlebih dahulu."
                )

        return self.customers.pop(customer_id)

    def remove_driver(self, driver_id: str) -> Driver:
        driver_id = self._validate_identifier(
            driver_id, "ID Driver"
        )

        if driver_id not in self.drivers:
            raise KeyError(
                f"Driver dengan ID {driver_id} tidak ditemukan."
            )

        driver = self.drivers[driver_id]

        for booking in self.bookings.values():
            if booking.driver is driver:
                raise ValueError(
                    f"Driver {driver_id} masih memiliki booking. "
                    "Batalkan booking terlebih dahulu."
                )

        return self.drivers.pop(driver_id)

    def list_customers(self) -> list[Customer]:
        return list(self.customers.values())

    def list_drivers(self) -> list[Driver]:
        return list(self.drivers.values())