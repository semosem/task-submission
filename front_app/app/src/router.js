import Vue from 'vue';
import Router from 'vue-router';
import store from '@/store.js';
import Access from '@/api/access/access';

Vue.use(Router);

let roles = Access.roles;

const router = new Router({
    routes: [
        // Landing page — redirects to login or dashboard
        {
            path: '/',
            name: 'lander',
            component: () => import('./views/Lander.vue'),
            meta: {
                authRequired: false,
                hideToolbarBtns: true
            }
        },
        // Login page
        {
            path: '/login',
            name: 'login',
            component: () => import('./views/Login.vue'),
            meta: {
                authRequired: false,
                hideToolbarBtns: true
            }
        },
        // Dashboard
        {
            path: '/dashboard',
            name: 'dashboard',
            component: () => import('./views/Dashboard.vue'),
            meta: {
                authRequired: true
            }
        },
        // ====================
        // Brand routes
        // ====================
        {
            path: '/brands',
            name: 'brands',
            component: () => import('./views/Brands.vue'),
            meta: {
                authRequired: true,
                allowedRoles: [roles.admin, roles.organization_read_only, roles.brand_read]
            }
        },
        {
            path: '/brands/:id',
            name: 'brand',
            props: true,
            component: () => import('./views/single/BrandSingle.vue'),
            meta: {
                authRequired: true,
                allowedRoles: [roles.admin, roles.organization_read_only, roles.brand_read]
            }
        },
        // ====================
        // Product routes
        // ====================
        {
            path: '/products',
            name: 'products',
            component: () => import('./views/Products.vue'),
            meta: {
                authRequired: true,
                allowedRoles: [roles.admin, roles.organization_read_only, roles.product_read]
            }
        },
        {
            path: '/products/:id',
            name: 'product',
            props: true,
            component: () => import('./views/single/ProductSingle.vue'),
            meta: {
                authRequired: true,
                allowedRoles: [roles.admin, roles.organization_read_only, roles.product_read]
            }
        },
        // ====================
        // Instance Group routes
        // ====================
        {
            path: '/instance-groups',
            name: 'instance-groups',
            component: () => import('./views/InstanceGroups.vue'),
            meta: {
                authRequired: true,
                allowedRoles: [roles.admin, roles.organization_read_only, roles.instance_read]
            }
        },
        {
            path: '/instance-groups/train',
            name: 'artwork-training.title',
            component: () => import('./views/ArtworkTraining.vue'),
            meta: {
                authRequired: true,
                allowedRoles: [roles.admin, roles.organization_admin, roles.instance_write]
            }
        },
        // ====================
        // Instance routes
        // ====================
        {
            path: '/instances',
            name: 'instances',
            component: () => import('./views/Instances.vue'),
            meta: {
                authRequired: true,
                allowedRoles: [roles.admin, roles.organization_read_only, roles.instance_read]
            }
        },
        {
            path: '/instances/:id',
            name: 'instance',
            props: true,
            component: () => import('./views/single/InstanceSingle.vue'),
            meta: {
                authRequired: true,
                allowedRoles: [roles.admin, roles.organization_read_only, roles.instance_read]
            }
        },
        // ====================
        // Scan Group routes
        // ====================
        {
            path: '/inspections',
            name: 'inspections',
            component: () => import('./views/ScanGroups.vue'),
            meta: {
                authRequired: true,
                allowedRoles: [roles.admin, roles.organization_read_only, roles.scan_read]
            }
        },
        // ====================
        // Scan routes
        // ====================
        {
            path: '/results',
            name: 'results',
            component: () => import('./views/Scans.vue'),
            meta: {
                authRequired: true,
                allowedRoles: [roles.admin, roles.organization_read_only, roles.scan_read]
            }
        },
        // 404 catch-all
        {
            path: '*',
            name: 'not-found',
            component: () => import('./views/NotFound.vue'),
            meta: {
                authRequired: false,
                hideToolbarBtns: true
            }
        }
    ]
});


// Navigation guard — checks auth and roles before each route
router.beforeEach((to, from, next) => {
    if (to.meta.authRequired) {
        if (store.getters.isAuthenticated) {
            // Check role permissions if defined
            if (to.meta.allowedRoles) {
                let userRoles = store.state.roles;
                let allowed = to.meta.allowedRoles.some(role => userRoles.includes(role));
                // Admins always have access
                if (store.getters.isAdmin) {
                    allowed = true;
                }
                if (allowed) {
                    next();
                } else {
                    next('/dashboard');
                }
            } else {
                next();
            }
        } else {
            // Not authenticated — check session, then redirect
            store.dispatch('checkLogin').then(isAuth => {
                if (isAuth) {
                    next();
                } else {
                    store.dispatch('setRedirectPath', to.path);
                    next('/login');
                }
            });
        }
    } else {
        next();
    }
});

export default router;
