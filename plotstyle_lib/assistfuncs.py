"""
This module contains assistant functions (sometimes stupid shortcuts) for 
data manipulation and presentation.
"""

import numpy as np
from . import _warnings
from .values import *
from scipy.interpolate import splrep, sproot
import itertools
import imageio as _imageio
import glob
import os
import sys
import pdf2image
import win32api
import git
import plotstyle_lib  # just to get the git hash
from PyPDF2 import PdfFileReader, PdfFileMerger


class Bunch(dict):
    """Bunch attributes with convenient syntax and autocomplete."""

    def __init__(self, **kw):
        dict.__init__(self, kw)
        self.__dict__ = self


def _blockprint():
    """
    Blocks print output
    """
    sys.stdout = open(os.devnull, 'w')


def _enableprint():
    """
    Enables print output
    """
    sys.stdout = sys.__stdout__


def column(matrix, i):
    """
    Returns column i of matrix (list of lists).
    """
    return [row[i] for row in matrix]


def normalize(array, floor=False):
    """
    Normalizes data (divide by maximum value) with option for flooring (set 
    minimum value to 0). When given negative 
    values the data is shifted to above 0.
    
    :param array: list or np.array of any dimension.
    :param floor: if True floors the data such that minimum value is 0.
    :return: np.array with normalized and optionally shifted values.
    """

    if np.min(array) < 0 and floor:
        array = np.array(array) - np.min(array)
    elif np.min(array) >= 0 and floor:
        array = np.array(array) - np.min(array)

    if np.max(array) == 0:
        _warnings.warn(
                "Maximum value in array is 0 (possibly the array is flat "
                "containing only zeros). Original or floored "
                "array will be returned.")
        return array
    else:
        return array / np.max(array)


def frequency(wavelength, angular=False):
    """
    Simple wavelength to frequency shortcut

    :param wavelength: in m
    :param angular: True or False
    :return: frequency
    """
    if angular is False:
        return CONST_C / wavelength
    if angular is True:
        return 2. * np.pi * CONST_C / wavelength


def wavelength(frequency, angular=False):
    """
    Simple frequency to wavelength shortcut

    :param wavelength: in m
    :param angular: True or False
    :return: frequency
    """
    if angular is False:
        return (CONST_C / frequency)
    if angular is True:
        return (2. * np.pi * CONST_C / frequency)


def findwidth_simple(x, y, level=2):
    """
    Determine full-with-half-maximum of a peaked set of points, x and y.

    Assumes that there is only one peak present in the dataset. The function 
    simply finds datapoints at half the 
    maximum and uses no interpolation of any kind.
    """
    d = y - (max(y) / level)
    indexes = np.where(d > 0)[0]
    return abs(x[indexes[-1]] - x[indexes[0]])


def findwidth_spline(x, y, level=2.0, s=None):
    """
    Determine full-with-half-maximum of a peaked set of points, x and y.

    Assumes that there is only one peak present in the datasset.  The 
    function uses a spline interpolation of order k.
    """

    class MultiplePeaks(Exception):
        pass

    class NoPeaksFound(Exception):
        pass

    half_max = np.amax(y) / level
    s = splrep(x, y - half_max, k=3, s=s)
    roots = sproot(s)

    if len(roots) > 2:
        raise MultiplePeaks(
                "The dataset appears to have multiple peaks, and thus the FWHM "
                "can't be determined.")
    elif len(roots) < 2:
        raise NoPeaksFound(
                "No proper peaks were found in the data set; likely the "
                "dataset "
                "is flat (e.g. all zeros).")
    else:
        return abs(roots[1] - roots[0])


def rms(array):
    """
    Calculate the root mean square error of an array of values.

    :param array: 1D list or array
    :return: root mean square error(absolute)
    """
    array = np.array(array)
    return np.sqrt(np.average((array - np.average(array)) ** 2))


def flatten_list(l):
    """Quick flatten function for lists.

    :param l: input list
    :return: flat list
    """
    flat_list = [entry for sublist in l for entry in sublist]
    return flat_list


