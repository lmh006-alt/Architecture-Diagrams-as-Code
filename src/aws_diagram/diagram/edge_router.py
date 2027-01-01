from __future__ import annotations

import heapq
import itertools
import math

from collections import defaultdict
from dataclasses import dataclass, field

from .layout import (
    Point,
    Rectangle,
    LayoutResult,
)

from .edge_projection import (
    ProjectedEdge,
    ProjectionResult,
)


# ============================================================
# Routing configuration
# ============================================================

GRID_SIZE = 5

OBSTACLE_MARGIN = 7
CANVAS_MARGIN = 5

MOVE_COST = 10
BEND_COST = 25
CROSSING_COST = 180
OVERLAP_COST = 10000

LINE_CLEARANCE = 15
PARALLEL_COST = 250

REFERENCE_WIDTH = 200
REFERENCE_HEIGHT = 70
REFERENCE_GAP = 30

PORT_DISTANCE = 15

DIRECTIONS = (
    (1, 0),
    (-1, 0),
    (0, 1),
    (0, -1),
)

OPPOSITE = {
    0: 1,
    1: 0,
    2: 3,
    3: 2,
}

PORT_DIRECTIONS = {
    "right": 0,
    "left": 1,
    "bottom": 2,
    "top": 3,
}


# ============================================================
# Routing data models
# ============================================================

@dataclass(frozen=True)
class RoutingPort:

    side: str
    point: Point
    entrance: tuple[int, int]
    direction: int


@dataclass
class RoutedEdge:

    edge: ProjectedEdge

    points: list[Point] = field(
        default_factory=list
    )

    cost: float = 0

    source_port: str = ""
    target_port: str = ""

    @property
    def id(self) -> str:
        return self.edge.id

    @property
    def color(self) -> str:
        return self.edge.color

    @property
    def line_style(self) -> str:
        return self.edge.line_style

    @property
    def count_label(self) -> str:
        return self.edge.count_label

    @property
    def bend_count(self) -> int:

        return max(0, len(self.points) - 2)

    @property
    def length(self) -> float:

        total = 0.0

        for start, end in zip(
            self.points,
            self.points[1:],
        ):

            total += (
                abs(end.x - start.x)
                + abs(end.y - start.y)
            )

        return total

    @property
    def label_position(self) -> Point | None:

        if len(self.points) < 2:
            return None

        longest_segment = max(
            zip(self.points, self.points[1:]),
            key=lambda pair: (
                abs(pair[1].x - pair[0].x)
                + abs(pair[1].y - pair[0].y)
            ),
        )

        start, end = longest_segment

        return Point(
            x=(start.x + end.x) / 2,
            y=(start.y + end.y) / 2,
        )


@dataclass
class RoutingResult:

    scope_id: str

    routes: list[RoutedEdge] = field(
        default_factory=list
    )

    reference_bounds: dict[str, Rectangle] = field(
        default_factory=dict
    )

    unrouted_edges: list[ProjectedEdge] = field(
        default_factory=list
    )

    warnings: list[str] = field(
        default_factory=list
    )

    @property
    def routed_count(self) -> int:

        return len(self.routes)

    @property
    def unrouted_count(self) -> int:

        return len(self.unrouted_edges)

    @property
    def total_bends(self) -> int:

        return sum(
            route.bend_count
            for route in self.routes
        )

    @property
    def total_length(self) -> float:

        return sum(
            route.length
            for route in self.routes
        )

    @property
    def total_cost(self) -> float:

        return sum(
            route.cost
            for route in self.routes
        )

    def get_routes_for_node(
        self,
        node_id: str,
    ) -> list[RoutedEdge]:

        return [
            route
            for route in self.routes
            if (
                route.edge.source_id == node_id
                or route.edge.target_id == node_id
            )
        ]


# ============================================================
# Orthogonal edge routing engine
# ============================================================

