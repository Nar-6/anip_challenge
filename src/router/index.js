import { createRouter, createWebHistory } from 'vue-router';
import UserLogin from '../views/UserLogin.vue';
import AppDashboard from '../views/AppDashboard.vue';

const routes = [
    { path: '/login', name: 'UserLogin', component: UserLogin },
    {
    path: '/',
    redirect: '/login' // Redirection vers login
    },
    { path: '/dashboard', name: 'AppDashboard', component: AppDashboard },
];

const router = createRouter({
    history: createWebHistory(),
    routes,
});

export default router;
