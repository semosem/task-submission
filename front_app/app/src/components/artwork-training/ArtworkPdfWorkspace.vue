<template>
    <div class="workspace-root" :class="{ 'has-floating-toolbar': previewReady }">
        <draggable-panel v-if="previewReady" class="toolbar-dock">
            <template v-slot:header>
                <div class="toolbar-drag-handle">
                    <v-icon>open_with</v-icon>
                </div>
            </template>
            <div class="editor-toolbar">
                <div class="tool-toggle">
                    <v-btn
                        icon
                        flat
                        :class="{ active: tool === 'target' }"
                        :disabled="!previewReady"
                        @click="$emit('tool-change', 'target')"
                    >
                        <v-icon>crop_free</v-icon>
                        <span class="tool-label">{{ $t('artwork-training.tools.target') }}</span>
                    </v-btn>
                    <v-btn
                        icon
                        flat
                        :class="{ active: tool === 'mask' }"
                        :disabled="!selectedTarget"
                        @click="$emit('tool-change', 'mask')"
                    >
                        <v-icon>texture</v-icon>
                        <span class="tool-label">{{ $t('artwork-training.tools.mask') }}</span>
                    </v-btn>
                    <v-btn
                        icon
                        flat
                        :class="{ active: tool === 'pan' }"
                        :disabled="!previewReady"
                        @click="$emit('tool-change', 'pan')"
                    >
                        <v-icon>pan_tool</v-icon>
                        <span class="tool-label">{{ $t('artwork-training.tools.pan') }}</span>
                    </v-btn>
                </div>
                <div class="toolbar-actions">
                    <v-btn
                        icon
                        flat
                        color="secondary"
                        :disabled="!previewReady || rendering"
                        @click="$emit('detect')"
                    >
                        <v-icon>auto_fix_high</v-icon>
                        <span class="tool-label">{{ $t('artwork-training.actions.detect') }}</span>
                    </v-btn>
                    <div class="zoom-controls">
                        <v-btn icon small flat :disabled="!previewReady || zoom <= 0.6" @click="$emit('zoom-change', -0.25)">
                            <v-icon>zoom_out</v-icon>
                        </v-btn>
                        <span class="zoom-label">{{ Math.round(zoom * 100) }}%</span>
                        <v-btn icon small flat :disabled="!previewReady || zoom >= 3" @click="$emit('zoom-change', 0.25)">
                            <v-icon>zoom_in</v-icon>
                        </v-btn>
                    </div>
                    <div v-if="pageCount > 1" class="page-controls">
                        <v-btn icon small flat :disabled="pageNumber <= 1" @click="$emit('page-change', -1)">
                            <v-icon>chevron_left</v-icon>
                        </v-btn>
                        <span class="page-label">{{ $t('artwork-training.labels.page') }} {{ pageNumber }} / {{ pageCount }}</span>
                        <v-btn icon small flat :disabled="pageNumber >= pageCount" @click="$emit('page-change', 1)">
                            <v-icon>chevron_right</v-icon>
                        </v-btn>
                    </div>
                </div>
            </div>
        </draggable-panel>

        <div v-if="pdfLoading && !pdfDocument" class="empty-editor">
            <v-progress-circular color="secondary" indeterminate></v-progress-circular>
            <h3>{{ $t('artwork-training.pdf.opening') }}</h3>
            <p>{{ pdfFileName }}</p>
        </div>

        <div
            v-else-if="!previewReady"
            class="empty-editor upload-empty-state"
            :class="{ 'file-drop-active': fileDropActive }"
            @click="$emit('request-file')"
            @dragenter.prevent="fileDropActive = true"
            @dragover.prevent="fileDropActive = true"
            @dragleave.self="fileDropActive = false"
            @drop.prevent="handleFileDrop"
        >
            <span class="upload-prompt-icon">
                <v-icon>file_upload</v-icon>
            </span>
            <h3>
                {{ $t('artwork-training.pdf.drag-drop') }}
                {{ $t('artwork-training.pdf.or') }}
                <button type="button" @click.stop="$emit('request-file')">
                    {{ $t('artwork-training.pdf.browse') }}
                </button>
            </h3>
            <p>{{ $t('artwork-training.pdf.upload-caption') }}</p>
        </div>

        <div v-else ref="stage" class="canvas-stage">
            <v-progress-circular
                v-if="rendering && pdfDocument"
                class="render-loader"
                color="secondary"
                indeterminate
            ></v-progress-circular>
            <div
                ref="overlay"
                class="canvas-overlay"
                :class="{ drawing: canDraw, panning: tool === 'pan', grabbing: panStart }"
                :style="nativePreview ? nativeFrameStyle : null"
                @mousedown="startDrawing"
                @mousemove="updateDrawing"
                @mouseup="finishDrawing"
                @mouseleave="cancelDrawing"
            >
                <object
                    v-if="nativePreview"
                    :data="pdfObjectUrl"
                    type="application/pdf"
                    class="native-pdf-preview"
                >
                    <p>{{ $t('artwork-training.pdf.preview-error') }}</p>
                </object>
                <canvas v-else ref="pdfCanvas" class="pdf-canvas"></canvas>
                <editable-artwork-region
                    v-for="target in visibleTargets"
                    :key="target.id"
                    :region="target"
                    :active="activeTargetId === target.id"
                    :editable="tool === 'target'"
                    :muted="(focusSelected || tool === 'mask') && activeTargetId !== target.id"
                    @select="$emit('select-target', $event)"
                    @bounds-change="$emit('target-bounds-change', $event)"
                ></editable-artwork-region>
                <editable-artwork-region
                    v-for="mask in visibleMasks"
                    :key="mask.id"
                    :region="mask"
                    variant="mask"
                    :active="activeMaskId === mask.id"
                    :editable="tool === 'mask'"
                    :constraint-bounds="selectedTarget ? selectedTarget.bounds : null"
                    @select="$emit('select-mask', $event)"
                    @bounds-change="$emit('mask-bounds-change', $event)"
                ></editable-artwork-region>
                <div
                    v-if="draftRect"
                    class="draft-box"
                    :class="{ mask: tool === 'mask' }"
                    :style="rectStyle(draftRect)"
                ></div>
            </div>
        </div>

        <div class="workspace-action-slot" @click.stop>
            <slot name="actions"></slot>
        </div>
    </div>
