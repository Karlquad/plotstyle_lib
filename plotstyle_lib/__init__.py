"""
Personal library of Karl Schubert. Import as pltstyle
"""

__all__ = ['assistfuncs', 'values', 'mathfuncs', 'dataclasses', 'plotting']

import warnings as _warnings  # Hidden imports and functions for global use
# inside this package.
from . import values, mathfuncs, dataclasses, plotting, assistfuncs
from .assistfuncs import git_get_rlhash

_ = git_get_rlhash(printb=True)

Colors = plotting.Colors


def _simple_format_warning(message, category, filename, lineno, file=None,
                           line=None):
    """
    Simple warning format that doesn't show code line to override 
    warnings.formatwarning.
    """
    return ' %s:%s: %s:%s' % (filename, lineno, category.__name__, message)


# replace format with simple form
_warnings.formatwarning = _simple_format_warning
