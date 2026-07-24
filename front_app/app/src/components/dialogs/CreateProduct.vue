<!-- CreateProduct.vue — Custom create dialog for Product
     
     Demonstrates the relationship pattern: Product belongs to a Brand.
     When opened, it fetches all brands from the API to populate a dropdown.
     If a `brand` prop is passed (e.g., from BrandSingle page), it pre-selects that brand.
-->
<template>
    <v-dialog
        v-model="dialog"
        max-width="420px"
        v-if="$store.getters.hasRole($roles.organization_admin, $roles.product_write)"
        persistent
        lazy
    >
        <template v-slot:activator="{ on }">
            <a-btn color="primary" :message="$t('create')" icon="add" :on="on"></a-btn>
        </template>
        <v-card>
            <v-card-title>
                <span class="headline">{{ $t("create-product") }}</span>
            </v-card-title>
            <v-card-text>
                <v-container>
                    <v-layout wrap>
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
                            <template v-if="!brand">
                                <v-select
                                    :items="brands"
                                    item-text="title"
                                    item-value="value"
                                    :label="$t('brand')"
                                    v-model="form.brand_id"
                                    :rules="[rules.required]"
                                ></v-select>
                            </template>
                            <small>{{ $t('required-field-hint') }}</small>
                        </v-form>
                    </v-layout>
                </v-container>
            </v-card-text>
            <v-card-actions>
                <v-spacer></v-spacer>
                <v-btn depressed @click="dialog = false" :disabled="loading">{{ $t('close') }}</v-btn>
                <v-btn depressed color="primary" @click="createProduct()" :loading="loading" :disabled="!valid || loading">{{ $t('save') }}</v-btn>
            </v-card-actions>
        </v-card>
    </v-dialog>
</template>

<script>
import Product from '@/api/models/product';
import Brand from '@/api/models/brand';

export default {
    name: 'createproduct',
    data() {
        return {
            valid: false,
            dialog: false,
            brands: [],
            form: {
                name: null,
                brand_id: null,
                description: null,
            },
            loading: false,
            rules: {
                required: value => !!value || this.$t('required')
            }
        };
    },
    props: {
        brand: { type: String, required: false },
        callback: { type: Function, required: false },
    },
    methods: {
        getBrands: function () {
            this.brands = [];
            Brand.getListRaw(null).then(response => {
                let content = response.data.brands;
                for (let i in content) {
                    this.brands.push({
                        title: content[i].name,
                        value: content[i].public_id
                    });
                }
            });
        },
        createProduct: function () {
            this.loading = true;
            Product.create(this.form).then(data => {
                if (data) {
                    this.dialog = false;
                    this.$bus.emit('refreshproductpage');
                    if (this.$props.callback) {
                        this.$props.callback();
                    }
                }
                this.loading = false;
            });
        },
        resetForm: function () {
            this.form = { name: null, brand_id: null, description: null };
            this.brands = [];
            this.$refs.form.reset();
        }
    },
    watch: {
        dialog: function (val) {
            if (!val) {
                this.resetForm();
            } else {
                if (!this.$props.brand) {
                    this.getBrands();
                } else {
                    this.form.brand_id = this.$props.brand;
                }
            }
        }
    },
};
</script>
