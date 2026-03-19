"""
This module contains mathematical functions (curve shapes) for data 
manipulation, fitting and presentation.
"""

import numpy as np
from scipy.optimize import curve_fit
from peakutils import indexes as peakdetect
from scipy.special import erfc
from scipy.special import erf


def gaussian(x, *params):
    """
    Returns a Gaussian curve for values of x (floats).
    
    params=[amplitude, mu, sigma]
    """
    amplitude, mu, sigma = params
    return amplitude * np.exp(-(x - mu) ** 2 / (2. * sigma ** 2))


def gaussian_woffset(x, *params):
    """
    Returns a Gaussian curve for values of x (floats) with offset.

    params=[amplitude, mu, sigma, y0]
    """
    amplitude, mu, sigma, y0 = params
    return (amplitude * np.exp(-(x - mu) ** 2 / (2. * sigma ** 2)) + y0)


def super_gaussian(x, n, *params):
    """
    Returns a super Gaussian curve of power n for values of x (floats).
    
    params = [amplitude, mu, sigma]
    """
    amplitude, mu, sigma = params
    return amplitude * np.exp(-(x - mu) ** n / (2. * sigma ** n))


def super_gaussian_v2(n, x, *params):
    """
    Returns a super Gaussian curve of power n for values of x (floats).

    params = [amplitude, mu, sigma]
    """
    amplitude, mu, sigma = params
    return amplitude * np.exp(-(x - mu) ** n / (2. * sigma ** n))


def gaussian_2d(x, y, *params):
    """
    Returns a 2D Gaussian array for values of x and y (floats).
    
    params=[amplitude, mux, muy, sigmax, sigmay]
    """

    x, y = np.meshgrid(x, y)
    amplitude, mux, muy, sigmax, sigmay = params

    def exp_term(ex, mu, sigma):
        """Single exponent term in the gaussian expression."""
        return -((ex - mu) ** 2 / (2. * sigma ** 2))

    exptermall = np.sum([exp_term(x, m, s) for x, m, s in
                         zip([x, y], [mux, muy], [sigmax, sigmay])], axis=0)
    return amplitude * np.exp(exptermall)


def lorentzian(x, *params):
    """
    Returns a lorentzian curve for values of x (floats).

    params = [area, linewidth, x0, offset]
    """
    area, linewidth, x0, offset = params
    return offset + (2. / np.pi) * area * linewidth / (
            4. * (x - x0) ** 2 + linewidth ** 2)


def exponential(x, *params):
    """
    Returns an exponential curve for values of x (floats).

    params = [amplitude, slope, shift]
    """
    amplitude, slope, shift = params
    return amplitude * np.exp(slope * (x - shift))


def exponential_doubledecay(x, *params):
    """
    Returns a double exponential decay curve for values of x (floats).

    params = [amplitude1, slope1, shift1, amplitude2, slope2, shift2]
    """
    amplitude1, slope1, shift1, amplitude2, slope2, shift2 = params
    return amplitude1 * np.exp(slope1 * (x - shift1)) + amplitude2 * np.exp(
            slope2 * (x - shift2))


def power_law(x, a, k):
    """Returns y = a*x**k
    """
    return a * x ** k


def line(x, a, b):
    """Linear function

    :param x:
    :param a: slope
    :param b: offset
    :return: a*x+b
    """
    return a * x + b


def fit_loglog(x, y, sigma=None, return_std=False, **kwargs):
    """Fits a power law to the log of the data.

    :param x:
    :param y:
    :return: (offset,slope), or ((offset,slope),(offset_std,slope_std))
    """
    if isinstance(sigma, type(None)):
        pass
    else:  # error propagation for logarithm.
        sigma = sigma / y

    popt, pcov = curve_fit(line, np.log(x), np.log(y), sigma=sigma, **kwargs)
    perr = np.sqrt(np.diag(pcov))
    if return_std:
        return (np.e ** popt[1], popt[0]), (np.abs(np.e ** popt[1]) * perr[1], perr[0])
    else:
        return np.e ** popt[1], popt[0]


def fit_n_gauss(x, y, threshold=0.5, width_guess=0.5, peak_guess=None):
    """Fit an arbitrary number of Gaussians.

    :param x:
    :param y:
    :param threshold: Peak detect threshold, see :func:`peakutils.indexes`.
    :param width_guess: Guess of the width values of the Gaussians.
    :return: popt, fitfunc(), guess
    """

    def func(xx, *params):
        """Sum of n Gaussians, where n=len(params)/3

        :param xx: x-axis parameter
        :param params: List of Gaussian fit parameters
        :return: Sum of Gaussians
        """
        gauss = np.zeros_like(xx)
        for i in range(0, len(params), 3):
            amp = params[i]
            ctr = params[i + 1]
            wid = params[i + 2]
            gauss = gauss + amp * np.exp(-((xx - ctr) / wid) ** 2)
        return gauss

    if peak_guess:
        guess = peak_guess
        n = len(guess)
    else:
        peaks_idx = peakdetect(y, thres=threshold)
        peaks_y = y[peaks_idx]
        peaks_x = x[peaks_idx]
        n = len(peaks_idx)
        guess = np.concatenate([(A, mu, width_guess)
                                for A, mu in zip(peaks_y, peaks_x)])
    # print('fitting %i Gaussians' % n)
    popt, pcov = curve_fit(func, x, y, p0=guess)

    return popt, func, guess


