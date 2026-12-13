"""

    This file is a part of the Nova Physics Engine
    Python Binding and distributed under the MIT license.

    Repository: https://github.com/kadir014/nova-physics-python
    Issues:     https://github.com/kadir014/nova-physics-python/issues

"""

from typing import Any, TYPE_CHECKING
from dataclasses import dataclass
from enum import Enum, auto

from nova.typing import Coordinate
from nova.common import lib
from nova.vector import Vector2

if TYPE_CHECKING:
    from nova.space import Space
    from nova.body import RigidBody
    from nova.shape import Shape


__all__ = [
    "AABB",
    "CollisionFilter",
    "Contact",
    "ContactEvent",
    "ContactEventType",
    "ContactSolverInfo",
    "Material",
    "PersistentContactPair",
    "Profiler",
    "RayCastResult",
    "RayCastOrder",
    "RigidBodyType",
    "ShapeType",
    "SolverEventType",
    "VisitorAuxiliary",
]


class ShapeType(Enum):
    CIRCLE = 0
    POLYGON = 1


class RigidBodyType(Enum):
    STATIC = 0
    DYNAMIC = 1


@dataclass
class AABB:
    """
    Axis-aligned bounding box.

    Attributes
    ----------
    min_x
        Minimum X coordinate of the boundary (left).
    min_y
        Minimum Y coordinate of the boundary (bottom).
    max_x
        Maximum X coordinate of the boundary (right).
    max_y
        Maximum Y coordinate of the boundary (top).
    """

    min_x: float
    min_y: float
    max_x: float
    max_y: float

    @property
    def width(self) -> float:
        """ Width of the AABB. """
        return abs(self.max_x - self.min_x)

    @property
    def height(self) -> float:
        """ Height of the AABB. """
        return abs(self.max_y - self.min_y)

    def collide_aabb(self, aabb: "AABB") -> bool:
        """ Check collision against another AABB. """
    
        return not (self.max_x <= aabb.min_x or aabb.max_x <= self.min_x or
                    self.max_y <= aabb.min_y or aabb.max_y <= self.min_y)

    def collide_point(self, point: Coordinate) -> bool:
        """ Check if point is inside AABB. """

        point = Vector2(point)
        return (self.min_x <= point.x and point.x <= self.max_x and
                self.min_y <= point.y and point.y <= self.max_y)

    @classmethod
    def from_tuple(cls, tup: tuple[float, float, float, float]) -> "AABB":
        """ Initialize AABB from tuple representation. """
        return cls(
            min_x=tup[0],
            min_y=tup[1],
            max_x=tup[2],
            max_y=tup[3]
        )

    def to_tuple(self) -> tuple[float, float, float, float]:
        """ Get tuple representation of the AABB. """
        return (self.min_x, self.min_y, self.max_x, self.max_y)


@dataclass
class Profiler:
    """
    Physics frame profiler. Timings are in seconds.

    Attributes
    ----------
    step
        Time spent in one simulation step.
    broadphase
        Time spent for broadphase.
    broadphase_finalize
        Time spent finalizing broadphase.
    bvh_build
        Time spent constructing the BVH-tree.
    bvh_traverse
        Time spent traversing the BVH-tree.
    narrowphase
        Time spent for narrowphase.
    contact_sort
        Time spent sorting contact pairs.
    integrate_accelerations
        Time spend integrating accelerations.
    presolve
        Time spent preparing constraints for solving.
    warmstart
        Time spent warmstarting constraints.
    solve_velocities
        Time spent solving velocity constraints.
    integrate_velocities
        Time spent integrating velocities.
    casts
        Time spent for casts until last simulation step.
    queries
        Time spent for queries until last simulation step.
    """

    step: float = 0.0
    broadphase: float = 0.0
    broadphase_finalize: float = 0.0
    bvh_build: float = 0.0
    bvh_traverse: float = 0.0
    narrowphase: float = 0.0
    contact_sort: float = 0.0
    integrate_accelerations: float = 0.0
    presolve: float = 0.0
    warmstart: float = 0.0
    solve_velocities: float = 0.0
    integrate_velocities: float = 0.0
    casts: float = 0.0
    queries: float = 0.0


