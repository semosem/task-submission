<template>
    <v-container style="padding:0;">
        <h2>{{ $t('not-found') }}</h2>
        <p>{{ $t('not-found-description') }}</p>
        <v-btn color="primary" @click="$router.push('/dashboard')">{{ $t('dashboard') }}</v-btn>
    </v-container>
</template>

<script>
export default {
    name: 'notfound',
};
</script>
