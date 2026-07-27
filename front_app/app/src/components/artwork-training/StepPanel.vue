<template>
    <draggable-panel class="context-dock">
        <template v-slot:header>
            <div class="review-header">
                <div>
                    <h3>{{ $t(activeStep.titleKey) }}</h3>
                    <p>{{ $t(activeStep.captionKey) }}</p>
                </div>
                <v-icon>open_with</v-icon>
            </div>
        </template>

        <template v-if="step === 2">
            <verification-surface-list
                :targets="targets"
                :active-target-id="activeTargetId"
                :surface-roles="surfaceRoles"
                :show-metadata="false"
                @select="$emit('select-target', $event)"
                @remove="$emit('remove-target', $event)"
                @update-role="$emit('update-role', $event)"
                @update-name="$emit('update-name', $event)"
            ></verification-surface-list>
        </template>

        <template v-if="step === 3">
            <verification-surface-list
                :targets="targets"
                :active-target-id="activeTargetId"
                :surface-roles="surfaceRoles"
                :show-review-status="true"
                :editable-details="false"
                :allow-remove="false"
                @select="$emit('select-target', $event)"
            ></verification-surface-list>
            <div class="surface-review-actions">
                <v-btn
                    icon
                    depressed
                    :disabled="activeTargetIndex <= 0"
                    @click="$emit('select-adjacent', -1)"
                >
                    <v-icon>chevron_left</v-icon>
                </v-btn>
                <v-btn
                    depressed
                    color="secondary"
                    :disabled="!selectedTarget"
                    @click="$emit('mark-reviewed')"
                >
                    <v-icon left>check</v-icon>
                    {{ selectedTarget && selectedTarget.reviewed
                        ? $t('artwork-training.status.reviewed')
                        : $t('artwork-training.actions.mark-reviewed') }}
                </v-btn>
                <v-btn
                    icon
                    depressed
                    :disabled="activeTargetIndex < 0 || activeTargetIndex >= targets.length - 1"
                    @click="$emit('select-adjacent', 1)"
                >
                    <v-icon>chevron_right</v-icon>
                </v-btn>
            </div>
        </template>

        <template v-if="step === 4">
            <v-alert v-if="!selectedTarget" type="warning" :value="true" outline>
                {{ $t('artwork-training.help.select-target-for-mask') }}
            </v-alert>
            <template v-else>
                <v-select
                    class="mask-target-select"
                    :value="activeTargetId"
                    :items="targets"
                    item-text="name"
                    item-value="id"
                    :label="$t('artwork-training.labels.surface-to-mask')"
                    hide-details
                    @change="$emit('select-mask-target', $event)"
                ></v-select>
                <div v-if="selectedTarget.masks.length" class="mask-list">
                    <div
                        v-for="(mask, index) in selectedTarget.masks"
                        :key="mask.id"
                        class="mask-row"
                        :class="{ active: activeMaskId === mask.id }"
                    >
                        <button type="button" @click="$emit('select-mask', mask.id)">
                            <strong>{{ mask.name || $t('artwork-training.labels.mask-name') + ' ' + (index + 1) }}</strong>
                        </button>
                        <v-btn
                            icon
                            small
                            flat
                            :aria-label="$t('delete') + ' ' + (mask.name || $t('artwork-training.labels.mask-name') + ' ' + (index + 1))"
                            @click="$emit('remove-mask', mask.id)"
                        >
                            <v-icon small>delete</v-icon>
                        </v-btn>
                    </div>
                    <v-btn
                        small
                        flat
                        class="clear-masks-action"
                        @click="$emit('clear-masks')"
                    >
                        <v-icon small left>delete_sweep</v-icon>
                        {{ $t('artwork-training.actions.clear-target-masks') }}
                    </v-btn>
                </div>
                <div v-else class="mask-empty">
                    <v-icon>texture</v-icon>
                    <strong>{{ $t('artwork-training.help.no-masks') }}</strong>
                    <span>{{ $t('artwork-training.help.edit-masks') }}</span>
                </div>
            </template>
        </template>

        <template v-if="step === 5">
            <v-alert v-if="submitError" type="error" :value="true" outline>
                {{ submitError }}
            </v-alert>
            <div class="confirmation-summary">
                <div>
                    <span>{{ $t('product') }}</span>
                    <strong>{{ productName }}</strong>
                </div>
                <div>
                    <span>{{ $t('artwork-training.labels.source-file') }}</span>
                    <strong>{{ pdfFileName }}</strong>
                </div>
                <div>
                    <span>{{ $t('artwork-training.labels.verification-surfaces') }}</span>
                    <strong>{{ targets.length }}</strong>
                </div>
                <div>
                    <span>{{ $t('artwork-training.labels.variable-data-masks') }}</span>
                    <strong>{{ totalMaskCount }}</strong>
                </div>
            </div>
            <div class="layer-confirmation">
                <h4>{{ $t('artwork-training.layers.title') }}</h4>
                <p>{{ $t('artwork-training.layers.help') }}</p>
                <div class="training-layer-selector">
                    <v-checkbox
                        v-for="layer in trainingLayers"
                        :key="layer.key"
                        :input-value="layer.enabled"
                        :label="$t(layer.titleKey)"
                        color="secondary"
                        hide-details
                        @change="$emit('toggle-training-layer', layer.key)"
                    ></v-checkbox>
                </div>
                <small v-if="enabledTrainingLayers.length === 0">
                    {{ $t('artwork-training.layers.required') }}
                </small>
            </div>
        </template>
    </draggable-panel>
