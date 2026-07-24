<!-- InstanceSingle.vue — Instance detail view
     
     TODO: Implement this view following the same pattern as BrandSingle.vue and ProductSingle.vue
     
     Steps:
     1. Import the Instance model
     2. Fetch instance data by ID using Instance.getID(id)
     3. Display instance fields using <content-template> and <list-tile>
     4. Add edit and delete buttons
     5. Show related scan groups if desired (bonus)
     
     Hints:
     - Instance fields to display: name, product_name, package_type, threshold, active
     - The `id` prop comes from Vue Router (props: true in route config)
     - Use this.$bus.emit('overrideName', ...) to update the breadcrumb
-->
<template>
    <v-container style="padding: 0; max-width: 100%;">
        <v-layout wrap row>
            <v-flex xs12 md6>
                <content-template :title="$t('instance')">
                    <!-- TODO: Add edit-dialog and delete-dialog in header-actions slot -->
                    <template v-slot:list-objects>
                        <!-- TODO: Display instance fields using <list-tile> components -->
                        <list-tile :header="$t('name')" :content="'TODO: Implement this view'" />
                    </template>
                </content-template>
            </v-flex>
        </v-layout>
    </v-container>
</template>

<script>
// TODO: Import Instance model
// import Instance from '@/api/models/instance';

export default {
    name: 'instancingle',
    props: { id: { type: String, required: true } },
    data: () => ({
        instance: null,
    }),
    methods: {
        // TODO: Implement getInstance method
        // TODO: Implement refreshContent method
    },
    mounted() {
        // TODO: Fetch instance data and listen for refresh events
    },
};
</script>
