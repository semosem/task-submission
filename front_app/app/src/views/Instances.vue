<!-- Instances.vue — Instance list view
     
     TODO: Implement this view following the same pattern as Brands.vue and Products.vue
     
     Steps:
     1. Use <list-page-template> with type="instance"
     2. Make sure the Instance model is registered in objects.js
-->
<template>
    <list-page-template :title="$t('instances')" type="instance">
        <!-- TODO: Add header-actions slot with create button if needed -->
    </list-page-template>
</template>

<script>
export default {
    name: 'instances',
};
</script>
