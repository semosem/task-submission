<!-- CreateBrand.vue — Custom create dialog for Brand
     
     This is a CUSTOM create dialog (vs. the generic CreateDialog.vue).
     It manually defines its form fields in the template.
     
     Compare this with CreateDialog.vue to see both patterns:
     - CreateDialog: auto-generates fields from model.CreateFormTemplate()
     - CreateBrand: manually defines <v-text-field> etc. in the template
     
     Both patterns are valid and used throughout the main project.
-->
<template>
    <v-dialog
        v-model="dialog"
        max-width="420px"
        v-if="$store.getters.hasRole($roles.organization_admin, $roles.brand_write)"
        persistent
        lazy
    >
        <template v-slot:activator="{ on }">
            <a-btn color="primary" :message="$t('create')" icon="add" :on="on"></a-btn>
        </template>
        <v-card>
            <v-card-title>
                <span class="headline">{{ $t("create-brand") }}</span>
            </v-card-title>
            <v-card-text>
                <v-container>
                    <v-layout>
                        <v-form ref="form" v-model="valid">
                            <v-text-field
                                :label="$t('name') + '*'"
                                v-model="form.name"
                                :rules="[rules.required]"
                            ></v-text-field>
                            <v-text-field
                                :label="$t('description') + '*'"
                                v-model="form.description"
                                :rules="[rules.required]"
                            ></v-text-field>
                            <small>{{ $t('required-field-hint') }}</small>
                        </v-form>
                    </v-layout>
                </v-container>
            </v-card-text>
            <v-card-actions>
                <v-spacer></v-spacer>
                <v-btn depressed @click="dialog = false" :disabled="loading">{{ $t('close') }}</v-btn>
                <v-btn depressed color="primary" @click="createBrand()" :loading="loading" :disabled="!valid || loading">{{ $t('save') }}</v-btn>
            </v-card-actions>
        </v-card>
    </v-dialog>
</template>

<script>
import Brand from '@/api/models/brand';

export default {
    name: 'createbrand',
    data() {
        return {
            valid: false,
            dialog: false,
            form: {
                name: null,
                description: null,
            },
            rules: {
                required: value => !!value || this.$t('required')
            },
            loading: false,
        };
    },
    methods: {
        createBrand: function () {
            this.loading = true;
            Brand.create(this.form).then(data => {
                if (data) {
                    this.dialog = false;
                    this.$bus.emit('refreshbrandpage');
                }
                this.loading = false;
            });
        },
        resetForm: function () {
            this.form = { name: null, description: null };
            this.$refs.form.reset();
        }
    },
    watch: {
        dialog: function (val) {
            if (!val) {
                this.resetForm();
                this.$bus.emit('refreshbrandpage');
            }
        }
    },
};
</script>