def fit_leastsq_lin(x, y, ysigmas=None, toggle_print=True):
    """Perform linear least squares fit.

    :param x: 1D data
    :param y: 1D data
    :param ysigmas: Standard deviations of y.
    :param bool toggle_print: Print results.
    :return: 4 tuples (params, errors, sigmas, various):
        -   (intercept, slope)
        -   (intercept standard error, slope standard error),
        -   (intercept standard deviation, slope_standard deviation),
        -   (R-squared, Adj.R-squared,Reduced Chi2, Chi2, RSS, covariance matrix, degrees of freedom)
    """

    x = np.array(x)
    y = np.array(y)

    idx = np.isfinite(y)
    y = y[idx]
    x = x[idx]

    if not isinstance(ysigmas, type(None)):
        ysigmas = np.array(ysigmas)

    def u(x, alpha, beta, ysigmas=None):
        if alpha not in [1, 0] or beta not in [1, 0]:
            raise ValueError('Alpha and beta should be 1 or 0.')

        if isinstance(ysigmas, type(None)):
            u = np.sum(x ** (alpha + beta))
        else:
            u = np.sum(x ** (alpha + beta) / ysigmas ** 2)
        return u

    def v(x, y, alpha, ysigmas=None):
        if alpha not in [1, 0]:
            raise ValueError('Alpha should be 1 or 0.')
        if isinstance(ysigmas, type(None)):
            res = np.sum(y * x ** alpha)
        else:
            res = np.sum(y * x ** alpha / ysigmas ** 2)
        return res

    U11 = u(x, 1, 1, ysigmas)
    U00 = u(x, 0, 0, ysigmas)
    U10 = U01 = u(x, 1, 0, ysigmas)
    v0 = v(x, y, 0, ysigmas)
    v1 = v(x, y, 1, ysigmas)

    U = [[U00, U01], [U10, U11]]
    D = U00 * U11 - U01 ** 2
    U_inv = (1 / D) * np.array([[U00, -1 * U01], [-1 * U10, U11]])

    intercept = (U11 * v0 - U01 * v1) / D
    slope = (-U01 * v0 + U00 * v1) / D

    n = len(x)
    ndof = n - 2
    y_fit = x * slope + intercept
    y_mean = np.mean(y)
    rss = np.sum((y - y_fit) ** 2)
    sumofsquares_total = np.sum((y - y_mean) ** 2)
    rsquared = 1 - rss / sumofsquares_total
    rsquared_adj = 1 - ((1 - rsquared) * (n - 1) / (n - 1 - 1))
    #     rsquared_adj = 1 - (rss/(ndof-1))/(sumofsquares_total/(len(x)-1))

    if isinstance(None, type(None)):
        chi2 = rss
    else:
        chi2 = np.sum((y - y_fit) ** 2 / ysigmas ** 2)

    chi2_red = chi2 / ndof

    cov = U_inv * chi2
    intercept_std = np.sqrt(cov[1][1])
    slope_std = np.sqrt(cov[0][0])
    intercept_stderr = intercept_std / np.sqrt(ndof)
    slope_stderr = slope_std / np.sqrt(ndof)

    cov /= ndof

    if toggle_print:
        print('Results')
        print('Intercept = %.2f(%.2f)' % (intercept, intercept_stderr))
        print('Slope = %.2f(%.2f)' % (slope, slope_stderr))
        print('Standard deviations = %.2f %.2f' % (intercept_std, slope_std))
        print('Ndof = %i' % ndof)
        print('RSS = %.3f' % rss)
        print('R-squared = %.5f' % rsquared)
        print('Adj. R-squared = %.5f' % rsquared_adj)
        print('Chi2 = %.3f' % chi2)
        print('Chi2 reduced = %.3f' % chi2_red)
        print('Cov matrix', cov)

    return (intercept, slope), \
           (intercept_stderr, slope_stderr), \
           (intercept_std, slope_std), \
           (rsquared, rsquared_adj, chi2_red, chi2, rss, cov, ndof)


def cum_norm(x, amp, x0, offset, sigma):
    """Cumulative normal distribution function (error function).

    :param list\array x: x
    :param float amp: Amplitude.
    :param float x0: Shift.
    :param float offset: Offset.
    :param float sigma: Standard deviation of normal distribution.
    :return: y
    """
    return offset + amp * (0.5 * (1 + erf((x - x0) / (np.sqrt(2) * sigma))))


def cum_norm_comp(x, amp, x0, offset, sigma):
    """Complementary cumulative normal distribution function (inverse error function).

    :param list\array x: x
    :param float amp: Amplitude.
    :param float x0: Shift.
    :param float offset: Offset.
    :param float sigma: Standard deviation of normal distribution.
    :return: y
    """

    return offset + amp * (0.5 * erfc((x - x0) / (np.sqrt(2) * sigma)))
