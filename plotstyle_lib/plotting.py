"""
This module contains assistant functions for efficient plotting as well as a 
collection of plot parameters, including:

    - The function set_rcparams which sets a collection fo custom plot 
    parameters like font and filesaving properties
    - A list of custom "default" colors which is also used to change the 
    default trace color sweep.
    - A list of sequences for custom colormaps.
    - cmap: an ordered list of matplotlib colormap names
"""

import matplotlib as mpl
from matplotlib import rc
import matplotlib.pyplot as plt
import matplotlib.colors as mcolors
import numpy as np

__all__ = ['plot', 'savefig', 'set_rcparams']

markers_cycle = 'osdP>^D'


def set_rcfont(latex=False, font='sans', fontname=None):
    """Set font"""
    if latex:
        # setlatexfont()
        rc('text', usetex=True)
        if font == 'sans':
            mpl.rcParams['text.latex.preamble'] = [
                r'\usepackage{siunitx}',  # i need upright \micro symbols, but you need...
                r'\usepackage{helvet}',  # set the normal font here
                r'\usepackage{sansmathfonts}',
                r'\sisetup{detect-all}'  # ...this to force siunitx to actually use your fonts
                ]
            mpl.rcParams['font.family'] = 'sans-serif'
            mpl.rcParams['mathtext.default'] = 'regular'

        elif font == 'serif':
            mpl.rcParams['text.latex.preamble'] = [r'\usepackage{siunitx}',
                                                   r'\usepackage{lmodern}',
                                                   r'\renewcommand\rmdefault{lmr}',
                                                   r'\renewcommand{\familydefault}{\rmdefault}',
                                                   r'\sisetup{detect-all}'
                                                   ]  # <- tricky!
            mpl.rcParams['font.family'] = 'serif'
            mpl.rcParams['mathtext.default'] = 'regular'

    else:
        if fontname:
            mpl.rcParams['font.serif'] = [fontname]
            mpl.rcParams['font.family'] = 'serif'
            mpl.rcParams['mathtext.fontset'] = 'cm'  # doesnt do anything if default = regular
            mpl.rcParams['mathtext.default'] = 'regular'  # it,rm,sf,regular
        else:
            mpl.rcParams['font.serif'] = ['Latin Modern Math', 'Times New Roman', 'CMU Serif',
                                          'Playfair Display']
            mpl.rcParams['font.sans-serif'] = ["Open Sans", 'CMU Sans Serif', "Arial",
                                               'Roboto Light', "Helvetica"]
            if font == 'sans':
                mpl.rcParams['font.family'] = 'sans-serif'
                mpl.rcParams['mathtext.fontset'] = 'cm'  # doesnt do anything if default = regular
                mpl.rcParams['mathtext.default'] = 'regular'  # it,rm,sf,regular
            elif font == 'serif':
                mpl.rcParams['font.family'] = 'serif'
                mpl.rcParams['mathtext.fontset'] = 'cm'  # doesnt do anything if default = regular
                mpl.rcParams['mathtext.default'] = 'regular'  # it,rm,sf,regular


