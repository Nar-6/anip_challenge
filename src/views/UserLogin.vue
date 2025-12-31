<template>
  <div class="login-container">
    <h1>Connexion</h1>
    <form @submit.prevent="login">
      <input v-model="email" type="text" placeholder="Email de l'utilisateur" required />
      <input v-model="password" type="password" placeholder="Mot de passe" required />
      <button type="submit">Se connecter</button>
    </form>
  </div>
</template>

<script>
import { apiPost, setCookie } from '@/utils/api-services';
import { useToastService } from '@/utils/toast-services';
export default {
  data() {
    return {
      email: '',
      password: '',
      // error: []
    };
  },
  methods: {
    async login() {
      const formData = new FormData();
      formData.append('username', this.email);
      formData.append('password', this.password);

      const response = await apiPost('/auth/login', formData);
      
      if (response?.status == 200) {
        useToastService().success('Connexion réussie !')
        setCookie('userInfo', response.data);
        setCookie('accessToken', response.data.access_token);
        this.$router.push('/dashboard');
      }
      // Pour l'instant on redirige directement
    },
  },
};
</script>

<style scoped>
.login-container {
    display: flex;
    flex-direction: column;
    align-items: center;
    justify-content: center;
    height: 100vh;
}
form {
    display: flex;
    flex-direction: column;
    gap: 15px;
    width: 300px;
}
</style>
