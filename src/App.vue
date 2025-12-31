<template>
  <div id="app">
    <router-view></router-view>
  </div>
</template>

<script>
export default {
  name: 'App'
}
</script>

<style>
#app {
  font-family: Avenir, Helvetica, Arial, sans-serif;
  -webkit-font-smoothing: antialiased;
  -moz-osx-font-smoothing: grayscale;
  text-align: center;
  color: #a4b5c5;
  margin-top: 0; /* Retirer la marge du haut */
}

/* Styles globaux */
body {
  margin: 0;
  padding: 0;
  background-color: #f5f5f5;
}
</style>