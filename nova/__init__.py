"""

    This file is a part of the Nova Physics Engine
    Python Binding and distributed under the MIT license.

    Repository: https://github.com/kadir014/nova-physics-python
    Issues:     https://github.com/kadir014/nova-physics-python/issues

"""


__version_major__ = 0
__version_minor__ = 7
__version_patch__ = 0
__version__ = f"{__version_major__}.{__version_minor__}.{__version_patch__}"

from nova.common import get_version_buffer
__nova_version__ = get_version_buffer()
del get_version_buffer

import nova.body
import nova.shape
import nova.constraint
import nova.space
import nova.models
import nova.vector

from nova.body import *
from nova.shape import *
from nova.constraint import *
from nova.space import Space
from nova.models import *
from nova.vector import *
from nova import math


__all__ = (
    [
        "__nova_version__",
        "__version__",
        "__version_major__",
        "__version_minor__",
        "__version_patch__",
    ]
    + nova.body.__all__
    + nova.shape.__all__
    + nova.constraint.__all__
    + nova.space.__all__
    + nova.models.__all__
    + nova.vector.__all__
)
