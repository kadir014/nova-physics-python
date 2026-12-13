"""

    This file is a part of the Nova Physics Engine
    Python Binding and distributed under the MIT license.

    Repository: https://github.com/kadir014/nova-physics-python
    Issues:     https://github.com/kadir014/nova-physics-python/issues

"""

from typing import TYPE_CHECKING

from nova.common import lib, ffi, get_error_buffer, ensure_uint32
from nova.typing import Coordinate
from nova.models import AABB
from nova.error import NovaError
from nova.vector import Vector2
from nova.extensions.mpm.material import MPMFluid, MPMElastic

if TYPE_CHECKING:
    from nova.space import Space


class MPMSpace:
    def __init__(self,
            bounds: AABB,
            cell_size: float,
            max_particles: int = 10_000
            ) -> None:
        """
        Create a MPM space whose grid covers the requested bounds.

        The bounds are a minimum coverage. Grid dimensions are rounded up to whole
        cells, so the resulting grid may extend past bounds.max_x/max_y.

        Parameters
        ----------
        bounds
            Domain boundaries for minimum coverage.
        cell_size
            Dimension of one cell.
        max_particles
            Number of space to allocate for particles.
        """

        self._space = lib.nvMPMSpace_new(bounds.to_tuple(), cell_size, max_particles)
        if self._space == ffi.NULL:
            raise NovaError(get_error_buffer())

    def __del__(self) -> None:
        lib.nvMPMSpace_free(self._space)
        self._space = None

    def clear(self) -> None:
        """ Clear all particle and grid data. """

        lib.nvMPMSpace_clear(self._space)

    def add_particle(self,
            position: Coordinate,
            material: MPMFluid | MPMElastic,
            velocity: Coordinate = Vector2(0.0, 0.0),
            mass: float = 1.0,
            affine_conservation: float = 1.0,
            is_static: bool = False,
            user_data: int | None = None
            ) -> None:
        """
        Lower-level particle creation function.

        Consider using @ref add_region instead. It handles mass and volume
        calculation automatically.

        Parameters
        ----------
        position
            Position of particle in world space.
        velocity
            Initial linear velocity.
        mass
            Mass.
        material
            MPM material model.
        affine_conservation
            How much to conserve affine velocity, in range [0, 1].
            For fluids, you can lower this to increase the viscosity effect
            without straining the solver.
        is_static
            Is the particle static (fixed in space)?
            For fluid material, this does not make any simulation-wise sense.
        user_data
            User data.
        """
        position = Vector2(position)
        velocity = Vector2(velocity)
        if user_data is None: user_data = 0
        user_data = ensure_uint32(user_data) # TODO: Use in rest of the project

        if isinstance(material, MPMFluid):
            lib.nvMPMSpace_add_fluid_particle(
                self._space,
                position.to_tuple(),
                velocity.to_tuple(),
                mass,
                material.rest_density,
                material.viscosity,
                material.tait_stiffness,
                material.tait_power,
                affine_conservation,
                is_static,
                user_data
            )
        elif isinstance(material, MPMElastic):
            lib.nvMPMSpace_add_elastic_particle(
                self._space,
                position.to_tuple(),
                velocity.to_tuple(),
                mass,
                0.0,
                material.lame_lambda,
                material.lame_mu,
                affine_conservation,
                is_static,
                user_data
            )
            lib.nvMPMSolver_calculate_volume(self._space)
        else:
            raise TypeError(f"Unknown MPM material model type: {type(material)}")

    def add_elastic_particle(self,
            position: Coordinate,
            velocity: Coordinate = Vector2(0.0, 0.0),
            mass: float = 1.0,
            material: MPMElastic = MPMElastic.from_simple(),
            affine_conservation: float = 1.0,
            is_static: bool = False,
            user_data: int | None = None
            ) -> None:
        """
        Lower-level elastic particle creation function.
        
        Consider using @ref add_elastic_region instead. It handles mass and volume
        calculation automatically.
        """
        position = Vector2(position)
        velocity = Vector2(velocity)
        if user_data is None: user_data = 0
        user_data = ensure_uint32(user_data)

        lib.nvMPMSpace_add_elastic_particle(
            self._space,
            position.to_tuple(),
            velocity.to_tuple(),
            mass,
            0.0,
            material.lame_lambda,
            material.lame_mu,
            affine_conservation,
            is_static,
            user_data
        )

    def step(self, rigid_space: "Space", dt: float, substeps: int) -> None:
        """
        Advance MPM simulation.

        Parameters
        ----------
        rigid_space
            `nova.Space` owning the rigid body simulation.
        dt
            Time step size.
        substeps
            Number of substeps.
        """

        lib.nvMPMSpace_step(self._space, rigid_space._space, dt, substeps)

    @property
    def total_memory_used(self) -> int:
        """
        Total amount of memory used by this MPM space instance in bytes.
        """

        return lib.nvMPMSpace_total_memory_used(self._space)