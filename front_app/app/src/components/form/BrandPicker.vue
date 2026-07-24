<!-- BrandPicker.vue — Autocomplete picker for selecting a brand
     
     This is a form component that provides search-as-you-type brand selection.
     It fetches brands from the API via Brand.search() and displays results
     in a Vuetify v-autocomplete dropdown.
     
     The v-model pattern:
     - Receives value via `value` prop
     - Emits changes via this.$emit('input', val)
     - This enables standard v-model binding: <brand-picker v-model="form.brand_id">
-->
<template v-if="$store.getters.hasRole($roles.organization_read_only, $roles.brand_read)">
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
        :label="label || $t('brand')"
    ></v-autocomplete>
</template>

<script>
import Brand from '@/api/models/brand';

export default {
    name: 'brandpicker',
    props: {
        value: { required: true },
        label: { type: String, required: false },
    },
    data: () => ({
        input: null,
        search: '',
        items: [],
        initialized: false,
    }),
    methods: {
        getItems: function () {
            let inputInResults = false;
            let filters = { name: this.search };

            Brand.search(filters, 1).then((response) => {
                this.items = [];
                let content = response.entries;
                for (let i in content) {
                    let entry = { title: content[i].name, value: content[i].public_id };
                    this.items.push(entry);
                    if (entry.value == this.input) {
                        inputInResults = true;
                    }
                }
                // If the selected value isn't in search results, fetch it directly
                if (!inputInResults && this.input != null) {
                    Brand.getID(this.input).then((response) => {
                        this.items.push({ title: response.name, value: response.public_id });
                    });
                }
            });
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
            if (val != null) {
                let inputInResults = this.items.some(item => item.value == this.input);
                if (!inputInResults) {
                    this.getItems();
                }
            }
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
