<!-- Brands.vue — Brand list view
     
     This is a REFERENCE view. Study how simple it is:
     1. Uses <list-page-template> with type="brand" to auto-generate the table.
     2. The template looks up "brand" in objects.js → gets the Brand model.
     3. The model defines tableHeaders(), searchFields(), search(), getList().
     4. Slots add custom header actions (CreateBrand button).
     
     To create a new list view for another model, follow this exact pattern.
-->
<template>
    <list-page-template :title="$t('brands')" type="brand">
        <template v-slot:header-actions>
            <create-brand></create-brand>
        </template>
    </list-page-template>
</template>

<script>
import CreateBrand from '@/components/dialogs/CreateBrand';

export default {
    name: 'brands',
    components: {
        CreateBrand
    }
};
</script>