</template>

<script>
import DraggablePanel from '@/components/artwork-training/DraggablePanel.vue';
import EditableArtworkRegion from '@/components/artwork-training/EditableArtworkRegion.vue';
import {
    boundsToPercentStyle,
    calculateFitScale,
    createBounds,
    normalizePointerPosition,
} from '@/utils/artworkGeometry.mjs';

export default {
    name: 'artworkpdfworkspace',
    components: {
        DraggablePanel,
        EditableArtworkRegion,
    },
    props: {
        pdfDocument: { required: false },
        pdfObjectUrl: { type: String, required: false },
        pdfLoading: { type: Boolean, required: true },
        pdfFileName: { type: String, required: false },
        pageNumber: { type: Number, required: true },
        pageCount: { type: Number, required: true },
        zoom: { type: Number, required: true },
        tool: { type: String, required: true },
        targets: { type: Array, required: true },
        activeTargetId: { required: false },
        selectedTarget: { required: false },
        activeMaskId: { required: false },
        focusSelected: { type: Boolean, default: false },
    },
    data: () => ({
        rendering: false,
        dragStart: null,
        draftRect: null,
        panStart: null,
        resizeTimer: null,
        fileDropActive: false,
    }),
    computed: {
        previewReady: function () {
            return Boolean(this.pdfDocument || this.pdfObjectUrl);
        },
        nativePreview: function () {
            return !this.pdfDocument && this.pdfObjectUrl;
        },
        visibleTargets: function () {
            return this.targets.filter(target => target.page === this.pageNumber);
        },
        visibleMasks: function () {
            let masks = [];
            let maskTargets = this.visibleTargets;

            if (this.tool === 'mask' && this.selectedTarget) {
                maskTargets = [this.selectedTarget];
            }

            maskTargets.forEach(target => {
                if (target.page !== this.pageNumber) return;
                target.masks.forEach((mask, index) => {
                    masks.push(Object.assign({}, mask, {
                        name: mask.name || this.$t('artwork-training.labels.mask-name') + ' ' + (index + 1),
                    }));
                });
            });
            return masks;
        },
        canDraw: function () {
            return this.previewReady && (this.tool === 'target' || (this.tool === 'mask' && this.selectedTarget));
        },
        nativeFrameStyle: function () {
            return {
                height: (this.zoom * 100) + '%',
                width: (this.zoom * 100) + '%',
            };
        },
    },
    watch: {
        pdfDocument: function () {
            this.$nextTick(this.renderPage);
        },
        pageNumber: function () {
            this.$nextTick(this.renderPage);
        },
        zoom: function () {
            this.$nextTick(this.renderPage);
        },
    },
    mounted() {
        window.addEventListener('resize', this.queueRenderPage);
        this.$nextTick(this.renderPage);
    },
    beforeDestroy() {
        window.removeEventListener('resize', this.queueRenderPage);
        if (this.resizeTimer) {
            clearTimeout(this.resizeTimer);
        }
    },
    methods: {
        queueRenderPage: function () {
            if (this.resizeTimer) {
                clearTimeout(this.resizeTimer);
            }
            this.resizeTimer = setTimeout(() => {
                this.renderPage();
            }, 120);
        },
        handleFileDrop: function (event) {
            this.fileDropActive = false;
            let file = event.dataTransfer && event.dataTransfer.files
                ? event.dataTransfer.files[0]
                : null;
            if (file) {
                this.$emit('file-drop', file);
            }
        },
        renderPage: function () {
            if (!this.pdfDocument) return;
            if (!this.$refs.pdfCanvas) {
                this.$nextTick(this.renderPage);
                return;
            }

            this.rendering = true;
            this.pdfDocument.getPage(this.pageNumber).then(page => {
                let baseViewport = page.getViewport({ scale: 1 });
                let stageSize = this.getStageContentSize(baseViewport);
                let stageWidth = stageSize.width;
                let stageHeight = stageSize.height;
                let viewport = page.getViewport({
                    scale: calculateFitScale(baseViewport, {
                        width: stageWidth,
                        height: stageHeight,
                    }, this.zoom),
                });
                let canvas = this.$refs.pdfCanvas;
                let context = canvas.getContext('2d');

                canvas.width = Math.round(viewport.width);
                canvas.height = Math.round(viewport.height);
                canvas.style.width = canvas.width + 'px';
                canvas.style.height = canvas.height + 'px';

                page.render({ canvasContext: context, viewport: viewport }).promise.then(() => {
                    this.rendering = false;
                    this.$emit('rendered', canvas);
                }).catch(error => {
                    this.rendering = false;
                    this.$emit('error', this.$t('artwork-training.pdf.render-error') + ': ' + this.formatError(error));
                });
            }).catch(error => {
                this.rendering = false;
                this.$emit('error', this.$t('artwork-training.pdf.page-load-error') + ': ' + this.formatError(error));
            });
        },
        getStageContentSize: function (fallbackViewport) {
            let stage = this.$refs.stage;
            if (!stage) {
                return {
                    width: fallbackViewport.width,
                    height: fallbackViewport.height,
                };
            }

            let style = window.getComputedStyle(stage);
            let horizontalPadding = parseFloat(style.paddingLeft) + parseFloat(style.paddingRight);
            let verticalPadding = parseFloat(style.paddingTop) + parseFloat(style.paddingBottom);

            return {
                width: Math.max(240, stage.clientWidth - horizontalPadding),
                height: Math.max(240, stage.clientHeight - verticalPadding),
            };
        },
        getPointer: function (event) {
            let rect = this.$refs.overlay.getBoundingClientRect();
            return normalizePointerPosition({
                x: event.clientX,
                y: event.clientY,
            }, rect);
        },
        startDrawing: function (event) {
            if (this.tool === 'pan') {
                this.startPanning(event);
                return;
            }
            if (!this.canDraw) return;
            this.dragStart = this.getPointer(event);
            this.draftRect = {
                page: this.pageNumber,
                bounds: { x: this.dragStart.x, y: this.dragStart.y, width: 0, height: 0 },
            };
        },
        updateDrawing: function (event) {
            if (this.panStart) {
                this.updatePanning(event);
                return;
            }
            if (!this.dragStart) return;
            this.draftRect = {
                page: this.pageNumber,
                bounds: createBounds(this.dragStart, this.getPointer(event)),
            };
        },
        finishDrawing: function (event) {
            if (this.panStart) {
                this.stopPanning();
                return;
            }
            if (!this.dragStart) return;
            let bounds = createBounds(this.dragStart, this.getPointer(event));

            this.dragStart = null;
            this.draftRect = null;

            if (bounds.width < 0.01 || bounds.height < 0.01) return;
            this.$emit('draw', bounds);
        },
        cancelDrawing: function () {
            this.dragStart = null;
            this.draftRect = null;
            this.panStart = null;
        },
        startPanning: function (event) {
            let stage = this.$refs.stage;
            if (!stage) return;

            this.panStart = {
                x: event.clientX,
                y: event.clientY,
                left: stage.scrollLeft,
                top: stage.scrollTop,
            };
        },
        updatePanning: function (event) {
            let stage = this.$refs.stage;
            if (!stage || !this.panStart) return;

            stage.scrollLeft = this.panStart.left - (event.clientX - this.panStart.x);
            stage.scrollTop = this.panStart.top - (event.clientY - this.panStart.y);
        },
        stopPanning: function () {
            this.panStart = null;
        },
        rectStyle: function (item) {
            return boundsToPercentStyle(item.bounds);
        },
        formatError: function (error) {
            if (!error) return this.$t('artwork-training.pdf.unknown-error');
            return error.message || error.name || String(error);
        },
        getCanvas: function () {
            return this.$refs.pdfCanvas || null;
        },
    },
};
</script>

