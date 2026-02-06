<template>
  <div class="container">
    <h2>Company Dashboard</h2>

    <div class="card">
      <p><b>Company:</b> {{ company.name }}</p>
      <p><b>Website:</b> {{ company.website }}</p>
    </div>

    <h3>Your Jobs</h3>

   <table>
  <thead>
    <tr>
      <th>Title</th>
      <th>Status</th>
      <th>Deadline</th>
    </tr>
  </thead>

  <tbody>
    <tr v-for="job in jobs" :key="job.id">
      <td>{{ job.title }}</td>
      <td>{{ job.status }}</td>
      <td>{{ job.deadline }}</td>
    </tr>
  </tbody>
</table>

  </div>
</template>

<script>
import api from "../services/api";

export default {
  data() {
    return {
      company: {},
      jobs: []
    };
  },

  mounted() {
    const userId = localStorage.getItem("user_id");

    api.get(`/company/dashboard/${userId}`)
      .then(res => {
        this.company = res.data.company;
        this.jobs = res.data.jobs;
      })
      .catch(() => {
        alert("Failed to load dashboard");
      });
  }
};
</script>

<style scoped>
.container {
  width: 90%;
  margin: 30px auto;
  font-family: Arial, Helvetica, sans-serif;
}

.card {
  background: #ffffff;
  padding: 15px;
  border: 1px solid #ccc;
  margin-bottom: 20px;
}

table {
  width: 100%;
  border-collapse: collapse;
}

th, td {
  border: 1px solid #999;
  padding: 8px;
  text-align: left;
}

th {
  background: #f0f0f0;
}
</style>
