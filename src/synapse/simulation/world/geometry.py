"""Continuous disc motion against rectangular cover and a stationary disc."""

from math import cos, hypot, sin, sqrt

type Point = tuple[float, float]
type Box = tuple[float, float, float, float]
type Hit = tuple[float, float, float]
EPS = 1e-9


def unit(angle: float) -> Point:
    return cos(angle), sin(angle)


def clear(p: Point, radius: float, walls: tuple[Box, ...]) -> bool:
    x, y = p
    return all(
        hypot(max(a - x, 0, x - c), max(b - y, 0, y - d)) >= radius - EPS for a, b, c, d in walls
    )


def ray(p: Point, d: Point, walls: tuple[Box, ...], limit: float) -> float:
    """Closed slab intersection. Direction has unit length."""
    x, y = p
    dx, dy = d
    for a, b, c, e in walls:
        near, far = 0.0, limit
        if abs(dx) < EPS:
            if not a <= x <= c:
                continue
        else:
            t, u = (a - x) / dx, (c - x) / dx
            near = max(near, min(t, u))
            far = min(far, max(t, u))
        if near > far:
            continue
        if abs(dy) < EPS:
            if not b <= y <= e:
                continue
        else:
            t, u = (b - y) / dy, (e - y) / dy
            near = max(near, min(t, u))
            far = min(far, max(t, u))
        if near <= far:
            limit = near
    return limit


def circle_hit(p: Point, v: Point, q: Point, r: float) -> Hit | None:
    x, y = p[0] - q[0], p[1] - q[1]
    dx, dy = v
    a = dx * dx + dy * dy
    b = x * dx + y * dy
    det = b * b - a * (x * x + y * y - r * r)
    if a < EPS**2 or b >= 0 or det <= 0:
        return None
    t = (-b - sqrt(det)) / a
    if -EPS <= t <= 1:
        return max(0.0, t), (x + t * dx) / r, (y + t * dy) / r
    return None


def first(p: Point, v: Point, r: float, walls: tuple[Box, ...], other: Point | None) -> Hit | None:
    x, y = p
    dx, dy = v
    best = None
    for a, b, c, e in walls:
        if (
            min(x, x + dx) > c + r
            or max(x, x + dx) < a - r
            or min(y, y + dy) > e + r
            or max(y, y + dy) < b - r
        ):
            continue
        hits: list[Hit] = []
        if abs(dx) > EPS:
            t = ((a - r if dx > 0 else c + r) - x) / dx
            if -EPS <= t <= 1 and b <= y + t * dy <= e:
                hits.append((max(t, 0.0), -1.0 if dx > 0 else 1.0, 0.0))
        if abs(dy) > EPS:
            t = ((b - r if dy > 0 else e + r) - y) / dy
            if -EPS <= t <= 1 and a <= x + t * dx <= c:
                hits.append((max(t, 0.0), 0.0, -1.0 if dy > 0 else 1.0))
        for corner in ((a, b), (a, e), (c, b), (c, e)):
            hit = circle_hit(p, v, corner, r)
            if hit:
                hits.append(hit)
        for candidate in hits:
            if best is None or candidate[0] < best[0]:
                best = candidate
    if other is not None:
        hit = circle_hit(p, v, other, 2 * r)
        if hit and (best is None or hit[0] < best[0]):
            best = hit
    return best


def sweep(
    p: Point,
    velocity: Point,
    dt: float,
    r: float,
    walls: tuple[Box, ...],
    other: Point | None = None,
) -> tuple[Point, Point, bool]:
    """Stable order is wall order, x face, y face, corners, then sentry."""
    x, y = p
    vx, vy = velocity
    collided = False
    for _ in range(6):
        dx, dy = vx * dt, vy * dt
        hit = first((x, y), (dx, dy), r, walls, other)
        if not hit:
            return (x + dx, y + dy), (vx, vy), collided
        collided = True
        t, nx, ny = hit
        x += dx * t
        y += dy * t
        normal = vx * nx + vy * ny
        vx -= normal * nx
        vy -= normal * ny
        dt *= 1 - t
        if hypot(vx, vy) * dt < EPS:
            break
    return (x, y), (0.0, 0.0), collided
