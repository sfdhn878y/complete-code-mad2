<template>
  <div class="box">
    <h2>Admin Dashboard</h2>

    

    <div >
      <p><b>Total Users:</b> {{ stats.total_users }}</p>
      <p><b>Companies:</b> {{ stats.companies }}</p>
      <p><b>Students:</b> {{ stats.students }}</p>

      <button @click="logout">Logout</button>
    </div>
  </div>
</template>

<script>
import api from "../services/api";

export default {
  data() {
    return {
      loading: true,
      stats: {}
    };
  },

  mounted() {
    // frontend role check (extra safety)
    const role = localStorage.getItem("role");

    if (role !== "admin") {
      alert("Access denied");
      this.$router.push("/login");
      return;
    }

    // call admin API
    api.get("/api/admin/dashboard")
      .then(res => {
        this.stats = res.data;
        this.loading = false;
      })
      .catch(err => {
        alert("Session expired or unauthorized");
        this.$router.push("/login");
      });
  },

  methods: {
    logout() {
      localStorage.clear();
      this.$router.push("/login");
    }
  }
};
</script>

<style scoped>
.box {
  width: 400px;
  margin: 80px auto;
  padding: 20px;
  background: #fff;
  border: 1px solid #ccc;
  font-family: Arial;
}
button {
  margin-top: 20px;
  padding: 10px;
}
</style>