def flatten(l):
    """Quick flatten function for lists.

    :param l: input list
    :return: flat list
    """

    ltemp = []
    for entry in l:
        if not isinstance(entry, list):
            ltemp.append([entry])
        else:
            ltemp.append(entry)

    return list(itertools.chain(*ltemp))


def flatten_adv(container, n=1):
    """

    :param container:
    :param n:
    :return:
    """
    for i in container:
        if isinstance(i, (list, tuple)):
            if n == 1:
                for j in i:
                    yield j
            elif n == 2:
                for j in flatten(i):
                    yield j
            elif n == 3:
                for j in flatten(i):
                    for k in flatten(j):
                        yield k
        else:
            yield i


def imstacktovid(directory, goaldir=None, fps=25, tag="", imgextension=".tiff",
                 videoextension=".avi", macro_block_size=1, crop=None, reverse=False, #macro_block_size=16
                 subsample=None, codec='libx264', quality=5, skips=0,
                 cropoffsets=(0, 0)):
    """ Create a video from an automatically sorted stack of images.

    A simple numbering suffix will suffice.

    :param directory: folder that contains the images
    :param fps: frames per second
    :param tag: part of the filenames that belong together, to distinguish
    from other files in the same folder.
    :param imgextension: extension of images as string (include .)
    :param videoextension: extension of output video as string (include .)
    :param macro_block_size: ffmpeg parameter, set to none if error. Might
    result in unplayable video.
    :param codec: 'msmpeg4' for .wmv files, 'libx264' for everything else
    :param quality: sets the quality (duh)
    :param crop: If cropping is wanted, set the crop size (dx,dy), otherwise
    leave None
    :param cropoffsets: set the origin of the crop frame (x,y)
    :param skips: integer, allows for skipping amount of images from start of
    the series
    :param subsample: integer, subsample the frames by this amount.
    :return: video.avi
    """

    directory = directory + "\\"
    filelist = glob.glob(directory + "*" + tag + "*" + imgextension)[
               ::skips + 1]
    images = []
    videoname = filelist[0][0:-1 * len(imgextension)]

    for file in filelist:
        img = _imageio.imread(file)
        if img.dtype == 'uint16':
            img = (img / 16).astype('uint8')
        if crop is not None:
            img = img[crop[0] + cropoffsets[0]:-crop[0] + cropoffsets[0],
                  crop[1] + cropoffsets[1]:-crop[1] + cropoffsets[1]]
        if subsample is not None:
            img = img[::subsample, ::subsample]
        images.append(img)

    if reverse:
        images = images[::-1]

    if goaldir is None:
        goalfile = videoname + videoextension
    else:
        goalfile = goaldir + "\\" + videoname.split("\\")[-1] + videoextension
    _imageio.mimsave(goalfile, images, fps=fps,
                     macro_block_size=macro_block_size, codec=codec,
                     quality=quality)

    print(("Saved" + videoname + videoextension))


def writeconfig(classobject, dir=""):
    """Writes a config file with the passed object attributes in a single section called "Parameters".

    :param classobject: Object of which the config is to be written.
    :param dir: optional directory, else uses current directory
    """
    import configparser
    parser = configparser.ConfigParser()

    parameters = vars(classobject)

    parser.add_section("Parameters")
    for key in list(parameters.keys()):
        parser.set('Parameters', key, parameters[key])

    with open(dir + 'config.ini', 'w') as f:
        parser.write(f)


def readconfig(classobject, dir=""):
    """Reads config file with single section and replaces classobject__dict__ with the read config.

    :param classobject: Object of which the config is to be read to.
    :param dir: optional directory, else uses current directory
    :return: changed classobject
    """

    import configparser
    parser = configparser.ConfigParser()
    parser.read('config.ini')
    classobject.__dict__ = dict(parser.items(parser.sections()[0]))
    return classobject


# TODO: make this work again
def _get_git_hash():
    """Returns the git hash of the HEAD.
    :return: string
    """
    import subprocess
    process = subprocess.Popen(['git', 'rev-parse', 'HEAD'], shell=False,
                               stdout=subprocess.PIPE)
    return process.communicate()[0].strip()


