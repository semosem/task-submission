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
import Product from '@/api/models/product';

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
            let inputInResults = false;
            let filters = { name: this.search };

            Product.search(filters, 1).then((response) => {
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
                    Product.getID(this.input).then((response) => {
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
