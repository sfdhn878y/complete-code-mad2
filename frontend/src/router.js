import { createRouter, createWebHistory } from "vue-router";

import Login from "./views/Login.vue";
import Register from "./views/Register.vue";
import CompanyDashboard from "./views/CompanyDashboard.vue";
import AdminDashboard from "./views/AdminDashboard.vue";

const routes = [
  { path: "/", redirect: "/login" },

  // auth
  { path: "/login", component: Login },
  { path: "/register", component: Register },

  // dashboards
  { path: "/company-dashboard", component: CompanyDashboard },
  { path: "/admin", component: AdminDashboard }
];

const router = createRouter({
  history: createWebHistory(),
  routes
});

export default router;
