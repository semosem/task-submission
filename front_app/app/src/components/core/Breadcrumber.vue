<!-- Breadcrumber — shows navigation path based on current route -->
<template>
    <v-flex class="breadcrumber">
        <template v-for="(key, index) in paths">
            <v-btn
                flat small
                @click.stop="$router.push(key.path)"
                style="padding:5px;margin:0;min-width:0;"
                :disabled="index >= paths.length - 1"
                :key="index"
            >
                {{key.name}}
            </v-btn>
            <v-icon v-if="index < paths.length - 1" :key="'sep-'+index">navigate_next</v-icon>
        </template>
    </v-flex>
</template>
<script>
export default {
    name: 'Breadcrumber',
    data: () => ({
        paths: []
    }),
    methods: {
        overrideName(override) {
            if (this.paths.length > 0) {
                this.paths[this.paths.length - 1].name = override;
            }
        },
        buildPaths(){
            let fullPath = this.$route.path;
            let segments = fullPath.split('/').filter(s => s.length > 0);
            let paths = [];
            let builtPath = '';

            for(let i = 0; i < segments.length; i++){
                builtPath += '/' + segments[i];
                let resolved = this.$router.resolve(builtPath);
                let name = resolved.resolved.name || segments[i];
                paths.push({
                    name: this.$t(name),
                    path: builtPath
                });
            }
            this.paths = paths;
        }
    },
    watch: {
        '$route': function() {
            this.buildPaths();
        }
    },
    mounted() {
        this.buildPaths();

        this.$bus.on('overrideBreadcrumb', (name) => {
            this.overrideName(name);
        });
    }
};
</script>
