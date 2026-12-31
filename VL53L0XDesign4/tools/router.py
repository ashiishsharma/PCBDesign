"""
A Lee-style maze router for a single copper layer.

Single-sided routing is a planarity problem: two nets that need to swap order
between two pin columns cannot both get through, and hand-planning it turns
into whack-a-mole. This routes on a uniform grid instead, net by net, and
reports honestly which connections it could not close so they can be turned
into wire links.

Everything is in millimetres. The grid is fine enough (default 0.25 mm) that
paths land on sane coordinates, and turn-penalised BFS keeps them tidy
rather than staircased.
"""

import heapq
from collections import namedtuple

Obstacle = namedtuple("Obstacle", "kind data net clearance")

# direction indices: 0 = +x, 1 = -x, 2 = +y, 3 = -y
DIRS = ((1, 0), (-1, 0), (0, 1), (0, -1))
TURN_COST = 6          # in grid steps; biases toward long straight runs


def _seg_point_dist2(ax, ay, bx, by, px, py):
    dx, dy = bx - ax, by - ay
    if dx == 0 and dy == 0:
        return (px - ax) ** 2 + (py - ay) ** 2
    t = ((px - ax) * dx + (py - ay) * dy) / (dx * dx + dy * dy)
    t = max(0.0, min(1.0, t))
    cx, cy = ax + t * dx, ay + t * dy
    return (px - cx) ** 2 + (py - cy) ** 2


