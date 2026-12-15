.. _deconvolution:

Bayesian deconvolution
----------------------

Definitions and ideas
~~~~~~~~~~~~~~~~~~~~~

In its discrete form, convolution is an operation that mixes values at
neighboring mesh nodes:

.. math::
   d_i = \sum_j{\Phi_{ij} t_j} + n_i\quad {\rm or}\quad
   \mathbf{d} = \Phi\mathbf{t} + \mathbf{n}
   :label: conv

where :math:`\mathbf{d}` is the experimental data and :math:`\mathbf{t}` is
the "true" (deconvolved) data, both defined on a grid of an independent
variable :math:`x` (e.g. energy). The broadening matrix :math:`\Phi` depends
on the difference :math:`x_i-x_j` and is therefore symmetric, while
:math:`\mathbf{n}` represents additive noise.

Neglecting :math:`\mathbf{n}`, a direct inversion of :math:numref:`conv`
would yield

.. math::
   \mathbf{t} = (\Phi^T\Phi)^{-1}\Phi^T\mathbf{d}.

The problem is that :math:`\Phi` is often extremely ill-conditioned
(nearly singular), particularly when the broadening width is much larger
than the typical grid spacing. Consequently, the inversion becomes unstable
or even impossible.

A simple regularization scheme adds a diagonal term weighted by a
regularization parameter (regularizer) :math:`\alpha`. A more useful
approach introduces a matrix :math:`\Omega` that also serves an additional
purpose. If :math:`\Omega` represents the integral of the squared second
derivative of :math:`\mathbf{t}`, the regularizer also controls the
smoothness of the solution.

Rather than directly inverting a matrix, the Bayesian approach constructs
the posterior probability distribution of :math:`\mathbf{t}` given the
experimental data, the regularization parameter, and the noise standard
deviation. The solution is then obtained as the mean of this distribution,
while its variance provides an estimate of the uncertainty. The
regularization parameter :math:`\alpha` can itself be determined using
Bayesian arguments by maximizing its posterior probability given the data.

The mathematical formulation of Bayesian deconvolution with smoothing
regularization was presented in [Kle1]_, particularly Eq. (A.27). The
broadening matrix, denoted there by :math:`r`, is renamed here
:math:`\Phi` to follow the convention of using capital letters for
matrices. In [Kle2]_, three criteria were proposed for selecting the
optimal value of :math:`\alpha`.

The following subsection reformulates the expressions from [Kle1]_,
originally written as sums over grid nodes, in matrix notation suitable
for implementation with NumPy. Additionally, the formulation in [Kle1]_ used
eigendecomposition, whereas the present formulation uses matrix inversion. Both
operations scale as O(n³), but matrix inversion is approximately an order of
magnitude faster in practice.

.. [Kle1] K V Klementev, J. Phys. D: Appl. Phys. **34** (2001) 209–217.
.. [Kle2] K V Klementev, J. Phys. D: Appl. Phys. **34** (2001) 2241–2247.


Matrix representation
~~~~~~~~~~~~~~~~~~~~~

The smoothing matrix :math:`\Omega`, defined in Eqs. (A.5)--(A.7) of
[Kle1]_, can be expressed through matrix operations rather than individual
matrix elements.

For a discrete function :math:`\mathbf{t}=(t_1,\ldots,t_N)^T` defined on a
possibly nonuniform grid :math:`x_1,\ldots,x_N` with spacings
:math:`\Delta_i=x_{i+1}-x_i`, the integral of its squared second derivative
is approximated by the quadratic form

.. math::
   \int_{x_1}^{x_N}\left(\frac{d^2t}{dx^2}\right)^2 dx
   \approx \sum_{i=1}^{N-2}
   \frac{2}{\Delta_i+\Delta_{i+1}}
   \left[\frac{t_{i+2}-t_{i+1}}{\Delta_{i+1}} -
   \frac{t_{i+1}-t_i}{\Delta_i}\right]^2
   = \mathbf{t}^T\Omega\mathbf{t},

where :math:`\Omega` is a symmetric pentadiagonal :math:`N\times N` matrix:

.. math::
   \Omega=D^TWD.

