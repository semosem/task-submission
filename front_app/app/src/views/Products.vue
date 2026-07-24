<!-- Products.vue — Product list view
     
     Same pattern as Brands.vue. Uses <list-page-template> type="product".
-->
<template>
    <list-page-template :title="$t('products')" type="product">
        <template v-slot:header-actions>
            <create-product></create-product>
        </template>
    </list-page-template>
</template>

<script>
import CreateProduct from '@/components/dialogs/CreateProduct';

export default {
    name: 'products',
    components: {
        CreateProduct
    }
};
</script>
