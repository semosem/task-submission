<template>
    <v-container>
        <v-layout wrap row>
            <v-flex xs12>
                <h2>{{ $t('dashboard') }}</h2>
                <p>{{ $t('welcome') }}, {{ $store.getters.userName }}!</p>
            </v-flex>
        </v-layout>
    </v-container>
</template>

<script>
export default {
    name: 'dashboard',
};
</script>