def git_get_hash(path):
    """Returns the git hash of the HEAD of repository at path.

    :return: string
    """

    repo = git.Repo(path=path, search_parent_directories=True)
    sha = repo.head.object.hexsha
    gitdir = repo.git_dir

    return gitdir, sha


def git_get_rlhash(printb=False):
    """Returns the git hash of the HEAD of repository containing plotstyle_lib.

    :return: (Path of repo, hash)
    """
    path = os.path.abspath(plotstyle_lib.__file__)
    repopath, sha = git_get_hash(path)
    if printb:
        print('Git info: plotstyle_lib from %s, head is @ %s' % (repopath, sha[:6]))
    return repopath, sha


def sbsvid(vid1, vid2, out, quality=5, vidcodec='libx264', vidext='mkv'):
    """Generates side by side video from 2 individual files using ffmpeg.

    For powerpoint/windows compatible videos use vidcodec='msmpeg4' and
    vidext='wmv'

    :param vid1: path to left video
    :param vid2: path to right video
    :param out: path to output file
    :param quality: integer (higher is better, normal values between 1 and 10)
    :param vidcodec: string ('libx264','msmpeg4',etc.)
    :param vidext: string ('mkv','mp4,'avi',etc.)
    """

    command = 'ffmpeg -i ' + vid1 + ' -i ' + vid2 + ' -filter_complex\
    "[0:v:0]pad=iw*2:ih[bg];[bg][1:v:0]overlay=w"\
    -c:v ' + vidcodec + ' -q:v ' + str(quality) + ' ' + out + '.' + vidext
    print(command)
    os.system(command)


def find_nearest(array, value):
    """
    Returns the index of the value in the array closest to your value
    :param array: any array
    :param value: the value of which you want the index
    :return: index (int)
    """
    idx = (np.abs(array - value)).argmin()
    return int(idx)


def sections(l, n):
    """Yield successive n-sized sections from l."""
    for i in range(0, len(l), n):
        yield l[i:i + n]


def create_circular_mask(h, w, center=None, radius=None):
    """Creates a circular mask

    :param h:
    :param w:
    :param center:
    :param radius:
    :return:
    """
    y, x = np.ogrid[:h, :w]
    dist_from_center = np.sqrt((x - center[0]) ** 2 + (y - center[1]) ** 2)

    mask = dist_from_center <= radius
    return mask


def pdf2jpg(path, **kwargs):
    """Creates a png image from a pdf.

    :param path:
    :**kwargs:
    """

    img = pdf2image.convert_from_path(path, fmt='jpeg', **kwargs)

    if len(img) == 1:
        img = img[0]
        img.save(path[:-4] + '.jpeg')
    elif len(img) > 1:
        for i, im in enumerate(img):
            im.save(path[:-3] + '_' + f'{i:03}' + '.jpeg')
    print('Done', end='\r')

    return img


def shortpath(path):
    """Get short path (unc) of long path with too many characters.

    If a path is longer than 257 characters some python modules including the os
    package will fail to find it. This function will return a (true) shorter
    path pointing to the same directory/file.

    :param str path:
    :return: str short path
    """

    if path.endswith('\\'):
        path = path[:-1]
    pathend = path.split("\\")[-1]
    pathbase = '\\'.join(path.split("\\")[:-1])
    short_unc = win32api.GetShortPathName(pathbase)
    return_path = '\\'.join([short_unc, pathend])
    if len(return_path) > 257:
        _warnings.warn('Returned path is still too long. (>257 char)')

    return '\\'.join([short_unc, pathend])


def pdf_merge(files, pages, outputfile):
    """Merges pages of pdf files.

    :param list(str) files: List of pdf filenames.
    :param list(tuple) pages: List of (start, stop(,step)) tuples with the
                              corresponding pages.
    :param outputfile: Output file path
    :return:
    """
    merger = PdfFileMerger()
    for filename, pagetuple in zip(files, pages):
        pdf = PdfFileReader(filename)
        merger.append(pdf, pages=pagetuple)
    merger.write(outputfile)


