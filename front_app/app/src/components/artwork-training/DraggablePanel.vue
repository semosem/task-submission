<template>
    <aside class="draggable-panel" :style="dragStyle">
        <div
            class="draggable-panel-handle"
            @mousedown="startDrag"
            @dblclick="resetPosition"
        >
            <slot name="header"></slot>
        </div>
        <slot></slot>
    </aside>
</template>

<script>
export default {
    name: 'draggablepanel',
    data: () => ({
        offset: { x: 0, y: 0 },
        dragStart: null,
    }),
    computed: {
        dragStyle: function () {
            return {
                transform: 'translate(' + this.offset.x + 'px, ' + this.offset.y + 'px)',
            };
        },
    },
    methods: {
        startDrag: function (event) {
            if (event.button !== 0) return;
            event.preventDefault();

            this.dragStart = {
                startX: event.clientX,
                startY: event.clientY,
                offsetX: this.offset.x,
                offsetY: this.offset.y,
            };
            window.addEventListener('mousemove', this.updateDrag);
            window.addEventListener('mouseup', this.stopDrag);
        },
        updateDrag: function (event) {
            if (!this.dragStart) return;

            this.offset = {
                x: this.dragStart.offsetX + event.clientX - this.dragStart.startX,
                y: this.dragStart.offsetY + event.clientY - this.dragStart.startY,
            };
        },
        stopDrag: function () {
            this.dragStart = null;
            window.removeEventListener('mousemove', this.updateDrag);
            window.removeEventListener('mouseup', this.stopDrag);
        },
        resetPosition: function () {
            this.offset = { x: 0, y: 0 };
        },
    },
    beforeDestroy() {
        this.stopDrag();
    },
};
</script>

<style>
.draggable-panel {
    background: rgba(28, 27, 31, 0.95);
    border: 1px solid rgba(141, 161, 168, 0.28);
    border-radius: 8px;
    box-shadow: 0 18px 42px rgba(0, 0, 0, 0.22);
    color: #dce7e8;
    position: absolute;
    top: 50px;
    z-index: 6;
}

.draggable-panel-handle {
    cursor: grab;
    user-select: none;
}

.draggable-panel-handle:active {
    cursor: grabbing;
}
</style>
