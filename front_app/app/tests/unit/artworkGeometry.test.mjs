import assert from 'node:assert/strict';
import test from 'node:test';

import {
    boundsToPercentStyle,
    calculateFitScale,
    constrainBounds,
    createBounds,
    moveBounds,
    normalizePointerPosition,
    normalizeBounds,
    resizeBounds,
} from '../../src/utils/artworkGeometry.mjs';

function assertBoundsApproximately(actual, expected) {
    for (let key of ['x', 'y', 'width', 'height']) {
        assert.ok(
            Math.abs(actual[key] - expected[key]) < Number.EPSILON * 4,
            `${key} expected ${expected[key]}, received ${actual[key]}`
        );
    }
}

test('normalizeBounds keeps a region inside the normalized artwork area', () => {
    let bounds = normalizeBounds({ x: 1.2, y: -0.2, width: 0, height: 4 });

    assert.deepEqual(bounds, {
        x: 0.98,
        y: 0,
        width: 0.02,
        height: 1,
    });
});

test('normalizePointerPosition converts and clamps viewport coordinates', () => {
    let rect = { left: 100, top: 50, width: 400, height: 200 };

    assert.deepEqual(
        normalizePointerPosition({ x: 300, y: 150 }, rect),
        { x: 0.5, y: 0.5 }
    );
    assert.deepEqual(
        normalizePointerPosition({ x: 50, y: 300 }, rect),
        { x: 0, y: 1 }
    );
});

test('createBounds and percentage styles are independent of drawing direction', () => {
    let bounds = createBounds({ x: 0.8, y: 0.7 }, { x: 0.2, y: 0.1 });

    assertBoundsApproximately(bounds, {
        x: 0.2,
        y: 0.1,
        width: 0.6,
        height: 0.6,
    });
    assert.deepEqual(boundsToPercentStyle({
        x: 0.2,
        y: 0.1,
        width: 0.3,
        height: 0.4,
    }), {
        left: '20%',
        top: '10%',
        width: '30%',
        height: '40%',
    });
});

test('calculateFitScale fits a PDF viewport and applies zoom', () => {
    let viewport = { width: 1000, height: 500 };

    assert.equal(
        calculateFitScale(viewport, { width: 500, height: 500 }, 1.5),
        0.75
    );
    assert.equal(
        calculateFitScale(viewport, { width: 10, height: 10 }, 1),
        0.2
    );
});

test('constrainBounds clips a mask to its verification surface', () => {
    let mask = { x: 0.1, y: 0.3, width: 0.5, height: 0.6 };
    let surface = { x: 0.2, y: 0.2, width: 0.3, height: 0.4 };

    assertBoundsApproximately(constrainBounds(mask, surface), {
        x: 0.2,
        y: 0.3,
        width: 0.3,
        height: 0.3,
    });
});

test('constrainBounds returns an empty intersection for separate regions', () => {
    let mask = { x: 0, y: 0, width: 0.1, height: 0.1 };
    let surface = { x: 0.5, y: 0.5, width: 0.2, height: 0.2 };
    let constrained = constrainBounds(mask, surface);

    assert.equal(constrained.width, 0);
    assert.equal(constrained.height, 0);
});

test('moveBounds keeps size and clamps movement to the constraint', () => {
    let bounds = { x: 0.3, y: 0.3, width: 0.2, height: 0.2 };
    let constraint = { x: 0.2, y: 0.2, width: 0.6, height: 0.6 };

    assertBoundsApproximately(moveBounds(bounds, { x: 1, y: -1 }, constraint), {
        x: 0.6,
        y: 0.2,
        width: 0.2,
        height: 0.2,
    });
});

test('resizeBounds enforces minimum size and constraint edges', () => {
    let bounds = { x: 0.2, y: 0.2, width: 0.3, height: 0.3 };

    assertBoundsApproximately(resizeBounds(bounds, { x: 1, y: 1 }, 'se'), {
        x: 0.2,
        y: 0.2,
        width: 0.8,
        height: 0.8,
    });

    assertBoundsApproximately(resizeBounds(bounds, { x: 1, y: 1 }, 'nw'), {
        x: 0.48,
        y: 0.48,
        width: 0.02,
        height: 0.02,
    });
});
