<template>
    <v-menu bottom offset-y v-if="$store.getters.isAuthenticated">
        <template v-slot:activator="{ on }">
            <v-btn flat v-on="on">
                <div v-if="$vuetify.breakpoint.mdAndUp">
                    <div>{{$store.getters.userName}}</div>
                    <div class="caption" style="text-transform: none;font-size:0.3em;">{{$store.getters.orgName}}</div>
                </div>
                <v-icon :right="$vuetify.breakpoint.mdAndUp">person</v-icon>
            </v-btn>
        </template>
        <v-list>
            <v-list-tile @click.stop="logOut()">
                <v-list-tile-action>
                    <v-icon>power_settings_new</v-icon>
                </v-list-tile-action>
                <v-list-tile-title>{{ $t('logout') }}</v-list-tile-title>
            </v-list-tile>
        </v-list>
    </v-menu>
</template>
<script>
export default {
    methods: {
        logOut(){
            this.$store.dispatch('userSignOut');
        }
    }
};
</script>
