<template>
    <ol class="artwork-stepper">
        <li
            v-for="item in steps"
            :key="item.id"
            class="artwork-stepper-item"
            :class="{ active: currentStep === item.id, complete: currentStep > item.id }"
        >
            <button
                type="button"
                class="artwork-stepper-step"
                @click="$emit('select', item.id)"
            >
                <span class="artwork-stepper-node">
                    <v-icon v-if="currentStep > item.id">check</v-icon>
                    <span v-else>{{ item.id }}</span>
                </span>
                <span class="artwork-stepper-label">{{ $t(item.titleKey) }}</span>
            </button>
            <span v-if="item.id < steps.length" class="artwork-stepper-connector"></span>
        </li>
    </ol>
</template>

<script>
export default {
    name: 'artworktrainingstepper',
    props: {
        steps: { type: Array, required: true },
        currentStep: { type: Number, required: true },
    },
};
</script>

<style>
.artwork-stepper {
    align-items: center;
    display: grid;
    flex: 1;
    grid-template-columns: repeat(4, minmax(0, 1fr)) auto;
    height: 100%;
    list-style: none;
    margin: 0;
    min-width: 0;
    padding: 0;
}

.artwork-stepper-item {
    align-items: center;
    display: flex;
    min-width: 0;
}

.artwork-stepper-step {
    align-items: center;
    background: transparent;
    border: 0;
    color: #8da1a8;
    cursor: pointer;
    display: flex;
    min-width: 0;
    padding: 0;
    text-align: left;
}

.artwork-stepper-node {
    align-items: center;
    background: var(--artwork-neutral-raised, #28272c);
    border: 1px solid rgba(141, 161, 168, 0.24);
    border-radius: 50%;
    color: #9cafb6;
    display: flex;
    flex: 0 0 auto;
    font-size: 13px;
    font-weight: 700;
    height: 32px;
    justify-content: center;
    width: 32px;
}

.artwork-stepper-item.complete .artwork-stepper-node {
    background: var(--artwork-secondary, #4caf50);
    border-color: var(--artwork-secondary, #4caf50);
    color: #fff;
}

.artwork-stepper-item.active .artwork-stepper-node {
    background: var(--artwork-primary, #003399);
    border-color: var(--artwork-tertiary, #0066ff);
    color: #fff;
}

.artwork-stepper-node .v-icon {
    color: #fff;
    font-size: 19px;
}

.artwork-stepper-label {
    color: #e5e3e9;
    display: block;
    font-size: 13px;
    font-weight: 800;
    letter-spacing: 0.01em;
    margin-left: 8px;
    overflow: hidden;
    text-overflow: ellipsis;
    white-space: nowrap;
}

.artwork-stepper-item.active .artwork-stepper-label {
    color: #fff;
}

.artwork-stepper-connector {
    background: rgba(141, 161, 168, 0.28);
    display: block;
    flex: 1;
    height: 2px;
    margin: 0 14px 0 12px;
    min-width: 24px;
}

.artwork-stepper-item.complete .artwork-stepper-connector {
    background: rgba(76, 175, 80, 0.72);
}

@media (max-width: 960px) {
    .artwork-stepper {
        grid-template-columns: 1fr;
        height: auto;
        row-gap: 8px;
    }

    .artwork-stepper-connector {
        display: none;
    }
}
</style>
