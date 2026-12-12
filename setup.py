# Hacky solution to be able to import local scripts
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from setuptools import setup

from fetch_nova import ensure_nova_source


ensure_nova_source()

setup(
    packages=["nova"],
    cffi_modules=["nova/_cffi_gen.py:ffibuilder"],
)