def set_rcparams(fontsize=25, figsize=(15, 8), markersize=10, latex=False, font='sans',
                 fontname=None, tight=True):
    """
    Set default plot parameters to include a custom plot color cycle,
    tight and transparent figure saving, and custom fonts.

    :param int fontsize: Size of fonts
    :param tuple figsize: Figure size
    :param int markersize: Marker size
    :param bool latex: True for laTeX text
    :param str font: 'sans' or 'sans-serif'.
            'serif'      : Latin Modern
            'sans'       : Open Sans / Helvet
    :param str fontname: Load a custom font by specifying its name.
    :param book tight: If True save figures using bbox_inches = 'tight'.
        This is on by default since it is convenient. But since it does
        not respect figure size, it is a problem for making paper figures.
        Set False when fontsize and figure size really matter!
    :return:
    """
    from cycler import cycler

    # font
    # it needs a reset to turn latex off, for some reason, 4 lines below is reset
    rc('text', usetex=False)
    set_rcfont(latex=latex, font=font, fontname=fontname)
    mpl.rcParams['pdf.fonttype'] = 42
    mpl.rcParams['ps.fonttype'] = 42
    mpl.rcParams['mathtext.fallback'] = 'cm'
    mpl.rcParams['font.size'] = fontsize

    # figure
    mpl.rcParams['figure.figsize'] = figsize
    mpl.rcParams['figure.subplot.left'] = 0.12
    mpl.rcParams['figure.subplot.right'] = 0.97
    mpl.rcParams['figure.subplot.top'] = 0.97
    mpl.rcParams['figure.subplot.bottom'] = 0.13

    mpl.rcParams['savefig.transparent'] = True

    # other
    mpl.rcParams['legend.fancybox'] = True
    mpl.rcParams['legend.frameon'] = True
    mpl.rcParams['legend.handlelength'] = 1

    mpl.rcParams['lines.linewidth'] = 2.5
    mpl.rcParams['lines.markersize'] = markersize
    mpl.rcParams['errorbar.capsize'] = '2'

    # grid
    mpl.rcParams['axes.grid'] = False
    mpl.rcParams['grid.alpha'] = 0.5  # grid transparency

    # axes
    mpl.rcParams['axes.prop_cycle'] = cycler("color", Colors.cuscolors)
    mpl.rcParams['axes.titlepad'] = 12
    mpl.rcParams['axes.xmargin'] = 0.05
    mpl.rcParams['axes.ymargin'] = 0.05
    mpl.rcParams['axes.linewidth'] = 2

    # ticks
    mpl.rcParams['xtick.top'] = True
    mpl.rcParams['ytick.right'] = True
    for s in ['x', 'y']:
        mpl.rcParams['%stick.minor.visible' % s] = True
        mpl.rcParams['%stick.major.pad' % s] = '5'
        mpl.rcParams['%stick.major.size' % s] = 7
        mpl.rcParams['%stick.major.width' % s] = 2
        mpl.rcParams['%stick.minor.width' % s] = mpl.rcParams['%stick.major.width' % s] / 1.3
        mpl.rcParams['%stick.minor.size' % s] = mpl.rcParams['%stick.major.size' % s] / 2
        mpl.rcParams['%stick.direction' % s] = 'in'

    if tight:
        mpl.rcParams['savefig.bbox'] = "tight"

    set_rcfont(latex=latex, font=font, fontname=fontname)
    print('Matplotlib default settings configured.\n')


def setlatexfont(font='helvetica', ucode=True):
    """
    Set Matplotlibs rcParams to use LaTeX for font rendering.
    Revert all changes by calling rcdefault() from matplotlib.

    Parameters:
    -----------
    font: string
        "Helvetica"
        "Times"
        "Computer Modern"

    usetex: Boolean
        Use unicode. Default: False.
    """

    # Use TeX for all figure text!
    plt.rc('text', usetex=True)

    font = font.lower().replace(" ", "")
    if font == 'times':
        # Times
        font = {'family': 'serif', 'serif': ['Times']}
        preamble = r"""
                       \usepackage{color}
                       \usepackage{mathptmx}
                    """
    elif font == 'helvetica':
        # Helvetica
        # set serif, too. Otherwise setting to times and then
        # Helvetica causes an error.
        font = {'family': 'sans-serif', 'sans-serif': ['Helvetica'],
                'serif' : ['cm10']}
        preamble = [
            r"\usepackage[notextcomp,sfmath,partialup,uprightgreeks]{kpfonts}"]
    # \usepackage[T1]{fontenc}
    #                     \usepackage[utf8x]{inputenc}
    #                     \usepackage[Symbol]{upgreek}
    #                     \usepackage{color}
    #                     \usepackage[tx]{sfmath}
    #                     \usepackage[Symbol]{upgreek}
    #                     \usepackage{euler}
    #                     \usepackage{textgreek}

    else:
        # Computer modern serif
        font = {'family': 'serif', 'serif': ['cm10']}
        preamble = r"""
                       \usepackage{color}
                    """

    if str:
        # Unicode for Tex
        # preamble =  r"""\usepackage[utf8]{inputenc}""" + preamble
        # inputenc should be set automatically
        plt.rcParams['text.latex.unicode'] = True

    # print font, preamble
    plt.rc('font', **font)
    plt.rcParams['text.latex.preamble'] = preamble


