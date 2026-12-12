from models.base import Vehicle


class Customer:
    """Class untuk menyimpan data pelanggan rental mobil."""

    def __init__(
        self,
        customer_id: str,
        name: str,
        phone: str,
        address: str
    ) -> None:
        self.customer_id = customer_id
        self.name = name
        self.phone = phone
        self.address = address
        self.__deposit_balance = 0.0

    def show_customer(self) -> None:
        print(f"ID Customer : {self.customer_id}")
        print(f"Nama        : {self.name}")
        print(f"Telepon     : {self.phone}")
        print(f"Alamat      : {self.address}")

    @property
    def deposit_balance(self) -> float:
        return self.__deposit_balance

    @deposit_balance.setter
    def deposit_balance(self, value: float) -> None:
        if value < 0:
            raise ValueError("Deposit tidak boleh negatif.")
        self.__deposit_balance = value


class Driver:
    """Class untuk menyimpan data pengemudi rental mobil."""

    def __init__(
        self,
        driver_id: str,
        name: str,
        license_number: str,
        phone: str
    ) -> None:
        self.driver_id = driver_id
        self.name = name
        self.license_number = license_number
        self.phone = phone

    def show_driver(self) -> None:
        print(f"ID Driver : {self.driver_id}")
        print(f"Nama      : {self.name}")
        print(f"No. SIM   : {self.license_number}")
        print(f"Telepon   : {self.phone}")


class RentalBooking:
    """Class untuk mengelola pemesanan rental mobil."""

    def __init__(
        self,
        booking_id: str,
        customer: Customer,
        driver: Driver,
        vehicle: Vehicle,
        rental_days: int
    ) -> None:

        if rental_days <= 0:
            raise ValueError(
                "Durasi rental harus lebih dari 0 hari."
            )

        # Aggregation
        self.booking_id = booking_id
        self.customer = customer
        self.driver = driver
        self.vehicle = vehicle
        self.rental_days = rental_days

    def show_booking(self) -> None:
        print("\n=== DETAIL PEMESANAN RENTAL ===")
        print(f"Booking ID : {self.booking_id}")
        print(f"Customer   : {self.customer.name}")
        print(f"Driver     : {self.driver.name}")
        print(
            f"Kendaraan  : {self.vehicle.brand} "
            f"{self.vehicle.model}"
        )
        print(f"Lama Rental: {self.rental_days} hari")

    def calculate_total(self) -> float:
        return self.vehicle.calculate_rental_fee(
            self.rental_days
        )
