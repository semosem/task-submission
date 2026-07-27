export const MINIMUM_REGION_SIZE = 0.02;
export const UNIT_BOUNDS = Object.freeze({ x: 0, y: 0, width: 1, height: 1 });

export function clamp(value, minimum, maximum) {
    return Math.max(minimum, Math.min(maximum, value));
}

export function normalizePointerPosition(point, rect) {
    let x = clamp(point.x - rect.left, 0, rect.width);
    let y = clamp(point.y - rect.top, 0, rect.height);

    return {
        x: x / rect.width,
        y: y / rect.height,
    };
}

export function createBounds(from, to) {
    return {
        x: Math.min(from.x, to.x),
        y: Math.min(from.y, to.y),
        width: Math.abs(to.x - from.x),
        height: Math.abs(to.y - from.y),
    };
}

export function boundsToPercentStyle(bounds) {
    return {
        left: (bounds.x * 100) + '%',
        top: (bounds.y * 100) + '%',
        width: (bounds.width * 100) + '%',
        height: (bounds.height * 100) + '%',
    };
}

export function calculateFitScale(viewport, contentSize, zoom) {
    let fitScale = Math.min(
        contentSize.width / viewport.width,
        contentSize.height / viewport.height
    );
    return Math.max(0.2, fitScale * zoom);
}

export function constrainBounds(bounds, container = UNIT_BOUNDS) {
    let left = Math.max(container.x, bounds.x);
    let top = Math.max(container.y, bounds.y);
    let right = Math.min(container.x + container.width, bounds.x + bounds.width);
    let bottom = Math.min(container.y + container.height, bounds.y + bounds.height);

    return {
        x: left,
        y: top,
        width: Math.max(0, right - left),
        height: Math.max(0, bottom - top),
    };
}

export function normalizeBounds(bounds, minimumSize = MINIMUM_REGION_SIZE) {
    let x = clamp(bounds.x, 0, 1 - minimumSize);
    let y = clamp(bounds.y, 0, 1 - minimumSize);

    return {
        x,
        y,
        width: clamp(bounds.width, minimumSize, 1 - x),
        height: clamp(bounds.height, minimumSize, 1 - y),
    };
}

export function moveBounds(bounds, delta, constraint = UNIT_BOUNDS) {
    return {
        x: clamp(bounds.x + delta.x, constraint.x, constraint.x + constraint.width - bounds.width),
        y: clamp(bounds.y + delta.y, constraint.y, constraint.y + constraint.height - bounds.height),
        width: bounds.width,
        height: bounds.height,
    };
}

export function resizeBounds(
    bounds,
    delta,
    direction,
    constraint = UNIT_BOUNDS,
    minimumSize = MINIMUM_REGION_SIZE
) {
    let left = bounds.x;
    let top = bounds.y;
    let right = bounds.x + bounds.width;
    let bottom = bounds.y + bounds.height;

    if (direction.includes('w')) {
        left = clamp(left + delta.x, constraint.x, right - minimumSize);
    }
    if (direction.includes('e')) {
        right = clamp(right + delta.x, left + minimumSize, constraint.x + constraint.width);
    }
    if (direction.includes('n')) {
        top = clamp(top + delta.y, constraint.y, bottom - minimumSize);
    }
    if (direction.includes('s')) {
        bottom = clamp(bottom + delta.y, top + minimumSize, constraint.y + constraint.height);
    }

    return {
        x: left,
        y: top,
        width: right - left,
        height: bottom - top,
    };
}
