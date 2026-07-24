<!-- Scans.vue — Scan (Results) list view
     
     TODO: Implement this view following the same pattern as Brands.vue
     
     Steps:
     1. Use <list-page-template> with type="scan"
     2. Make sure the Scan model is registered in objects.js
-->
<template>
    <list-page-template :title="$t('results')" type="scan">
        <!-- TODO: Add header-actions slot if needed -->
    </list-page-template>
</template>

<script>
export default {
    name: 'scans',
};
</script>
