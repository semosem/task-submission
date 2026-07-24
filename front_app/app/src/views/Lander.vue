<template>
    <v-container id="bg" fluid fill-height>
        <v-layout align-center justify-center>
            <v-flex xs12 sm8 md4>
                <loader :message="''" :size="200"></loader>
            </v-flex>
        </v-layout>
    </v-container>
</template>

<script>
import Loader from '@/components/core/Loader';

export default {
    name: 'lander',
    components: { Loader },
    methods: {
        checkLogin() {
            this.$store.dispatch('checkLogin').then(response => {
                if (response) {
                    this.$store.dispatch('RedirectHome');
                } else {
                    this.$router.push('/login');
                }
            });
        }
    },
    mounted() {
        this.checkLogin();
    }
};
</script>

<style>
#bg {
    background-size: cover;
}
</style>