def plot(x, y, xlabel='x', ylabel='y', lw=3, alpha=0.7, **kwargs):
    """Custom plot function"""
    plt.plot(x, y, lw=lw, alpha=alpha, **kwargs)
    plt.xlim(np.min(x), np.max(x))
    plt.xlabel(xlabel)
    plt.ylabel(ylabel)


def imshow_grid(data, cmap='Greys_r', height=None, width=None, normalize=False,
                padsize=1, padval=0, order='h'):
    """"
    Take an array of shape (N, H, W) or (N, H, W, C)
    and visualize each (H, W) image in a grid style (height x width).

    :param data:
    :param cmap:
    :param height:
    :param width:
    :param normalize:
    :param padsize:
    :param padval:
    :param order: 'v' for vertical ordering, 'h' for horizontal ordering
    :return:
    """

    if type(cmap) == str:
        cmap = mpl.cm.get_cmap(cmap)

    if normalize:
        data -= data.min()
        data /= data.max()

    N = data.shape[0]
    if height is None:
        if width is None:
            height = int(np.ceil(np.sqrt(N)))
        else:
            height = int(np.ceil(N / float(width)))

    if width is None:
        width = int(np.ceil(N / float(height)))

    assert height * width >= N

    # append padding
    padding = ((0, (width * height) - data.shape[0]), (0, padsize),
               (0, padsize)) + ((0, 0),) * (data.ndim - 3)
    data = np.pad(data, padding, mode='constant',
                  constant_values=(padval, padval))

    # tile the filters into an image
    if order == 'h':
        data = data.reshape((height, width) + data.shape[1:]).transpose(
                (0, 2, 1, 3) + tuple(range(4, data.ndim + 1)))
    elif order == 'v':
        data = data.reshape((width, height) + data.shape[1:]).transpose(
                (1, 2, 0, 3) + tuple(range(4, data.ndim + 1)))
    data = data.reshape(
            (height * data.shape[1], width * data.shape[3]) + data.shape[4:])

    plt.imshow(data, cmap=cmap)
    ax = plt.gca()
    ax.set_frame_on(False)
    ax.get_yaxis().set_visible(False)
    ax.get_xaxis().set_visible(False)


# TODO: define flexible subplots function

def savefig(path, dpi=400, transparent=True, **kwargs):
    """Saves both in in pdf and png with default dpi=400.
    """

    plt.savefig(path + '.png', dpi=dpi, transparent=transparent, **kwargs)
    plt.savefig(path + '.pdf', dpi=dpi, transparent=transparent, **kwargs)


