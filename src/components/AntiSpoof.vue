<template>
  <div class="container">
    <div class="card">
      <h2>Vérifier que c'est une vraie photo</h2>

      <div class="uploads">
        <!-- Upload 1
        <label class="upload">
          <span v-if="!file1">Choisir la première image</span>
          <img v-else :src="preview1" alt="Preview 1" class="preview" />
          <input type="file" accept="image/*" @change="onFileChange($event, 1)" />
        </label> -->

        <!-- Upload 2 -->
        <label class="upload">
          <span v-if="!file2">Choisir l'image</span>
          <img v-else :src="preview2" alt="Preview 2" class="preview" />
          <input type="file" accept="image/*" @change="onFileChange($event, 2)" />
        </label>
      </div>

      <button  :disabled="!file2 || loading" @click="estimateAge">
        <template v-if="!loading">
            🚀 Vérifier
        </template>
        <template v-else>
            <div class="spinner"></div>
        </template>
      </button>

      <div v-if="result" class="result-ui">
        <!-- Statut -->
        <div
            class="status"
            :class="result.real ? 'status-real' : 'status-fake'"
        >
            <span class="icon">{{ result.real ? '✅' : '❌' }}</span>
            <span class="text">
            {{ result.real ? 'Visage réel détecté' : 'Faux visage détecté' }}
            </span>
        </div>

        <!-- Détails -->
        <div class="metrics">
            <div class="metric">
            <span class="label">Score :</span>
            <span class="value">{{ result.score.toFixed(3) }}</span>
            </div>
            <div class="metric">
            <span class="label">Laplacian Var :</span>
            <span class="value">{{ result.laplacian_var.toFixed(2)  }}</span>
            </div>
            <div class="metric">
            <span class="label">Histogram Var :</span>
            <span class="value">{{ result.hist_var.toFixed(2)  }}</span>
            </div>
        </div>
      </div> 

    </div>
  </div>
</template>

<script>
import { apiPost } from '@/utils/api-services';
import { useToastService } from '@/utils/toast-services';

export default {
  data() {
    return { 
      file1: null, 
      file2: null, 
      preview1: null, 
      preview2: null, 
      result: null,
      loading: false
    };
  },
  methods: {
    onFileChange(event, index) {
      const file = event.target.files[0];
      if (!file) return;

      const url = URL.createObjectURL(file);

      if (index === 1) {
        this.file1 = file;
        this.preview1 = url;
      } else {
        this.file2 = file;
        this.preview2 = url;
      }
    },
    async estimateAge() {
      this.loading = true;
      const form = new FormData();
      form.append("file", this.file2);

      const response = await apiPost('/face/anti-spoofing', form);
      
      if (response?.status == 200 && !response.data.data.error) {
        useToastService().success('Vérification réussie !');
        this.result = response.data.data;

      } else if (response?.status == 200 && response.data.data.error) {
        useToastService().error('Aucun visage détecté !');
      }
      this.loading = false;
    },
  },
};
</script>

<style scoped>
/* Container principal */
.container {
  display: flex;
  justify-content: center;
  align-items: center;
  background-color: #1a1a1a;
  font-family: Arial, sans-serif;
  color: white;
  /* min-height: 100vh;
  padding: 20px; */
}

.spinner {
    width: 20px;
    height: 20px;
    border: 5px solid rgba(255, 255, 255, 0.2);
    border-radius: 50%;
    border-top-color: #3b82f6;
    animation: spin 0.8s linear infinite;
    margin: 0 auto;
}

@keyframes spin {
    to { transform: rotate(360deg); }
}

/* Carte principale */
.card {
  width: 100%;
  max-width: 600px;
  border-radius: 20px;
  padding: 30px;
  text-align: center;
  transition: transform 0.3s;
}

.card:hover {
  transform: scale(1.02);
}

/* Titre */
.card h2 {
  color: #4fa3ff;
  font-size: 28px;
  margin-bottom: 25px;
  font-weight: bold;
}

/* Uploads */
.uploads {
  display: flex;
  gap: 20px;
  margin-bottom: 25px;
}

.upload {
  flex: 1;
  border: 2px dashed #555;
  border-radius: 12px;
  height: 400px;
  display: flex;
  justify-content: center;
  align-items: center;
  cursor: pointer;
  transition: all 0.3s;
  position: relative;
  overflow: hidden;
}

.upload:hover {
  border-color: #4fa3ff;
  background-color: rgba(79,163,255,0.1);
}

.upload span {
  pointer-events: none;
}

.upload input {
  display: none;
}

.preview {
  width: 100%;
  height: 100%;
  object-fit: cover;
  border-radius: 12px;
}

/* Bouton */
button {
  width: 100%;
  padding: 12px 0;
  border: none;
  border-radius: 12px;
  font-size: 16px;
  font-weight: bold;
  background-color: #4fa3ff;
  color: white;
  cursor: pointer;
  transition: all 0.3s;
}

button:hover:not(:disabled) {
  background-color: #3a8ee0;
  transform: scale(1.02);
}

button:disabled {
  background-color: #555;
  cursor: not-allowed;
}

/* Résultat */
.result {
  margin-top: 20px;
  background-color: #3a3a3a;
  padding: 15px;
  border-radius: 12px;
  overflow-x: auto;
  text-align: left;
  font-size: 14px;
}

.result-ui {
  margin-top: 20px;
  padding: 20px;
  background-color: #2e2e2e;
  border-radius: 16px;
  text-align: center;
  color: white;
}

/* Statut principal */
.status {
  display: flex;
  justify-content: center;
  align-items: center;
  gap: 10px;
  font-size: 20px;
  font-weight: bold;
  margin-bottom: 20px;
}
.status-real { color: #4caf50; }  /* Vert */
.status-fake { color: #ff4d4d; }  /* Rouge */
.status .icon { font-size: 28px; }

/* Métriques */
.metrics {
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: 12px;
}
.metric {
  background: #3a3a3a;
  padding: 10px;
  border-radius: 10px;
}
.metric .label {
  display: block;
  font-size: 14px;
  color: #aaa;
}
.metric .value {
  font-size: 16px;
  font-weight: bold;
}

</style>
