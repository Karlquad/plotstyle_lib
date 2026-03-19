"""
Intended to contain commonly used constants and values.
"""

import scipy.constants

# Fundamental constants
CONST_C = scipy.constants.c  # Lightspeed in m/s
CONST_KB = scipy.constants.Boltzmann  # Boltzmann constant

# Material properties
DENSITY_AU = 19300.  # Density of gold in kg/m^3
DENSITY_TIN_200C = 7e6  # Density of liquid tin@200C in kg/m^3
SPEEDOFSOUND_TIN = 2471  # Speed of sound in tin (m/s)
MASS_TIN = 118.710 * 1.66053886e-27  # Mass of Tin in kg
SURFACETENSION_TIN = 0.532  # Surface tentsion of tin in N/m (from paper Dmitry)
