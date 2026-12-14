# coding: utf-8
"""
A test of DeconvolutionGroupBox widget performed on a real EXAFS spectrum.
"""
__author__ = "Konstantin Klementiev"
__date__ = "9 Dec 2026"

import sys
import numpy as np
# np.set_printoptions(threshold=sys.maxsize)

from silx.gui import qt

import sys; sys.path.append('../..')  # analysis:ignore
from parseq.gui.gdeconvolution import DeconvolutionGroupBox
from silx.gui.plot import Plot1D

curveLabel = 'test_curve'


def test_curve():
    fpath = "data/cur-Cu-foil_EXAFS_23070.txt.gz"
    data = np.loadtxt(fpath)
    e = data[:, 0]
    mu = np.log(data[:, 1]/data[:, 2])
    ncut = len(e) // 2  # make it shorter to run faster
    return e[:ncut], mu[:ncut], fpath


def main():
    app = qt.QApplication([])  # Start QApplication

    # Create the plot widget and add a curve
    e0, mu0, header = test_curve()
    print("test data length = {}".format(len(mu0)))
    plot = Plot1D()
    plot.setGraphTitle(header)
    plot.setGraphXLabel(label='energy (eV)')
    plot.setGraphYLabel(label='normalized absorptance')
    plot.addCurve(e0, mu0, legend=curveLabel)

    # make DeconvolutionGroupBox and put it into a dock widget
    rightDockWidget = qt.QWidget()
    layout = qt.QVBoxLayout()
    deconvolutionWidget = DeconvolutionGroupBox(None, 'e', plot)
    deconvolutionWidget.editKernel.setText('gau(e, 0, 1.0)')
    deconvolutionWidget.editReg.setText('0.0225')
    deconvolutionWidget.datax = e0
    deconvolutionWidget.datay = mu0
    layout.addWidget(deconvolutionWidget)
    layout.addStretch()
    rightDockWidget.setLayout(layout)

    dock = qt.QDockWidget('Deconvolution')
    dock.setWidget(rightDockWidget)
    plot.addDockWidget(qt.Qt.RightDockWidgetArea, dock)

    # Show the widget and start the application
    plot.show()
    result = app.exec()
    app.deleteLater()
    sys.exit(result)


if __name__ == '__main__':
    main()
