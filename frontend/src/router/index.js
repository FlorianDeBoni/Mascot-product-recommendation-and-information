import { createRouter, createWebHistory } from 'vue-router';
import HomePageVue from '../components/HomePage.vue';
import ChatbotHomeVue from '../components/information/ChatbotHomeVue.vue';
import HomeVue from '../components/recommendation/HomeVue.vue';
import TestVue from '@/components/TestVue.vue';

const routes = [
    {
        path: '',
        name: 'home',
        component: HomePageVue,
    },
    {
        path: '/mascot-product-information',
        name: 'information',
        component: ChatbotHomeVue,
    },
    {
        path: '/mascot-product-recommendation',
        name: 'recommendation',
        component: HomeVue,
    },
    {
        path: '/test',
        name: 'test',
        component: TestVue,
    }
];

const router = createRouter({
    history: createWebHistory(process.env.VUE_APP_BASE_URL),
    routes,
});

export default router;
