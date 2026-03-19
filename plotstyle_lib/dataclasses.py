"""
This module contains classes for importing and processing of data files 
obtained from specific sources and tries to import them to a general data 
format.
"""

__all__ = ['Trace', 'SwScope', 'SwWaveform', 'Array', 'Beamage']

from . import plotting
from . import assistfuncs

import glob as _glob
import sys as _sys
import pandas as _pd
import numpy as np
import matplotlib.pyplot as _plt
from scipy import ndimage
from scipy import interpolate
from numpy.linalg import eig, inv


class Trace:
    """Generic parent trace class for data analysis.
    
    Create child classes from this with their own import methods.
    """

    def __init__(self, x, y):
        self.x = x
        self.y = y
        self.path = 'none'
        self.source = 'manual'
        self.xvar = 'unknown'
        self.yvar = 'unknown'
        self.xunit = 'unknown'
        self.yunit = 'unknown'
        self.trace = [x, y]
        self.meta = {}

    def plot(self, xscaling=1, yscaling=1, normalize=False, floor=False,
             **kwargs):
        plotx = self.x * xscaling
        ploty = self.y * yscaling
        if normalize:
            ploty = assistfuncs.normalize(ploty, floor=floor)
        plotting.plot(plotx, ploty, xlabel=self.xunit, ylabel=self.yunit,
                      **kwargs)

        # TODO: # def save(self):
        # TODO: Ideas: Fitting, transforming?


class SwScope(Trace):
    """Trace object for Silly Walks exports."""

    def __init__(self, path):
        self.file = path
        self.trace = np.genfromtxt(self.file, delimiter='\t')
        x = self.trace[:, 0]
        y = self.trace[:, 1]
        Trace.__init__(self, x, y)

        self.path = path
        self.source = "SillyWalks-scope"
        self.xvar = 'time'
        self.yvar = 'voltage'
        self.xunit = ['seconds', 's']
        self.yunit = ['volts', 'V']


class SwWaveform(Trace):
    """Trace class for loading the SillyWalks waveform files."""

    def __init__(self, path):
        self.file = path
        self.lines = self.read_header()
        self.frequency = float(self.lines[0].split('=')[-1].strip()[:-2])
        self.dt = 1 / self.frequency
        self.npoints = int(self.lines[1].split('=')[-1].strip())
        x = np.linspace(0, self.npoints - 1, self.npoints) * self.dt
        y = np.loadtxt(self.file, skiprows=4)

        Trace.__init__(self, x, y)
        self.path = path
        self.source = "SillyWalks-scope"
        self.xvar = 'time'
        self.yvar = 'voltage'
        self.xunit = ['seconds', 's']
        self.yunit = ['volts', 'V']

    def read_header(self, nlines=4):
        lines = []
        with open(self.file) as f:
            for i in range(4):
                lines.append(f.readline())

        return lines


class TraceMEASTRO_Dep(Trace):
    """Trace object for MEASTRO energy/power meter files."""

    def __init__(self, path):
        self.path = path
        y = self.get_data()
        x = list(range(len(y)))
        Trace.__init__(self, x, y)

        self.path = path
        self.source = "MEASTRO"
        self.xvar = 'time'
        self.xunit = ['seconds', '?']
        self.headerlines = 12
        self.meta = self.get_headers(self.headerlines)

        if self.meta['Units'] is 'W':
            self.yvar = 'power'
            self.yunit = ['power', 'W']
        if self.meta['Units'] is 'J':
            self.yvar = 'energy'
            self.yunit = ['energy', 'J']

    def get_headers(self, headerlines):
        """Read headers in file."""
        headers = {}
        with open(self.path) as file:
            lines = file.readlines()
            for line in lines[:headerlines]:
                try:
                    text = ''.join(line.split('\x00'))
                    text = text.split(':')
                    if len(text) > 2:
                        newtext = [text[0], ':'.join(text[1:])]
                        text = newtext
                    text = [t.strip('\n') for t in text]
                    headers[text[0]] = text[1].strip(' ')
                except IndexError:
                    pass
        if len(headers) is 0:
            headers = {'Name'          : '?',
                       'Serial Number' : '?',
                       'Units'         : '?',
                       'Wavelength'    : '?',
                       'Sample Rate'   : '?',
                       'Total Duration': '?'}
        return headers

    def get_data(self):
        """Get the data from file."""
        data = []
        with open(self.path) as file:
            lines = file.readlines()
            for line in lines:
                try:
                    data.append(float(''.join(line.split('\x00'))))
                except ValueError:
                    pass
        return data


