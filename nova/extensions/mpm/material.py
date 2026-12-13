"""

    This file is a part of the Nova Physics Engine
    Python Binding and distributed under the MIT license.

    Repository: https://github.com/kadir014/nova-physics-python
    Issues:     https://github.com/kadir014/nova-physics-python/issues

"""

from dataclasses import dataclass


@dataclass
class MPMFluid:
    """
    Weakly-compressible fluid model using Tait equation of state.

    Attributes
    ----------
    rest_density
        Rest density.
    viscosity
        Viscosity of the fluid. In range [0, ∞).
        Higher values requires smaller timesteps.
    tait_stiffness
        Stiffness value for Tait EoS, in range [0, ∞).
        Higher values make the fluid less compressible, but may require smaller timesteps.
    tait_power
        Exponent for Tait EoS, in range [0, ∞). Usually around 4-8.
    """

    rest_density: float = 2.5
    viscosity: float = 0.0
    tait_stiffness: float = 500.0
    tait_power: float = 7.0


@dataclass
class MPMElastic:
    """
    Hyper-elastic solid model using Neo-Hookean.

    You can use from_simple classmethod to initialize from mote intuitive values.

    Attributes
    ----------
    lame_lambda
        First Lamé parameter (λ).
    lame_mu
        Second Lamé parameter (μ).
    """

    lame_lambda: float
    lame_mu: float

    @classmethod
    def from_simple(cls,
            stiffness: float = 1e4,
            volume_ratio: float = 0.45
            ) -> MPMElastic:
        """
        Calculate elastic material terms from simpler, intuitive parameters.

        Parameters
        ----------
        stiffness
            Overall stiffness of the elastic material.

            This represents Young's Modulus, it's usually a logarithmic scale.
            For example, 1e3 for a *very* soft jelly, 1e4 for rubber,
            1e5 and above for stiffer solids. You should test the values
            in your simulation configuration too, higher stiffness requires
            smaller timestep or higher substeps.
        volume_ratio
            Volume preservation ratio for compressibility.
            Higher values resist compression more.

            This is Poisson's ratio, it's a linear scale in range [0, 0.5).
            Approaching 0.5 gets closer to division by 0, so be careful with higher values.
        """

        # Exact v=0.5 leads to divide by 0.
        max_v = 0.5 - 0.00001 # NV_FLOAT_TOLERANCE
        volume_ratio = min(volume_ratio, max_v)

        e = stiffness
        v = volume_ratio

        z = 1.0 + v
        lame_lambda = (e * v) / (z * (1.0 - 2.0 * v))
        lame_mu = e / (2.0 * z)

        return cls(lame_lambda=lame_lambda, lame_mu=lame_mu)