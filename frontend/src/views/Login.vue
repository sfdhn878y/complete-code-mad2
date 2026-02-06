<template>
  <div class="box">
    <h2>Login</h2>

    <form @submit.prevent="loginUser">
      <label>Email</label>
      <input type="email" v-model="email" required />

      <label>Password</label>
      <input type="password" v-model="password" required />

      <button>Login</button>
    </form>

    <p class="link">
      New user? 
      <router-link to="/register">Register</router-link>
    </p>
  </div>
</template>

<script>
import api from "../services/api";

export default {
  data() {
    return {

      email: "",      // user email input
      password: ""    // user password input

    };
  },

  methods: {
    loginUser() {
      // basic check (helps beginners understand flow)
      if (!this.email || !this.password) {
        alert("Please enter email and password");
        return;
      }

      // send login request to backend
      api.post("/login", {
        email: this.email,
        password: this.password
      })
      .then(response => {
        // login success
        console.log("login success", response.data);

        // save user info in browser
        localStorage.setItem("user_id", response.data.user_id);
        localStorage.setItem("role", response.data.role);

        // redirect based on role
        if (response.data.role === "company") {
          this.$router.push("/company-dashboard");
        } 
        else if (response.data.role === "student") {
          this.$router.push("/student-dashboard");
        } 
        else if (response.data.role === "admin") {
          // admin
          this.$router.push("/admin");
        }
      })
      .catch(error => {
        console.log("login error", error);

        // backend sent an error message
        if (error.response && error.response.data) {
          alert(error.response.data.msg);
        } 
        else {
          // server not running / network issue
          alert("Server not reachable. Is Flask running?");
        }
      });
    }
  }
};
</script>

<style scoped>
body {
  background: #f2f2f2;
}

.box {
  width: 360px;
  margin: 80px auto;
  background: #ffffff;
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
  font-size: 14px;
}

input {
  width: 100%;
  padding: 8px;
  margin-top: 5px;
  border: 1px solid #999;
}

button {
  width: 100%;
  margin-top: 20px;
  padding: 10px;
  background: #2563eb;
  color: white;
  border: none;
  cursor: pointer;
}

button:hover {
  background: #1e40af;
}

.link {
  margin-top: 15px;
  text-align: center;
  font-size: 14px;
}
</style>
