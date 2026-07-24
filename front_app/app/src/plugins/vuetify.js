import Vue from 'vue';
import Vuetify from 'vuetify/lib';
import 'vuetify/src/stylus/app.styl';
import 'vuetify/dist/vuetify.min.css';
import {Ripple} from 'vuetify/lib/directives';

Vue.use(Vuetify, {
    iconfont: 'md',
    theme: {
        primary: '#90c44f',
        secondary: '#408cfa',
        accent: '#055fe3',
        error: '#FF5A3D',
        info: '#2196F3',
        inactive: 'CCCCCC',
        success: '#4CAF50',
        warning: '#e0950a',
        white: '#FFFFFF'
    },
    directives: {
        Ripple
    }
});
