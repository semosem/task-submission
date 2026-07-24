<!-- ContentTemplate.vue — Simple detail view layout
     
     Used by single-item views (BrandSingle, ProductSingle) to display detail fields.
     Provides header, loading indicator, and slot-based content areas.
-->
<template>
    <v-container class="list-template-container" style="max-width:100%;">
        <v-card class="elevation-0">
            <v-toolbar flat>
                <h3>
                    {{ title }}
                    <span style="margin-left: 15px" class="subheading">{{ subtitle }}</span>
                    <transition name="fade">
                        <v-progress-circular
                            v-if="loading"
                            color="secondary"
                            small
                            indeterminate
                            style="margin-left: 15px; position: absolute"
                        ></v-progress-circular>
                    </transition>
                </h3>
                <slot name="header-after"></slot>
                <v-spacer></v-spacer>
                <slot name="header-center"></slot>
                <v-spacer />
                <slot name="header-actions"></slot>
            </v-toolbar>
            <v-toolbar flat v-if="twoBars">
                <slot name="header-sub"></slot>
            </v-toolbar>
            <div style="position: relative">
                <v-layout row wrap v-if="!loading">
                    <v-flex xs12>
                        <v-list two-line>
                            <slot name="list-objects"></slot>
                        </v-list>
                    </v-flex>
                </v-layout>
            </div>
        </v-card>
    </v-container>
</template>

<script>
export default {
    name: 'contenttemplate',
    props: {
        title: { type: String, required: false },
        subtitle: { type: String, required: false },
        loading: { type: Boolean, required: false },
        twoBars: { type: Boolean, required: false },
    },
};
</script>