class TraceMEASTRO(Trace):
    """Trace object for MEASTRO energy/power meter files."""

    def __init__(self, path):
        self.path = path
        y, nheader_lines = self.get_data()
        x = list(range(len(y)))
        Trace.__init__(self, x, y)

        self.path = path
        self.source = "MEASTRO"
        self.xvar = 'time'
        self.xunit = ['seconds', '?']
        # self.headerlines = nheader_lines
        # self.meta = self.get_headers(self.headerlines)
        #
        # if self.meta['Units'] is 'W':
        #     self.yvar = 'power'
        #     self.yunit = ['power', 'W']
        # if self.meta['Units'] is 'J':
        #     self.yvar = 'energy'
        #     self.yunit = ['energy', 'J']

    def get_headers(self, headerlines):
        """Read headers in file."""
        headers = {}
        with open(self.path) as file:
            lines = file.readlines()
            for line in lines[:headerlines]:
                try:
                    text = ''.join(line.split('\x00'))
                    text = text.split(':')
                    if len(text) > 2:
                        newtext = [text[0], ':'.join(text[1:])]
                        text = newtext
                    text = [t.strip('\n') for t in text]
                    headers[text[0]] = text[1].strip(' ')
                except IndexError:
                    pass
        if len(headers) is 0:
            headers = {'Name'          : '?',
                       'Serial Number' : '?',
                       'Units'         : '?',
                       'Wavelength'    : '?',
                       'Sample Rate'   : '?',
                       'Total Duration': '?'}
        return headers

    def get_data(self):
        """Get the lines from file."""
        header_data_sep = '------------------'
        data = []
        with open(self.path) as file:
            lines = file.readlines()
            header = True
            for i, line in enumerate(lines):
                if header:
                    if header_data_sep in line:
                        header = False
                        nheader_lines = i
                    else:
                        pass
                else:
                    try:
                        data.append(float(line.strip().split('\t')[-1]))
                    except ValueError:
                        pass

        return data, nheader_lines


class Array:
    """
    Generic parent array class for data analysis.

    Create child classes from this with their own import methods.
    """

    def __init__(self, array):
        self.path = 'none'
        self.source = 'manual'
        self.array = array
        self.shape = np.shape(self.array)
        self.xvar = 'unknown'
        self.yvar = 'unknown'
        self.xunit = 'unknown'
        self.yunit = 'unknown'

        # TODO: def plot(self, xscaling=1, yscaling=1, **kwargs):
        #     plotx = self.x * xscaling
        #     ploty = self.y * yscaling
        #     plot(plotx, ploty, xlabel=self.Xunit, ylabel=self.Yunit, **kwargs)

        # TODO: # def save(self):
        # TODO: Ideas: Fitting, transforming?


class WavefrontFS(Array):
    """
    Child array class for wavefront files exported with Frontsurfer. 
       
    A label is used to separate different exports that share a path.
    """

    def __init__(self, label, path='.'):
        def importing(self, label, path="."):
            filedict = {}
            filetags = ['wf', 'far', 'zernike', 'interf', 'main',
                        'report', 'params']  # tags that are used by frontsurfer
            # when exporting
            for tag in filetags:  # look for files
                file = _glob.glob(self.path + '/*' + label + '*' + tag + '*')
                filedict[tag] = file
            if not filedict:
                _sys.exit("No files found, check your label")
            else:
                if filedict["params"]:
                    params = _pd.read_table(filedict["params"][0])
                    # TODO: make into dict
                else:
                    print("No parameters file")

                array = _pd.read_table(filedict[0],
                                       delim_whitespace=True,
                                       header=None).values / 1.064
                self.zernike = _pd.read_table(
                        _glob.glob(self.path + '/*' + label +
                                   "*_zernike.txt*")[
                            0], delim_whitespace=True,
                        names=['value', 'i', 'j', '?'])
            return array, filedict, params

        array, self.filedict, self.params = importing(self, label, path)
        Array.__init__(self, importing(self, label, path))
        self.path = path
        self.source = 'Frontsurfer'
        self.shape = np.shape(self.array)
        self.xvar = 'x'
        self.yvar = 'y'
        self.xunit = 'nm'
        self.yunit = 'nm'
        self.label = label


