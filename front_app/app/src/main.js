import Vue from 'vue';
import './plugins/vuetify';
import App from './App.vue';
import router from './router';
import store from './store';
import i18n from './i18n';
import VueBus from 'vue-bus';
import './styles/main.styl';
import Access from '@/api/access/access';

// Global components — registered here so they can be used in any template without importing
import ABtn from './components/core/ActionBtn.vue';
import ListPageTemplate from './components/templates/ListPageTemplate.vue';
import Filters from './components/templates/Filters.vue';
import DataTable from './components/templates/DataTable.vue';
import TmPagination from './components/core/Pagination.vue';

import CreateDialog from './components/dialogs/generic/CreateDialog.vue';
import EditDialog from './components/dialogs/generic/EditDialog.vue';
import DeleteDialog from './components/dialogs/generic/DeleteDialog.vue';

import BrandPicker from './components/form/BrandPicker.vue';
import ProductPicker from './components/form/ProductPicker.vue';
import ContentTemplate from './components/templates/ContentTemplate.vue';
import ListTile from './components/core/ListTile.vue';

Vue.component('a-btn', ABtn);
Vue.component('list-page-template', ListPageTemplate);
Vue.component('filters', Filters);
Vue.component('data-table', DataTable);
Vue.component('tm-pagination', TmPagination);
Vue.component('create-dialog', CreateDialog);
Vue.component('edit-dialog', EditDialog);
Vue.component('delete-dialog', DeleteDialog);
Vue.component('brand-picker', BrandPicker);
Vue.component('product-picker', ProductPicker);
Vue.component('content-template', ContentTemplate);
Vue.component('list-tile', ListTile);

Vue.use(VueBus);

Vue.config.productionTip = false;
Vue.prototype.$roles = Access.roles;

// Initialize Vue
const vueApp = new Vue({
    router,
    store,
    i18n,
    render: h => h(App),
}).$mount('#app');
