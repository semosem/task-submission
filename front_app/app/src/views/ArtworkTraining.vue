<template>
    <v-container fluid class="artwork-training-page">
        <div class="stepper-rail">
            <artwork-training-stepper
                :steps="steps"
                :current-step="step"
                @select="goToStep"
            ></artwork-training-stepper>
        </div>

        <div class="editor-shell">
            <v-card flat class="editor-card">
                <artwork-pdf-workspace
                    ref="workspace"
                    :pdf-document="pdfDocument"
                    :pdf-object-url="pdfObjectUrl"
                    :pdf-loading="pdfLoading"
                    :pdf-file-name="pdfFileName"
                    :page-number="pageNumber"
                    :page-count="pageCount"
                    :zoom="zoom"
                    :tool="tool"
                    :targets="targets"
                    :active-target-id="activeTargetId"
                    :selected-target="selectedTarget"
                    :active-mask-id="activeMaskId"
                    :focus-selected="step === 3"
                    @tool-change="tool = $event"
                    @detect="autoDetectTargets"
                    @page-change="changePage"
                    @zoom-change="changeZoom"
                    @request-file="triggerFilePicker"
                    @file-drop="openPdfFile"
                    @select-target="selectTarget"
                    @target-bounds-change="updateTargetBounds"
                    @select-mask="activeMaskId = $event"
                    @mask-bounds-change="updateMaskBounds"
                    @draw="handleDraw"
                    @rendered="handleRendered"
                    @error="handlePdfError"
                >
                    <template v-slot:actions>
                        <div class="workspace-actions">
                            <span
                                v-if="step > 1 && !setupReady"
                                class="workspace-actions__validation"
                                role="status"
                                aria-live="polite"
                            >
                                <v-icon small>warning</v-icon>
                                {{ $t('artwork-training.help.complete-setup') }}
                            </span>
                            <v-btn v-if="step === 1" depressed @click="returnToInstanceGroups">
                                {{ $t('cancel') }}
                            </v-btn>
                            <v-btn v-if="step > 1" depressed @click="goBack">
                                {{ $t('back') }}
                            </v-btn>
                            <v-tooltip
                                v-if="step === 1 && previewReady && !canContinue"
                                top
                                lazy
                            >
                                <template v-slot:activator="{ on }">
                                    <span
                                        class="workspace-actions__disabled"
                                        tabindex="0"
                                        v-on="on"
                                    >
                                        <v-btn depressed color="primary" disabled>
                                            {{ $t('continue') }}
                                            <v-icon small right>chevron_right</v-icon>
                                        </v-btn>
                                    </span>
                                </template>
                                <span>{{ setupValidationMessage }}</span>
                            </v-tooltip>
                            <v-btn
                                v-else-if="step < steps.length"
                                depressed
                                color="primary"
                                :disabled="!canContinue"
                                @click="continueToNextStep"
                            >
                                {{ $t('continue') }}
                                <v-icon small right>chevron_right</v-icon>
                            </v-btn>
                            <v-btn
                                v-else
                                depressed
                                color="primary"
                                :disabled="!canSubmit"
                                :loading="submitting"
                                @click="submitTraining"
                            >
                                {{ $t('create') }}
                            </v-btn>
                        </div>
                    </template>
                </artwork-pdf-workspace>
            </v-card>

            <setup-panel
                ref="setupPanel"
                :step="step"
                :setup-ready="setupReady"
                :preview-ready="previewReady"
                :product-id="productId"
                :group-name="groupName"
                :group-description="groupDescription"
                :pdf-loading="pdfLoading"
                :pdf-file-name="pdfFileName"
                :page-count="pageCount"
                :target-count="targets.length"
                :pdf-error="pdfError"
                @product-change="productId = $event"
                @name-change="groupName = $event"
                @description-change="groupDescription = $event"
                @file-selected="openPdfFile"
            ></setup-panel>

            <step-panel
                v-if="step > 1"
                :step="step"
                :active-step="activeStep"
                :targets="targets"
                :active-target-id="activeTargetId"
                :active-mask-id="activeMaskId"
                :selected-target="selectedTarget"
                :active-target-index="activeTargetIndex"
                :surface-roles="surfaceRoles"
                :submit-error="submitError"
                :product-name="productName"
                :pdf-file-name="pdfFileName"
                :total-mask-count="totalMaskCount"
                :training-layers="trainingLayers"
                :enabled-training-layers="enabledTrainingLayers"
                @select-target="selectTarget"
                @remove-target="removeTarget"
                @update-role="updateTargetRole"
                @update-name="updateTargetName"
                @select-adjacent="selectAdjacentTarget"
                @mark-reviewed="markSelectedTargetReviewed"
                @select-mask-target="selectMaskTarget"
                @select-mask="activeMaskId = $event"
                @remove-mask="removeMask"
                @clear-masks="clearSelectedMasks"
                @toggle-training-layer="toggleTrainingLayer"
            ></step-panel>

        </div>
    </v-container>
