"""Free media starter stack: ReSmush.it, ApyHub, Shotstack, JSON2Video,
WaveSpeedAI, Audo, Pexels. Keys come from environment variables; no keys
are stored in files. See README.md.
"""

from .audo import list_tools as audo_list_tools, try_tool as audo_try_tool
from .apyhub import ApyHub
from .common import MissingKeyError, require_key
from .json2video import JSON2Video
from .pexels import Pexels
from .resmush import compress_image, compress_image_to_file
from .shotstack import Shotstack
from .wavespeed import WaveSpeed

__version__ = "1.0.0"

__all__ = [
    "ApyHub",
    "JSON2Video",
    "MissingKeyError",
    "Pexels",
    "Shotstack",
    "WaveSpeed",
    "audo_list_tools",
    "audo_try_tool",
    "compress_image",
    "compress_image_to_file",
    "require_key",
]
