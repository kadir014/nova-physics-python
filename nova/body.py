"""

    This file is a part of the Nova Physics Engine
    Python Binding and distributed under the MIT license.

    Repository: https://github.com/kadir014/nova-physics-python
    Issues:     https://github.com/kadir014/nova-physics-python/issues

"""

from typing import TYPE_CHECKING
from collections.abc import Iterator

from nova.common import lib, ffi, get_error_buffer
from nova.typing import Coordinate, enforce
from nova.error import NovaError
from nova.models import RigidBodyType, Material, AABB, CollisionFilter
from nova.vector import Vector2

if TYPE_CHECKING:
    from nova.shape import Shape


__all__ = [
    "RigidBody",
]


class RigidBody:
    """
    A rigid body is a non deformable object with mass in space.
    It can be affected by various forces and constraints depending on its type.
   
    Few things to consider to keep the simulation accurate and stable:
     - If you want to move bodies in space, applying forces may be a better solution
       than changing velocities directly. Changing transforms (positions and angles)
       basically means teleporting them around so you should avoid it unless you
       know what you are doing.
     - In order to not lose floating point precision, it's best to not variate
       sizes of dynamic bodies too much and choose good scales.
       
    Please read the 'Units, Scales & Measurements' section in the C documentation:
    https://nova-physics.readthedocs.io/en/latest/getting_started/units.html
    """

    def __init__(
            self,
            type: RigidBodyType = RigidBodyType.STATIC,
            position: Coordinate = Vector2(0.0, 0.0),
            angle: float = 0.0,
            linear_velocity: Coordinate = Vector2(0.0, 0.0),
            angular_velocity: float = 0.0,
            material: Material = Material()
        ) -> None:
        enforce("type", type, RigidBodyType)
        enforce("position", position, Coordinate)
        enforce("angle", angle, float)
        enforce("linear_velocity", linear_velocity, Coordinate)
        enforce("angular_velocity", angular_velocity, float)
        enforce("material", material, Material)

        position = Vector2(position)
        linear_velocity = Vector2(linear_velocity)

        init = lib.nvRigidBodyInitializer_default
        init.type = type.value
        init.position = position.to_tuple()
        init.angle = angle
        init.linear_velocity = linear_velocity.to_tuple()
        init.angular_velocity = angular_velocity
        init.material = material.to_tuple()
        self._rigidbody = lib.nvRigidBody_new(init)
        self._refd = False

        # To keep GC
        self._shape_ref: list["Shape"] = []

        if self._rigidbody == ffi.NULL:
            raise NovaError(get_error_buffer())

    def __del__(self) -> None:
        if not hasattr(self, "_rigidbody"): return
        if self._refd: return

        lib.nvRigidBody_free(self._rigidbody)
        self._rigidbody = None

        # Do not clear shape references
        # because nvRigidBody_free already frees all shapes
        # heap corruption -> for shape in self._shape_ref: shape._refd = False
        self._shape_ref.clear()

    def __hash__(self) -> int:
        return hash(self.id)

    def __eq__(self, other: "RigidBody") -> bool:
        if not isinstance(other, RigidBody):
            return False

        return self.id == other.id

    def _get_shape_by_pointer(self, cshape) -> "Shape | None":
        for shape in self._shape_ref:
            if shape._shape == cshape:
                return shape
        return None

    def add_shape(self, shape: "Shape", rebuild: bool = False) -> None:
        """
        Add a shape to the body.

        Parameters
        ----------
        shape
            Shape to add
        rebuild
            Immediately rebuild the collision tree after the addition.

            This is a SLOW process, you generally don’t want this if you’re only initializing a scene.

            You can consider enabling this if you’re adding a new shape from an event callback and you want changes to reflect immediately without waiting for the next simulation step, or if the simulation is paused.
        """
        add_shape_fn = lib.nvRigidBody_add_shape_rebuild if rebuild else lib.nvRigidBody_add_shape

        if (add_shape_fn(self._rigidbody, shape._shape)):
            raise NovaError(get_error_buffer())

        shape._refd = True
        self._shape_ref.append(shape)

    def remove_shape(self, shape: "Shape") -> None:
        if (lib.nvRigidBody_remove_shape(self._rigidbody, shape._shape)):
            raise NovaError(get_error_buffer())

        shape._refd = False
        self._shape_ref.remove(shape)

    def iter_shapes(self) -> Iterator["Shape"]:
        for shape in self._shape_ref:
            yield shape

    def apply_force(self, force: Coordinate) -> None:
        force = Vector2(force)
        lib.nvRigidBody_apply_force(self._rigidbody, force.to_tuple())

    def apply_force_at(self, force: Coordinate, position: Coordinate) -> None:
        force = Vector2(force)
        position = Vector2(position)
        lib.nvRigidBody_apply_force_at(
            self._rigidbody, force.to_tuple(), position.to_tuple()
        )

    def apply_torque(self, torque: float) -> None:
        lib.nvRigidBody_apply_torque(self._rigidbody, torque)

    def reset_velocities(self) -> None:
        lib.nvRigidBody_reset_velocities(self._rigidbody)

    @property
    def id(self) -> int:
        """ Unique identity number of the body. """
        if hasattr(self, "_refd") and self._refd:
            return lib.nvRigidBody_get_id(self._rigidbody)

        return id(self)

    @property
    def type(self) -> RigidBodyType:
        type = lib.nvRigidBody_get_type(self._rigidbody)
        if type == 0:
            return RigidBodyType.STATIC
        elif type == 1:
            return RigidBodyType.DYNAMIC
        else:
            raise ValueError(f"Body has type '{type}' which is invalid.")
    
    @type.setter
    def type(self, type: RigidBodyType) -> None:
        if lib.nvRigidBody_set_type(self._rigidbody, type.value):
            raise NovaError(get_error_buffer())

    @property
    def mass(self) -> float:
        return lib.nvRigidBody_get_mass(self._rigidbody)

    @mass.setter
    def mass(self, mass: float) -> None:
       if lib.nvRigidBody_set_mass(self._rigidbody, mass):
           raise NovaError(get_error_buffer())

    @property
    def inertia(self) -> float:
        return lib.nvRigidBody_get_inertia(self._rigidbody)
    
    @inertia.setter
    def inertia(self, inertia: float) -> None:
        lib.nvRigidBody_set_inertia(self._rigidbody, inertia)

    @property
    def aabb(self) -> AABB:
        aabb = lib.nvRigidBody_get_aabb(self._rigidbody)
        return AABB(aabb.min_x, aabb.min_y, aabb.max_x, aabb.max_y)

    @property
    def local_transform(self) -> tuple[Vector2, float]:
        xform = lib.nvRigidBody_get_local_transform(self._rigidbody)
        return (Vector2(xform.position.x, xform.position.y), xform.angle)

    @property
    def position(self) -> Vector2:
        pos = lib.nvRigidBody_get_position(self._rigidbody)
        return Vector2(pos.x, pos.y)
    
    @position.setter
    def position(self, position: Vector2) -> None:
        lib.nvRigidBody_set_position(self._rigidbody, position.to_tuple())

    @property
    def angle(self) -> float:
        return lib.nvRigidBody_get_angle(self._rigidbody)
    
    @angle.setter
    def angle(self, angle: Vector2) -> None:
        lib.nvRigidBody_set_angle(self._rigidbody, angle)

    @property
    def linear_velocity(self) -> Vector2:
        vel = lib.nvRigidBody_get_linear_velocity(self._rigidbody)
        return Vector2(vel.x, vel.y)
    
    @linear_velocity.setter
    def linear_velocity(self, linear_velocity: Vector2) -> None:
        lib.nvRigidBody_set_linear_velocity(self._rigidbody, linear_velocity.to_tuple())

    @property
    def angular_velocity(self) -> float:
        return lib.nvRigidBody_get_angular_velocity(self._rigidbody)
    
    @angular_velocity.setter
    def angular_velocity(self, angular_velocity: float) -> None:
        lib.nvRigidBody_set_angular_velocity(self._rigidbody, angular_velocity)

    @property
    def linear_damping_scale(self) -> float:
        return lib.nvRigidBody_get_linear_damping_scale(self._rigidbody)
    
    @linear_damping_scale.setter
    def linear_damping_scale(self, linear_damping_scale: float) -> None:
        lib.nvRigidBody_set_linear_damping_scale(self._rigidbody, linear_damping_scale)

    @property
    def angular_damping_scale(self) -> float:
        return lib.nvRigidBody_get_angular_damping_scale(self._rigidbody)
    
    @angular_damping_scale.setter
    def angular_damping_scale(self, angular_damping_scale: float) -> None:
        lib.nvRigidBody_set_angular_damping_scale(self._rigidbody, angular_damping_scale)

    @property
    def gravity_scale(self) -> float:
        return lib.nvRigidBody_get_gravity_scale(self._rigidbody)

    @gravity_scale.setter
    def gravity_scale(self, gravity_scale: float) -> None:
        lib.nvRigidBody_set_gravity_scale(self._rigidbody, gravity_scale)

    @property
    def material(self) -> Material:
        """
        Returns a copy of the material.
        
        Mutating the returned object does not change this body's material.
        Assign the updated material back to apply changes.
        """
        mat = lib.nvRigidBody_get_material(self._rigidbody)
        return Material(mat.density, mat.restitution, mat.friction)

    @material.setter
    def material(self, material: Material) -> NovaError:
        lib.nvRigidBody_set_material(self._rigidbody, material.to_tuple())

    @property
    def linear_kinetic_energy(self) -> float:
        return lib.nvRigidBody_get_linear_kinetic_energy(self._rigidbody)

    @property
    def rotational_kinetic_energy(self) -> float:
        return lib.nvRigidBody_get_rotational_kinetic_energy(self._rigidbody)

    @property
    def total_kinetic_energy(self) -> float:
        return lib.nvRigidBody_get_total_kinetic_energy(self._rigidbody)

    @property
    def collision_filter(self) -> CollisionFilter:
        """
        Returns a copy of the collision filter.
        
        Mutating the returned object does not change this body's filter.
        Assign the updated filter back to apply changes.
        """
        f = lib.nvRigidBody_get_collision_filter(self._rigidbody)
        return CollisionFilter(
            enabled=f.enabled,
            group=f.group,
            category=f.category,
            mask=f.mask
        )

    @collision_filter.setter
    def collision_filter(self, collision_filter: CollisionFilter) -> None:
        lib.nvRigidBody_set_collision_filter(
            self._rigidbody,
            collision_filter.as_c_type()
        )