# TODO: test below class, seems broken.
class Wavefront:
    """BROKEN?: Class for analysing wavefront data (obtained with frontsurfer.)
    """
    def __init__(self, label, path='.'):
        self.path = path
        self.label = label

        filelist = []
        filetags = ['_wf', '_far', '_zernike', '_interf', '_main', '_report']
        for tag in filetags:
            filelist.append(
                    _glob.glob(self.path + '/*' + self.label + '*' + tag + '*'))
        self.filelist = np.array(filelist)

        if not self.filelist.any():
            _sys.exit("No files found, check your label")

        else:
            self.data = _pd.read_table(
                    _glob.glob(self.path + '/*' + self.label + "*_wf.txt*")[0],
                    delim_whitespace=True, header=None).values / 1.064
            self.zernike = _pd.read_table(
                    _glob.glob(self.path + '/*' + self.label +
                               "*_zernike.txt*")[
                        0], delim_whitespace=True,
                    names=['value', 'i', 'j', '?'])

        pars = _glob.glob(self.path + '/*' + self.label + "*_params.txt*")
        if not pars:
            print("No parameters file")
        else:
            self.params = _pd.read_table(pars[0])

    def plot(self, figwidth=15, figheight=4, pad=0, w_pad=1.5, h_pad=0,
             Nzernike=14):
        fig, axes = _plt.subplots(nrows=1, ncols=2)
        fig.set_figwidth(figwidth)
        fig.set_figheight(figheight)
        _plt.tight_layout(pad=pad, w_pad=w_pad, h_pad=h_pad)

        # Surface plot
        _plt.sca(axes[0])

        norm = plotting.MidpointNormalize(midpoint=0)
        cmap = plotting.ColorMap()
        cmap = cmap.make(plotting.Colors.cmapseq_phase)
        wfplot = _plt.imshow(self.data, interpolation='none', cmap=cmap,
                             norm=norm)
        _plt.axis('off')
        cax = fig.add_axes([0.4, 0.1, 0.015, 0.66])
        _plt.colorbar(mappable=wfplot, cax=cax)

        # important values tekst
        _plt.text(-2.2, 1.2, 'peak-to-valley: 0.000', fontsize=12)
        _plt.text(-2.2, 1.1, 'RMS: 0.000', fontsize=12)
        _plt.text(-2.2, 1.3, 'Diameter: 0.00 mm', fontsize=12)

        # Zernike coefficient bar plot
        _plt.sca(axes[1])

        zkplot = self.zernike['value'].values[0:Nzernike]
        x = _plt.bar(x, zkplot, 1, color=plotting.Colors.cusred)
        _plt.grid(b=1, which='major', axis='x')
        # plt.yscale("symlog")
        _plt.xlim(x[0], x[-1])
        _plt.xticks(x[1:] - 0.5)
        _plt.xlabel(r'$Z_i$')
        _plt.ylabel(r'Phase (Waves)')

        self.fig = fig

        return fig, axes

    def saveplot(self, savedir='.'):
        # plt.figure(self.fig.number)
        self.fig.savefig('plot_' + self.label + '.pdf', bbox_inches='tight',
                         transparant=True)
        self.fig.savefig('plot_' + self.label + '.png', bbox_inches='tight',
                         transparant=True, dpi=600)


