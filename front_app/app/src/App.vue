<template>
	<v-app id="truemed" :dark="$store.getters.dark">

		<!-- Drawer Area -->
		<drawer v-if="
			!$route.meta.hideToolbarBtns && 
			$store.getters.isAuthenticated"
		></drawer>

		<!-- Toolbar Area -->
		<v-toolbar v-if="!$route.meta.hideTopBar && $store.getters.isAuthenticated" dark :color="$store.getters.dark ? null : 'secondary'" 
			app scroll-toolbar-off-screen flat
		>
			<!-- Toolbar Side Icon -->
			<v-toolbar-side-icon @click.stop="toggleDrawer" 
				v-if="!$route.meta.hideDrawer && !$route.meta.hideToolbarBtns">
			</v-toolbar-side-icon>

			<!-- Back button -->
			<v-btn v-if="$route.meta.hideDrawer" icon dark @click="$router.go(-1)">
				<v-icon>navigate_before</v-icon>
			</v-btn>
			
			<!-- Title -->
			<v-toolbar-title style="margin-left:5px;" v-if="!$route.meta.hideToolbarBtns">
				<breadcrumber></breadcrumber>
			</v-toolbar-title>
			
			<v-spacer></v-spacer>

			<!-- User menu -->
			<user-menu />
			
		</v-toolbar>

		<!-- Content Area -->
		<v-content style="position:relative;">
			<transition name="fade" mode="out-in">
				<router-view :key="$route.path"></router-view>
			</transition>
		</v-content>

		<!-- Alerts -->
		<v-snackbar :timeout="6000" bottom right :color="snackbar.color" v-model="snackbar.show">
			{{ snackbar.text }}
			<v-btn dark flat @click.native="snackbar.show = false" icon>
				<v-icon>close</v-icon>
			</v-btn>
		</v-snackbar>
	</v-app>
</template>

<script>
import Drawer from './components/core/Drawer.vue';
import AppEvents from './events.js';
import Breadcrumber from './components/core/Breadcrumber.vue';
import UserMenu from './components/core/UserMenu.vue';

export default {
    data: () => ({
        drawer: false,
        snackbar: {
            show: false,
            text: '',
            color: ''
        },
    }),
    components: {
        Drawer,
        Breadcrumber,
        UserMenu
    },
    methods: {
        toggleDrawer() {
            this.$bus.emit('toggleDrawer');
        },
    },
    mounted() {
        //Register the global Vue instance (used by events and some legacy patterns)
        window.getApp = this;
    },
    created() {
        // Register event listeners from events.js
        for (let event of AppEvents) {
            this.$bus.on(event.name, event.callback.bind(this));
        }
    }
};
</script>

<style>
.fade-enter-active, .fade-leave-active {
    transition: opacity .3s;
}
.fade-enter, .fade-leave-to {
    opacity: 0;
}
</style>
