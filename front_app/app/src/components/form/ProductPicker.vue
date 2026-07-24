<!-- ProductPicker.vue — Autocomplete picker for selecting a product
     
     TODO: Implement this component following the same pattern as BrandPicker.vue
     
     Steps:
     1. Import the Product model
     2. Implement getItems() to search products via Product.search()
     3. Wire up v-autocomplete with proper item-text/item-value
     4. Emit changes via this.$emit('input', val) for v-model support
     5. Handle the case where selected value isn't in search results
     
     Hint: Copy BrandPicker.vue and replace Brand references with Product.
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
        :label="$t('product')"
    ></v-autocomplete>
</template>

<script>
// TODO: Import Product model
// import Product from '@/api/models/product';

export default {
    name: 'productpicker',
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
        // TODO: Implement getItems — fetch products via Product.search()
        getItems: function () {
            // Follow the pattern from BrandPicker.vue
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
