<template>
    <v-layout row wrap class="tm-filters">
        <template v-for="key in Object.keys(search)">
            <!-- Brand picker filter -->
            <template v-if="searchTypes[key] == 'brand'">
                <v-flex xs12 sm6 md4 lg2 style="padding: 0px 10px" :key="key">
                    <brand-picker v-model="search[key]"></brand-picker>
                </v-flex>
            </template>
            <!-- Product picker filter -->
            <template v-else-if="searchTypes[key] == 'product_single'">
                <v-flex xs12 sm6 md4 lg2 style="padding: 0px 10px" :key="key">
                    <brand-picker v-model="search[key]" :label="$t('product')"></brand-picker>
                    <!-- TODO (Candidate): Replace with a ProductPicker component -->
                </v-flex>
            </template>
            <!-- Hidden field -->
            <template v-else-if="searchTypes[key] == 'hidden'">
            </template>
            <!-- Default: plain text field -->
            <template v-else>
                <v-flex xs12 sm6 md4 lg2 style="padding: 0px 10px" :key="key">
                    <v-text-field
                        :label="$t(key)"
                        v-model="search[key]"
                    ></v-text-field>
                </v-flex>
            </template>
        </template>
    </v-layout>
</template>

<script>
// Filters.vue — Generates search input fields based on model searchFields() types.
//
// How it works:
//   - Receives `value` (search object) and `searchTypes` (field type map) as props.
//   - Iterates over the keys in the search object.
//   - Renders the appropriate input component based on the searchType for that key.
//   - For simple string types, renders a v-text-field.
//   - For pickers like 'brand', renders the BrandPicker component.
//
// NOTE: The search object is passed by reference (it's an object), so changes
//       are reflected in the parent without needing $emit. This deviates from
//       Vue best practices but matches the pattern in the main project.

export default {
    data: () => ({
        search: [],
    }),
    name: 'filters',
    props: {
        value: {
            required: true,
        },
        searchTypes: {
            required: true,
        },
    },
    watch: {
        value: function (val) {
            if (val != null) {
                this.search = val;
            }
        },
    },
    mounted() {
        this.search = this.$props.value;
    },
};
</script>