def rename_all(rootdir, substring, replacement):
    """Replaces substring in all files in directory.

    :param str rootdir: Directory containing files to be renamed.
    :param str substring: The substring to be replaced.
    :param str replacement: The replacement string.
    :return:
    """

    for root, dirs, files in os.walk(rootdir, topdown=False):

        for filename in files:

            if substring in filename:
                newfilename = filename.replace(substring, replacement)
                os.rename(root + os.sep + filename, root + os.sep + newfilename)

        for direc in dirs:

            if substring in direc:
                newdirname = direc.replace(substring, replacement)
                os.rename(root + os.sep + direc, root + os.sep + newdirname)

    print('Done replacing %s with %s' % (substring, replacement))


def pad_to_dense(to_pad):
    """Appends the minimal required amount of NaN at the end of each array
    in the jagged array `to_pad`, such that `to_pad` looses its jagedness."""

    maxlen = max(len(r) for r in to_pad)

    padded = np.zeros((len(to_pad), maxlen))
    padded[:] = np.nan

    for enu, row in enumerate(to_pad):
        padded[enu, :len(row)] = row
    return padded


def pad_2d(to_pad, axis=0):
    """Appends the minimal required amount of NaN at the end of each array
    in the jagged array `to_pad`, such that `to_pad` looses its jagedness."""
    n = to_pad[0].shape[0]
    maxlen = max(len(r[axis]) for r in to_pad)

    padded = np.zeros((len(to_pad) * n, maxlen))
    padded[:] = np.nan

    def pad_line(enu, line):
        """Pad one line"""
        if axis == 0:
            padded[enu, :len(line)] = line
        elif axis == 1:
            padded[:len(line), enu] = line
        return padded

    k = 0
    for i, subdata in enumerate(to_pad):
        if type(subdata) in [list, np.ndarray]:
            for j, row in enumerate(subdata):
                padded = pad_line(k, row)
                k += 1

        else:
            padded = pad_line(i, row)

    return padded


def numpy_padna(data, pad):
    """Pad an irregular numpy array with *pad*.

    :param np.ndarray data: Numpy array to pad.
    :param pad: What to pad the array with.
    :return: Padded array.
    """
    data = np.array(data)

    # Get lengths of each row of data
    lens = np.array([len(i) for i in data])

    # Mask of valid places in each row
    mask = np.arange(lens.max()) < lens[:, None]

    # Setup output array and put elements from data into masked positions
    out = np.ones(mask.shape, dtype=data.dtype) * pad
    out[mask] = np.concatenate(data)
    return out


def isiter(input_object):
    """Checks is the input is an iterable.

    :param input_object: any object
    :return: boolean
    """
    # check if delay is an iterable
    try:
        _ = iter(input_object)
        is_iter = True
    except TypeError:
        is_iter = False

    return is_iter


def range_selection(x: np.ndarray, ys: np.ndarray, xrange: tuple,
                    nan=False) -> (np.ndarray, np.ndarray):
    """Crop data to a given range of x.

    :param np.ndarray x: Array to select range on.
    :param np.ndarray ys: Accompanying array(s).
    :param tuple xrange: Data limits.
    :param bool nan: Make the values outside the range NaN instead.
    :return: x,y .
    """

    if isinstance(xrange, list):
        idx = (x > xrange[0][0]) & (x < xrange[0][1])
        for drange in xrange[1:]:
            idx += (x > drange[0]) & (x < drange[1])
    else:
        idx = (x > xrange[0]) & (x < xrange[1])

    x[~idx] = np.nan

    if isinstance(ys, list):
        for y in ys:
            y[~idx] = np.nan
    else:
        ys[~idx] = np.nan

    if not nan:
        x, ys = isfinite_selection(x, ys)

    return x, ys


def isfinite_selection(x: np.ndarray, ys: np.ndarray) -> (np.ndarray, np.ndarray):
    """Return x and y where x is finite.

    :param np.ndarray x: Array to select range on.
    :param np.ndarray ys: Accompanying array(s).
    :return: x,ys.
    """

    idx = np.isfinite(x)
    x = x[idx]

    if isinstance(ys, list):
        ys = [y[idx] for y in ys]
    else:
        ys = ys[idx]

    return x, ys