class DataSet:
    """
    An object dataset class using the dataclasses for measurementset plotting 
    and manipulation of a set of traces or arrays.
    """

    def __init__(self, classname, filelist=None, extension="unknown",
                 folder='',
                 label='', **kwargs):
        self.classname = str(classname)
        self.extension = extension
        if filelist is not None:
            self.filelist = filelist
        else:
            self.filelist = _glob.glob(
                    folder + '*' + label + '*' + self.extension)

        objectlist = []
        for file in self.filelist:
            objectlist.append(classname(file), **kwargs)
        self.objectlist = objectlist

    def plot(self, i=0, **kwargs):
        """ Plots one of the measurement objects."""
        self.objectlist[i].plot()

    def subplot(self, ncols=None, nrows=None, sharex=False, sharey=False, pad=0,
                w_pad=1,
                h_pad=1, removelabels=True, plot_kw=dict(),
                subplot_kw=dict(adjustable='box-forced'), **fig_kw):
        if not ncols and not nrows:
            if len(self.objectlist) % 2 == 0:
                ncols = 2
            else:
                ncols = 3
            nrows = len(self.objectlist) / ncols

        fig, axes = _plt.subplots(nrows=nrows, ncols=ncols, sharex=sharex,
                                  sharey=sharey, squeeze=True,
                                  subplot_kw=subplot_kw, **fig_kw)
        _plt.tight_layout(pad=pad, w_pad=w_pad, h_pad=h_pad)

        for obj, ax in zip(self.objectlist, axes.flat):
            _plt.sca(ax)
            obj.plot(**plot_kw)

        # Remove unwanted axes labels
        if removelabels:
            if nrows + ncols is 1:
                print("Whats the point dude")
            elif nrows is 1:
                for xx in range(1, ncols):
                    axes[xx].set_ylabel("")
                pass
            elif ncols is 1:
                for yy in range(0, nrows - 1):
                    axes[yy].set_xlabel("")
                pass
            else:
                for xx in range(1, ncols):
                    for ax in axes[:, xx]:
                        ax.set_ylabel("")
                for yy in range(nrows - 1):
                    for ax in axes[yy, :]:
                        ax.set_xlabel("")

        return fig, axes


