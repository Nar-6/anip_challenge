import axios from 'axios';
import { ref } from 'vue';
import { useToast } from 'vue-toastification';
const error = ref([]);
const loading = ref(false);
const toastr = useToast();
const apiUrl = process.env.VUE_APP_API_URL

export function setCookie(name, value, days = null) {
    let expires = '';
    if (days !== null) {
        const date = new Date();
        date.setTime(date.getTime() + days * 24 * 60 * 60 * 1000);
        expires = '; expires=' + date.toUTCString();
    }

    let secure = '';
    if (window.location.protocol === 'https:') {
        secure = '; Secure'; // Ajoute le flag Secure si la connexion est HTTPS
    }

    document.cookie = name + '=' + (value || '') + expires + '; path=/' + secure;
}

export function deleteCookie(name) {
    let secure = '';
    if (window.location.protocol === 'https:') {
        secure = '; Secure';
    }

    document.cookie = name + '=; expires=Thu, 01 Jan 1970 00:00:00 UTC; path=/;' + secure;
}


export function getCookie(name) {
    const nameEQ = name + '=';
    const ca = document.cookie.split(';');
    for (let i = 0; i < ca.length; i++) {
        let c = ca[i];
        while (c.charAt(0) == ' ') c = c.substring(1, c.length);
        if (c.indexOf(nameEQ) == 0) return c.substring(nameEQ.length, c.length);
    }
    return null;
}

/**
 * Fonction pour envoyer une requête POST
 * @param {string} endpoint - L'endpoint de l'API
 * @param {Object} formData - Les données à envoyer
 */
export async function apiPost(endpoint, formData, file = false) {
    // Indiquer que la requête est en cours
    loading.value = true;

    try {
        // Envoie de la requête POST
        const response = 
        file == false
            ? await axios.post(apiUrl + endpoint, formData, {
                headers: {
                    Authorization: `Bearer ${getCookie('accessToken')}`
                }
            })
            : await axios.post(apiUrl + endpoint, formData, {
                headers: {
                    Authorization: `Bearer ${getCookie('accessToken')}`,
                    "Content-Type":  "multipart/form-data"
                }
            });        
        // Vérification de la réponse
        if (response.status === 200  || response.status === 201  ) {
            return response;
        } else {
            return null;
        }
    } catch (err) {
        handleApiError(err);
    } finally {
        loading.value = false;
    }
}

/**
 * Fonction pour envoyer une requête GET
 * @param {string} endpoint - L'endpoint de l'API
 * @param {Object} element - L'objet pour stocker les données reçues
 */
export async function apiGet(endpoint, element) {
    loading.value = true;

    try {
        const response = await axios.get(apiUrl + endpoint, {
            headers: {
                Authorization: `Bearer ${getCookie('accessToken')}`
            }
        });
        if (response.status === 200) {
            element.items = response.data;
        }
    } catch (err) {
        handleApiError(err);
    } finally {
        loading.value = false;
    }
}

/**
 * Fonction pour envoyer une requête PATCH
 * @param {string} endpoint - L'endpoint de l'API
 * @param {Object} formData - Les données à envoyer
 * @param {Object} element - L'objet pour stocker les données mises à jour
 */
export async function apiPatch(endpoint, formData = null, file = false) {
    loading.value = true;

    try {
        const response =
            formData == null
                ? await axios.patch(apiUrl + endpoint, {
                      headers: {
                          Authorization: `Bearer ${getCookie('accessToken')}`
                      }
                  })
                :
                file == false
                    ? await axios.patch(apiUrl + endpoint, formData, {
                            headers: {
                                Authorization: `Bearer ${getCookie('accessToken')}`
                            }
                        })
                    : await axios.patch(apiUrl + endpoint, formData, {
                        headers: {
                            Authorization: `Bearer ${getCookie('accessToken')}`,
                            "Content-Type": "multipart/form-data"
                        }
                    });

        if (response.status === 200 ) {
            return response;
        } else {
            return null;
        }
    } catch (err) {
        handleApiError(err);
    } finally {
        loading.value = false;
    }
}

/**
 * Fonction pour envoyer une requête DELETE
 * @param {string} endpoint - L'endpoint de l'API
 */
export async function apiDelete(endpoint) {
    loading.value = true;

    try {
        const response = await axios.delete(apiUrl + endpoint, {
            headers: {
                Authorization: `Bearer ${getCookie('accessToken')}`
            }
        });

        if (response.status === 200) {
            return response;
        } else {
            return null;
        }
    } catch (err) {
        handleApiError(err);
    } finally {
        loading.value = false;
    }
}

export async function get(endpoint) {
    loading.value = true;
    try {
        const response = await axios.get(apiUrl + endpoint, {
            headers: {
                Authorization: `Bearer ${getCookie('accessToken')}`
            }
        });
        if (response.status === 200) {
            return response.data;
        }
    } catch (err) {
        handleApiError(err);
    } finally {
        loading.value = false;
    }
}

/**
 * Gestion des erreurs API
 * @param {Object} err - L'objet erreur
 */
function handleApiError(err) {
    console.log(err);
    if (err.response && err.response.status >= 400) {
        const messages = err.response.data.detail;
        if (Array.isArray(messages)) {
            messages.forEach((msg) => {
                error.value.push(msg || 'An error occurred');
                toastr.error(msg || 'An error occurred');
            });
        } else {
            error.value.push(messages || 'An error occurred');
            toastr.error(messages || 'An error occurred');
        }
    } else {
        error.value.push('An unexpected error occurred');
        toastr.error('An unexpected error occurred');
    }
}

export { error, loading };