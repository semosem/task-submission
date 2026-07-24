<template>
    <v-list-tile v-if="item.canShow" @click.stop="push(item.path)" :style="getColors(item.path)" :ripple="$route.path != item.path">
        <v-list-tile-action>
            <v-icon :style="getColors($route.path.includes(item.path))">{{item.icon}}</v-icon>
        </v-list-tile-action>
        <v-list-tile-content>
            <v-list-tile-title>{{$t(item.name)}}</v-list-tile-title>
        </v-list-tile-content>
    </v-list-tile>
</template>
<script>
export default {
    name: 'drawertile',
    props: {
        item: {type: Object, required: true}
    },
    methods: {
        push(target) {
            if(this.$route.path !== target){
                this.$router.push(target);
            }
        },
        getColors(path) {
            if(typeof(path) == 'string'){
                let split = this.$route.path.split('/');
                let isThisPage = false;
                if(split.length > 1){
                    isThisPage = split[1] == path.split('/')[1];
                }
                if(isThisPage){
                    if(this.$store.getters.dark){
                        return {color: this.$vuetify.theme.primary};
                    } else {
                        return {backgroundColor: this.$vuetify.theme.primary, color: this.$vuetify.theme.white};
                    }
                }
            }
        }
    }
};
</script>
