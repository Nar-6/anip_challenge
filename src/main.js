import { createApp } from 'vue';
import App from './App.vue';
import router from './router';
import './assets/style.css';
import Toast, { POSITION } from "vue-toastification";
import "vue-toastification/dist/index.css";

const app = createApp(App);

const toastOptions = {
  position: POSITION.TOP_RIGHT,
  timeout: 3000,
  closeOnClick: true,
  pauseOnFocusLoss: true,
  pauseOnHover: true,
  draggable: true,
  draggablePercent: 0.6,
  showCloseButtonOnHover: false,
  hideProgressBar: false,
  closeButton: "button",
  icon: true,
  rtl: false,
  toastDefaults: {
    // Toast success - Vert personnalisé
    success: {
        color: '#FFFFFF', // Texte blanc
        backgroundColor: '#000', // Vert plus moderne
        iconColor: '#FFFFFF',
        bodyColor: '#FFFFFF'
    },
    // Toast error - Rouge personnalisé
    error: {
        color: '#FFFFFF',
        backgroundColor: '#EF4444', // Rouge vif
        iconColor: '#FFFFFF',
        bodyColor: '#FFFFFF'
    },
    // Toast warning - Orange personnalisé
    warning: {
        color: '#FFFFFF',
        backgroundColor: '#F59E0B', // Orange ambré
        iconColor: '#FFFFFF',
        bodyColor: '#FFFFFF'
    },
    // Toast info - Bleu personnalisé
    info: {
        color: '#FFFFFF',
        backgroundColor: '#3B82F6', // Bleu électrique
        iconColor: '#FFFFFF',
        bodyColor: '#FFFFFF'
    }
  }
};

app.use(Toast, toastOptions);
app.use(router);
app.mount('#app');