class Colors:
    """
    Container class for custom colors, colormap sequences and collections.
    """

    # custom colors
    cusred = '#A10000'
    cusblue = '#2D5B89'
    cusgreen = '#669E0B'
    cusyellow = '#c9a802'
    cusaqua = '#009fc6'
    cuspurple = '#6b28ad'
    cusorange = "#dd6700"
    cusgreen_dark = "#1b4900"
    cuspink = '#f64dff'
    cuscolors = [cusblue, cusred, cusgreen, cusorange, cuspurple, cusaqua,
                 cusgreen_dark, cuspink, cusyellow]

    # custom colormap sequences
    cmapseq_hot = [(0.0, 0.0, 0.0), 0.1, (0.35, 0.0, 0.0), (1.0, 0.0, 0.0), 0.3,
                   (1, 0.0, 0.0), (1, 1, 0)]
    cmapseq_phase = [(0.0, 0.1, 0.4), (0, 0.3, 0.8), 0.2, (0, 0.3, 0.8),
                     (1, 1, 1), 0.5, (1, 1, 1), (0.8, 0.15, 0), 0.8,
                     (0.8, 0.15, 0.1), (0.3, 0.15, 0)]
    cmaps = [('Perceptually Uniform Sequential',
              ['viridis', 'inferno', 'plasma', 'magma']), ('Sequential',
                                                           ['Blues', 'BuGn',
                                                            'BuPu', 'GnBu',
                                                            'Greens', 'Greys',
                                                            'Oranges', 'OrRd',
                                                            'PuBu', 'PuBuGn',
                                                            'PuRd', 'Purples',
                                                            'RdPu', 'Reds',
                                                            'YlGn', 'YlGnBu',
                                                            'YlOrBr',
                                                            'YlOrRd']), (
                 'Sequential (2)',
                 ['afmhot', 'autumn', 'bone', 'cool', 'copper', 'gist_heat',
                  'gray', 'hot', 'pink', 'spring', 'summer', 'winter']), (
                 'Diverging',
                 ['BrBG', 'bwr', 'coolwarm', 'PiYG', 'PRGn', 'PuOr', 'RdBu',
                  'RdGy', 'RdYlBu', 'RdYlGn', 'Spectral', 'seismic']), (
                 'Qualitative',
                 ['Accent', 'Dark2', 'Paired', 'Pastel1', 'Pastel2', 'Set1',
                  'Set2', 'Set3']), ('Miscellaneous',
                                     ['gist_earth', 'terrain', 'ocean',
                                      'gist_stern', 'brg', 'CMRmap',
                                      'cubehelix', 'gnuplot', 'gnuplot2',
                                      'gist_ncar', 'nipy_spectral', 'jet',
                                      'rainbow', 'gist_rainbow', 'hsv', 'flag',
                                      'prism'])]


class ColorMap:
    """Class to handle colormaps.

    Can be used to make a new colormap or
    discretize an existing one
    Rewrite to include make into init.
    """

    def __init__(self, name=None):
        if name is None:
            name = 'Custom'
        else:
            self.cmap = plt.get_cmap(name)
        self.name = name

    def make(self, seq):
        """ Returns a LinearSegmentedColormap

        seq: a sequence of floats and RGB-tuples. The floats should be 
        increasing
        and in the interval (0,1).
        """
        c = mcolors.ColorConverter().to_rgb
        for color in seq:
            if isinstance(color, str):
                seq[seq.index(color)] = c(color)

        seq = [(None,) * 3, 0.0] + list(seq) + [1.0, (None,) * 3]
        cdict = {'red': [], 'green': [], 'blue': []}
        for i, item in enumerate(seq):
            if isinstance(item, float):
                r1, g1, b1 = seq[i - 1]
                r2, g2, b2 = seq[i + 1]
                cdict['red'].append([item, r1, r2])
                cdict['green'].append([item, g1, g2])
                cdict['blue'].append([item, b1, b2])

        self.cmap = mcolors.LinearSegmentedColormap('CustomMap', cdict)
        return self.cmap

    def generator(self, N):
        """
        Colorlist generator:
        iterates through colormap (cmap) in n steps and returns RGB color
        """
        self.cgen = (self.cmap(1. * i / N) for i in range(N))
        return self.cgen

    def discretize(self, N):
        """Return a discrete colormap from the continuous colormap cmap.
             N: number of colors.
        """

        if type(self.cmap) == str:
            cmap = plt.get_cmap(self.cmap)
        colors_i = np.concatenate((np.linspace(0, 1., N), (0., 0., 0., 0.)))
        colors_rgba = cmap(colors_i)
        indices = np.linspace(0, 1., N + 1)
        cdict = {}
        for ki, key in enumerate(('red', 'green', 'blue')):
            cdict[key] = [
                (indices[i], colors_rgba[i - 1, ki], colors_rgba[i, ki]) for i
                in range(N + 1)]
        # Return colormap object.
        return mpl.colors.LinearSegmentedColormap(cmap.name + "_%d" % N, cdict,
                                                  1024)


