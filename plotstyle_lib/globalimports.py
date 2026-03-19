"""
List of common imports.

To import the full list into current namespace use: from 
plotstyle_lib.global_imports import *
"""

from plotstyle_lib.assistfuncs import Bunch

print("Bunch imported")

import os

print("os imported")

import sys

print("sys imported")

import glob

print("glob imported")

import numpy as np

print("numpy imported as np")

import matplotlib as mpl

print("matplotlib imported as mpl")

import matplotlib.pyplot as plt

print("pyplot imported as plt")

import pandas as pd

print("pandas imported as pd")

from pathlib import Path

print("Path imported from pathlib")

import time

today = '%i%02i%02i' % time.localtime()[:3]
print("time imported, today is %s" % today)

import itertools as it

print("itertools imported as it")

from scipy.optimize import curve_fit

print("imported curve_fit from scipy")

from tqdm.autonotebook import tqdm

print("imported tqdm")
