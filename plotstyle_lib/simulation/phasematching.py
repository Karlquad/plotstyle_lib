"""
Does refractive index calculations using the Sellmeier equations and phase 
matching calculations
"""

# TODO: Go through module and clarify code

from math import *
from plotstyle_lib.assistfuncs import *
from plotstyle_lib.values import *


class SellmeierCoefficients:
    """
    Class containing the Sellmeier coefficients of several crystals along 
    different axes.
    
    Has: bbo,ktp,kta
    """

    def __init__(self):
        self.bbo_o = [2.7359, 0.01878, 0.01822, 0.01471, 0.0006081, 0.00006740]
        self.bbo_e_90 = [2.3753, 0.01224, 0.01667, 0.01627, 0.0005716,
                         0.00006305]
        self.ktp_x = [3.29100, 0.04140, 0.03978, 9.35522, 31.45571]
        self.ktp_y = [3.45018, 0.04341, 0.04597, 16.98825, 39.43799]
        self.ktp_z = [4.59423, 0.06206, 0.04763, 110.80672, 86.12171]
        self.kta_x = [1.90713, 1.23522, 0.19692, 0.01025]
        self.kta_y = [2.15912, 1.00099, 0.21844, 0.01096]
        self.kta_z = [2.14786, 1.29559, 0.22719, 0.01436]


def ref_index(sellmeiercoefficients, wavelength_micron):
    """Calculates the refractive index using the Sellmeier equation"""

    wavelength = wavelength_micron
    sc = sellmeiercoefficients

    if len(sc) is 5:
        return sqrt(sc[0] + sc[1] / (wavelength ** 2 - sc[2]) + sc[3] / (
                wavelength ** 2 - sc[4]))
    elif len(sc) is 6:
        return sqrt(sc[0] + sc[1] / (wavelength ** 2 - sc[2]) - sc[
            3] * wavelength ** 2 + sc[4] * wavelength ** 4 - sc[
                        5] * wavelength ** 6)
    elif len(sc) is 4:
        return sqrt(sc[0] + sc[1] * wavelength ** 2 / (
                wavelength ** 2 - sc[2] ** 2) - sc[3] * wavelength ** 2)


def ref_index_multiaxis(sc_1, sc_2, angle, wavelength_micron):
    """
    :param sc_1: Sellmeier coefficients of ordinary axis (for example BBO_o, 
    or KTP_x)
    :param sc_2: Sellmeier coefficients of extraordinary axis (KTA_z)
    :param angle:
    :param wavelength_micron:
    :return: refractive index
    """
    no = ref_index(sc_1, wavelength_micron)
    ne = ref_index(sc_2, wavelength_micron)
    return no * ne / sqrt(
            no * no * sin(angle) * sin(angle) + ne * ne * cos(angle) * cos(
                    angle))


def calc_pm_angle(n1e, n1o, n2, n3, cw_1, cw_2, cw_3, alpha, ewave="pump",
                  printing=0):
    """

    three waves:
    1 = extraordinary
    2 = ordinary
    3 = idler (ordinary)

    :param n1e: extraordinary refractive index wave 1
    :param n1o: ordinary refractive index wave 1
    :param n2: refractive index wave 2 (ordinary)
    :param n3: refractive index wave 3 (ordinary)
    :param cw_1: center wavelength wave 1 in micron
    :param cw_2:    "   2
    :param cw_3:    "   3
    :param alpha: noncollinear angle
    :param ewave: which is extraordinary wave? pump or seed, default=seed
    :return:
    """

    cf_1 = CONST_C / (cw_1 * 1e-6)
    cf_2 = CONST_C / (cw_2 * 1e-6)
    cf_3 = CONST_C / (cw_3 * 1e-6)

    if ewave is 'pump':
        idler_angle = asin(sin(alpha) * n2 * cf_2 / (n3 * cf_3))
        block = n1o * n1e * cf_1 / (
                n2 * cf_2 * cos(alpha) + n3 * cf_3 * cos(idler_angle))
    elif ewave is 'seed':
        idler_angle = asin(sin(alpha) * n2 * cf_2 / (n3 * cf_3))
        block = n1o * n1e * cf_1 / (
                n2 * cf_2 * cos(alpha) - n3 * cf_3 * cos(idler_angle))
    prefactor = 1. / (n1o ** 2 - n1e ** 2)

    angle = asin(sqrt(prefactor * (block ** 2 - n1e ** 2)))
    mismatch = (n2 * cf_2 - ref_index_multiaxis(sc().kta_x, sc().kta_z, angle,
                                                cw_1) * cf_1 - n3 * cf_3) / \
               CONST_C

    if printing:
        print("Idler angle:", idler_angle)
        print("e-wave:", ewave)
        print("Frequencies: Seed,Pump,Idler", cf_1, cf_2, cf_3)
        print("Wavelengths:", cw_1, cw_2, cw_3)
        print("Indices:", n1e, n1o, n2, n3)
        print("Params:", (n1o * n1e) / block, prefactor, block ** 2 - n1e ** 2)
        print("PM angle:", angle * 360.0 / (2 * pi))
        print("Mismatch:", mismatch)

    return angle, mismatch


