# TODO: Import code from notebook, separate different methods

import numpy as np


def calc_energy(pulse):
    """
    Determines the energy as function of t for a given pulse shape by 
    numerically integrating using numpy.trapz.
    :param pulse: 2x array, [time, intensity]
    :return: energy: 2x array, [time, energy]
    """
    E = np.array([np.trapz(pulse[1][0:i], pulse[0][0:i]) for i, x in
                  enumerate(pulse[0])])
    return [pulse[0], E]


def calc_input(defined_output, ssg, Esat):
    """
    Determines the input shape corresponding to a given output pulse shape (
    defOutput) from an amplifier stage with given small signal gain (ssg) and 
    saturation energy (Esat).
    :param defined_output: 2x array, [time, intensity]
    :param ssg: foat, Small signal gain.
    :param Esat: floet, Saturation energy.
    :return: calc_input: 2x array, [time, intensity]
    """

    E = calc_energy(defined_output)
    input = defined_output[1] / (1. + (ssg - 1.) * np.exp(-1. * E[1] / Esat))
    return [defined_output[0], input]


def calcOutput(defInput, ssg, Esat):
    output = []
    estEout = []
    for n, i in enumerate(defInput[0]):
        estEout.append(np.trapz(output, defInput[0][0:n]))
        est = defInput[1][n] * (
                1. + (ssg - 1.) * np.exp(-1. * estEout[n] / Esat))
        output.append(est)

    return [defInput[0], output]