The :math:`(N-2)\times N` second-difference matrix :math:`D` is defined as

.. math::
   D_{ij}=\begin{cases}
   \frac{1}{\Delta_i}, & j=i,\\[4pt]
   -\left(\frac{1}{\Delta_i}+\frac{1}{\Delta_{i+1}}\right), & j=i+1,\\[4pt]
   \frac{1}{\Delta_{i+1}}, & j=i+2,\\[4pt]
   0, & \text{otherwise}
   \end{cases}.

The diagonal :math:`(N-2)\times(N-2)` weight matrix :math:`W` has elements

.. math::
   W_{ii}=\frac{2}{\Delta_i+\Delta_{i+1}}.

The posterior probability distribution of :math:`t_j`, given by
Eq. (A.27) of [Kle1]_, can be expressed as

.. math::
   P(t_j|\mathbf{d}, \sigma, \alpha) \propto
   \int d\mathbf{t}_{\ne j}
   \sigma^{-2N}\alpha^{N/2}
   \exp\left(-\frac{1}{2\sigma^2}\left[
   \mathbf{d}^T\mathbf{d} - 2\mathbf{d}^T\Phi\mathbf{t} +
   \mathbf{t}^T A \mathbf{t}\right]\right),

where

.. math::
   A = \alpha\Omega + \Phi^T\Phi.

The expected value of :math:`\mathbf{t}` and its variance are then

.. math::
   \bar{\mathbf{t}} = A^{-1}\Phi^T\mathbf{d}, \qquad
   \delta^2 =
   \frac{\mathbf{d}^T(\mathbf{d}-\Phi\bar{\mathbf{t}})}{N-2}
   {\rm diag}\left(A^{-1}\right).

The posterior probability distribution of the regularization parameter
:math:`\alpha`, given by Eq. (A.20) of [Kle1]_, is

.. math::
   P(\alpha|\mathbf{d}) \propto
   {\rm det}(A)^{-1/2}\alpha^{N/2-1}
   \left[\mathbf{d}^T(\mathbf{d}-\Phi\bar{\mathbf{t}})\right]^{-N/2}.

Quality indicators
~~~~~~~~~~~~~~~~~~

To check the solution, we convolve the recovered solution with the original
kernel and calculate the relative squared deviation:

.. math::
   R = \frac
   {(\mathbf{d}-\Phi\bar{\mathbf{t}})^T
   (\mathbf{d}-\Phi\bar{\mathbf{t}})}
   {\mathbf{d}^T\mathbf{d}}.

The residual :math:`R` decreases monotonically as :math:`\alpha`
decreases and therefore cannot, by itself, provide a practical criterion
for selecting :math:`\alpha`.

The three quality indicators proposed in [Kle2]_ are implemented as

.. math::
   \begin{align}
   \xi_1 &= \ln\left(P(\alpha|\mathbf{d})\right), \\
   \xi_2 &= \sigma(\mathbf{d}) / \sigma(\Phi\bar{\mathbf{t}}), \\
   \xi_3 &= \tfrac{1}{2}\ln({\rm det}(A)) + \tfrac{1}{2}N.
   \end{align}

The corresponding criteria for selecting the optimal regularization
parameter are:

* :math:`\alpha_1` maximizes :math:`\xi_1`, i.e. the posterior probability
  of the regularization parameter.
* :math:`\alpha_2` satisfies :math:`\xi_2=1`, preserving the noise level.
* :math:`\alpha_3` satisfies :math:`\xi_3=0`. This criterion differs from
  that in [Kle2]_ and provides better scaling with varying grid sizes.

The optimal values :math:`\alpha_1`, :math:`\alpha_2`, and :math:`\alpha_3`
are not determined automatically, as numerical optimization may be
computationally expensive. Criteria 2 and 3 typically require only a few
manual iterations to converge and usually yield similar optimal values of
:math:`\alpha`.

Deconvolution function
~~~~~~~~~~~~~~~~~~~~~~

.. autofunction:: parseq.utils.math.deconvolution

Deconvolution widget
~~~~~~~~~~~~~~~~~~~~

.. automodule:: parseq.gui.gdeconvolution
