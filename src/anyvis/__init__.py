import importlib.metadata

from .widget import AnyVisWidget

try:
    __version__ = importlib.metadata.version("anyvis")
except importlib.metadata.PackageNotFoundError:
    __version__ = "unknown"

__all__ = ["AnyVisWidget"]