</template>

<script>
import InstanceGroup from '@/api/models/grouping/instancegroup';
import Product from '@/api/models/product';
import ArtworkPdfWorkspace from '@/components/artwork-training/ArtworkPdfWorkspace.vue';
import ArtworkTrainingStepper from '@/components/artwork-training/ArtworkTrainingStepper.vue';
import SetupPanel from '@/components/artwork-training/SetupPanel.vue';
import StepPanel from '@/components/artwork-training/StepPanel.vue';
import { loadPdfFile } from '@/services/pdfLoader';
import {
    defaultVerificationSurfaces,
    detectVerificationSurfaces,
} from '@/utils/artworkSurfaceDetection';
import {
    constrainBounds,
    normalizeBounds,
} from '@/utils/artworkGeometry.mjs';

export default {
    name: 'artworktraining',
    components: {
        ArtworkPdfWorkspace,
        ArtworkTrainingStepper,
        SetupPanel,
        StepPanel,
    },
    data: () => ({
        step: 1,
        steps: [
            { id: 1, titleKey: 'artwork-training.steps.setup.title', captionKey: 'artwork-training.steps.setup.caption' },
            { id: 2, titleKey: 'artwork-training.steps.targets.title', captionKey: 'artwork-training.steps.targets.caption' },
            { id: 3, titleKey: 'artwork-training.steps.review.title', captionKey: 'artwork-training.steps.review.caption' },
            { id: 4, titleKey: 'artwork-training.steps.masks.title', captionKey: 'artwork-training.steps.masks.caption' },
            { id: 5, titleKey: 'artwork-training.steps.layers.title', captionKey: 'artwork-training.steps.layers.caption' },
        ],
        productId: null,
        productName: '',
        groupName: '',
        groupDescription: '',
        pdfDocument: null,
        pdfFileName: '',
        pdfError: '',
        pdfLoading: false,
        pdfObjectUrl: null,
        pageNumber: 1,
        pageCount: 0,
        zoom: 1,
        tool: 'target',
        targets: [],
        activeTargetId: null,
        activeMaskId: null,
        autoDetectAfterRender: false,
        trainingLayers: [
            { key: 'graphics', titleKey: 'artwork-training.detection-layers.graphics', enabled: true },
            { key: 'guides', titleKey: 'artwork-training.detection-layers.guides', enabled: true },
            { key: 'braille', titleKey: 'artwork-training.detection-layers.braille', enabled: true },
            { key: 'barcodes', titleKey: 'artwork-training.detection-layers.barcodes', enabled: true },
        ],
        submitting: false,
        submitError: '',
    }),
    computed: {
        activeStep: function () {
            return this.steps[this.step - 1];
        },
        selectedTarget: function () {
            return this.targets.find(target => target.id === this.activeTargetId) || null;
        },
        activeTargetIndex: function () {
            return this.targets.findIndex(target => target.id === this.activeTargetId);
        },
        reviewedTargetCount: function () {
            return this.targets.filter(target => target.reviewed).length;
        },
        totalMaskCount: function () {
            return this.targets.reduce((total, target) => total + target.masks.length, 0);
        },
        enabledTrainingLayers: function () {
            return this.trainingLayers.filter(layer => layer.enabled).map(layer => layer.key);
        },
        surfaceRoles: function () {
            return [
                { key: 'front', label: this.$t('artwork-training.surface-roles.front') },
                { key: 'back', label: this.$t('artwork-training.surface-roles.back') },
                { key: 'side', label: this.$t('artwork-training.surface-roles.side') },
                { key: 'braille', label: this.$t('artwork-training.surface-roles.braille') },
                { key: 'other', label: this.$t('artwork-training.surface-roles.other') },
            ];
        },
        previewReady: function () {
            return Boolean(this.pdfDocument || this.pdfObjectUrl);
        },
        setupReady: function () {
            return Boolean(this.productId && this.groupName && this.previewReady);
        },
        setupValidationMessage: function () {
            if (!this.productId && !this.groupName.trim()) {
                return this.$t('artwork-training.help.missing-product-and-name');
            }
            if (!this.productId) {
                return this.$t('artwork-training.help.missing-product');
            }
            if (!this.groupName.trim()) {
                return this.$t('artwork-training.help.missing-name');
            }
            return this.$t('artwork-training.help.complete-setup');
        },
        canContinue: function () {
            if (!this.setupReady) {
                return false;
            }
            if (this.step === 2) {
                return this.targets.length > 0;
            }
            if (this.step === 3) {
                return Boolean(this.targets.length && this.reviewedTargetCount === this.targets.length);
            }
            return true;
        },
        canSubmit: function () {
            return Boolean(
                this.setupReady &&
                this.targets.length > 0 &&
                this.enabledTrainingLayers.length > 0 &&
                !this.submitting
            );
        },
        trainingPayload: function () {
            return {
                instance_group: {
                    name: this.groupName,
                    description: this.groupDescription,
                    product_id: this.productId,
                },
                artwork: {
                    file_name: this.pdfFileName,
                    page_count: this.pageCount,
                    included_layers: this.enabledTrainingLayers,
                },
                verification_surfaces: this.targets.map(target => ({
                    name: target.name,
                    role: target.role,
                    page: target.page,
                    bounds: target.bounds,
                    masks: target.masks.map(mask => mask.bounds),
                })),
            };
        },
    },
    watch: {
        productId: function (val) {
            if (val) {
                this.loadProductName(val);
            } else {
                this.productName = '';
            }
        },
    },
    methods: {
        goToStep: function (targetStep) {
            if (targetStep <= this.step) {
                this.step = targetStep;
                if (targetStep === 3) {
                    this.startReview();
                }
                if (targetStep === 4) {
                    this.startMasking();
                }
                return;
            }
            if (targetStep === this.step + 1 && this.canContinue) {
                this.advanceToStep(targetStep);
            }
        },
        continueToNextStep: function () {
            if (this.canContinue && this.step < this.steps.length) {
                this.advanceToStep(this.step + 1);
            }
        },
        advanceToStep: function (targetStep) {
            if (this.step === 2 && targetStep === 3) {
                this.startReview();
            }
            if (targetStep === 4) {
                this.startMasking();
            }
            if (targetStep === 5) {
                this.startConfirmation();
            }
            this.step = targetStep;
        },
        goBack: function () {
            if (this.step <= 1) return;
            this.goToStep(this.step - 1);
        },
        returnToInstanceGroups: function () {
            this.$router.push({ name: 'instance-groups' });
        },
        startConfirmation: function () {
            this.tool = 'pan';
            this.activeMaskId = null;
        },
        triggerFilePicker: function () {
            this.$refs.setupPanel.triggerFilePicker();
        },
        loadProductName: function (id) {
            Product.getID(id).then(response => {
                if (response) {
                    this.productName = response.name;
                }
            });
        },
        openPdfFile: function (file) {
            let isPdf = file.type === 'application/pdf' || /\.pdf$/i.test(file.name);

            if (!isPdf) {
                this.pdfError = this.$t('artwork-training.pdf.type-error');
                return;
            }

            this.pdfError = '';
            this.pdfLoading = true;
            this.pdfDocument = null;
            this.pageCount = 0;
            this.pageNumber = 1;
            this.zoom = 1;
            this.targets = [];
            this.activeTargetId = null;
            this.activeMaskId = null;
            this.pdfFileName = file.name;
            if (this.pdfObjectUrl) {
                URL.revokeObjectURL(this.pdfObjectUrl);
            }
            this.pdfObjectUrl = null;
            if (!this.groupName) {
                this.groupName = file.name.replace(/\.pdf$/i, '');
            }

            return loadPdfFile(file).then(result => {
                this.pdfDocument = result.pdfDocument;
                this.pdfObjectUrl = result.objectUrl;
                this.pdfFileName = result.fileName;
                this.pageCount = result.pageCount;
                this.pageNumber = 1;
                this.autoDetectAfterRender = true;
            }).catch(error => {
                this.pdfObjectUrl = error.objectUrl || null;
                this.pdfFileName = error.fileName || file.name;

                if (error.stage === 'library') {
                    console.error('PDF tools failed to load:', error.cause);
                    this.pdfDocument = null;
                    this.pageCount = 1;
                    this.pdfError = this.$t('artwork-training.pdf.fallback-warning');
                    this.autoDetectTargets();
                } else if (error.stage === 'read') {
                    this.pdfError = this.$t('artwork-training.pdf.read-error');
                } else {
                    console.error('PDF open failed:', error.cause);
                    this.pdfError = this.$t('artwork-training.pdf.open-error') + ': ' + this.formatPdfError(error.cause);
                }
            }).then(() => {
                this.pdfLoading = false;
            });
        },
        formatPdfError: function (error) {
            if (!error) return this.$t('artwork-training.pdf.unknown-error');
            return error.message || error.name || String(error);
        },
        changePage: function (delta) {
            let nextPage = this.pageNumber + delta;
            if (nextPage < 1 || nextPage > this.pageCount) return;
            this.pageNumber = nextPage;
        },
        changeZoom: function (delta) {
            this.zoom = Math.max(0.6, Math.min(3, Math.round((this.zoom + delta) * 10) / 10));
        },
        handleDraw: function (bounds) {
            if (this.tool === 'target') {
                this.addTarget(bounds, this.$t('artwork-training.labels.surface'));
                return;
            }

            if (this.tool === 'mask' && this.selectedTarget) {
                let constrainedBounds = constrainBounds(bounds, this.selectedTarget.bounds);
                if (constrainedBounds.width < 0.01 || constrainedBounds.height < 0.01) return;

                this.selectedTarget.masks.push({
                    id: this.nextId('mask'),
                    name: this.$t('artwork-training.labels.mask-name') + ' ' + (this.selectedTarget.masks.length + 1),
                    page: this.pageNumber,
                    bounds: constrainedBounds,
                });
                this.activeMaskId = this.selectedTarget.masks[this.selectedTarget.masks.length - 1].id;
            }
        },
        handleRendered: function () {
            this.pdfLoading = false;
            this.pdfError = '';
            if (this.autoDetectAfterRender && this.targets.length === 0) {
                this.autoDetectAfterRender = false;
                this.autoDetectTargets();
            }
        },
        handlePdfError: function (message) {
            this.pdfLoading = false;
            this.pdfError = message;
        },
        selectTarget: function (id) {
            this.activeTargetId = id;
            let target = this.selectedTarget;
            if (target && target.page !== this.pageNumber) {
                this.pageNumber = target.page;
            }
        },
        updateTargetRole: function (change) {
            let target = this.targets.find(item => item.id === change.id);
            if (!target) return;

            this.$set(target, 'role', change.role);
            this.$set(target, 'name', this.nextSurfaceRoleName(change.role, target.id));
            this.$set(target, 'reviewed', false);
        },
        updateTargetName: function (change) {
            let target = this.targets.find(item => item.id === change.id);
            if (!target) return;

            let name = String(change.name || '').trim();
            this.$set(target, 'name', name || this.nextSurfaceRoleName(target.role, target.id));
            this.$set(target, 'reviewed', false);
        },
        nextSurfaceRoleName: function (role, targetId) {
            let option = this.surfaceRoles.find(item => item.key === role);
            let label = option ? option.label : this.$t('artwork-training.labels.surface');
            let matchingCount = this.targets.filter(target => {
                return target.id !== targetId && target.role === role;
            }).length;
            return matchingCount ? label + ' ' + (matchingCount + 1) : label;
        },
        updateTargetBounds: function (change) {
            let target = this.targets.find(item => item.id === change.id);
            if (!target) return;

            let bounds = normalizeBounds(change.bounds);
            let masks = target.masks.map(mask => {
                return Object.assign({}, mask, {
                    bounds: constrainBounds(mask.bounds, bounds),
                });
            }).filter(mask => mask.bounds.width >= 0.01 && mask.bounds.height >= 0.01);

            this.$set(target, 'bounds', bounds);
            this.$set(target, 'masks', masks);
            this.$set(target, 'reviewed', false);
        },
        updateMaskBounds: function (change) {
            if (!this.selectedTarget) return;
            let mask = this.selectedTarget.masks.find(item => item.id === change.id);
            if (!mask) return;

            let bounds = constrainBounds(change.bounds, this.selectedTarget.bounds);
            if (bounds.width < 0.01 || bounds.height < 0.01) return;
            this.$set(mask, 'bounds', bounds);
        },
        removeTarget: function (id) {
            this.targets = this.targets.filter(target => target.id !== id);
            if (this.activeTargetId === id) {
                this.activeTargetId = this.targets.length ? this.targets[0].id : null;
                this.activeMaskId = null;
            }
        },
        startMasking: function () {
            this.tool = 'mask';
            if (!this.selectedTarget && this.targets.length) {
                this.selectTarget(this.targets[0].id);
            }
            this.activeMaskId = this.selectedTarget && this.selectedTarget.masks.length
                ? this.selectedTarget.masks[0].id
                : null;
        },
        selectMaskTarget: function (id) {
            this.selectTarget(id);
            this.activeMaskId = this.selectedTarget && this.selectedTarget.masks.length
                ? this.selectedTarget.masks[0].id
                : null;
        },
        removeMask: function (id) {
            if (!this.selectedTarget) return;
            this.selectedTarget.masks = this.selectedTarget.masks.filter(mask => mask.id !== id);
            if (this.activeMaskId === id) {
                this.activeMaskId = this.selectedTarget.masks.length
                    ? this.selectedTarget.masks[0].id
                    : null;
            }
        },
        toggleTrainingLayer: function (key) {
            let layer = this.trainingLayers.find(item => item.key === key);
            if (layer) {
                this.$set(layer, 'enabled', !layer.enabled);
            }
        },
        startReview: function () {
            this.tool = 'target';
            let target = this.targets.find(item => !item.reviewed) || this.targets[0];
            if (target) {
                this.selectTarget(target.id);
            }
        },
        selectAdjacentTarget: function (direction) {
            let nextIndex = this.activeTargetIndex + direction;
            if (nextIndex < 0 || nextIndex >= this.targets.length) return;
            this.selectTarget(this.targets[nextIndex].id);
        },
        markSelectedTargetReviewed: function () {
            if (!this.selectedTarget) return;

            this.$set(this.selectedTarget, 'reviewed', true);
            let nextTarget = this.targets.find((target, index) => {
                return index > this.activeTargetIndex && !target.reviewed;
            }) || this.targets.find(target => !target.reviewed);

            if (nextTarget) {
                this.selectTarget(nextTarget.id);
            }
        },
        clearSelectedMasks: function () {
            if (this.selectedTarget) {
                this.selectedTarget.masks = [];
                this.activeMaskId = null;
            }
        },
        autoDetectTargets: function () {
            let workspace = this.$refs.workspace;
            let canvas = workspace ? workspace.getCanvas() : null;
            let translate = key => this.$t(key);
            this.removeDetectedTargetsForPage();
            if (!canvas) {
                this.addDetectedTargets(defaultVerificationSurfaces(translate));
                return;
            }

            this.addDetectedTargets(detectVerificationSurfaces(canvas, translate));
        },
        addDetectedTargets: function (surfaces) {
            surfaces.forEach(surface => {
                this.addTarget(surface.bounds, surface.name, 'detected', false, surface.role);
            });
            if (surfaces.length) {
                this.activeTargetId = this.targets[this.targets.length - 1].id;
            }
        },
        addTarget: function (bounds, namePrefix, source = 'manual', appendSequence = true, role = 'other') {
            let target = {
                id: this.nextId('target'),
                name: appendSequence ? namePrefix + ' ' + (this.targets.length + 1) : namePrefix,
                role: role,
                page: this.pageNumber,
                bounds: bounds,
                masks: [],
                source: source,
                reviewed: false,
            };
            this.targets.push(target);
            this.activeTargetId = target.id;
            this.tool = 'target';
        },
        removeDetectedTargetsForPage: function () {
            this.targets = this.targets.filter(target => {
                return target.page !== this.pageNumber || target.source !== 'detected';
            });
        },
        nextId: function (prefix) {
            return prefix + '-' + Date.now() + '-' + Math.floor(Math.random() * 10000);
        },
        submitTraining: function () {
            if (!this.canSubmit) return;

            this.submitting = true;
            this.submitError = '';
            let description = this.groupDescription;
            if (!description) {
                description = this.$t('artwork-training.submit.default-description') + ' ' + this.targets.length + ' ' + this.$t('artwork-training.submit.verification-targets') + '.';
            }

            let payload = Object.assign({}, this.trainingPayload, {
                instance_group: Object.assign({}, this.trainingPayload.instance_group, {
                    description,
                }),
            });

            InstanceGroup.createArtworkTraining(payload).then(response => {
                this.submitting = false;
                if (response) {
                    this.$bus.emit('refreshinstance_grouppage');
                    this.$router.push({ name: 'instance-groups' });
                }
            }).catch(() => {
                this.submitting = false;
                this.submitError = this.$t('artwork-training.submit.error');
            });
        },
    },
    mounted() {
        if (this.$route.query.product) {
            this.productId = this.$route.query.product;
        }
    },
    beforeDestroy() {
        if (this.pdfObjectUrl) {
            URL.revokeObjectURL(this.pdfObjectUrl);
        }
    },
};
</script>

