<!-- Action button — responsive button that collapses to icon-only on small screens -->
<template>
  <v-btn
    :fab="$vuetify.breakpoint.smAndDown || icononly"
    :small="$vuetify.breakpoint.smAndDown || icononly || small"
    :icon="$vuetify.breakpoint.smAndDown || icononly"
    :color="color"
    :disabled="disabled"
    :flat="flat"
    :outline="outline"
    :block="block"
    v-on="on"
    :loading="loading"
    depressed
    @click.stop="onClick()"
  >
    <v-icon v-if="icon" :left="$vuetify.breakpoint.mdAndUp && !icononly">{{ icon }}</v-icon>
    <template v-if="$vuetify.breakpoint.mdAndUp && !icononly">
      {{ message }}
    </template>
  </v-btn>
</template>
<script>
export default {
    name: 'ActionBtn',
    props: {
        message: { type: String },
        icon: { type: String },
        icononly: { type: Boolean },
        disabled: { type: Boolean },
        loading: { type: Boolean },
        color: { type: String, default: 'secondary' },
        on: { type: Object },
        onclick: { type: Function },
        flat: { type: Boolean },
        outline: { type: Boolean },
        small: { type: Boolean },
        block: { type: Boolean, default: false }
    },
    methods: {
        onClick: function () {
            if (typeof this.$props.onclick === 'function') {
                this.$props.onclick();
            }
        }
    },
};
</script>
