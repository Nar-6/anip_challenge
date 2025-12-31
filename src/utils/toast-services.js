import { useToast } from "vue-toastification";

class ToastService {
  constructor() {
    this.toast = useToast();
  }

  success(message, options = {}) {
    this.toast.success(message, {
      timeout: 3000,
      ...options
    });
  }

  error(message, options = {}) {
    this.toast.error(message, {
      timeout: 5000,
      ...options
    });
  }

  warning(message, options = {}) {
    this.toast.warning(message, {
      timeout: 4000,
      ...options
    });
  }

  info(message, options = {}) {
    this.toast.info(message, {
      timeout: 3000,
      ...options
    });
  }

  // Toast avec action personnalisée
  withAction(message, actionText, actionCallback, options = {}) {
    this.toast(message, {
      timeout: false, // Ne pas fermer automatiquement
      closeOnClick: false,
      ...options,
      action: {
        text: actionText,
        onClick: (e, toastObject) => {
          actionCallback();
          toastObject.goAway(0);
        }
      }
    });
  }
}

// Instance globale
export const toastService = new ToastService();

// Pour l'utiliser dans les composants
export const useToastService = () => toastService;