<style>
.artwork-training-page {
    --artwork-brand: #055fe3;
    --artwork-primary: #003399;
    --artwork-secondary: #4caf50;
    --artwork-tertiary: #0066ff;
    --artwork-neutral: #1c1b1f;
    --artwork-neutral-raised: #28272c;
    --artwork-canvas: #10151d;
    --artwork-text: #f4f2f7;
    --artwork-text-muted: #aaa7b3;
    background: var(--artwork-canvas);
    height: calc(100vh - 64px);
    overflow: hidden;
    padding: 6px 0 0;
}

.stepper-rail {
    align-items: center;
    background: var(--artwork-neutral);
    display: flex;
    height: 54px;
    padding: 0 28px;
}

.editor-shell {
    height: calc(100% - 60px);
    position: relative;
}

.editor-card {
    border: 0;
    border-radius: 0;
    height: 100%;
    overflow: visible;
}

.workspace-actions {
    align-items: center;
    background: var(--artwork-neutral);
    border: 1px solid rgba(141, 161, 168, 0.34);
    border-radius: 6px;
    box-shadow: 0 12px 30px rgba(0, 0, 0, 0.24);
    display: flex;
    padding: 8px;
    position: relative;
    z-index: 8;
}

.workspace-actions .v-btn {
    margin: 0;
    min-width: 96px;
}

