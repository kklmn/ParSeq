# -*- coding: utf-8 -*-

"""
The captions can be viewed by clicking on the images.

+-----------+-----------+-----------+
| |tdec1|   | |tdec2a|  | |tdec2b|  |
+===========+===========+===========+
| |wdec1|   | |wdec2a|  | |wdec2b|  |
+-----------+-----------+-----------+

.. |tdec1| replace:: ``DeconvolutionGroupBox`` widget
.. |tdec2a| replace:: Deconvolution on
.. |tdec2b| replace:: Deconvolution off

.. |wdec1| imagezoom:: _images/widgetdeconv1.png
   :alt: &ensp;Deconvolution widget defining a Gaussian broadening kernel.
         The regularization parameter was manually optimized to bring xi_3
         close to zero, whereas its typical values range from a few thousand
         negative to a few thousand positive. The bottom labels have a tooltip
         explaining the quality indicators.

.. |wdec2a| imagezoom:: _images/widgetdeconv2a.png
   :alt: &ensp;A deconvolved spectrum (thin line) and its convolution
         (thick line).

.. |wdec2b| imagezoom:: _images/widgetdeconv2b.png
   :alt: &ensp;The original spectrum without deconvolution (thin line)
         and the convolved-deconvolved spectrum (thick line).
   :loc: upper-right-corner
"""
__author__ = "Konstantin Klementiev"
__date__ = "9 Dec 2026"
# !!! SEE CODERULES.TXT !!!

from parseq.utils import math as uma
from silx.gui import qt


class DeconvolutionGroupBox(qt.QGroupBox):
    def __init__(self, parent=None, xvar='e', plot=None):
        super().__init__(parent)
        self.plot = plot
        # tt = "Note: deconvolution can be very expensive.\n"\
        #     "It will only start manually by the Run button."
        # self.setToolTip(tt)

        layout = qt.QVBoxLayout()
        self.setTitle('deconvolution')
        self.setCheckable(True)
        if plot is not None:  # for tests with test_deconvolution.py
            self.toggled.connect(self.activate)

        layoutDec = qt.QHBoxLayout()
        ttk = (
            "<b>Formula defining the broadening</b><br>"
            "Uses '{0}' as the independent variable, where {0}={1}-{1}'.<br>"
            "The formula may use NumPy functions via the 'np' namespace.<br>"
            "The following helper functions are also available:<br>"
            "gau({0}, m, s)  [m: center, s: sigma]<br>"
            "lor({0}, m, s)  [m: center, s: HWHM]").format(xvar, xvar.upper())
        self.labelKernel = qt.QLabel('kernel')
        self.labelKernel.setToolTip(ttk)
        self.editKernel = qt.QLineEdit()
        self.editKernel.setToolTip(ttk)
        self.editKernel.setMinimumWidth(90)
        self.editKernel.setSizePolicy(
            qt.QSizePolicy.Ignored, qt.QSizePolicy.Fixed)

        tta = (r"<b>Regularizer α</b><br>"
               r"Typically 0.001 &lt; α &lt; 0.1. Should be manually optimized"
               r" basing on one of the ξ indicators.")
        self.labelReg = qt.QLabel('α')
        self.labelReg.setToolTip(tta)
        self.editReg = qt.QLineEdit()
        self.editReg.setToolTip(tta)
        self.editReg.setMinimumWidth(40)
        self.editReg.setSizePolicy(
            qt.QSizePolicy.Ignored, qt.QSizePolicy.Fixed)

        layoutDec.addWidget(self.labelKernel)
        layoutDec.addWidget(self.editKernel, 4)
        layoutDec.addWidget(self.labelReg)
        layoutDec.addWidget(self.editReg, 1)

        if plot is not None:  # for tests with test_deconvolution.py
            self.startButton = qt.QPushButton('Run')
            self.startButton.clicked.connect(self.testRun)
            self.startButton.setFixedWidth(40)
            layoutDec.addWidget(self.startButton, 0)

        tti = (
            "<b>Deconvolution indicators</b><br>"
            "<i>R</i> = Σ(conv(deconv(y))-y)² / Σy²<br>"
            "ξ₁ = log p(α|y); optimum α: ξ₁=max<br>"
            "ξ₂ = noise(y) / noise(deconv(y)); ↑α ⇒ ↑ξ₂; optimum α: ξ₂=1<br>"
            "ξ₃ = log det(G); ↑α ⇒ ↑ξ₃; optimum α: ξ₃=0<br>"
            "See the documentation chapter Deconvolution.")
        tti = "<span style='white-space: nowrap;'>"+tti+"</span>"
        layoutInd = qt.QHBoxLayout()
        self.R = qt.QLabel('<i>R</i>=')
        self.xi1 = qt.QLabel('ξ₁=')
        self.xi2 = qt.QLabel('ξ₂=')
        self.xi3 = qt.QLabel('ξ₃=')
        for label in (self.R, self.xi1, self.xi2, self.xi3):
            label.setToolTip(tti)
            layoutInd.addWidget(label)

        layout.addLayout(layoutDec)
        layout.addLayout(layoutInd)
        self.setLayout(layout)

    def testRun(self):
        formula = self.editKernel.text()
        try:
            alpha = float(self.editReg.text())
        except Exception:
            return
        labels = self.R, self.xi1, self.xi2, self.xi3
        decres = uma.deconvolution(self.datax, self.datay, formula, alpha)
        if decres is not None and self.plot is not None:
            # 'dec', 'delta', 'convdec', 'convdecR', 'xi1', 'xi2', 'xi3'
            self.dec = decres['dec']
            self.delta = decres['delta']
            self.convdec = decres['convdec']
            self.plot.addCurve(
                self.datax, self.dec, legend='deconvolved', color='red',
                resetzoom=False)
            self.plot.addCurve(
                self.datax, self.dec-self.delta, legend='deconvolved-delta',
                fill=True, baseline=self.dec, color='#ff000050',
                linewidth=0.5, resetzoom=False)
            self.plot.addCurve(
                self.datax, self.dec+self.delta, legend='deconvolved+delta',
                fill=True, baseline=self.dec, color='#ff000050',
                linewidth=0.5, resetzoom=False)
            self.plot.addCurve(
                self.datax, self.convdec, legend='convolved-deconvolved',
                color='cyan', resetzoom=False)
            values = (decres['convdecR'],
                      decres['xi1'], decres['xi2'], decres['xi3'])
            fmts = '<i>R</i>={0:.2g}', 'ξ₁={0:.2g}', 'ξ₂={0:.2f}', 'ξ₃={0:.2g}'
            for label, value, fmt in zip(labels, values, fmts):
                ss = fmt.format(value)
                for r in (("e-0", "e-"), ("e+0", "e+")):
                    ss = ss.replace(*r)
                label.setText(ss)
        else:
            for label in labels:
                label.setText('')

    def activate(self, on):
        if not hasattr(self, 'dec'):
            return
        legends = ('deconvolved', 'deconvolved-delta', 'deconvolved+delta',
                   'convolved-deconvolved')
        ys = self.dec, self.dec-self.delta, self.dec+self.delta, self.convdec
        for legend, y in zip(legends, ys):
            curve = self.plot.getCurve(legend)
            if curve is None:
                continue
            curve.setData(self.datax, y)
            if legend in ('deconvolved-delta', 'deconvolved+delta'):
                curve._setBaseline(baseline=self.dec)
            if legend == 'convolved-deconvolved':
                curve.setVisible(True)
            else:
                curve.setVisible(on)
