<!-- EditDialog.vue — Generic edit dialog
     
     Works like CreateDialog, but pre-populates the form by calling object.getID(id)
     when the dialog opens. Submits changes via object.updateID(id, form).
     
     Uses the model's EditFormTemplate() to define editable fields.
-->
<template>
    <v-dialog v-model="dialog" max-width="420px" persistent lazy>
        <template v-slot:activator="{ on }">
            <a-btn color="secondary" :message="$t('edit')" icon="edit" icononly :on="on" :flat="flat"></a-btn>
        </template>
        <v-card>
            <v-card-title>
                <span class="headline">{{ title }}</span>
            </v-card-title>
            <v-card-text class="mt-0 pt-0">
                <v-form ref="form" v-model="valid">
                    <v-layout row wrap v-for="(field, index) in fields" :key="index">
                        <v-flex xs12 v-if="isInlineField(field.key) == false">
                            <component
                                :is="field.component"
                                v-bind="field.properties"
                                :label="$t(field.text) + (field.required ? ' *' : '')"
                                :rules="field.rules"
                                v-model="form[field.key]"
                            />
                        </v-flex>
                    </v-layout>
                    <small>{{ $t("required-field-hint") }}</small>
                </v-form>
            </v-card-text>
            <v-card-actions>
                <v-spacer></v-spacer>
                <v-btn depressed @click="dialog = false" :disabled="loading">{{$t('close')}}</v-btn>
                <v-btn depressed color="primary" @click="submit()" :loading="loading" :disabled="!valid || loading">{{$t('save')}}</v-btn>
            </v-card-actions>
        </v-card>
    </v-dialog>
</template>

<script>
import { VTextField, VSwitch, VSelect, VTextarea, VCheckbox } from 'vuetify/lib';

export default {
    name: 'editdialog',
    props: {
        id: { type: String, required: true },
        flat: { type: Boolean, required: false, default: false },
        object: { type: Object, required: true },
        refreshTarget: { type: String, required: false },
        successCallback: { type: Function, required: false },
        inlineFields: { type: Object, required: false },
    },
    components: { VTextField, VSwitch, VSelect, VTextarea, VCheckbox },
    data() {
        return {
            valid: false,
            dialog: false,
            form: {},
            fields: [],
            title: '',
            loading: false,
        };
    },
    methods: {
        getData: function (id) {
            this.object.getID(id).then(response => {
                let content = response;
                // Remove keys not present in form fields
                Object.keys(content).forEach(key => {
                    if (!this.fields.some(field => field.key === key)) {
                        delete content[key];
                    }
                });
                this.form = content;
            });
        },
        submit: function () {
            this.loading = true;
            this.object.updateID(this.$props.id, this.form).then(response => {
                if (response) {
                    this.dialog = false;
                    if (this.$props.refreshTarget) {
                        this.$bus.emit(this.$props.refreshTarget);
                    }
                    if (this.$props.successCallback) {
                        this.$props.successCallback();
                    }
                }
                this.loading = false;
            });
        },
        isInlineField: function (key) {
            if (this.$props.inlineFields) {
                return Object.prototype.hasOwnProperty.call(this.$props.inlineFields, key);
            }
            return false;
        },
    },
    watch: {
        dialog: function (val) {
            if (val) {
                this.getData(this.$props.id);
            }
        },
        inlineFields: {
            handler: function (val) {
                if (val) {
                    for (let key in val) {
                        this.form[key] = val[key];
                    }
                }
            },
            deep: true
        },
    },
    mounted() {
        let template = this.object.EditFormTemplate();
        this.title = template.title;
        this.fields = template.fields;
    }
};
</script>
