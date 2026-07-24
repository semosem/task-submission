<template>
    <v-container id="loginbg" fluid fill-height>
        <v-layout align-center justify-center>
            <v-flex xs12 sm8 md4 style="max-width:400px;">
                <v-card class="elevation-12">
                    <v-card-title class="white--text">
                        <v-icon>mdi-account-circle</v-icon>
                        <span class="headline">{{ $t("login-hello") }}</span>
                    </v-card-title>
                    <v-card-text>
                        <v-form ref="form" v-model="valid">
                            <v-text-field
                                ref="email"
                                prepend-icon="person"
                                name="login"
                                :label="$t('email')"
                                type="text"
                                v-model="user.email"
                                :disabled="loading"
                            ></v-text-field>
                            <v-text-field
                                id="password"
                                prepend-icon="lock"
                                name="password"
                                :label="$t('password')"
                                v-model="user.password"
                                :type="showPassword ? 'text' : 'password'"
                                :append-icon="showPassword ? 'visibility' : 'visibility_off'"
                                :disabled="loading"
                                @click:append="showPassword = !showPassword"
                                @keydown.enter="login()"
                            ></v-text-field>
                        </v-form>
                        <v-btn block depressed color="primary" @click.stop="login()" :loading="loading" :disabled="loading">
                            {{ $t("login") }}
                        </v-btn>
                    </v-card-text>
                </v-card>
            </v-flex>
        </v-layout>
    </v-container>
</template>

<script>
import store from '@/store';

export default {
    name: 'login',
    data: () => ({
        valid: false,
        user: {
            email: null,
            password: null,
            remember: true,
        },
        showPassword: false,
        loading: false,
    }),
    methods: {
        login() {
            this.loading = true;
            if (this.$refs.form.validate()) {
                this.$store.dispatch('userLogin', this.user).then((response) => {
                    if (response && response.success) {
                        let redirPath = this.$store.getters.getRedirectPath;
                        if (redirPath) {
                            this.$router.push(redirPath);
                        } else {
                            store.dispatch('RedirectHome');
                        }
                    }
                    this.loading = false;
                });
            }
        },
        checkLogin() {
            this.$store.dispatch('checkLogin').then((response) => {
                if (response) {
                    let redirPath = this.$store.getters.getRedirectPath;
                    if (redirPath) {
                        this.$router.push(redirPath);
                    } else {
                        store.dispatch('RedirectHome');
                    }
                }
            });
        },
    },
    mounted() {
        this.$refs.email.focus();
        this.checkLogin();
    },
};
</script>

<style>
#loginbg {
    background-size: 45%;
    background-position: 15% 10%;
}
</style>
