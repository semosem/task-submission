<!-- CreateDialog.vue — Generic create dialog
     
     This is the GENERIC create dialog. It auto-generates form fields from a model's
     CreateFormTemplate() method. This means any model that defines CreateFormTemplate()
     can use this dialog without needing a custom component.
     
     How it works:
     1. Receives an `object` prop (a model like Brand or Product).
     2. Calls object.CreateFormTemplate() to get { title, description, fields }.
     3. Renders each field dynamically using <component :is="field.component">.
     4. On submit, sends the form data via object.create(form).
     5. Emits a refresh event on success.
     
     Compare this with CreateBrand.vue (a CUSTOM create dialog) to see both patterns.
-->
<template>
    <v-dialog v-model="dialog" max-width="420px" persistent lazy>
        <template v-slot:activator="{ on }">
            <a-btn color="primary" :message="buttonText ? buttonText : $t('create')" :icon="buttonIcon" :on="on" :block="block" :icononly="smallButton"></a-btn>
        </template>
        <v-card>
            <v-card-title>
                <span class="headline">{{ title }}</span>
            </v-card-title>
            <v-card-text v-if="description">
                {{ description }}
            </v-card-text>
            <v-form class="pr-3 pl-3" ref="form">
                <v-layout row wrap v-for="(field, index) in fields" :key="index">
                    <v-flex xs12 v-if="field.hidden !== true && isInlineField(field.key) == false">
                        <component
                            :is="field.component"
                            v-bind="field.properties"
                            :label="field.required ? $t(field.text) + ' *' : $t(field.text)"
                            :rules="field.rules"
                            v-model="form[field.key]"
                        />
                    </v-flex>
                </v-layout>
            </v-form>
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
    name: 'createdialog',
    props: {
        object: { type: Object, required: true },
        buttonIcon: { type: String, required: false, default: 'add' },
        buttonText: { type: String, required: false },
        block: { type: Boolean, required: false },
        redirectOnCreate: { type: Boolean, required: false, default: false },
        smallButton: { type: Boolean, required: false, default: false },
        refreshTarget: { type: String, required: false },
        inlineFields: { type: Object, required: false },
        successCallback: { type: Function, required: false }
    },
    components: { VTextField, VTextarea, VSwitch, VSelect, VCheckbox },
    data() {
        return {
            valid: false,
            dialog: false,
            form: {},
            fields: [],
            title: '',
            description: '',
            loading: false,
        };
    },
    methods: {
        submit: function () {
            this.loading = true;

            // Remove null values from form
            for (let key in this.form) {
                if (this.form[key] == null || this.form[key] == undefined) {
                    delete this.form[key];
                }
            }

            this.object.create(this.form).then(response => {
                if (response) {
                    this.dialog = false;
                    if (this.$props.refreshTarget) {
                        this.$bus.emit(this.$props.refreshTarget);
                    }
                    if (this.$props.redirectOnCreate) {
                        this.$router.push(`/${this.object.name}/${response.public_id}`);
                    }
                    if (this.$props.successCallback) {
                        this.$props.successCallback(response);
                    }
                }
                this.loading = false;
                this.form = {};
                if (this.$props.inlineFields) {
                    for (let key in this.$props.inlineFields) {
                        this.form[key] = this.$props.inlineFields[key];
                    }
                }
            });
        },
        isInlineField: function (key) {
            if (this.$props.inlineFields) {
                return Object.prototype.hasOwnProperty.call(this.$props.inlineFields, key);
            }
            return false;
        },
        validateForm: function (val) {
            let valid = true;
            for (let index in this.fields) {
                let field = this.fields[index];
                if (field.required) {
                    if (val[field.key] == null || val[field.key] == '' || val[field.key] == undefined) {
                        valid = false;
                        break;
                    }
                }
            }
            this.valid = valid;
            this.$forceUpdate();
        }
    },
    watch: {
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
        form: {
            handler: function (val) {
                this.validateForm(val);
            },
            deep: true
        },
        dialog: {
            handler: function (val) {
                if (val) {
                    this.$nextTick(() => {
                        this.validateForm(this.form);
                    });
                }
            }
        }
    },
    mounted() {
        let template = this.object.CreateFormTemplate();
        this.title = template.title;
        this.description = template.description;
        this.fields = template.fields;

        for (let index in this.fields) {
            let field = this.fields[index];
            if (field.value != null && field.value != undefined) {
                this.form[field.key] = field.value;
            }
        }

        if (this.$props.inlineFields) {
            for (let key in this.$props.inlineFields) {
                this.form[key] = this.$props.inlineFields[key];
            }
        }
    }
};
</script>
