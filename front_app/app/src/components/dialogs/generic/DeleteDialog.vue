<!-- DeleteDialog.vue — Generic delete confirmation dialog
     
     Calls Services.deleteID(type, id) after user confirmation.
     Supports both single-item and multi-item deletion.
-->
<template>
    <v-dialog v-model="dialog" max-width="320px" persistent lazy>
        <template v-slot:activator="{ on }">
            <a-btn
                color="error"
                :disabled="disabled"
                :message="buttonMessage"
                icon="delete"
                :icononly="small"
                :flat="flat"
                :on="on"
                :block="block"
            ></a-btn>
        </template>
        <v-card>
            <v-card-title v-if="query == null">
                <span class="headline" style="text-align:center;width:100%;">{{ permanent ? $t("delete-tip") : $t("disable-tip") }}</span>
            </v-card-title>
            <v-card-title v-else>
                <span class="headline" style="text-align:center;width:100%;">{{ $t("delete-mass-tip") }}</span>
            </v-card-title>
            <p v-if="query == null" style="text-align:center;width:100%;">{{ permanent ? $t("delete-tip-desc") : $t("disable-tip-desc") }}</p>
            <p v-else style="text-align:center;width:100%;">{{ $t("delete-mass-tip-desc") }}</p>
            <v-card-actions>
                <v-spacer></v-spacer>
                <v-btn depressed @click="dialog = false" :disabled="loading">{{$t('cancel')}}</v-btn>
                <v-btn depressed color="error" @click="Disable()" :loading="loading" :disabled="loading">{{ permanent ? $t('delete') : $t('disable') }}</v-btn>
            </v-card-actions>
        </v-card>
    </v-dialog>
</template>

<script>
import Services from '@/api/services';

export default {
    name: 'deletedialog',
    props: {
        type: { type: String, required: true },
        id: { type: String, required: false },
        refreshtarget: { type: String, required: false },
        backondelete: { type: Boolean, required: false, default: false },
        small: { type: Boolean, required: false, default: true },
        flat: { type: Boolean, required: false, default: false },
        block: { type: Boolean, required: false, default: false },
        permanent: { type: Boolean, required: false, default: false },
        disabled: { type: Boolean, required: false, default: false },
        query: { type: Array, required: false },
        successCallback: { type: Function, required: false },
    },
    data: () => ({
        dialog: false,
        loading: false,
    }),
    computed: {
        buttonMessage: function () {
            let msg = this.$props.permanent ? this.$t('delete') : this.$t('disable');
            if (this.$props.query) {
                msg += ' (' + this.$props.query.length + ')';
            }
            return msg;
        }
    },
    methods: {
        Disable: function () {
            this.loading = true;

            if (this.$props.query) {
                let ids = this.$props.query.slice();
                Services.deleteMultipleIDs(this.$props.type, ids).then(() => {
                    if (this.$props.refreshtarget) {
                        this.$bus.emit(this.$props.refreshtarget);
                    }
                    if (this.$props.successCallback) {
                        this.$props.successCallback();
                    }
                    this.dialog = false;
                    this.loading = false;
                });
            } else {
                Services.deleteID(this.$props.type, this.$props.id).then(response => {
                    if (response) {
                        if (this.$props.backondelete) {
                            this.$router.go(-1);
                        }
                        if (this.$props.refreshtarget) {
                            this.$bus.emit(this.$props.refreshtarget);
                        }
                        if (this.$props.successCallback) {
                            this.$props.successCallback();
                        }
                    }
                    this.dialog = false;
                    this.loading = false;
                });
            }
        }
    }
};
</script>