</template>

<script>
import DraggablePanel from '@/components/artwork-training/DraggablePanel.vue';
import VerificationSurfaceList from '@/components/artwork-training/VerificationSurfaceList.vue';

export default {
    name: 'steppanel',
    components: {
        DraggablePanel,
        VerificationSurfaceList,
    },
    props: {
        step: { type: Number, required: true },
        activeStep: { type: Object, required: true },
        targets: { type: Array, required: true },
        activeTargetId: { required: false },
        activeMaskId: { required: false },
        selectedTarget: { required: false },
        activeTargetIndex: { type: Number, required: true },
        surfaceRoles: { type: Array, required: true },
        submitError: { type: String, required: true },
        productName: { type: String, required: true },
        pdfFileName: { type: String, required: true },
        totalMaskCount: { type: Number, required: true },
        trainingLayers: { type: Array, required: true },
        enabledTrainingLayers: { type: Array, required: true },
    },
};
</script>

<style>
.context-dock {
    display: flex;
    flex-direction: column;
    max-height: calc(100% - 132px);
    overflow: auto;
    padding: 14px;
    right: 20px;
    width: 292px;
}

.review-header {
    align-items: flex-start;
    border-bottom: 1px solid rgba(255, 255, 255, 0.08);
    display: flex;
    justify-content: space-between;
    margin: -14px -14px 12px;
    padding: 14px;
}

.review-header h3 {
    color: #fff;
    font-size: 18px;
    margin: 0;
}

.review-header p {
    color: #8da1a8;
    font-size: 13px;
}

.review-header .v-icon {
    color: #8da1a8;
    font-size: 18px;
    margin-top: 2px;
}

.surface-review-actions {
    align-items: center;
    display: flex;
    justify-content: space-between;
}

.surface-review-actions .v-btn {
    margin: 0;
}

.mask-target-select {
    margin-bottom: 14px;
}

.mask-empty {
    align-items: center;
    color: #9fb1b7;
    display: flex;
    flex-direction: column;
    padding: 24px 12px 20px;
    text-align: center;
}

.mask-empty .v-icon {
    color: #f08b73;
    font-size: 28px;
    margin-bottom: 8px;
}

.mask-empty strong {
    color: #edf3f4;
    font-size: 13px;
}

.mask-empty span {
    font-size: 12px;
    line-height: 1.45;
    margin-top: 4px;
}

.mask-list {
    margin: 4px 0 0;
    max-height: 240px;
    overflow: auto;
}

.mask-row {
    align-items: center;
    background: rgba(255, 255, 255, 0.08);
    border: 1px solid rgba(255, 255, 255, 0.12);
    border-radius: 5px;
    display: flex;
    margin-bottom: 6px;
}

.mask-row.active {
    border-color: #f26d4d;
    box-shadow: inset 3px 0 0 #f26d4d;
}

.mask-row > button {
    background: transparent;
    border: 0;
    color: #edf3f4;
    cursor: pointer;
    flex: 1;
    padding: 10px 12px;
    text-align: left;
}

.mask-row .v-btn {
    color: #b8c8cc;
    margin: 0 2px;
}

.clear-masks-action {
    color: #b8c8cc;
    margin: 4px 0 0 !important;
}

.confirmation-summary {
    background: rgba(255, 255, 255, 0.06);
    border: 1px solid rgba(255, 255, 255, 0.12);
    border-radius: 6px;
    margin-bottom: 14px;
    padding: 4px 12px;
}

.confirmation-summary > div {
    align-items: center;
    border-bottom: 1px solid rgba(255, 255, 255, 0.08);
    display: flex;
    justify-content: space-between;
    padding: 8px 0;
}

.confirmation-summary > div:last-child {
    border-bottom: 0;
}

.confirmation-summary span {
    color: #9fb1b7;
    font-size: 11px;
}

.confirmation-summary strong {
    color: #edf3f4;
    font-size: 12px;
    max-width: 150px;
    overflow: hidden;
    text-align: right;
    text-overflow: ellipsis;
    white-space: nowrap;
}

.layer-confirmation h4 {
    color: #fff;
    font-size: 13px;
    margin: 0 0 4px;
}

.layer-confirmation p {
    color: #9fb1b7;
    font-size: 12px;
    line-height: 1.4;
    margin: 0 0 10px;
}

.layer-confirmation > small {
    color: #f0a28f;
    display: block;
    font-size: 11px;
    margin-top: 8px;
}

.training-layer-selector {
    display: grid;
    gap: 4px 12px;
    grid-template-columns: 1fr 1fr;
}

.training-layer-selector .v-input {
    margin: 0;
}

@media (max-width: 960px) {
    .context-dock {
        order: 3;
    }
}

@media (max-width: 520px) {
    .training-layer-selector {
        grid-template-columns: 1fr;
    }
}
</style>
