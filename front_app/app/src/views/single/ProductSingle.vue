<!-- ProductSingle.vue — Product detail view
     
     Demonstrates the relationship chain: Product → Brand, Product → Instances, Product → InstanceGroups.
     Fetches related items (instance groups, instances) and displays them in sub-sections.
-->
<template>
    <v-container style="padding: 0; max-width: 100%;">
        <v-layout row wrap>
            <!-- Product details -->
            <v-flex xs12 md6>
                <content-template :title="product ? product.name : ''">
                    <template v-slot:header-actions>
                        <edit-dialog
                            v-if="$store.getters.hasRole($roles.organization_admin, $roles.product_write)"
                            :object="productModel"
                            :id="id"
                            :refreshTarget="'refreshProductPage'"
                        ></edit-dialog>
                        <delete-dialog
                            v-if="$store.getters.hasRole($roles.organization_admin, $roles.product_write)"
                            :type="'product'"
                            :id="id"
                            :backondelete="true"
                        ></delete-dialog>
                        <a-btn
                            v-if="$store.getters.hasRole($roles.organization_admin, $roles.instance_write)"
                            color="primary"
                            icon="wallpaper"
                            :message="$t('artwork-training.title')"
                            :onclick="openArtworkTraining"
                        ></a-btn>
                    </template>
                    <template v-slot:list-objects>
                        <list-tile :header="$t('description')" :content="product ? product.description : ''" :allowgrow="true" />
                        <list-tile :header="$t('brand')" :content="product ? product.brand_name : ''" />
                    </template>
                </content-template>
            </v-flex>

            <!-- Instance Groups -->
            <v-flex xs12 md6>
                <content-template :title="$t('instance-groups')" :loading="groupsLoading" twoBars>
                    <template v-slot:header-sub>
                        <v-spacer />
                        <tm-pagination v-if="groupsPageCount > 1" v-model="groupsPage" :totalPages="groupsPageCount" />
                    </template>
                    <template v-slot:list-objects>
                        <data-table :items="groups" :path="'instance-groups'" :headers="instanceGroupHeaders" />
                    </template>
                </content-template>

                <!-- Instances -->
                <content-template :title="$t('instances')" :loading="instancesLoading" twoBars>
                    <template v-slot:header-sub>
                        <v-spacer />
                        <tm-pagination v-if="instancesPageCount > 1" v-model="instancesPage" :totalPages="instancesPageCount" />
                    </template>
                    <template v-slot:list-objects>
                        <data-table :items="instances" :path="'instances'" :headers="instanceHeaders" />
                    </template>
                </content-template>
            </v-flex>
        </v-layout>
    </v-container>
</template>

<script>
import Product from '@/api/models/product';
import DataTable from '@/components/templates/DataTable';
import TmPagination from '@/components/core/Pagination';

// NOTE: These models need to be implemented by the candidate.
// Until then, the instance groups and instances sections won't load data.
let Instance = null;
let InstanceGroup = null;

try {
    Instance = require('@/api/models/instance').default;
} catch (e) {
    console.warn('Instance model not yet implemented');
}

try {
    InstanceGroup = require('@/api/models/grouping/instancegroup').default;
} catch (e) {
    console.warn('InstanceGroup model not yet implemented');
}

export default {
    name: 'productsingle',
    components: { DataTable, TmPagination },
    props: { id: { type: String, required: true } },
    data: () => ({
        product: null,
        productModel: Product,
        instances: [],
        instancesPage: 1,
        instancesPageCount: 1,
        instancesLoading: false,
        groups: [],
        groupsPage: 1,
        groupsPageCount: 1,
        groupsLoading: false,
        instanceHeaders: Instance ? Instance.tableHeaders() : [],
        instanceGroupHeaders: InstanceGroup ? InstanceGroup.tableHeaders() : [],
    }),
    methods: {
        getProduct: function () {
            Product.getID(this.$props.id).then((response) => {
                this.product = response;
                this.$bus.emit('overrideName', this.product.name);
                this.getProductInstances();
                this.getProductInstanceGroups();
            });
        },
        getProductInstances: function () {
            if (!Instance) return;
            this.instancesLoading = true;
            Instance.search({ product: this.$props.id }, this.instancesPage).then((response) => {
                this.instances = response.entries;
                this.instancesPageCount = response.maxPages;
                this.instancesLoading = false;
            });
        },
        getProductInstanceGroups: function () {
            if (!InstanceGroup) return;
            this.groupsLoading = true;
            InstanceGroup.search({ product: this.$props.id }, this.groupsPage).then((response) => {
                this.groups = response.entries;
                this.groupsPageCount = response.maxPages;
                this.groupsLoading = false;
            });
        },
        refreshContent: function () {
            this.getProduct();
        },
        openArtworkTraining: function () {
            this.$router.push({ name: 'artwork-training.title', query: { product: this.$props.id } });
        },
    },
    watch: {
        instancesPage: function () {
            this.getProductInstances();
        },
        groupsPage: function () {
            this.getProductInstanceGroups();
        },
    },
    mounted() {
        this.$bus.on('refreshProductPage', this.refreshContent);
        this.refreshContent();
    },
    beforeDestroy() {
        this.$bus.off('refreshProductPage', this.refreshContent);
    },
};
</script>
