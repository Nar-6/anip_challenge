<template>
  <div class="container">
    <div class="card">
      <h2>Comparaison de visages</h2>

      <div class="uploads">
        <!-- Upload 1 -->
        <label class="upload">
          <span v-if="!file1">Choisir la première image</span>
          <img v-else :src="preview1" alt="Preview 1" class="preview" />
          <input type="file" accept="image/*" @change="onFileChange($event, 1)" />
        </label>

        <!-- Upload 2 -->
        <label class="upload">
          <span v-if="!file2">Choisir la deuxième image</span>
          <img v-else :src="preview2" alt="Preview 2" class="preview" />
          <input type="file" accept="image/*" @change="onFileChange($event, 2)" />
        </label>
      </div>

      <button  :disabled="!file1 || !file2 || loading" @click="compare">
        <template v-if="!loading">
            🚀 Comparer
        </template>
        <template v-else>
            <div class="spinner"></div>
        </template>
      </button>

      <div v-if="result" class="result-ui">
        <div :class="['status', result.similarity_score.verified ? 'match' : 'nomatch']">
          <span class="icon">
            {{ result.similarity_score.verified ? '✅' : '❌' }}
          </span>
          <span class="message">
            {{ result.similarity_score.verified ? 'Les visages correspondent !' : 'Les visages ne correspondent pas.' }}
          </span>
        </div>
        <div class="score">
          <p><strong>Similarité :</strong> {{ result.similarity_score.similarity.toFixed(2) }}%</p>
          <p><strong>Distance :</strong> {{ result.similarity_score.distance.toFixed(3) }}</p>
          <p><strong>Seuil :</strong> {{ result.similarity_score.threshold }}</p>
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
    async compare() {
      this.loading = true;
      const form = new FormData();
      form.append("file1", this.file1);
      form.append("file2", this.file2);

      const response = await apiPost('/face/compare', form);
      
      if (response?.status == 200) {
        useToastService().success('Comparaison réussie !');
        this.result = response.data;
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
  max-width: 1000px;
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

.result-ui { margin-top: 20px; padding: 20px; background-color: #2c2c2c; border-radius: 16px; text-align: center; }
.status { display: flex; align-items: center; justify-content: center; gap: 10px; font-size: 18px; font-weight: bold; margin-bottom: 15px; }
.status.match { color: #4fa3ff; }
.status.nomatch { color: #ff4d4f; }
.score p { margin: 4px 0; font-size: 14px; color: #ddd; }
</style>
