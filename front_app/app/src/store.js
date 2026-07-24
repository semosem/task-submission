import Vue from 'vue';
import Vuex from 'vuex';
import Axios from './api/apiconf.js';
import Access from './api/access/access.js';
import router from './router.js';
import VueCookies from 'vue-cookies';
import i18n from '@/i18n';

Vue.use(VueCookies);
Vue.use(Vuex);

export default new Vuex.Store({
    state: {
        user: null,
        userData: null,
        name: null,
        org: null,
        orgName: null,
        roles: [],
        isAuthenticated: false,
        redirectSource: null,
        darkMode: !(window.$cookies.get('darkMode') == 'false'),
        headerSelector: (!window.$cookies.get('headerSelector'))?'{}':true,
    },
    mutations: {
        setUserData(state, payload) {
            if (payload) {
                let entity = payload.user ? payload.user : payload.api_key;

                state.user = entity.id;
                state.name = entity.name;
                state.userData = entity;
                state.org = entity.organization_id;
                state.orgName = entity.organization_name;
                state.isAuthenticated = payload.authenticated;

                let roles = [];
                if (entity.role != null) {
                    for (let i = 0; i < entity.role.length; i++) {
                        let newRole = Access.checkRole(entity.role[i]);
                        roles.push(newRole);
                    }
                }

                if (roles != null && roles.length > 0) {
                    state.roles = roles;
                } else {
                    state.roles = [];
                    state.user = null;
                    state.userData = null;
                    state.name = null;
                    state.org = null;
                    state.isAuthenticated = false;
                    window.getApp.$emit('ERROR_RESOURCES', 'Role: ' + entity.role + ' is not valid.');
                }
            } else {
                state.user = null;
                state.userData = null;
                state.name = null;
                state.org = null;
                state.isAuthenticated = false;
                state.roles = [];
            }
        },
        setRedirPath(state, payload) {
            state.redirectSource = payload;
        },
        setUser(state, payload) {
            state.user = payload.data.user.id;
        },
        setDarkMode(state, payload) {
            window.$cookies.set('darkMode', payload);
            state.darkMode = payload;
        },
        setHeaderSelector(state, payload) {
            window.$cookies.set('headerSelector', payload);
            state.headerSelector = payload;
        }
    },
    actions: {
        userLogin({ commit }, credentials) {
            return Axios.truemedAPI.post('/auth/login', credentials, { withCredentials: true })
                .then(response => {
                    commit('setUser', response.data);
                    commit('setUserData', response.data.data);
                    return response.data;
                }).catch((e) => {
                    let errorMsg = i18n.t('Unable to connect to the server. Please try again later.');

                    if (e.response) {
                        switch (e.response.status) {
                        case 400:
                            errorMsg = i18n.t('Unable to login. Incorrect email or password.');
                            window.getApp.$emit('WARNING_RESOURCES', errorMsg);
                            break;
                        default:
                            window.getApp.$emit('ERROR_RESOURCES', errorMsg);
                            break;
                        }
                    } else {
                        window.getApp.$emit('ERROR_RESOURCES', errorMsg);
                    }

                    return e.response ? e.response.data : null;
                });
        },
        checkLogin({ commit }) {
            return Axios.truemedAPI.get('/auth/check-loggedin', { withCredentials: true })
                .then(response => {
                    response = response.data;
                    if (response.data.authenticated) {
                        commit('setUserData', response.data);
                    } else {
                        commit('setUserData', null);
                    }
                    return this.state.isAuthenticated;
                }).catch(() => {
                    return null;
                });
        },
        userSignOut({ commit }) {
            return Axios.truemedAPI.get('/auth/logout', { withCredentials: true })
                .then(response => {
                    if (response) {
                        commit('setUserData', null);
                        router.push('/');
                        return true;
                    }
                    return false;
                }).catch((e) => {
                    window.getApp.$emit('ERROR_RESOURCES', e.name + ': ' + e.message);
                    return false;
                });
        },
        userThrowOut({ commit }) {
            commit('setUserData', null);
            router.push('/login');
            window.getApp.$emit('ERROR_RESOURCES', i18n.t('Your login session has expired. Please log in again.'));
            return true;
        },
        setRedirectPath({ commit }, path) {
            commit('setRedirPath', path);
            return true;
        },
        RedirectHome() {
            router.push('/dashboard');
            return true;
        },
        setDarkMode({ commit }, mode) {
            commit('setDarkMode', mode);
        },
        setHeaderSelector({ commit }, payload) {
            commit('setHeaderSelector', payload);
        }
    },
    getters: {
        userName(state) {
            return state.name;
        },
        userID(state) {
            return state.user;
        },
        userData(state) {
            return state.userData;
        },
        orgID(state) {
            return state.org;
        },
        orgName(state) {
            return state.orgName;
        },
        isAuthenticated(state) {
            return state.user !== null && state.user !== undefined && state.isAuthenticated;
        },
        isAdmin(state) {
            return state.roles.some(r => r === Access.roles.admin);
        },
        canAccessAllOrgs(state) {
            return state.roles.some(r => r === Access.roles.admin || r === Access.roles.access_all_organizations);
        },
        isOrgAdmin(state) {
            return state.roles.some(r => r === Access.roles.organization_admin);
        },
        roles(state) {
            return state.roles;
        },
        dark(state) {
            return state.darkMode;
        },
        headers() {
            return window.$cookies.get('headerSelector');
        },
        getRedirectPath(state) {
            return state.redirectSource;
        },
        // Returns true if the user has one of the roles passed in (or is admin)
        hasRole: (state) => (...roles) => {
            if (state.roles.some(r => r === Access.roles.admin)) {
                return true;
            }
            return roles.some(role => state.roles.includes(role));
        },
        hasRoleTM: (state) => (role) => {
            if (state.roles.some(r => r === Access.roles.admin)) {
                return true;
            }
            if (state.roles.some(r => r === Access.roles.access_all_organizations)) {
                return state.roles.includes(role);
            }
            return false;
        }
    }
});
