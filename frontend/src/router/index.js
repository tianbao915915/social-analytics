import { createRouter, createWebHistory } from 'vue-router'
import Dashboard from '../views/Dashboard.vue'
import Posts from '../views/Posts.vue'
import Keywords from '../views/Keywords.vue'
import Reports from '../views/Reports.vue'

const routes = [
  { path: '/', name: 'Dashboard', component: Dashboard },
  { path: '/posts', name: 'Posts', component: Posts },
  { path: '/keywords', name: 'Keywords', component: Keywords },
  { path: '/reports', name: 'Reports', component: Reports },
]

const router = createRouter({
  history: createWebHistory(),
  routes,
})

export default router
