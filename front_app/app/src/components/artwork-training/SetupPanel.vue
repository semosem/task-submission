<template>
    <draggable-panel
        class="setup-dock"
        :class="{ 'setup-dock--with-toolbar': previewReady }"
    >
        <template v-slot:header>
            <div class="panel-header">
                <span>{{ $t('artwork-training.steps.setup.title') }}</span>
                <strong>{{ setupReady ? $t('artwork-training.status.ready') : $t('artwork-training.status.required') }}</strong>
            </div>
        </template>
        <div class="setup-panel">
            <div v-if="step === 1" class="setup-tip-inline">
                <v-icon>info</v-icon>
                <span>{{ $t('artwork-training.help.setup') }}</span>
            </div>
            <product-picker
                :value="productId"
                @input="$emit('product-change', $event)"
            ></product-picker>
            <v-text-field
                :value="groupName"
                :label="$t('name') + ' *'"
                hide-details
                @input="$emit('name-change', $event)"
            ></v-text-field>
            <v-textarea
                :value="groupDescription"
                :label="$t('description')"
                rows="2"
                hide-details
                @input="$emit('description-change', $event)"
            ></v-textarea>

            <input
                ref="fileInput"
                class="file-input"
                type="file"
                accept="application/pdf,.pdf"
                @click="clearFileInput"
                @change="onFileChange"
            />
            <v-btn
                block
                depressed
                color="accent"
                class="setup-pdf-action"
                :loading="pdfLoading"
                @click="triggerFilePicker"
            >
                <v-icon class="setup-pdf-icon">picture_as_pdf</v-icon>
                <span class="setup-pdf-copy">
                    <small>{{ $t('artwork-training.labels.source-file') }}</small>
                    <span class="setup-pdf-label">
                        {{ pdfFileName || $t('artwork-training.actions.select-pdf') }}
                    </span>
                </span>
                <span v-if="previewReady" class="setup-pdf-change">
                    <v-icon small>sync</v-icon>
                    {{ $t('artwork-training.actions.change-pdf') }}
                </span>
            </v-btn>
            <div v-if="previewReady" class="pdf-status">
                <v-icon small>check_circle</v-icon>
                {{ pageCount || 1 }} {{ (pageCount || 1) === 1 ? $t('artwork-training.status.page-loaded') : $t('artwork-training.status.pages-loaded') }}
                {{ targetCount }} {{ targetCount === 1 ? $t('artwork-training.status.target-selected') : $t('artwork-training.status.targets-selected') }}
            </div>
            <v-alert v-if="pdfError" type="error" :value="true" outline>
                {{ pdfError }}
            </v-alert>
        </div>
    </draggable-panel>
</template>

<script>
import DraggablePanel from '@/components/artwork-training/DraggablePanel.vue';
import ProductPicker from '@/components/form/ProductPicker.vue';

export default {
    name: 'setuppanel',
    components: {
        DraggablePanel,
        ProductPicker,
    },
    props: {
        step: { type: Number, required: true },
        setupReady: { type: Boolean, required: true },
        previewReady: { type: Boolean, required: true },
        productId: { required: false },
        groupName: { type: String, required: true },
        groupDescription: { type: String, required: true },
        pdfLoading: { type: Boolean, required: true },
        pdfFileName: { type: String, required: true },
        pageCount: { type: Number, required: true },
        targetCount: { type: Number, required: true },
        pdfError: { type: String, required: true },
    },
    methods: {
        triggerFilePicker: function () {
            this.$refs.fileInput.click();
        },
        clearFileInput: function (event) {
            event.target.value = null;
        },
        onFileChange: function (event) {
            let file = event.target.files[0];
            if (file) {
                this.$emit('file-selected', file);
            }
        },
    },
};
</script>

<style>
.setup-dock {
    left: 20px;
    max-height: calc(100% - 96px);
    overflow: auto;
    transition: left 160ms ease;
    width: 270px;
}

.setup-dock--with-toolbar {
    left: 72px;
}

.panel-header {
    align-items: center;
    border-bottom: 1px solid rgba(255, 255, 255, 0.08);
    display: flex;
    justify-content: space-between;
    padding: 12px 14px;
}

.panel-header span {
    color: var(--artwork-text);
    font-size: 13px;
    font-weight: 700;
    text-transform: uppercase;
}

.panel-header strong {
    background: rgba(87, 201, 107, 0.14);
    border-radius: 12px;
    color: var(--artwork-secondary);
    font-size: 11px;
    padding: 3px 8px;
    text-transform: uppercase;
}

.setup-panel {
    padding: 12px 16px 16px;
}

.setup-panel .v-input {
    margin-top: 12px;
    padding-top: 0;
}

.setup-pdf-action {
    height: 54px;
    margin-top: 40px !important;
}

.setup-pdf-action .v-btn__content {
    justify-content: flex-start;
    min-width: 0;
    width: 100%;
}

.setup-pdf-icon {
    flex: 0 0 auto;
    margin-right: 10px;
}

.setup-pdf-copy {
    display: flex;
    flex: 1;
    flex-direction: column;
    min-width: 0;
    text-align: left;
    text-transform: none;
}

.setup-pdf-copy small {
    font-size: 9px;
    font-weight: 700;
    letter-spacing: 0.08em;
    line-height: 1.2;
    opacity: 0.72;
    text-transform: uppercase;
}

.setup-pdf-label {
    display: block;
    font-size: 12px;
    line-height: 1.35;
    overflow: hidden;
    text-align: left;
    text-overflow: ellipsis;
    white-space: nowrap;
}

.setup-pdf-change {
    align-items: center;
    border-left: 1px solid rgba(255, 255, 255, 0.24);
    display: flex;
    flex: 0 0 auto;
    font-size: 10px;
    margin-left: 10px;
    padding-left: 10px;
}

.setup-pdf-change .v-icon {
    color: inherit;
    font-size: 15px !important;
    margin-right: 4px;
}

.pdf-status {
    align-items: center;
    color: var(--artwork-secondary);
    display: flex;
    font-size: 12px;
    margin-top: 10px;
}

.pdf-status .v-icon {
    color: var(--artwork-secondary);
    margin-right: 6px;
}

.file-input {
    display: none;
}

.setup-tip-inline {
    align-items: flex-start;
    color: #b8c8cc;
    display: flex;
    font-size: 12px;
    line-height: 1.4;
    margin: 2px 0 12px;
}

.setup-tip-inline .v-icon {
    color: var(--artwork-secondary);
    font-size: 16px;
    margin-right: 7px;
    margin-top: 1px;
}

@media (max-width: 960px) {
    .setup-dock {
        order: 1;
        transition: none;
    }

    .setup-dock--with-toolbar {
        left: auto;
    }
}
</style>
