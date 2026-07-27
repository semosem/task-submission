const DEFAULT_ARTWORK_BOUNDS = { x: 0.08, y: 0.08, width: 0.84, height: 0.84 };

export function defaultVerificationSurfaces(translate) {
    return buildArtworkAreaSurface(DEFAULT_ARTWORK_BOUNDS, translate);
}

export function detectVerificationSurfaces(canvas, translate) {
    return buildArtworkAreaSurface(detectArtworkBounds(canvas), translate);
}

function buildArtworkAreaSurface(bounds, translate) {
    return [{
        name: translate('artwork-training.surfaces.artwork-area'),
        role: 'other',
        bounds,
    }];
}

function detectArtworkBounds(canvas) {
    try {
        let { data } = canvas.getContext('2d').getImageData(0, 0, canvas.width, canvas.height);
        let bounds = findContentBounds(data, canvas.width, canvas.height);
        if (bounds && isUsefulBounds(bounds)) {
            return bounds;
        }
    } catch (error) {
        console.warn('Artwork detection fell back to default bounds:', error);
    }
    return DEFAULT_ARTWORK_BOUNDS;
}

function findContentBounds(data, width, height) {
    let edges = { minX: width, minY: height, maxX: 0, maxY: 0 };
    let found = false;

    for (let y = 0; y < height; y += 4) {
        for (let x = 0; x < width; x += 4) {
            let index = (y * width + x) * 4;
            let visible = data[index + 3] > 0;
            let nonWhite = data[index] < 245 || data[index + 1] < 245 || data[index + 2] < 245;
            if (!visible || !nonWhite) continue;

            found = true;
            edges.minX = Math.min(edges.minX, x);
            edges.minY = Math.min(edges.minY, y);
            edges.maxX = Math.max(edges.maxX, x);
            edges.maxY = Math.max(edges.maxY, y);
        }
    }
    if (!found) return null;

    let padding = 12;
    let left = Math.max(0, edges.minX - padding);
    let top = Math.max(0, edges.minY - padding);
    let right = Math.min(width, edges.maxX + padding);
    let bottom = Math.min(height, edges.maxY + padding);
    return {
        x: left / width,
        y: top / height,
        width: (right - left) / width,
        height: (bottom - top) / height,
    };
}

function isUsefulBounds(bounds) {
    return bounds.width >= 0.2 &&
        bounds.height >= 0.2 &&
        (bounds.width <= 0.96 || bounds.height <= 0.96);
}