class EdgeRouter:

    def __init__(
        self,
        grid_size: int = GRID_SIZE,
    ) -> None:

        if grid_size <= 0:
            raise ValueError(
                "Grid size must be positive"
            )

        self.grid_size = grid_size

        self.grid_width = 0
        self.grid_height = 0

        self.bounds: dict[str, Rectangle] = {}

        self.obstacles: dict[str, Rectangle] = {}

        self.blocked: set[
            tuple[int, int]
        ] = set()

        self.used_segments: set[
            tuple[
                tuple[int, int],
                tuple[int, int],
            ]
        ] = set()

        self.used_cells: dict[
            tuple[int, int],
            set[int],
        ] = defaultdict(set)

    # ========================================================
    # Coordinate conversion
    # ========================================================

    def _to_grid(
        self,
        value: float,
    ) -> int:

        return round(value / self.grid_size)

    def _to_point(
        self,
        cell: tuple[int, int],
    ) -> Point:

        return Point(
            x=cell[0] * self.grid_size,
            y=cell[1] * self.grid_size,
        )

    def _inside_grid(
        self,
        cell: tuple[int, int],
    ) -> bool:

        x, y = cell

        return (
            0 <= x <= self.grid_width
            and 0 <= y <= self.grid_height
        )

    def _segment_key(
        self,
        a: tuple[int, int],
        b: tuple[int, int],
    ):

        return (
            (a, b)
            if a <= b
            else (b, a)
        )

    # ========================================================
    # External reference placement
    # ========================================================

    def _place_references(
        self,
        layout: LayoutResult,
        projection: ProjectionResult,
        result: RoutingResult,
    ) -> None:

        references = sorted(
            projection.external_references.values(),
            key=lambda ref: (
                ref.type,
                ref.name,
                ref.id,
            ),
        )

        if not references:
            return

        large_references = layout.scope_type in {"az", "subnet"}

        reference_width = 280 if large_references else REFERENCE_WIDTH
        reference_height = 100 if large_references else REFERENCE_HEIGHT
        reference_gap = REFERENCE_GAP

        available_width = layout.width - 40

        capacity = int(
            (available_width + reference_gap)
            // (reference_width + reference_gap)
        )

        if capacity <= 0:

            result.warnings.append(
                "No space for external references"
            )

            return

        top = []
        bottom = []

        # Reserve the upper row for network references.
        for reference in references:

            if reference.type in {
                "route_table",
                "internet_gateway",
                "vpc",
            }:

                top.append(reference)

            else:
                bottom.append(reference)

        while len(top) > capacity and len(bottom) < capacity:
            bottom.append(top.pop())

        while len(bottom) > capacity and len(top) < capacity:
            top.append(bottom.pop())

        for items, y in (
            (top, 70),
            (
                bottom,
                layout.height - reference_height - 20,
            ),
        ):

            visible_items = items[:capacity]

            total_width = (
                len(visible_items) * reference_width
                + max(0, len(visible_items) - 1)
                * reference_gap
            )

            start_x = (
                layout.width - total_width
            ) / 2

            for index, reference in enumerate(
                visible_items
            ):

                x = start_x + index * (
                    reference_width + reference_gap
                )

                bounds = Rectangle(
                    x=x,
                    y=y,
                    width=reference_width,
                    height=reference_height,
                )

                result.reference_bounds[
                    reference.id
                ] = bounds

            for reference in items[capacity:]:

                result.warnings.append(
                    f"No space for reference: "
                    f"{reference.id}"
                )

    # ========================================================
    # Initialize routing grid
    # ========================================================

    def _initialize_grid(
        self,
        layout: LayoutResult,
        result: RoutingResult,
    ) -> None:

        self.grid_width = (
            layout.width // self.grid_size
        )

        self.grid_height = (
            layout.height // self.grid_size
        )

        self.blocked.clear()
        self.used_cells.clear()
        self.used_segments.clear()

        self.bounds = {
            node_id: node.bounds
            for node_id, node in layout.nodes.items()
        }

        self.bounds.update(
            result.reference_bounds
        )

        self.obstacles = {
            node_id: bounds.expand(
                OBSTACLE_MARGIN
            )
            for node_id, bounds in self.bounds.items()
        }

        for obstacle in self.obstacles.values():

            self._mark_obstacle(obstacle)

        # Reserve boundary cells.
        for x in range(self.grid_width + 1):

            for y in range(self.grid_height + 1):

                px = x * self.grid_size
                py = y * self.grid_size

                if (
                    px < CANVAS_MARGIN
                    or py < CANVAS_MARGIN
                    or px > layout.width - CANVAS_MARGIN
                    or py > layout.height - CANVAS_MARGIN
                ):

                    self.blocked.add((x, y))

    def _mark_obstacle(
        self,
        obstacle: Rectangle,
    ) -> None:

        left = max(
            0,
            math.floor(
                obstacle.left / self.grid_size
            ),
        )

        right = min(
            self.grid_width,
            math.ceil(
                obstacle.right / self.grid_size
            ),
        )

        top = max(
            0,
            math.floor(
                obstacle.top / self.grid_size
            ),
        )

        bottom = min(
            self.grid_height,
            math.ceil(
                obstacle.bottom / self.grid_size
            ),
        )

        for x in range(left, right + 1):

            for y in range(top, bottom + 1):

                self.blocked.add((x, y))

    # ========================================================
    # Collision detection
    # ========================================================

    @staticmethod
    def _segment_intersects_rectangle(
        start: Point,
        end: Point,
        rectangle: Rectangle,
    ) -> bool:

        if start.x == end.x:

            return (
                rectangle.left <= start.x <= rectangle.right
                and max(start.y, end.y) >= rectangle.top
                and min(start.y, end.y) <= rectangle.bottom
            )

        if start.y == end.y:

            return (
                rectangle.top <= start.y <= rectangle.bottom
                and max(start.x, end.x) >= rectangle.left
                and min(start.x, end.x) <= rectangle.right
            )

        raise ValueError(
            "Only orthogonal segments are supported"
        )

    def _port_is_clear(
        self,
        node_id: str,
        point: Point,
        entrance: tuple[int, int],
    ) -> bool:

        if not self._inside_grid(entrance):
            return False

        if entrance in self.blocked:
            return False

        entrance_point = self._to_point(
            entrance
        )

        for obstacle_id, obstacle in self.obstacles.items():

            if obstacle_id == node_id:
                continue

            if self._segment_intersects_rectangle(
                point,
                entrance_point,
                obstacle,
            ):

                return False

        return True

    # ========================================================
    # Build connection ports
    # ========================================================

    def _get_ports(
        self,
        node_id: str,
    ) -> list[RoutingPort]:

        bounds = self.bounds[node_id]

        center_x = self._to_grid(
            bounds.center_x
        )

        center_y = self._to_grid(
            bounds.center_y
        )

        top = math.floor(
            (bounds.top - PORT_DISTANCE)
            / self.grid_size
        )

        bottom = math.ceil(
            (bounds.bottom + PORT_DISTANCE)
            / self.grid_size
        )

        left = math.floor(
            (bounds.left - PORT_DISTANCE)
            / self.grid_size
        )

        right = math.ceil(
            (bounds.right + PORT_DISTANCE)
            / self.grid_size
        )

        candidates = []

        # Multiple candidate ports on horizontal sides.
        horizontal_offsets = [0]

        if bounds.width >= 60:

            offset = max(
                1,
                round(
                    bounds.width
                    / (4 * self.grid_size)
                ),
            )

            horizontal_offsets.extend(
                [-offset, offset]
            )

        for offset in horizontal_offsets:

            gx = center_x + offset
            px = gx * self.grid_size

            if not bounds.left < px < bounds.right:
                continue

            candidates.extend([
                (
                    "top",
                    Point(px, bounds.top),
                    (gx, top),
                ),
                (
                    "bottom",
                    Point(px, bounds.bottom),
                    (gx, bottom),
                ),
            ])

        # Multiple candidate ports on vertical sides.
        vertical_offsets = [0]

        if bounds.height >= 45:

            offset = max(
                1,
                round(
                    bounds.height
                    / (4 * self.grid_size)
                ),
            )

            vertical_offsets.extend(
                [-offset, offset]
            )

        for offset in vertical_offsets:

            gy = center_y + offset
            py = gy * self.grid_size

            if not bounds.top < py < bounds.bottom:
                continue

            candidates.extend([
                (
                    "left",
                    Point(bounds.left, py),
                    (left, gy),
                ),
                (
                    "right",
                    Point(bounds.right, py),
                    (right, gy),
                ),
            ])

        ports = []

        for side, point, entrance in candidates:

            if self._port_is_clear(
                node_id,
                point,
                entrance,
            ):

                ports.append(
                    RoutingPort(
                        side=side,
                        point=point,
                        entrance=entrance,
                        direction=PORT_DIRECTIONS[side],
                    )
                )

        return ports

    # ========================================================
    # A* cost and heuristic
    # ========================================================

    @staticmethod
    def _manhattan_distance(
        a: tuple[int, int],
        b: tuple[int, int],
    ) -> int:

        return (
            abs(a[0] - b[0])
            + abs(a[1] - b[1])
        )

    def _heuristic(
        self,
        cell: tuple[int, int],
        targets: list[RoutingPort],
    ) -> float:

        return min(
            self._manhattan_distance(
                cell,
                target.entrance,
            )
            for target in targets
        ) * MOVE_COST

    def _movement_cost(
        self,
        current: tuple[int, int],
        next_cell: tuple[int, int],
        previous_direction: int,
        direction: int,
    ) -> int:
        cost = MOVE_COST
        if previous_direction != direction:
            cost += BEND_COST

        axis = 0 if direction in (0, 1) else 1
        segment = self._segment_key(current, next_cell)
        if segment in self.used_segments:
            cost += OVERLAP_COST
        if (1 - axis) in self.used_cells.get(next_cell, set()):
            cost += CROSSING_COST

        clearance = math.ceil(LINE_CLEARANCE / self.grid_size)
        for offset in range(1, clearance):
            for sign in (-1, 1):
                dx, dy = (0, offset * sign) if axis == 0 else (offset * sign, 0)
                nearby = self._segment_key(
                    (current[0] + dx, current[1] + dy),
                    (next_cell[0] + dx, next_cell[1] + dy),
                )
                if nearby in self.used_segments:
                    cost += PARALLEL_COST * (clearance - offset)
        return cost

    def _port_cells(self, port: RoutingPort) -> list[tuple[int, int]]:
        x, y = port.entrance
        dx, dy = DIRECTIONS[port.direction]
        distance = abs(port.point.x - x * self.grid_size) + abs(port.point.y - y * self.grid_size)
        steps = math.ceil(distance / self.grid_size)
        return [(x - dx * i, y - dy * i) for i in range(steps, -1, -1)]

    def _port_cost(self, port: RoutingPort) -> float:
        cells = self._port_cells(port)
        return sum(
            self._movement_cost(a, b, port.direction, port.direction)
            for a, b in zip(cells, cells[1:])
        )

    # ========================================================
    # Multi-source A* search
    # ========================================================

    def _find_path(
        self,
        source_ports: list[RoutingPort],
        target_ports: list[RoutingPort],
    ):

        if not source_ports or not target_ports:
            return None

        queue = []

        counter = itertools.count()

        distances = {}
        parents = {}
        origins = {}

        target_map = defaultdict(list)
        target_costs = {id(port): self._port_cost(port) for port in target_ports}

        for port in target_ports:

            target_map[port.entrance].append(
                port
            )

        for port in source_ports:

            state = (
                port.entrance,
                port.direction,
            )

            initial_cost = self._port_cost(port)

            if initial_cost >= distances.get(
                state,
                math.inf,
            ):
                continue

            distances[state] = initial_cost
            parents[state] = None
            origins[state] = port

            priority = (
                initial_cost
                + self._heuristic(
                    port.entrance,
                    target_ports,
                )
            )

            heapq.heappush(
                queue,
                (
                    priority,
                    next(counter),
                    initial_cost,
                    state,
                ),
            )

        best_cost = math.inf
        best_state = None
        best_target = None

        while queue:

            (
                priority,
                _,
                current_cost,
                state,
            ) = heapq.heappop(queue)

            if priority >= best_cost:
                break

            if current_cost != distances.get(state):
                continue

            current, previous_direction = state

            if current in target_map:

                for target in target_map[current]:

                    final_direction = OPPOSITE[
                        target.direction
                    ]

                    if (
                        previous_direction
                        == target.direction
                    ):
                        continue

                    final_cost = (
                        current_cost
                        + target_costs[id(target)]
                    )

                    if previous_direction != final_direction:

                        final_cost += BEND_COST

                    if final_cost < best_cost:

                        best_cost = final_cost
                        best_state = state
                        best_target = target

            for direction, (dx, dy) in enumerate(
                DIRECTIONS
            ):

                # Avoid reversing direction immediately.
                if direction == OPPOSITE[
                    previous_direction
                ]:
                    continue

                next_cell = (
                    current[0] + dx,
                    current[1] + dy,
                )

                if not self._inside_grid(next_cell):
                    continue

                if next_cell in self.blocked:
                    continue

                new_cost = (
                    current_cost
                    + self._movement_cost(
                        current,
                        next_cell,
                        previous_direction,
                        direction,
                    )
                )

                next_state = (
                    next_cell,
                    direction,
                )

                if new_cost >= distances.get(
                    next_state,
                    math.inf,
                ):
                    continue

                estimated_cost = (
                    new_cost
                    + self._heuristic(
                        next_cell,
                        target_ports,
                    )
                )

                if estimated_cost >= best_cost:
                    continue

                distances[next_state] = new_cost
                parents[next_state] = state
                origins[next_state] = origins[state]

                heapq.heappush(
                    queue,
                    (
                        estimated_cost,
                        next(counter),
                        new_cost,
                        next_state,
                    ),
                )

        if best_state is None:
            return None

        source_port = origins[best_state]

        cells = []

        state = best_state

        while state is not None:

            cells.append(state[0])

            state = parents[state]

        cells.reverse()

        return (
            cells,
            source_port,
            best_target,
            best_cost,
        )

    # ========================================================
    # Path simplification
    # ========================================================

    @staticmethod
    def _simplify_path(
        points: list[Point],
    ) -> list[Point]:

        cleaned = []

        for point in points:

            if cleaned and cleaned[-1] == point:
                continue

            cleaned.append(point)

        if len(cleaned) <= 2:
            return cleaned

        simplified = [cleaned[0]]

        for index in range(1, len(cleaned) - 1):

            previous = simplified[-1]
            current = cleaned[index]
            following = cleaned[index + 1]

            same_x = (
                previous.x
                == current.x
                == following.x
            )

            same_y = (
                previous.y
                == current.y
                == following.y
            )

            if same_x or same_y:
                continue

            simplified.append(current)

        simplified.append(cleaned[-1])

        return simplified

    # ========================================================
    # Register existing routes
    # ========================================================

    def _register_path(
        self,
        cells: list[tuple[int, int]],
    ) -> None:

        for start, end in zip(
            cells,
            cells[1:],
        ):

            segment = self._segment_key(
                start,
                end,
            )

            self.used_segments.add(segment)

            axis = (
                0 if start[1] == end[1] else 1
            )

            self.used_cells[start].add(axis)
            self.used_cells[end].add(axis)

    # ========================================================
    # Edge ordering
    # ========================================================

    def _sort_edges(
        self,
        edges: list[ProjectedEdge],
    ) -> list[ProjectedEdge]:

        def distance(edge):

            source = self.bounds.get(
                edge.source_id
            )

            target = self.bounds.get(
                edge.target_id
            )

            if source is None or target is None:
                return math.inf

            return (
                abs(
                    source.center_x
                    - target.center_x
                )
                + abs(
                    source.center_y
                    - target.center_y
                )
            )

        return sorted(
            edges,
            key=lambda edge: (
                edge.is_external,
                edge.is_indirect,
                distance(edge),
                edge.relationship_type,
                edge.source_id,
                edge.target_id,
            ),
        )

    # ========================================================
    # Route one edge
    # ========================================================

    def _route_edge(
        self,
        edge: ProjectedEdge,
    ) -> RoutedEdge | None:

        if (
            edge.source_id not in self.bounds
            or edge.target_id not in self.bounds
        ):
            return None

        source_ports = self._get_ports(
            edge.source_id
        )

        target_ports = self._get_ports(
            edge.target_id
        )

        path = self._find_path(
            source_ports,
            target_ports,
        )

        if path is None:
            return None

        (
            cells,
            source_port,
            target_port,
            cost,
        ) = path

        points = [
            source_port.point,
            *[
                self._to_point(cell)
                for cell in cells
            ],
            target_port.point,
        ]

        points = self._simplify_path(points)

        if len(points) < 2:
            return None

        route = RoutedEdge(
            edge=edge,
            points=points,
            cost=cost,
            source_port=source_port.side,
            target_port=target_port.side,
        )

        self._register_path(cells)
        self._register_path(self._port_cells(source_port))
        self._register_path(self._port_cells(target_port))

        return route

    # ========================================================
    # Route all edges in one scope
    # ========================================================

    def route(
        self,
        layout: LayoutResult,
        projection: ProjectionResult,
    ) -> RoutingResult:

        if layout.scope_id != projection.scope_id:

            raise ValueError(
                "Layout and projection scopes do not match"
            )

        result = RoutingResult(
            scope_id=layout.scope_id
        )

        self._place_references(
            layout,
            projection,
            result,
        )

        self._initialize_grid(
            layout,
            result,
        )

        ordered_edges = self._sort_edges(
            projection.edges
        )

        for edge in ordered_edges:

            route = self._route_edge(edge)

            if route is None:

                result.unrouted_edges.append(edge)

                result.warnings.append(
                    f"Unable to route: "
                    f"{edge.source_id} -> "
                    f"{edge.target_id} "
                    f"({edge.relationship_type})"
                )

                continue

            result.routes.append(route)

        self.validate(
            layout,
            projection,
            result,
        )

        return result

    # ========================================================
    # Route all hierarchy scopes
    # ========================================================

    def route_all(
        self,
        layouts: dict[str, LayoutResult],
        projections: dict[str, ProjectionResult],
    ) -> dict[str, RoutingResult]:

        if set(layouts) != set(projections):

            raise ValueError(
                "Layout and projection scope sets differ"
            )

        return {
            scope_id: self.route(
                layout,
                projections[scope_id],
            )
            for scope_id, layout in layouts.items()
        }

    # ========================================================
    # Routing validation
    # ========================================================

    def validate(
        self,
        layout: LayoutResult,
        projection: ProjectionResult,
        result: RoutingResult,
    ) -> None:

        expected_ids = {
            edge.id
            for edge in projection.edges
        }

        routed_ids = {
            route.id
            for route in result.routes
        }

        unrouted_ids = {
            edge.id
            for edge in result.unrouted_edges
        }

        if routed_ids & unrouted_ids:

            raise ValueError(
                "Edge marked as both routed and unrouted"
            )

        if routed_ids | unrouted_ids != expected_ids:

            raise ValueError(
                "Missing or unexpected routed edges"
            )

        if len(result.routes) != len(routed_ids):

            raise ValueError(
                "Duplicate routed edges"
            )

        bounds = {
            node_id: node.bounds
            for node_id, node in layout.nodes.items()
        }

        bounds.update(
            result.reference_bounds
        )

        canvas = Rectangle(
            x=0,
            y=0,
            width=layout.width,
            height=layout.height,
        )

        for reference_id, reference in (
            result.reference_bounds.items()
        ):

            if not canvas.contains(reference):

                raise ValueError(
                    f"Reference outside canvas: "
                    f"{reference_id}"
                )

            for node_id, node_bounds in bounds.items():

                if reference_id == node_id:
                    continue

                if reference.intersects(node_bounds):

                    raise ValueError(
                        f"Overlapping reference: "
                        f"{reference_id} and {node_id}"
                    )

        for route in result.routes:

            if len(route.points) < 2:

                raise ValueError(
                    f"Invalid route: {route.id}"
                )

            for point in route.points:

                if not (
                    0 <= point.x <= layout.width
                    and 0 <= point.y <= layout.height
                ):

                    raise ValueError(
                        f"Route outside canvas: "
                        f"{route.id}"
                    )

            for start, end in zip(
                route.points,
                route.points[1:],
            ):

                if (
                    start.x != end.x
                    and start.y != end.y
                ):

                    raise ValueError(
                        f"Non-orthogonal segment: "
                        f"{route.id}"
                    )

                for node_id, rectangle in bounds.items():

                    if node_id in {
                        route.edge.source_id,
                        route.edge.target_id,
                    }:
                        continue

                    if self._segment_intersects_rectangle(
                        start,
                        end,
                        rectangle,
                    ):

                        raise ValueError(
                            f"Route {route.id} "
                            f"intersects node {node_id}"
                        )