class RiPm:
    """
    Class that calculates refractive indices using the Sellmeier equations
    and calculates phase matching angles for OPA.

    materials (input as string):

    bbo, ktp, kta
    """

    def __init__(self, material):
        self.material = material

        if material is "bbo":
            self.sc_x = [2.7359, 0.01878, 0.01822, 0.01471, 0.0006081,
                         0.00006740]
            self.sc_y = self.sc_x
            self.sc_z = [2.3753, 0.01224, 0.01667, 0.01627, 0.0005716,
                         0.00006305]
        elif material is "ktp":
            self.sc_x = [3.29100, 0.04140, 0.03978, 9.35522, 31.45571]
            self.sc_y = [3.45018, 0.04341, 0.04597, 16.98825, 39.43799]
            self.sc_z = [4.59423, 0.06206, 0.04763, 110.80672, 86.12171]
        elif material is "kta":
            self.sc_x = [1.90713, 1.23522, 0.19692, 0.01025]
            self.sc_y = [2.15912, 1.00099, 0.21844, 0.01096]
            self.sc_z = [2.14768, 1.29559, 0.22719, 0.01436]
        else:
            print("Choose material")

        self.sc = [self.sc_x, self.sc_y, self.sc_z]

    def ref_index(self, wavelength_micron, axis, alpha=0):
        """
        Calculates the refractive index using the Sellmeier equation

        :param wavelength_micron: wavelength in micron
        :param axis: the crystal axis:
                    - single value: "x","y","z"
                    - or multi-axis: ["x","y"], ["x","z"],...
        :param alpha: Angle in multi-axis case
        :return: refractive index.
        """
        wl = wavelength_micron
        dict = {"x": 0, "y": 1, "z": 2}

        def ref_index_axis(sc):
            if len(sc) is 5:
                return sqrt(sc[0] + sc[1] / (wl ** 2 - sc[2]) + sc[3] / (
                        wl ** 2 - sc[4]))
            elif len(sc) is 6:
                return sqrt(
                        sc[0] + sc[1] / (wl ** 2 - sc[2]) - sc[3] * wl ** 2 +
                        sc[4] * wl ** 4 - sc[5] * wl ** 6)
            elif len(sc) is 4:
                return sqrt(
                        sc[0] + sc[1] * wl ** 2 / (wl ** 2 - sc[2] ** 2) - sc[
                            3] * wl ** 2)

        if isinstance(axis, list):
            if len(axis) is 2:
                no = ref_index_axis(self.sc[dict[axis[0]]])
                ne = ref_index_axis(self.sc[dict[axis[1]]])
                return no * ne / sqrt(
                        no * no * sin(alpha) * sin(alpha) + ne * ne * cos(
                                alpha) * cos(alpha))
            else: print("Give one or two axes")
        else:
            sc = self.sc[dict[axis]]
            return ref_index_axis(sc)

    def calc_pm_angle_type1(self, cw_s, cw_p, e_axis, o_axis, alpha,
                            printing=0):
        """

        :param cw_s: Center wavelength seed in micron
        :param cw_p: " pump
        :param e_axis: extraordinary axis for pump: "x" or "y"
        :param o_axis: ordinary axis for seed en idler: opposite of e_axis
        :param alpha: noncollinear angle
        :param printing: print values or not
        :return:
        """

        cf_s = frequency(cw_s * 1e-6)
        cf_p = frequency(cw_p * 1e-6)
        cf_i = cf_p - cf_s
        cw_i = wavelength(cf_i) * 1e6
        self.wavelength_idler = cw_i

        npo = self.ref_index(cw_p, e_axis)
        npe = self.ref_index(cw_p, "z")
        ns = self.ref_index(cw_s, o_axis)
        ni = self.ref_index(cw_i, o_axis)

        self.idler_angle = asin(sin(alpha) * ns * cf_s / (ni * cf_i))
        block = npo * npe * cf_p / (
                ns * cf_s * cos(alpha) + ni * cf_i * cos(self.idler_angle))
        prefactor = 1. / (npo ** 2 - npe ** 2)

        self.pm_angle = asin(sqrt(prefactor * (block ** 2 - npe ** 2)))
        self.pm_mismatch = (self.ref_index(cw_p, [e_axis, "z"],
                                           alpha=self.pm_angle) * cf_p - ns *
                            cf_s - ni * cf_i) / CONST_C
        if printing:
            print("Idler angle:", self.idler_angle)
            print("Frequencies: Seed,Pump,Idler", cf_s, cf_p, cf_i)
            print("Wavelengths: Seed,Pump,Idler", cw_s, cw_p, cw_i)
            print("Indices: Seed,Pump,Idler", ns, npe, npo, ni)
            print("Params:", (npo * npe) / block, prefactor,
                  block ** 2 - npe ** 2)
            print("inside sqrt:", prefactor * (block ** 2 - npe ** 2))
            print("PM angle:", self.pm_angle * 360.0 / (2 * pi))
            print("Mismatch:", self.pm_mismatch)

        return self.pm_angle, self.pm_mismatch
