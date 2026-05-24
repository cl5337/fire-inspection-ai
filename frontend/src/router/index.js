import { createRouter, createWebHistory } from 'vue-router'
import Layout from '@/components/Layout.vue'

const routes = [
  {
    path: '/',
    component: Layout,
    redirect: '/clause-search',
    children: [
      {
        path: 'clause-search',
        name: 'ClauseSearch',
        component: () => import('@/views/ClauseSearch.vue'),
        meta: { title: '条文检索', icon: 'Search' }
      },
      {
        path: 'inspection-list',
        name: 'InspectionList',
        component: () => import('@/views/InspectionList.vue'),
        meta: { title: '查验清单', icon: 'List' }
      },
      {
        path: 'inspection-report',
        name: 'InspectionReport',
        component: () => import('@/views/InspectionReport.vue'),
        meta: { title: '审验报告', icon: 'Document' }
      },
      {
        path: 'conflict-detection',
        name: 'ConflictDetection',
        component: () => import('@/views/ConflictDetection.vue'),
        meta: { title: '冲突检测', icon: 'Warning' }
      }
    ]
  }
]

const router = createRouter({
  history: createWebHistory(),
  routes
})

export default router
