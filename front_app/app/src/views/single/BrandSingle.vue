<!-- BrandSingle.vue — Brand detail view
     
     This is a REFERENCE single-item view. It demonstrates:
     1. Fetching a single item by ID via Brand.getID(id)
     2. Using <content-template> for the layout
     3. Using <list-tile> to display field values
     4. Using <edit-dialog> and <delete-dialog> for CRUD actions
     5. Showing related items (Products belonging to this Brand)
     6. Listening for refresh events via $bus
     
     The `id` prop comes from Vue Router (props: true in the route config).
-->
<template>
    <v-container style="padding: 0; margin: 0; max-width: 100%;">
        <v-layout wrap row>
            <v-flex xs12 md6>
                <content-template :title="$t('brand')">
                    <template v-slot:header-actions>
                        <edit-dialog
                            v-if="$store.getters.hasRole($roles.organization_admin, $roles.brand_write)"
                            :object="brandModel"
                            :id="id"
                            :refreshTarget="'refreshBrandPage'"
                        ></edit-dialog>
                        <delete-dialog
                            v-if="$store.getters.hasRole($roles.organization_admin, $roles.brand_write)"
                            :type="'brand'"
                            :id="id"
                            :backondelete="true"
                        ></delete-dialog>
                    </template>
                    <template v-slot:list-objects>
                        <list-tile :header="$t('name')" :content="brand.name" />
                        <list-tile :header="$t('description')" :content="brand.description" :allowgrow="true" />
                    </template>
                </content-template>
            </v-flex>
            <v-flex xs12 md6>
                <content-template :title="$t('products')" :loading="productsLoading">
                    <template v-slot:header-center>
                        <tm-pagination
                            v-if="maxProductPages > 1"
                            v-model="productPage"
                            :totalPages="maxProductPages"
                        />
                    </template>
                    <template v-slot:header-actions>
                        <create-product :brand="brand.id" :callback="getProducts"></create-product>
                    </template>
                    <template v-slot:list-objects>
                        <data-table
                            :headers="productObj.tableHeaders()"
                            :items="products"
                            :path="productObj.name"
                        />
                    </template>
                </content-template>
            </v-flex>
        </v-layout>
    </v-container>
</template>

<script>
import DataTable from '@/components/templates/DataTable';
import Brand from '@/api/models/brand';
import Product from '@/api/models/product';
import CreateProduct from '@/components/dialogs/CreateProduct';
import TmPagination from '@/components/core/Pagination';

export default {
    name: 'brandsingle',
    components: {
        DataTable,
        CreateProduct,
        TmPagination,
    },
    props: { id: { type: String, required: true } },
    data: () => ({
        brand: { id: null, name: null, description: null },
        brandModel: Brand,
        products: [],
        maxProductPages: 0,
        productPage: 1,
        productsLoading: false,
    }),
    computed: {
        productObj: function () {
            return Product;
        },
    },
    methods: {
        getBrand: function (id) {
            Brand.getID(id).then((response) => {
                this.brand = response;
                this.$bus.emit('overrideName', this.brand.name);
                this.getProducts();
            });
        },
        getProducts: function () {
            this.productsLoading = true;
            Product.search({ brand: this.brand.id }, this.productPage).then((response) => {
                this.products = response.entries;
                this.maxProductPages = response.maxPages;
                this.productsLoading = false;
            });
        },
        refreshContent: function () {
            this.getBrand(this.$props.id);
        },
    },
    watch: {
        productPage: function () {
            this.getProducts();
        },
    },
    mounted() {
        this.$bus.on('refreshBrandPage', this.refreshContent);
        this.refreshContent();
    },
    beforeDestroy() {
        this.$bus.off('refreshBrandPage', this.refreshContent);
    },
};
</script>
