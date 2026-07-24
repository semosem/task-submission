<!-- Navigation drawer — simplified for interview app with 6 entity types -->
<template>
    <v-navigation-drawer v-model="drawer" fixed app :dark="$store.getters.dark">
        <v-toolbar dark flat color="accent">
            <v-toolbar-title>TrueMed</v-toolbar-title>
        </v-toolbar>

        <v-list dense>
            <drawer-tile v-for="(item, index) in drawerItems" :key="index" :item="item" />
        </v-list>
    </v-navigation-drawer>
</template>

<script>
import DrawerTile from '@/components/core/DrawerTile';

export default {
    name: 'menudrawer',
    data() {
        return {
            drawer: true,
            items: [
                {icon: 'dashboard', path: '/dashboard', name: 'dashboard', canShow: false},
                {icon: 'local_pharmacy', path: '/brands', name: 'brands', canShow: false},
                {icon: 'collections_bookmark', path: '/products', name: 'products', canShow: false},
                {icon: 'group_work', path: '/instance-groups', name: 'instance-groups', canShow: false},
                {icon: 'list_alt', path: '/instances', name: 'instances', canShow: false},
                {icon: 'assignment', path: '/inspections', name: 'inspections', canShow: false},
                {icon: 'document_scanner', path: '/results', name: 'scans', canShow: false},
            ],
            drawerItems: []
        };
    },
    components: {
        DrawerTile
    },
    methods: {
        toggle() {
            this.drawer = !this.drawer;
        },
        close() {
            this.drawer = false;
        },
        generateDrawerItems(){
            // Show all items if user is authenticated
            let parsedItems = [];
            for(let item of this.items){
                // Check role access — admins see everything
                if(this.$store.getters.isAdmin){
                    item.canShow = true;
                } else {
                    // Default to showing if the user is authenticated
                    item.canShow = this.$store.getters.isAuthenticated;
                }
                parsedItems.push(item);
            }
            this.drawerItems = parsedItems;
        }
    },
    watch: {
        '$store.state.isAuthenticated': function () {
            this.generateDrawerItems();
        },
        '$store.state.roles': function () {
            this.generateDrawerItems();
        }
    },
    mounted() {
        this.generateDrawerItems();
    },
    created(){
        this.$bus.on('toggleDrawer', () => {
            this.toggle();
        });
        this.$bus.on('closeDrawer', () => {
            this.close();
        });
    }
};
</script>
