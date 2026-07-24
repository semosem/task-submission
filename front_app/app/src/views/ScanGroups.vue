<!-- ScanGroups.vue — Scan Group (Inspection) list view
     
     TODO: Implement this view following the same pattern as Brands.vue
     
     Steps:
     1. Use <list-page-template> with type="scan_group"
     2. Make sure the ScanGroup model is registered in objects.js
-->
<template>
    <list-page-template :title="$t('inspections')" type="scan_group">
        <!-- TODO: Add header-actions slot if needed -->
    </list-page-template>
</template>

<script>
export default {
    name: 'scangroups',
};
</script>