class MidpointNormalize(mcolors.Normalize):
    """Use as normalisation for colorscales to center them around chosen midpoint
    """

    def __init__(self, vmin=None, vmax=None, midpoint=None, clip=False):
        self.midpoint = midpoint
        mcolors.Normalize.__init__(self, vmin, vmax, clip)

    def __call__(self, value, clip=None):
        # I'm ignoring masked values and all kinds of edge cases to mke a
        # simple example...
        x, y = [self.vmin, self.midpoint, self.vmax], [0, 0.5, 1]
        return np.ma.masked_array(np.interp(value, x, y))


class MidpointNormalizeSymLog(mpl.colors.SymLogNorm):
    """Use as normalisation for colorscales to center them around chosen midpoint
    """

    def __init__(self, vmin=None, vmax=None, midpoint=None,
                 linthresh=1, linscale=0.5, clip=False):
        self.midpoint = midpoint
        mpl.colors.SymLogNorm.__init__(self, linthresh=linthresh, linscale=linscale,
                                       vmin=vmin, vmax=vmax, clip=clip)

    def __call__(self, value, clip=None):
        # I'm ignoring masked values and all kinds of edge cases to mke a
        # simple example...
        x, y = [self.vmin, self.midpoint, self.vmax], [0, 0.5, 1]
        return np.ma.masked_array(np.interp(value, x, y))


def colormap_cycle(n, cmap='viridis', start=0, end=1):
    """Returns colormap iterator.

    :param int n: Amount of colors
    :param str cmap: Colormap name
    :param flaot start: Start color range (0-1)
    :param flaot end: End color range (0-1)
    :return: iterator
    """
    cmap = mpl.cm.get_cmap(cmap)
    return iter(cmap(np.linspace(start, end, n)))


def gradient_fill(x, y, fill_color=None, ax=None, min_alpha=0,
                  max_alpha=1, g_alpha=1, **kwargs):
    """
    Plot a line with a linear alpha gradient filled beneath it.

    Parameters
    ----------
    x, y : array-like
        The data values of the line.
    fill_color : a matplotlib color specifier (string, tuple) or None
        The color for the fill. If None, the color of the line will be used.
    ax : a matplotlib Axes instance
        The axes to plot on. If None, the current pyplot axes will be used.
    Additional arguments are passed on to matplotlib's ``plot`` function.

    Returns
    -------
    line : a Line2D instance
        The line plotted.
    im : an AxesImage instance
        The transparent gradient clipped to just the area beneath the curve.
    """
    if ax is None:
        ax = plt.gca()

    line, = ax.plot(x, y, **kwargs)
    if fill_color is None:
        fill_color = line.get_color()

    zorder = line.get_zorder()
    alpha = line.get_alpha()
    alpha = 1.0 if alpha is None else alpha

    z = np.empty((100, 1, 4), dtype=float)
    rgb = mpl.colors.colorConverter.to_rgb(fill_color)
    z[:, :, :3] = rgb
    z[:, :, -1] = np.linspace(min_alpha, max_alpha, 100)[:, None]

    xmin, xmax, ymin, ymax = x.min(), x.max(), y.min(), y.max()
    im = ax.imshow(z, aspect='auto', extent=[xmin, xmax, ymin, ymax],
                   origin='lower', zorder=zorder)

    xy = np.column_stack([x, y])
    xy = np.vstack([[xmin, ymin], xy, [xmax, ymin], [xmin, ymin]])
    clip_path = mpl.patches.Polygon(xy, facecolor=fill_color, edgecolor='none',
                                    closed=True, alpha=g_alpha)
    ax.add_patch(clip_path)
    im.set_clip_path(clip_path)

    ax.autoscale(True)
    return line, im
