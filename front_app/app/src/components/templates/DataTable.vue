<!-- DataTable — simplified data table component -->
<template>
  <v-data-table
    :headers="headers"
    :items="items"
    item-key="id"
    class="data-table"
    hide-actions
    :total-items="items.length"
    :loading="loading"
    :no-data-text="loading ? 'Loading...' : 'No data found'"
    :pagination.sync="pagination"
  >
    <template v-slot:items="props">
      <data-table-row 
        :canNavigate="true"
        :path="path"
        :properties="props"
        :headers="headers"
      ></data-table-row>
    </template>
  </v-data-table>
</template>
<script>
import DataTableRow from '@/components/templates/DataTableRow';

export default {
    name: 'datatable',
    components: {
        DataTableRow
    },
    props: {
        path: { required: true },
        items: { required: true },
        headers: { required: true },
        loading: { required: false, default: false }
    },
    data() {
        return {
            pagination: {
                sortBy: null,
                descending: false,
                page: 1,
                rowsPerPage: -1
            }
        };
    },
    watch: {
        pagination: {
            handler(newVal, oldVal) {
                if (oldVal && (newVal.sortBy !== oldVal.sortBy || newVal.descending !== oldVal.descending)) {
                    this.$emit('sort-changed', {
                        sortBy: newVal.sortBy,
                        descending: newVal.descending
                    });
                }
            },
            deep: true
        }
    }
};
</script>
