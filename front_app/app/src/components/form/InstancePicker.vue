<!-- InstancePicker.vue — Autocomplete picker for selecting an instance
     
     TODO (Bonus): Implement this component following the same pattern as BrandPicker.vue
     
     This is a bonus task. Follow the BrandPicker pattern but use the Instance model.
-->
<template>
    <v-autocomplete
        v-model="input"
        :items="items"
        :search-input.sync="search"
        hide-no-data
        hide-selected
        clearable
        height="42px"
        item-text="title"
        item-value="value"
        :label="$t('instance')"
    ></v-autocomplete>
</template>

<script>
// TODO: Import Instance model
// import Instance from '@/api/models/instance';

export default {
    name: 'instancepicker',
    props: {
        value: { required: true },
    },
    data: () => ({
        input: null,
        search: '',
        items: [],
        initialized: false,
    }),
    methods: {
        getItems: function () {
            // TODO: Implement — follow BrandPicker pattern
        },
    },
    watch: {
        search: function () {
            if (this.initialized) {
                this.getItems();
            }
            this.initialized = true;
        },
        value: function (val) {
            this.input = val;
        },
        input: function (val) {
            this.$emit('input', val);
        },
    },
    mounted() {
        this.input = this.value;
        this.getItems();
    },
};
</script>
