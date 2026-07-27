<template>
    <div class="target-list">
        <div v-if="activeTarget && editableDetails" class="surface-details-editor">
            <v-select
                :value="activeTarget.role || 'other'"
                :items="surfaceRoles"
                item-text="label"
                item-value="key"
                :label="$t('artwork-training.labels.surface-role')"
                hide-details
                @change="$emit('update-role', { id: activeTarget.id, role: $event })"
            ></v-select>
            <v-text-field
                :value="activeTarget.name"
                :label="$t('artwork-training.labels.surface-name')"
                hide-details
                @change="$emit('update-name', { id: activeTarget.id, name: $event })"
            ></v-text-field>
        </div>
        <div class="target-rows">
            <div v-if="targets.length === 0" class="empty-targets">
                <v-icon>crop_free</v-icon>
                <strong>{{ $t('artwork-training.help.no-targets') }}</strong>
                <span>{{ $t('artwork-training.help.no-targets-help') }}</span>
            </div>
            <div
                v-for="target in targets"
                :key="target.id"
                class="target-row"
                :class="{ active: activeTargetId === target.id }"
            >
                <button type="button" class="target-row-main" @click="$emit('select', target.id)">
                    <span class="target-name">
                        <strong>{{ target.name }}</strong>
                        <em v-if="showMetadata || (target.role && target.role !== 'other')">
                            {{ roleLabel(target) }}
                        </em>
                        <em v-if="target.source === 'detected'" class="detected">
                            {{ $t('artwork-training.labels.detected') }}
                        </em>
                        <em v-if="showReviewStatus && target.reviewed" class="reviewed">
                            {{ $t('artwork-training.status.reviewed') }}
                        </em>
                    </span>
                    <small v-if="showMetadata">
                        {{ $t('artwork-training.labels.page') }} {{ target.page }}
                        <template v-if="maskCount(target)">
                            · {{ maskCount(target) }} {{ maskCount(target) === 1 ? $t('artwork-training.labels.mask') : $t('artwork-training.labels.masks') }}
                        </template>
                    </small>
                </button>
                <v-btn
                    v-if="allowRemove"
                    icon
                    small
                    flat
                    :aria-label="$t('delete') + ' ' + target.name"
                    @click.stop="$emit('remove', target.id)"
                >
                    <v-icon small>delete</v-icon>
                </v-btn>
            </div>
        </div>
    </div>
</template>

<script>
export default {
    name: 'verificationsurfacelist',
    props: {
        targets: { type: Array, required: true },
        activeTargetId: { required: false },
        showReviewStatus: { type: Boolean, default: false },
        showMetadata: { type: Boolean, default: true },
        editableDetails: { type: Boolean, default: true },
        allowRemove: { type: Boolean, default: true },
        surfaceRoles: { type: Array, required: true },
    },
    computed: {
        activeTarget: function () {
            return this.targets.find(target => target.id === this.activeTargetId) || null;
        },
    },
    methods: {
        maskCount: function (target) {
            return target.masks ? target.masks.length : 0;
        },
        roleLabel: function (target) {
            let role = this.surfaceRoles.find(item => item.key === target.role);
            return role ? role.label : this.$t('artwork-training.surface-roles.other');
        },
    },
};
</script>

<style>
.target-list {
    display: flex;
    flex-direction: column;
    margin: 4px 0 12px;
    min-height: 0;
}

.target-rows {
    margin-top: 16px;
    max-height: 300px;
    overflow-y: auto;
    padding-right: 3px;
}

.surface-details-editor {
    border-bottom: 1px solid rgba(255, 255, 255, 0.1);
    padding: 6px 0 18px;
}

.surface-details-editor .v-input {
    margin-top: 12px;
    padding-top: 0;
}

.surface-details-editor .v-input + .v-input {
    margin-top: 20px;
}

.surface-details-editor .v-label {
    color: #9fb1b7;
}

.surface-details-editor input,
.surface-details-editor .v-select__selection {
    color: #edf3f4;
    font-size: 13px;
}

.empty-targets {
    align-items: center;
    color: #9fb1b7;
    display: flex;
    flex-direction: column;
    padding: 24px 12px;
    text-align: center;
}

.empty-targets .v-icon {
    color: #8da1a8;
    font-size: 28px;
    margin-bottom: 8px;
}

.empty-targets strong {
    color: #edf3f4;
    font-size: 13px;
}

.empty-targets span {
    font-size: 12px;
    line-height: 1.4;
    margin-top: 4px;
}

.target-row {
    align-items: center;
    background: rgba(255, 255, 255, 0.05);
    border: 1px solid rgba(255, 255, 255, 0.1);
    border-radius: 6px;
    display: flex;
    justify-content: space-between;
    margin-bottom: 8px;
    min-height: 46px;
    overflow: hidden;
    padding: 0 2px 0 0;
    width: 100%;
}

.target-row.active {
    background: rgba(0, 102, 255, 0.12);
    border-color: var(--artwork-tertiary, #0066ff);
    box-shadow: inset 3px 0 0 var(--artwork-tertiary, #0066ff);
}

.target-row-main {
    background: transparent;
    border: 0;
    cursor: pointer;
    flex: 1;
    min-width: 0;
    padding: 7px 8px 7px 12px;
    text-align: left;
}

.target-row small {
    color: #9fb1b7;
    display: block;
    font-size: 12px;
    margin-top: 4px;
}

.target-name {
    align-items: center;
    display: flex;
    flex-wrap: wrap;
    gap: 4px;
    line-height: 1.2;
}

.target-row strong {
    color: #edf3f4;
    font-size: 13px;
    margin-right: 2px;
    overflow: hidden;
    text-overflow: ellipsis;
    white-space: nowrap;
}

.target-row .v-btn {
    color: #9fb1b7;
    margin: 0;
}

.target-row em {
    background: rgba(0, 102, 255, 0.16);
    border-radius: 10px;
    color: #9db9ff;
    font-size: 10px;
    font-style: normal;
    padding: 2px 6px;
    text-transform: uppercase;
}

.target-row em.detected {
    background: rgba(47, 163, 143, 0.16);
    color: #73cfbf;
}

.target-row em.reviewed {
    background: rgba(76, 175, 80, 0.16);
    color: #78d47d;
}
</style>