@dataclass
class RayCastResult:
    """
    Result of a single ray cast query.

    Attributes
    ----------
    position
        Point in world space where ray intersects shape.
    normal
        Normal of the surface ray hit.
    body
        The rigid body that was hit
    shape
        First (and only) shape of the body which is involved in the collision.
    """

    position: Vector2
    normal: Vector2
    body: "RigidBody"
    shape: "Shape"


class RayCastOrder(Enum):
    """
    Ordering of ray cast intersections.

    Attributes
    ----------
    UNSORTED
        Results are not sorted. They are most likely in object creation order.
    CLOSEST_FIRST
        Results are sorted from closest to farthest along the ray.
    FARTHEST_FIRST
        Results are sorted from farthest to closest along the ray.
    """
    UNSORTED = 0
    CLOSEST_FIRST = 1
    FARTHEST_FIRST = 2


@dataclass
class VisitorAuxiliary:
    """
    Auxiliary information for visitor callback functions.
    
    Attributes
    ----------
    space
        Current space
    body
        Currently visited rigid body
    shape
        Currently visited shape
    user_arg
        User argument
    """

    space: "Space"
    body: "RigidBody"
    shape: "Shape"
    user_arg: Any | None = None


class ContactEventType(Enum):
    ADDED = auto()
    PERSISTED = auto()
    REMOVED = auto()


@dataclass
class ContactEvent:
    """
    Auxiliary information for one contact lifecycle event callback.

    Attributes
    ----------
    body_a
        Body A.
    body_b
        Body B.
    shape_a
        Colliding shape of body A.
    shape_b
        Colliding shape of body B.
    normal
        Collision normal.
    penetration
        Contact point penetration depth.
    position
        Contact point position in world space.
    normal_impulse
        Impulse applied for solving penetration.
    friction_impulse
        Impulse applied for solving surface friction.
    id
        Contact feature ID. 
    """

    body_a: "RigidBody"
    body_b: "RigidBody"
    shape_a: "Shape"
    shape_b: "Shape"
    normal: Vector2
    penetration: float
    position: Vector2
    normal_impulse: Vector2
    friction_impulse: Vector2
    id: int


@dataclass
class Material:
    density: float = 1.0
    restitution: float = 0.2
    friction: float = 0.5

    @classmethod
    def from_tuple(cls, tup: tuple[float, float, float]) -> "Material":
        return cls(
            density=tup[0],
            restitution=tup[1],
            friction=tup[2]
        )

    def to_tuple(self) -> tuple[float, float, float]:
        """ Get tuple representation of the material. """
        return (self.density, self.restitution, self.friction)


@dataclass
class CollisionFilter:
    enabled: bool = True
    group: int = 0
    category: int = 0b11111111111111111111111111111111
    mask: int = 0b11111111111111111111111111111111

    def as_c_type(self):
        c_filter = lib.nvCollisionFilter_default
        c_filter.enabled = self.enabled
        c_filter.group = self.group
        c_filter.category = self.category
        c_filter.mask = self.mask
        return c_filter


class SolverEventType(Enum):
    PRESOLVE = auto()
    POSTSOLVE = auto()


@dataclass
class ContactSolverInfo:
    normal_impulse: float
    tangent_impulse: float
    mass_normal: float
    mass_tangent: float
    velocity_bias: float
    position_bias: float
    friction: float


@dataclass
class Contact:
    anchor_a: Vector2
    anchor_b: Vector2
    separation: float
    id: int
    is_persisted: bool
    # remove_invoked: bool # Do not expose this, it's used for the internal queue
    solver_info: ContactSolverInfo


@dataclass
class PersistentContactPair:
    body_a: "RigidBody"
    body_b: "RigidBody"
    shape_a: "Shape"
    shape_b: "Shape"
    id: int
    normal: Vector2
    contacts: list[Contact]
