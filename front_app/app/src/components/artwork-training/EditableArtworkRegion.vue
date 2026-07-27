<template>
    <div
        class="editable-artwork-region"
        :class="{ active, editable, muted, 'mask-region': variant === 'mask' }"
        :style="regionStyle"
        @mousedown="startMove"
        @click.stop="$emit('select', region.id)"
    >
        <span v-if="region.name" class="region-label">{{ region.name }}</span>
        <template v-if="active && editable">
            <button
                v-for="direction in resizeDirections"
                :key="direction"
                type="button"
                class="resize-handle"
                :class="'resize-' + direction"
                @mousedown.stop="startResize(direction, $event)"
            ></button>
        </template>
    </div>
</template>

<script>
import {
    clamp,
    moveBounds,
    resizeBounds,
    UNIT_BOUNDS,
} from '@/utils/artworkGeometry.mjs';

export default {
    name: 'editableartworkregion',
    props: {
        region: { type: Object, required: true },
        active: { type: Boolean, default: false },
        editable: { type: Boolean, default: false },
        muted: { type: Boolean, default: false },
        variant: { type: String, default: 'target' },
        constraintBounds: { type: Object, required: false },
    },
    data: () => ({
        interaction: null,
        localBounds: null,
        resizeDirections: ['nw', 'n', 'ne', 'e', 'se', 's', 'sw', 'w'],
    }),
    computed: {
        displayedBounds: function () {
            return this.localBounds || this.region.bounds;
        },
        regionStyle: function () {
            let bounds = this.displayedBounds;
            return {
                left: (bounds.x * 100) + '%',
                top: (bounds.y * 100) + '%',
                width: (bounds.width * 100) + '%',
                height: (bounds.height * 100) + '%',
            };
        },
    },
    beforeDestroy() {
        this.stopInteraction();
    },
    methods: {
        startMove: function (event) {
            this.$emit('select', this.region.id);
            if (!this.editable || event.button !== 0) return;

            event.preventDefault();
            event.stopPropagation();
            this.startInteraction('move', null, event);
        },
        startResize: function (direction, event) {
            if (!this.editable || event.button !== 0) return;

            event.preventDefault();
            this.$emit('select', this.region.id);
            this.startInteraction('resize', direction, event);
        },
        startInteraction: function (type, direction, event) {
            this.interaction = {
                type,
                direction,
                start: this.getPointer(event),
                bounds: Object.assign({}, this.region.bounds),
            };
            this.localBounds = Object.assign({}, this.region.bounds);
            window.addEventListener('mousemove', this.updateInteraction);
            window.addEventListener('mouseup', this.stopInteraction);
        },
        updateInteraction: function (event) {
            if (!this.interaction) return;

            let pointer = this.getPointer(event);
            let delta = {
                x: pointer.x - this.interaction.start.x,
                y: pointer.y - this.interaction.start.y,
            };
            let bounds = this.interaction.type === 'move'
                ? this.moveBounds(this.interaction.bounds, delta)
                : this.resizeBounds(this.interaction.bounds, delta, this.interaction.direction);

            this.localBounds = bounds;
            this.$emit('bounds-change', { id: this.region.id, bounds });
        },
        stopInteraction: function () {
            this.interaction = null;
            this.localBounds = null;
            window.removeEventListener('mousemove', this.updateInteraction);
            window.removeEventListener('mouseup', this.stopInteraction);
        },
        getPointer: function (event) {
            let container = this.$el.parentElement.getBoundingClientRect();
            return {
                x: clamp((event.clientX - container.left) / container.width, 0, 1),
                y: clamp((event.clientY - container.top) / container.height, 0, 1),
            };
        },
        moveBounds: function (bounds, delta) {
            return moveBounds(bounds, delta, this.getConstraintBounds());
        },
        resizeBounds: function (bounds, delta, direction) {
            return resizeBounds(bounds, delta, direction, this.getConstraintBounds());
        },
        getConstraintBounds: function () {
            return this.constraintBounds || UNIT_BOUNDS;
        },
    },
};
</script>

<style scoped>
.editable-artwork-region {
    background: rgba(0, 51, 153, 0.08);
    border: 2px solid var(--artwork-primary, #003399);
    box-shadow: 0 0 0 1px rgba(255, 255, 255, 0.62);
    box-sizing: border-box;
    cursor: pointer;
    position: absolute;
}

.editable-artwork-region.active {
    background: rgba(0, 102, 255, 0.12);
    border-color: var(--artwork-tertiary, #0066ff);
    box-shadow: 0 0 0 2px rgba(255, 255, 255, 0.88);
}

.editable-artwork-region.active.editable {
    cursor: move;
}

.editable-artwork-region.muted {
    opacity: 0.28;
}

.editable-artwork-region.mask-region {
    background: rgba(207, 80, 52, 0.32);
    border: 2px solid #cf5034;
    box-shadow: 0 0 0 1px rgba(255, 255, 255, 0.78);
}

.editable-artwork-region.mask-region.active {
    background: rgba(207, 80, 52, 0.4);
    border-color: #f26d4d;
    box-shadow: 0 0 0 2px rgba(255, 255, 255, 0.92), 0 8px 20px rgba(120, 38, 23, 0.28);
}

.editable-artwork-region.mask-region .region-label {
    background: #cf5034;
}

.editable-artwork-region.mask-region .resize-handle {
    border-color: #cf5034;
}

.region-label {
    background: var(--artwork-primary, #003399);
    border-radius: 3px 3px 0 0;
    color: #fff;
    font-size: 11px;
    left: -1px;
    padding: 3px 7px;
    position: absolute;
    top: -24px;
    white-space: nowrap;
}

.editable-artwork-region.active .region-label {
    background: var(--artwork-tertiary, #0066ff);
}

.editable-artwork-region.mask-region.active .region-label {
    background: #cf5034;
}

.resize-handle {
    background: #fff;
    border: 2px solid var(--artwork-tertiary, #0066ff);
    height: 10px;
    margin: 0;
    padding: 0;
    position: absolute;
    width: 10px;
    z-index: 2;
}

.resize-nw,
.resize-ne,
.resize-se,
.resize-sw {
    border-radius: 2px;
}

.resize-nw {
    cursor: nwse-resize;
    left: -6px;
    top: -6px;
}

.resize-n {
    cursor: ns-resize;
    left: calc(50% - 5px);
    top: -6px;
}

.resize-ne {
    cursor: nesw-resize;
    right: -6px;
    top: -6px;
}

.resize-e {
    cursor: ew-resize;
    right: -6px;
    top: calc(50% - 5px);
}

.resize-se {
    bottom: -6px;
    cursor: nwse-resize;
    right: -6px;
}

.resize-s {
    bottom: -6px;
    cursor: ns-resize;
    left: calc(50% - 5px);
}

.resize-sw {
    bottom: -6px;
    cursor: nesw-resize;
    left: -6px;
}

.resize-w {
    cursor: ew-resize;
    left: -6px;
    top: calc(50% - 5px);
}
</style>