class Router:
    def __init__(self, width, height, pitch=0.25, edge_clearance=0.5):
        self.pitch = pitch
        self.nx = int(round(width / pitch)) + 1
        self.ny = int(round(height / pitch)) + 1
        self.width, self.height = width, height
        self.edge_clearance = edge_clearance
        self.obstacles = []

    # -- geometry registration -------------------------------------------
    def add_pad(self, x, y, radius, net, clearance):
        """Circular/oval keep-out around a pad. `radius` is the half-extent."""
        self.obstacles.append(Obstacle("circle", (x, y, radius), net,
                                       clearance))

    def add_rect(self, x0, y0, x1, y1, net, clearance):
        self.obstacles.append(Obstacle("rect", (x0, y0, x1, y1), net,
                                       clearance))

    def add_track(self, x0, y0, x1, y1, half_width, net, clearance):
        self.obstacles.append(Obstacle("seg", (x0, y0, x1, y1, half_width),
                                       net, clearance))

    # -- grid ------------------------------------------------------------
    def _blocked_mask(self, net, half_width):
        """Cells this net's centreline may not occupy."""
        blocked = bytearray(self.nx * self.ny)
        p = self.pitch

        def mark_disc(cx, cy, r):
            i0 = max(0, int((cx - r) / p))
            i1 = min(self.nx - 1, int((cx + r) / p) + 1)
            j0 = max(0, int((cy - r) / p))
            j1 = min(self.ny - 1, int((cy + r) / p) + 1)
            r2 = r * r
            for j in range(j0, j1 + 1):
                dy = j * p - cy
                row = j * self.nx
                for i in range(i0, i1 + 1):
                    dx = i * p - cx
                    if dx * dx + dy * dy <= r2:
                        blocked[row + i] = 1

        for ob in self.obstacles:
            if ob.net is not None and ob.net == net:
                continue
            grow = ob.clearance + half_width
            if ob.kind == "circle":
                cx, cy, r = ob.data
                mark_disc(cx, cy, r + grow)
            elif ob.kind == "rect":
                x0, y0, x1, y1 = ob.data
                i0 = max(0, int((x0 - grow) / p))
                i1 = min(self.nx - 1, int((x1 + grow) / p) + 1)
                j0 = max(0, int((y0 - grow) / p))
                j1 = min(self.ny - 1, int((y1 + grow) / p) + 1)
                for j in range(j0, j1 + 1):
                    row = j * self.nx
                    for i in range(i0, i1 + 1):
                        blocked[row + i] = 1
            else:
                x0, y0, x1, y1, hw = ob.data
                r = hw + grow
                lo_x, hi_x = min(x0, x1) - r, max(x0, x1) + r
                lo_y, hi_y = min(y0, y1) - r, max(y0, y1) + r
                i0 = max(0, int(lo_x / p))
                i1 = min(self.nx - 1, int(hi_x / p) + 1)
                j0 = max(0, int(lo_y / p))
                j1 = min(self.ny - 1, int(hi_y / p) + 1)
                r2 = r * r
                for j in range(j0, j1 + 1):
                    py = j * p
                    row = j * self.nx
                    for i in range(i0, i1 + 1):
                        if _seg_point_dist2(x0, y0, x1, y1, i * p, py) <= r2:
                            blocked[row + i] = 1

        # board edge
        margin = self.edge_clearance + half_width
        mi = int(margin / p) + 1
        for j in range(self.ny):
            row = j * self.nx
            near_edge = j < mi or j >= self.ny - mi
            for i in range(self.nx):
                if near_edge or i < mi or i >= self.nx - mi:
                    blocked[row + i] = 1
        return blocked

    def _snap(self, x, y):
        return (max(0, min(self.nx - 1, int(round(x / self.pitch)))),
                max(0, min(self.ny - 1, int(round(y / self.pitch)))))

    # -- routing ---------------------------------------------------------
    def route(self, net, half_width, points, seed=None):
        """
        Connect `points` (list of (x, y) pad centres) for `net`.

        `seed` is a set of grid cells already carrying this net from an
        earlier pass, so a second pass at a different trace width can tap
        into geometry the first pass laid down.

        Returns (polylines, unrouted, cells). Each polyline is a list of
        (x, y) in mm. `unrouted` lists pads it could not reach, which the
        caller must bridge with a wire link.
        """
        blocked = self._blocked_mask(net, half_width)
        nodes = [self._snap(x, y) for x, y in points]

        # Pad centres are always enterable even if their own keep-out
        # overlaps something; the DRC pass verifies the real geometry.
        for gx, gy in nodes:
            blocked[gy * self.nx + gx] = 0

        if seed:
            connected = set(seed)
            targets = list(nodes)
        else:
            connected = {nodes[0]}
            targets = nodes[1:]
        polylines = []
        unrouted = []

        for target in targets:
            if target in connected:
                continue
            path = self._bfs(blocked, connected, target)
            if path is None:
                unrouted.append(target)
                continue
            poly = self._simplify(path)
            polylines.append(poly)
            for i in range(len(poly) - 1):
                x0, y0 = poly[i]
                x1, y1 = poly[i + 1]
                self._mark_path(blocked, x0, y0, x1, y1)
            connected.update(path)

        return ([[(x * self.pitch, y * self.pitch) for x, y in poly]
                 for poly in polylines],
                [(x * self.pitch, y * self.pitch) for x, y in unrouted],
                connected)

    def _mark_path(self, blocked, x0, y0, x1, y1):
        """Own traces become free space for the rest of this net."""
        dx = (x1 > x0) - (x1 < x0)
        dy = (y1 > y0) - (y1 < y0)
        x, y = x0, y0
        while True:
            blocked[y * self.nx + x] = 0
            if (x, y) == (x1, y1):
                break
            x += dx
            y += dy

    def _bfs(self, blocked, sources, target):
        """Turn-penalised Dijkstra from every already-connected cell."""
        nx_, ny_ = self.nx, self.ny
        tx, ty = target
        INF = float("inf")
        best = {}
        pq = []
        for sx, sy in sources:
            for d in range(4):
                key = (sx, sy, d)
                best[key] = 0
                heapq.heappush(pq, (0, sx, sy, d))
        came = {}

        while pq:
            cost, x, y, d = heapq.heappop(pq)
            if best.get((x, y, d), INF) < cost:
                continue
            if (x, y) == (tx, ty):
                path = [(x, y)]
                key = (x, y, d)
                while key in came:
                    key = came[key]
                    if (key[0], key[1]) != path[-1]:
                        path.append((key[0], key[1]))
                path.reverse()
                return path
            for nd, (ddx, ddy) in enumerate(DIRS):
                mx, my = x + ddx, y + ddy
                if not (0 <= mx < nx_ and 0 <= my < ny_):
                    continue
                if blocked[my * nx_ + mx] and (mx, my) != (tx, ty):
                    continue
                ncost = cost + 1 + (TURN_COST if nd != d else 0)
                key = (mx, my, nd)
                if ncost < best.get(key, INF):
                    best[key] = ncost
                    came[key] = (x, y, d)
                    heapq.heappush(pq, (ncost, mx, my, nd))
        return None

    @staticmethod
    def _simplify(path):
        if len(path) < 3:
            return list(path)
        out = [path[0]]
        for i in range(1, len(path) - 1):
            # compare unit steps either side of this cell, not the delta back
            # to the last kept corner - that never matches on a straight run
            ax, ay = path[i - 1]
            bx, by = path[i]
            cx, cy = path[i + 1]
            if (bx - ax, by - ay) != (cx - bx, cy - by):
                out.append((bx, by))
        out.append(path[-1])
        return out
