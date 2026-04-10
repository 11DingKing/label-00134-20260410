import { createRouter, createWebHistory } from 'vue-router'

const router = createRouter({
  history: createWebHistory(),
  routes: [
    {
      path: '/',
      redirect: '/dashboard',
    },
    {
      path: '/dashboard',
      name: 'Dashboard',
      component: () => import('../views/Dashboard.vue'),
    },
    {
      path: '/analysis',
      name: 'StockAnalysis',
      component: () => import('../views/StockAnalysis.vue'),
    },
    {
      path: '/watchlist',
      name: 'Watchlist',
      component: () => import('../views/Watchlist.vue'),
    },
    {
      path: '/backtest',
      name: 'Backtest',
      component: () => import('../views/Backtest.vue'),
    },
  ],
})

export default router
