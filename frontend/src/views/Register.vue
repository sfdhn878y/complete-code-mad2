<template>
  <div class="box">
    <h2>Register</h2>

    <form @submit.prevent="registerUser">
      <label>Name</label>
      <input v-model="name" required />

      <label>Email</label>
      <input type="email" v-model="email" required />

      <label>Password</label>
      <input type="password" v-model="password" required />

      <label>Role</label>
      <select v-model="role" required>
        <option value="">Select</option>
        <option value="student">Student</option>
        <option value="company">Company</option>
      </select>

      <button>Register</button>
    </form>

    <p class="link">
      Already have an account?
      <router-link to="/login">Login</router-link>
    </p>
  </div>
</template>

<script>
import api from "../services/api";

export default {
  data() {
    return {
      name: "",
      email: "",
      password: "",
      role: ""
    };
  },
  methods: {
    registerUser() {
      api.post("/register", {
        name: this.name,
        email: this.email,
        password: this.password,
        role: this.role
      })
      .then(() => {
        alert("Registration successful. Please login.");
        this.$router.push("/login");
      })
      .catch(err => {
        alert(err.response.data.msg);
      });
    }
  }
};
</script>

<style scoped>


.box {
  width: 380px;
  margin: 60px auto;
  background: white;
  padding: 20px;
  border: 1px solid #ccc;
  font-family: Arial, Helvetica, sans-serif;
}

h2 {
  text-align: center;
  margin-bottom: 20px;
}

label {
  display: block;
  margin-top: 12px;
}

input, select {
  width: 100%;
  padding: 8px;
  margin-top: 5px;
  border: 1px solid #999;
}

button {
  width: 100%;
  margin-top: 20px;
  padding: 10px;
  background: #16a34a;
  color: white;
  border: none;
  cursor: pointer;
}

button:hover {
  background: #15803d;
}

.link {
  margin-top: 15px;
  text-align: center;
}
</style>
