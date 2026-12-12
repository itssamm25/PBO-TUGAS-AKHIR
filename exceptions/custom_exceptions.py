"""Hierarki Custom Exception untuk sistem manajemen rental kendaraan."""


class RentalSystemError(Exception):
    """Base exception untuk seluruh kesalahan dalam sistem rental."""


class ValidationError(RentalSystemError):
    """Dipicu ketika format input atau nilai atribut tidak valid."""


class DuplicateEntityError(RentalSystemError):
    """Dipicu ketika mencoba mendaftarkan ID atau plat nomor yang sudah ada."""


class EntityNotFoundError(RentalSystemError):
    """Dipicu ketika data kendaraan, customer, driver, atau booking tidak ditemukan."""


class VehicleUnavailableError(RentalSystemError):
    """Dipicu ketika kendaraan yang dipilih sedang dalam status disewa."""


class EntityInUseError(RentalSystemError):
    """Dipicu ketika kendaraan, customer, atau driver yang akan dihapus masih memiliki booking aktif."""


class StorageError(RentalSystemError):
    """Dipicu ketika terjadi kegagalan saat membaca atau menyimpan berkas JSON."""