.workspace-actions__disabled {
    display: inline-flex;
}

.workspace-actions__disabled:focus {
    border-radius: 4px;
    outline: 2px solid var(--artwork-tertiary);
    outline-offset: 2px;
}

.workspace-actions__validation {
    align-items: center;
    background: var(--artwork-neutral-raised);
    border-left: 3px solid #f0b84b;
    border-radius: 3px;
    bottom: calc(100% + 8px);
    box-shadow: 0 6px 16px rgba(0, 0, 0, 0.32);
    color: #f0c36d;
    display: flex;
    font-size: 12px;
    line-height: 1.3;
    padding: 9px 12px 9px 10px;
    position: absolute;
    right: 8px;
    white-space: nowrap;
}

.workspace-actions__validation::after {
    border-left: 6px solid transparent;
    border-right: 6px solid transparent;
    border-top: 6px solid var(--artwork-neutral-raised);
    bottom: -6px;
    content: '';
    position: absolute;
    right: 42px;
}

.workspace-actions__validation .v-icon {
    color: inherit;
    margin-right: 6px;
}

.workspace-actions .v-btn + .v-btn {
    margin-left: 8px;
}

@media (max-width: 960px) {
    .artwork-training-page {
        height: auto;
        overflow: visible;
    }

    .stepper-rail {
        height: auto;
        padding: 10px;
    }

    .editor-shell {
        display: flex;
        flex-direction: column;
        height: auto;
    }

    .editor-card {
        height: 560px;
        order: 2;
    }

    .draggable-panel {
        margin-bottom: 10px;
        position: static;
        width: auto;
    }

}

@media (max-width: 520px) {
    .workspace-actions {
        width: calc(100vw - 40px);
    }

    .workspace-actions .v-btn {
        flex: 1;
    }

    .workspace-actions__validation {
        max-width: calc(100vw - 40px);
        white-space: normal;
    }
}
</style>
