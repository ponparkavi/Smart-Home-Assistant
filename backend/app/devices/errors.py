class DeviceProviderError(Exception):
    """Base class for predictable provider errors."""


class DeviceOfflineError(DeviceProviderError):
    """Raised when a command targets an offline device."""


class UnsupportedDeviceCommandError(DeviceProviderError):
    """Raised when a provider does not support a requested device operation."""


class InvalidDeviceCommandError(DeviceProviderError):
    """Raised when an otherwise supported command has an invalid value."""