<style>
.workspace-root {
    background: var(--artwork-canvas, #0b0e13);
    height: 100%;
    overflow: visible;
    position: relative;
}

.workspace-root::before {
    background-image:
        radial-gradient(circle, rgba(122, 146, 176, 0.42) 1.15px, transparent 1.45px),
        radial-gradient(circle, rgba(122, 146, 176, 0.18) 0.9px, transparent 1.2px);
    background-position: 0 0, 16px 16px;
    background-size: 32px 32px, 32px 32px;
    content: '';
    inset: 0;
    opacity: 0.82;
    pointer-events: none;
    position: absolute;
}

.workspace-root > * {
    position: relative;
    z-index: 1;
}

.toolbar-dock {
    background: linear-gradient(90deg, #29282d 0%, var(--artwork-neutral, #1c1b1f) 100%);
    border: 0;
    border-right: 1px solid rgba(255, 255, 255, 0.09);
    border-radius: 0;
    bottom: 0;
    box-shadow:
        inset -1px 0 rgba(255, 255, 255, 0.04),
        10px 0 26px rgba(0, 0, 0, 0.28);
    left: 0;
    overflow: visible;
    position: absolute;
    top: 0;
    width: 52px;
    z-index: 20;
}

.toolbar-dock .draggable-panel-handle {
    align-items: center;
    background: rgba(255, 255, 255, 0.025);
    border-bottom: 1px solid rgba(255, 255, 255, 0.08);
    border-right: 0;
    display: flex;
    justify-content: center;
    min-height: 42px;
    padding: 0;
}

.toolbar-drag-handle .v-icon {
    color: #aaa7b3;
    font-size: 16px;
}

.editor-toolbar {
    display: flex;
    flex-direction: column;
    gap: 12px;
    height: calc(100% - 43px);
    padding: 12px 8px;
}

.tool-toggle {
    display: flex;
    flex-direction: column;
    gap: 12px;
}

.tool-toggle .v-btn {
    border-radius: 10px;
    height: 44px;
    justify-content: center;
    margin: 0;
    min-width: 0;
    overflow: visible;
    position: relative;
    transition: background 140ms ease, box-shadow 140ms ease;
    width: 44px;
    z-index: 1;
}

.tool-toggle .v-btn .v-icon,
.toolbar-actions > .v-btn .v-icon {
    color: #c7c4cd;
    font-size: 24px;
    position: relative;
    z-index: 3;
}

.tool-toggle .v-btn.active {
    background: rgba(0, 102, 255, 0.2);
    box-shadow:
        inset 0 0 0 1px rgba(157, 185, 255, 0.28),
        0 6px 14px rgba(0, 51, 153, 0.24);
}

.tool-toggle .v-btn.active .v-icon,
.toolbar-actions > .v-btn:hover .v-icon,
.tool-toggle .v-btn:hover .v-icon {
    color: #fff;
}

.tool-toggle .v-btn.active::after {
    background: var(--artwork-tertiary, #0066ff);
    content: '';
    height: 28px;
    left: -8px;
    position: absolute;
    top: 8px;
    width: 4px;
    z-index: 4;
}

.tool-toggle .v-btn:hover,
.toolbar-actions > .v-btn:hover {
    background: rgba(255, 255, 255, 0.07);
}

.tool-toggle .v-btn.active:hover {
    background: rgba(0, 102, 255, 0.24);
}

.toolbar-actions > .v-btn:hover {
    background: rgba(0, 102, 255, 0.18);
}

.tool-toggle .v-btn::before,
.toolbar-actions > .v-btn::before {
    display: none;
}

.tool-toggle .v-btn .v-btn__content,
.toolbar-actions > .v-btn .v-btn__content {
    align-items: center;
    display: flex;
    height: 100%;
    justify-content: center;
    width: 100%;
}

.tool-toggle .v-btn .tool-label,
.toolbar-actions > .v-btn .tool-label {
    align-items: center;
    background: var(--artwork-tertiary, #0066ff);
    border-radius: 10px;
    box-shadow: 0 10px 24px rgba(0, 102, 255, 0.3);
    color: #fff;
    display: flex;
    font-size: 13px;
    font-weight: 700;
    height: 44px;
    line-height: 1;
    left: 0;
    max-width: 0;
    opacity: 0;
    overflow: hidden;
    padding: 0 0 0 58px;
    pointer-events: none;
    position: absolute;
    text-transform: uppercase;
    top: 0;
    transition: max-width 150ms ease, opacity 120ms ease, padding-right 150ms ease;
    white-space: nowrap;
    z-index: 2;
}

.tool-toggle .v-btn:hover .tool-label,
.toolbar-actions > .v-btn:hover .tool-label {
    max-width: 180px;
    opacity: 1;
    padding-right: 22px;
}

.page-label {
    color: #52636b;
    font-size: 13px;
    margin: 0 8px;
    white-space: nowrap;
}

.zoom-label {
    color: #aebfc5;
    font-size: 11px;
    line-height: 1;
    min-width: 0;
    padding: 2px 0;
    text-align: center;
}

.toolbar-actions {
    align-items: center;
    border-top: 1px solid rgba(255, 255, 255, 0.09);
    display: flex;
    flex-direction: column;
    gap: 12px;
    margin-top: auto;
    min-width: 0;
    padding-top: 12px;
}

.toolbar-actions > .v-btn {
    background: rgba(0, 51, 153, 0.16);
    border: 1px solid rgba(0, 102, 255, 0.24);
    border-radius: 10px;
    height: 44px;
    margin: 0;
    overflow: visible;
    position: relative;
    transition: background 140ms ease, border-color 140ms ease;
    width: 44px;
    z-index: 1;
}

.zoom-controls,
.page-controls {
    align-items: center;
    display: flex;
    flex-direction: column;
    justify-content: center;
}

.zoom-controls {
    background: rgba(10, 10, 13, 0.58);
    border: 1px solid rgba(255, 255, 255, 0.08);
    border-radius: 10px;
    box-shadow: inset 0 2px 5px rgba(0, 0, 0, 0.3);
    padding: 4px 0;
    width: 44px;
}

.zoom-controls .v-btn,
.page-controls .v-btn {
    color: #d7e3e6;
    margin: 0;
}

.zoom-controls .v-btn .v-icon,
.page-controls .v-btn .v-icon {
    color: #d7e3e6;
}

.empty-editor {
    align-items: center;
    color: #92a8b0;
    cursor: pointer;
    display: flex;
    flex-direction: column;
    height: 100%;
    justify-content: center;
    text-align: center;
    width: 100%;
}

.empty-editor .v-icon {
    color: #9bb8c2;
    font-size: 64px;
}

.empty-editor h3 {
    color: #aebfc5;
}

.upload-empty-state {
    transition: background 140ms ease, box-shadow 140ms ease;
}

.upload-empty-state.file-drop-active {
    background: rgba(5, 95, 227, 0.08);
    box-shadow: inset 0 0 0 2px rgba(5, 95, 227, 0.68);
}

.upload-prompt-icon {
    align-items: center;
    background: var(--artwork-brand, #055fe3);
    border-radius: 50%;
    display: flex;
    height: 48px;
    justify-content: center;
    margin-bottom: 12px;
    width: 48px;
}

.upload-prompt-icon .v-icon {
    color: #fff;
    font-size: 22px;
}

.upload-empty-state h3 {
    color: #edf3f4;
    font-size: 14px;
    margin: 0;
}

.upload-empty-state h3 button {
    background: transparent;
    border: 0;
    color: var(--artwork-brand, #055fe3);
    cursor: pointer;
    font: inherit;
    font-weight: 700;
    padding: 0;
}

.upload-empty-state p {
    color: #9fb1b7;
    font-size: 13px;
    margin: 5px 0 0;
}

.canvas-stage {
    background: transparent;
    box-sizing: border-box;
    height: 100%;
    overflow: auto;
    padding: 32px 32px 92px;
    position: relative;
    text-align: center;
}

.has-floating-toolbar .canvas-stage {
    padding-left: 96px;
}

.canvas-overlay.drawing {
    cursor: crosshair;
}

.canvas-overlay.panning {
    cursor: grab;
}

.canvas-overlay.grabbing {
    cursor: grabbing;
}

.native-pdf-preview {
    background: #fff;
    border: 0;
    height: 100%;
    pointer-events: none;
    width: 100%;
}

.canvas-overlay {
    background: #fff;
    border: 1px solid rgba(181, 194, 198, 0.7);
    box-shadow: 0 18px 60px rgba(0, 0, 0, 0.34);
    display: inline-block;
    position: relative;
}

.workspace-action-slot {
    align-items: center;
    bottom: 18px;
    display: flex;
    justify-content: center;
    min-height: 52px;
    position: absolute;
    right: 18px;
    z-index: 25;
}

.render-loader {
    left: 50%;
    position: absolute;
    top: 50%;
    transform: translate(-50%, -50%);
    z-index: 5;
}

.pdf-canvas {
    background: #fff;
    border: 0;
    display: block;
}

.draft-box {
    background: rgba(31, 126, 114, 0.18);
    border: 2px dashed #1f7e72;
    box-sizing: border-box;
    pointer-events: none;
    position: absolute;
}

.draft-box.mask {
    background: rgba(207, 80, 52, 0.22);
    border-color: #cf5034;
}

@media (max-width: 960px) {
    .canvas-stage {
        height: 520px;
    }

    .workspace-action-slot {
        bottom: 10px;
        left: 10px;
        right: 10px;
    }
}
</style>
