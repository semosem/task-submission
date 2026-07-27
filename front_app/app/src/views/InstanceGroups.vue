<!-- InstanceGroups.vue — Instance Group list view
     
     TODO: Implement this view following the same pattern as Brands.vue
     
     Steps:
     1. Use <list-page-template> with type="instance_group"
     2. Add a create button in the header-actions slot (bonus task)
     3. Make sure the InstanceGroup model is registered in objects.js
-->
<template>
    <list-page-template :title="$t('instance-groups')" type="instance_group">
        <!-- TODO: Add header-actions slot with a create button -->
        <template v-slot:header-actions>
            <a-btn
                v-if="$store.getters.hasRole($roles.organization_admin, $roles.instance_write)"
                color="primary"
                icon="wallpaper"
                :message="$t('artwork-training.title')"
                :onclick="openArtworkTraining"
            ></a-btn>
        </template>
    </list-page-template>
</template>

<script>
export default {
    name: 'instancegroups',
    methods: {
        openArtworkTraining: function () {
            this.$router.push({ name: 'artwork-training.title' });
        },
    },
};
</script>