class Beamage:
    """Class for loading and analyzing images captured with Beamage software.

    :param str file: Path to the file
    :param str label: Optional label to pass.
    :param bool normalize: Normalize the data on load.
    """

    def __init__(self, file, label='empty', normalize=True):
        self.label = label
        self.file = file
        self.extension = file[-3:]
        self.pixelsize = 5.5E-3
        self.pixelsize_diagonal = np.sqrt(
                self.pixelsize ** 2 + self.pixelsize ** 2)
        self.pixelarea = self.pixelsize ** 2

        # 'Initialize' later defined attributes.
        self.data_intensity = []
        self.data_masked = []
        self.crossections = [[], [], [], []]
        self.cross_y = []
        self.cross_x = []
        self.cross_xy = []
        self.cross_yx = []

        if self.extension == 'txt':
            data = _pd.read_table(self.file, sep=';', skiprows=8,
                                  header=None).values
            data = np.delete(data, -1, axis=1)
            self.params = _pd.read_table(self.file, skiprows=1, header=None)[
                          0:7].values

        elif self.extension == 'bmg':
            data = np.fromfile(self.file, dtype='int16')
            data = data[223:]  # 233 headerlines
            data = data[0::2]  # 2 values per byte (booleans, negative or not?)
            npixels = int(np.sqrt(len(data)))
            data = data.reshape(npixels, npixels)

        # self.background_substract()
        if normalize:
            self.data = data / np.max(data)
        else:
            self.data = data
        self.data_roi = self.data

    def normalize(self):
        """Normalize the data."""
        self.data = self.data / np.max(self.data)

    def d4s(self, roi=True, threshold=0.05):
        """Calculate 4 sigma beamsize. Does not work well for CCD data"""

        if roi:
            data = np.copy(self.data_roi)
        else:
            data = np.copy(self.data)

        data[data < threshold * np.max(data)] = 0
        centroid = np.array(ndimage.measurements.center_of_mass(data)) * \
                   self.pixelsize
        x = np.linspace(0, len(data) * self.pixelsize, num=len(data))

        sizes = []
        for c in centroid:
            term1 = data * (x - c) ** 2
            numerator = np.trapz(np.trapz(term1, x=x, axis=1), x=x)
            denominator = np.trapz(np.trapz(data, x=x, axis=1), x=x)
            sizes.append(4 * np.sqrt(numerator / denominator))
        return sizes

    def fwhm(self, s=None, method='spline'):
        """Returns the FWHM of the crossections using a spline or simple method."""
        self.crossection()
        if method is 'spline':
            fwhms = [assistfuncs.findwidth_spline(*cross, level=2, s=s)
                     for cross in self.crossections]
        elif method is 'simple':
            fwhms = [assistfuncs.findwidth_simple(*cross, level=2)
                     for cross in self.crossections]
        return fwhms

    def background_substract(self, edgewidth=5, roi=True):
        """Finds background on edges of image and substracts

        :param int edgewidth: Width of the edges used to get background
        """

        if roi:
            data = self.data_roi
        else:
            data = self.data

        height, width = data.shape
        edge1 = data[0:edgewidth, :].mean()
        edge2 = data[-edgewidth:width, :].mean()
        edge3 = data[:, -edgewidth:height].mean()
        edge4 = data[:, 0:edgewidth].mean()
        backgroundlevel = np.average([edge1, edge2, edge3, edge4])

        if roi:
            self.data_roi = data - backgroundlevel
        else:
            self.data = data - backgroundlevel

    def find_center(self, threshold=0.5):
        """Find the center using the center of mass of a thresholded image.

        :param float threshold: 0 to 1, location of binary threshold. If 0, no
        threshold is applied.
        :return: center location (x,y)
        """

        data = np.copy(self.data)
        if threshold:
            data[data < threshold] = 0
            data[data > threshold] = 1
        center = np.array(ndimage.measurements.center_of_mass(data))[
                 ::-1] * self.pixelsize
        return center

    def roi(self, xcenter, ycenter, radius):
        """ Give center and radius in mm."""
        centers = [ycenter, xcenter]
        boundaries = []
        for c in centers:
            boundaries.append([round((c - radius) / self.pixelsize),
                               round((c + radius) / self.pixelsize)])
        b = np.round(np.array(boundaries)).astype('int')
        crit = (b[0][1] - b[0][0]) - (b[1][1] - b[1][0])
        if crit == 1:
            b[0][1] -= 1
        elif crit == -1:
            b[1][0] += 1
        self.data_roi = self.data[b[0][0]:b[0][1], b[1][0]:b[1][1]]

    def plot(self, ax=None, cmap='CMRmap', roi=True):
        """Simple imshow plot

        :param inst ax: axes to plot, can leave empty.
        :param inst/str cmap: colormap
        :param bool roi: use roi or not.
        """
        if roi:
            plotdata = self.data_roi
        else:
            plotdata = self.data

        if ax is not None:
            _plt.sca(ax)

        _plt.imshow(plotdata / np.max(plotdata), cmap=cmap, vmin=0, vmax=1,
                    extent=[0, int(plotdata.shape[0]) * self.pixelsize, 0,
                            int(plotdata.shape[1]) * self.pixelsize],
                    origin='lower')
        _plt.xlabel('x (mm)')
        _plt.ylabel('y (mm)')
        # plt.axis('off')

    def crossection(self):
        """Defines the crossection curves along x, y, and the two diagonals"""
        halfway = round(len(self.data_roi) / 2)
        self.cross_y = self.data_roi[:, halfway]
        self.cross_x = self.data_roi[halfway, :]
        self.cross_xy = np.diagonal(self.data_roi)
        self.cross_yx = np.diagonal(np.fliplr(self.data_roi))

        # x_diag = int((len(self.cross_x) * self.pixelsize_diagonal - len(
        #         self.cross_x) * self.pixelsize) // self.pixelsize_diagonal //
        #              2.)

        # x_straight = np.linspace(0, len(self.cross_x) * self.pixelsize,
        # len(self.cross_x))
        x_straight = np.arange(0, len(self.cross_x) * \
                               self.pixelsize - 0.01 * self.pixelsize,
                               self.pixelsize)
        x_straight -= x_straight[-1] / 2
        x_diagonal = x_straight * np.sqrt(2)
        # x_straight += x_straight[-1]
        # x_diagonal += x_diagonal[-1]

        # x_diagonal = np.diagonal(np.meshgrid(x_straight, x_straight)[0])
        # x_diagonal = np.arange(0, (
        #         len(self.cross_x) - 2. * x_diag) * self.pixelsize_diagonal,
        #                         self.pixelsize_diagonal)

        self.crossections = [np.array([x_straight, self.cross_x]),
                             np.array([x_straight, self.cross_y]),
                             # [x_diagonal, self.cross_xy[x_diag:-x_diag]],
                             # [x_diagonal, self.cross_yx[x_diag:-x_diag]]]
                             np.array([x_diagonal, self.cross_xy]),
                             np.array([x_diagonal, self.cross_yx])]

    def plot_cross(self):
        """Plots the crossections"""
        fig, axes = _plt.subplots(2, 2, sharex=True, sharey=True)

        titles = ["x", "y", "bl-tr", "tl-br"]
        for ax, y, title in zip(axes.flat, self.crossections, titles):
            _plt.sca(ax)
            _plt.plot(y[0], y[1] / np.max(y[1]), color=plotting.Colors.cusred,
                      lw=2)
            _plt.ylim(0, 1.05)
            _plt.yticks([0, 0.5, 1])
            _plt.title(title, y=0.1)
            _plt.xlabel("x (mm)")
            ax.set_xlim(y[0][0], y[0][-1])

        _plt.tight_layout(h_pad=0.30)

        return fig, axes

    def plot_comp(self, cmap="CMRmap", plot_kw=dict({"lw": 2, "color": 'k'}),
                  fig_kw=dict()):
        """Plot a comparison plot.

        :param inst/str cmap:
        :param dict plot_kw: Passed to plt.plot of crossections.
        :param dict fig_kw: Passed to plt.figure
        :return: fig, axes
        """
        fig = _plt.figure(**fig_kw)
        fig.add_subplot(1, 2, 1)
        self.plot(cmap=cmap)
        titles = ["x", "y", "bl-tr", "tl-br"]
        x = [(4, 2, 2), (4, 2, 4), (4, 2, 6), (4, 2, 8)]
        csaxes = []
        xlims = (self.crossections[0][0][0], self.crossections[0][0][-1])
        for (nrows, ncols, plot_number), trace, title in zip(x,
                                                             self.crossections,
                                                             titles):
            sub = fig.add_subplot(nrows, ncols, plot_number)
            csaxes.append(sub)
            sub.yaxis.set_label_position("right")
            _plt.ylabel(title)
            _plt.plot(trace[0], trace[1] / np.max(trace[1]), **plot_kw)
            sub.set_yticks([])
            sub.set_xticklabels([])
            sub.axis('tight')
            sub.set_xlim(*xlims)
            sub.set_ylim(0, 1.05)

        return fig, csaxes

    def interpolate(self, roi=True, step=0.1, **kwargs):
        """Interpolates the data. Be aware! pixelsize is not adjusted!

        :param bool roi: Interpolate roi data if True or raw data if False.
        :param float step: Interpolation step size (should be <1).
        :param kwargs: Passed to scipy.interpolate.interp2d
        """

        if roi:
            data = self.data_roi
        else:
            data = self.data

        x = range(data.shape[0])
        y = range(data.shape[1])
        f = interpolate.interp2d(x, y, data, **kwargs)
        xnew = np.arange(0, data.shape[0], step)
        ynew = np.arange(0, data.shape[1], step)
        data = f(xnew, ynew)

        return data

    def contourfit(self, roi=True, level=2, interpstep=1, plot=True, fig_kw={}):
        """Create and fit a contour at a value of max(data)/level

        Create a contour at a value of max(data)/level by thresholding and
        taking the image derivative. Fit the resulting contour with an ellipse
        using an eigenvalue problem approach.

        :param bool roi: Use the roi data or the raw data.
        :param float level: Level at which the contour is taken.
        :param interpstep: Interpolation stepsize (0.1 gives 10 pixels more.)
        :param bool plot: Plot results or not.
        :param dict fig_kw: Kwargs to pass to plt.subplots()
        :return: ellipse center, ellipse angle, ellipse axis lengths
        """

        # create contour
        data = self.interpolate(roi, interpstep)
        contour = np.copy(data)
        maximum = np.max(contour)
        contour[contour > maximum / level] = 255
        contour[contour < maximum / level] = 0
        contour = contour.astype('uint8')
        contour = np.sqrt(np.gradient(contour, axis=1) ** 2 + (
                np.gradient(contour, axis=0) ** 2))
        contour[contour > 0] = 255

        xx, yy = np.meshgrid(range(contour.shape[1]), range(contour.shape[0]))
        xx = xx * interpstep
        yy = yy * interpstep
        x = np.ma.array(xx, mask=contour - 255)
        x = x[x.mask == False].data
        y = np.ma.array(yy, mask=contour - 255)
        y = y[y.mask == False].data

        def ellipse_fit(x, y):
            """ fit ellipse"""
            x = x[:, np.newaxis]
            y = y[:, np.newaxis]
            d = np.hstack((x * x, x * y, y * y, x, y, np.ones_like(x)))
            s = np.dot(d.T, d)
            c = np.zeros([6, 6])
            c[0, 2] = c[2, 0] = 2;
            c[1, 1] = -1
            e, v = eig(np.dot(inv(s), c))
            n = np.argmax(np.abs(e))
            a = v[:, n]
            return a

        def ellipse_center(a):
            """return ellipse center"""
            b, c, d, f, g, a = a[1] / 2, a[2], a[3] / 2, a[4] / 2, a[5], a[0]
            num = b * b - a * c
            x0 = (c * d - b * f) / num
            y0 = (a * f - b * d) / num
            return np.array([x0, y0])

        def ellipse_axis_length(a):
            """return ellipse axis lengths"""
            b, c, d, f, g, a = a[1] / 2, a[2], a[3] / 2, a[4] / 2, a[5], a[0]
            up = 2 * (a * f * f + c * d * d + g * b * b - 2 * b * d * f - a * \
                      c * g)
            down1 = (b * b - a * c) * ((c - a) * np.sqrt(
                    1 + 4 * b * b / ((a - c) * (a - c))) - (c + a))
            down2 = (b * b - a * c) * ((a - c) * np.sqrt(
                    1 + 4 * b * b / ((a - c) * (a - c))) - (c + a))
            res1 = np.sqrt(up / down1)
            res2 = np.sqrt(up / down2)
            return np.array([res1, res2])

        def ellipse_angle_of_rotation(a):
            """return ellipse angle of rotation"""
            b, c, d, f, g, a = a[1] / 2, a[2], a[3] / 2, a[4] / 2, a[5], a[0]
            if b == 0:
                if a > c:
                    return 0
                else:
                    return np.pi / 2
            else:
                if a > c:
                    return np.arctan(2 * b / (a - c)) / 2
                else:
                    return np.pi / 2 + np.arctan(2 * b / (a - c)) / 2

        a = ellipse_fit(x, y)
        center = ellipse_center(a)
        phi = np.rad2deg(ellipse_angle_of_rotation(a))
        ellipse_axis = ellipse_axis_length(a)
        ellipse_axis_scale = ellipse_axis * self.pixelsize * 2
        if phi < 0:
            ellipse_axis = ellipse_axis[::-1]

        print("center = ", center)
        print("angle of rotation = ", phi)
        print("axes = ", ellipse_axis_scale)

        if plot:
            fig, axes = _plt.subplots(ncols=2, **fig_kw)
            axes[0].imshow(data, cmap='CMRmap', origin=(0, 0))
            axes[0].plot(x / interpstep, y / interpstep, '.', color='white')
            axes[1].set_aspect(1)
            axes[1].plot(x * self.pixelsize, y * self.pixelsize, '.', )

            def ellipse(center, axes, phi):
                """return ellipse"""
                b, a = axes
                arc = 2
                r = np.arange(0, arc * np.pi, 0.01)
                xx = center[0] + a * np.cos(r) * np.cos(phi) - b * np.sin(
                        r) * np.sin(phi)
                yy = center[1] + a * np.cos(r) * np.sin(phi) + b * np.sin(
                        r) * np.cos(phi)
                return xx, yy

            axes[1].plot(*ellipse(center * self.pixelsize,
                                  ellipse_axis * self.pixelsize,
                                  np.deg2rad(phi)),
                         color='red')
            axes[1].text(*center * self.pixelsize,
                         'long axis = %f mm \n short axis = %f mm ' %
                         (np.max(ellipse_axis_scale),
                          np.min(ellipse_axis_scale)),
                         horizontalalignment='center')

            axes[0].set_title('contour')
            axes[1].set_title('fit')
            axes[0].set_xlabel('x (px)')
            axes[0].set_ylabel('y (px)')
            axes[1].set_xlabel('x (mm)')
            axes[1].set_ylabel('y (mm)')

        return center, phi, ellipse_axis_scale

    def overlap(self, maskradius, roi=True, interpstep=0.1, plot=True,
                threshold=0, center_threshold=0):
        """Calculate the overlap of the beamprofile with a circular mask.

        :param float maskradius: Radius of cicular mask in mm
        :param bool roi: Use roi data or raw data
        :param float interpstep: Interpolation step size.
        :param bool plot: Plot data if True
        :param float threshold: Data threshold level for taking out background noise.
        :param float center_threshold: Threshold data only for finding center.
        :return: float: overlap
        """

        # First interpolate data.
        data = self.interpolate(roi, interpstep)

        # optional threshold
        maximum = np.max(data)
        data[data < maximum * threshold] = 0

        # optional finding center threshold
        data_centering = np.copy(data)
        data_centering[data_centering < maximum * center_threshold] = 0

        # re-center
        center = np.array(
                ndimage.measurements.center_of_mass(data_centering))[::-1]

        shadow = assistfuncs.create_circular_mask(*data.shape,
                                                  center=center,
                                                  radius=maskradius
                                                         / self.pixelsize /
                                                         interpstep)
        self.data_masked = np.ma.array(data, mask=shadow)
        masked = self.data_masked.filled(0)
        overlap = 1 - (np.sum(masked) / np.sum(data))

        if plot:
            fig, axes = _plt.subplots(ncols=2)
            axes[0].imshow(data, origin=(0, 0), cmap='CMRmap')
            axes[1].imshow(masked, origin=(0, 0), cmap='CMRmap')
            axes[0].set_title('Interpolated')
            axes[1].set_title('Masked')
            _plt.suptitle('Geometrical overlap = %.4f' % overlap)

        return overlap

    def intensity(self, energy, roi=True, threshold=0, interpstep=1):
        """Returns the data in J/cm^2 when energy given in J.

        :param float energy: Energy of laser pulse in J
        :param bool roi: Use roi data or raw data
        :param float threshold: Data threshold level for taking out background
                                noise.
        :param float interpstep: Interpolation step size.
        :return: array self.data_intensity
        """

        data = self.interpolate(roi, interpstep)

        # optional threshold
        maximum = np.max(data)
        data[data < maximum * threshold] = 0

        data_intensity = data / np.sum(data) * energy / \
                         (self.pixelsize * interpstep * 1e-3) ** 2

        self.data_intensity = data_intensity

        return data_intensity

    def intensity_overlap(self, energy, maskradius, roi=True, interpstep=0.1,
                          plot=True, threshold=0, center_threshold=0):
        """Calculate the overlap of the beamprofile with a circular mask.

        :param float energy: Pulse energy in J.
        :param float maskradius: Radius of cicular mask in mm
        :param bool roi: Use roi data or raw data
        :param float interpstep: Interpolation step size.
        :param bool plot: Plot data if True
        :param float threshold: Data threshold level for taking out background noise.
        :param float center_threshold: Threshold data only for finding center.
        :return: (float, ma.array): (average incident intensity,
                                     masked intensity data)
        """

        self.overlap(maskradius, roi, interpstep, plot, threshold,
                     center_threshold)
        mask = ~self.data_masked.mask

        data = self.intensity(energy, roi, threshold, interpstep)
        masked_data = np.ma.array(data, mask=mask)

        return np.average(masked_data), masked_data

# class BeamageAcquisition:
#     """Class for loading beamage acquisition sets.
#
#     """
#     def __init__(self, file):
