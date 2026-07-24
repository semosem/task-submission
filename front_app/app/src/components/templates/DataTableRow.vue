<!-- DataTableRow — renders a single row in the data table -->
<template>
    <tr :class="{ navigable: canNavigate }">
        <td v-if="canSelect">
            <v-checkbox v-model="properties.selected" primary hide-details color="primary"></v-checkbox>
        </td>
        <td v-for="header in headers"
            :key="header.value"
            @click.stop="canNavigate ? $router.push('/' + path + '/' + properties.item.id) : null"
        >
            <template v-if="header.type == 'icon'">
                <v-tooltip bottom lazy>
                    <template v-slot:activator="{ on }">
                        <v-icon v-on="on" :color="properties.item[header.value] ? properties.item[header.value].color : ''">
                            {{ properties.item[header.value] ? properties.item[header.value].name : '' }}
                        </v-icon>
                    </template>
                    <span>{{ properties.item[header.value] ? properties.item[header.value].tooltip : '' }}</span>
                </v-tooltip>
            </template>
            <template v-else>
                {{ properties.item[header.value] }}
            </template>
        </td>
    </tr>
</template>
<script>
export default {
    name: 'datatablerow',
    props: {
        canSelect: { required: false, default: false },
        canNavigate: { required: false, default: true },
        path: { required: true },
        properties: { required: true },
        headers: { required: true }
    }
};
</script>
<style scoped>
.navigable { cursor: pointer; }
.navigable:hover { background: rgba(0,0,0,0.05); }
</style>
