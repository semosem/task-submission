<template>
    <v-layout row justify-center align-center>
        <v-btn icon depressed :disabled="value <= 1" @click="$emit('input', value - 1)">
            <v-icon>chevron_left</v-icon>
        </v-btn>
        <small>{{ value }} {{ $t('of') }} {{ totalPages }} {{ $t('pages') }}</small>
        <v-btn depressed icon :disabled="value >= totalPages" @click="$emit('input', value + 1)">
            <v-icon>chevron_right</v-icon>
        </v-btn>
    </v-layout>
</template>
<script>
export default {
    name: 'tm-pagination',
    props: {
        value: { required: true },
        totalPages: { required: true }
    }
};
</script>
