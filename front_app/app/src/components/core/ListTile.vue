<!-- ListTile.vue — Displays a label/value pair in a v-list
     
     Used in single-item detail views to show individual fields like:
     <list-tile :header="'Name'" :content="brand.name" />
-->
<template>
    <v-list-tile :href="path" :class="allowgrow ? 'adjust-height' : null">
        <v-list-tile-content>
            <v-list-tile-sub-title>{{ header }}</v-list-tile-sub-title>
            <v-list-tile-title v-html="content !== null && content !== undefined ? content : '-'" :class="allowgrow ? 'allow-grow' : null"></v-list-tile-title>
        </v-list-tile-content>
    </v-list-tile>
</template>

<script>
export default {
    name: 'listtile',
    props: {
        header: { type: String, required: true },
        content: { required: true },
        href: { type: String, required: false },
        allowgrow: { type: Boolean, default: false, required: false },
    },
    computed: {
        path: function () {
            if (this.$props.href != null) {
                return '/#' + this.$props.href;
            }
            return null;
        },
    },
};
</script>

<style>
.allow-grow {
    text-overflow: unset;
    white-space: inherit;
    overflow: auto;
    height: fit-content;
}
.adjust-height {
    height: unset;
}
</style>
