<template>
  <div class="container">
    <h2 class="title">OCR / Import de documents</h2>

    <!-- Upload -->
       <!-- Drop zones -->
    <div class="dropzones">
      <!-- Excel -->
      <div class="dropzone excel flex flex-col" @click="$refs.excelInput.click()" @drop.prevent="handleDrop($event, 'excel')" @dragover.prevent>
        <img src="../assets/images/excel.png" alt="" width="50" height="50">
        <p>Déposez votre fichier Excel ou cliquez ici</p>
        <input type="file" ref="excelInput" class="hidden-input" accept=".xlsx,.xls" @change="handleFile($event, 'excel')" />
      </div>

      <!-- PDF -->
      <div class="dropzone pdf flex flex-col" @click="$refs.pdfInput.click()" @drop.prevent="handleDrop($event, 'pdf')" @dragover.prevent>
        <img src="../assets/images/pdf.png" alt="" width="50" height="50">
        <p>Déposez votre fichier PDF ou cliquez ici</p>
        <input type="file" ref="pdfInput" class="hidden-input" accept=".pdf" @change="handleFile($event, 'pdf')" />
      </div>

      <!-- Image -->
      <div class="dropzone image flex flex-col" @click="$refs.imgInput.click()" @drop.prevent="handleDrop($event, 'image')" @dragover.prevent>
        <img src="../assets/images/photo.png" alt="" width="50" height="50">
        <p>Déposez votre image ou cliquez ici</p>
        <input type="file" ref="imgInput" class="hidden-input" accept=".jpg,.jpeg,.png" @change="handleFile($event, 'image')" />
      </div>

      <!-- CSV -->
      <div class="dropzone csv flex flex-col" @click="$refs.csvInput.click()" @drop.prevent="handleDrop($event, 'csv')" @dragover.prevent>
        <img src="../assets/images/csv.png" alt="" width="50" height="50">
        <p>Déposez votre fichier CSV ou cliquez ici</p>
        <input type="file" ref="csvInput" class="hidden-input" accept=".csv" @change="handleFile($event, 'csv')" />
      </div>
    </div>

  

    <!-- Aperçu fichier sélectionné -->
    <div v-if="file" class="file-info">
      <p><strong>Fichier sélectionné :</strong> {{ file.name }}</p>
      <p><strong>Taille :</strong> {{ (file.size / 1024).toFixed(2) }} KB</p>
      <p><strong>Type :</strong> {{ file.type || 'Inconnu' }}</p>
    </div>

    <!-- Bouton envoyer -->
    <button @click="upload" :disabled="!file || loading" class="upload-btn">
      <template v-if="!loading">
            🚀 Envoyer
        </template>
        <template v-else>
            <div class="spinner"></div>
        </template>
    </button>

    <div v-if="fileType == 'excel'">
      <!-- Aperçu des feuilles Excel -->
      <div v-for="(sheet, sIndex) in parsedData" :key="sIndex" class="sheet">
      <h4>{{ sheet.sheet }}</h4>
      <table v-if="sheet.rows">
          <thead>
          <tr>
              <th v-for="(col, cIndex) in sheet.rows[0]" :key="cIndex">{{ col }}</th>
          </tr>
          </thead>
          <tbody>
          <tr v-for="(row, rIndex) in sheet.rows.slice(1)" :key="rIndex">
              <td v-for="(cell, cellIndex) in row" :key="cellIndex">{{ cell }}</td>
          </tr>
          </tbody>
      </table>
      <p v-else>Aucune donnée dans cette feuille</p>
      </div>
    </div>
    <div v-if="fileType == 'pdf'">
      <div v-for="(page, pIndex) in parsedData" :key="pIndex" class="pdf-page">
        <h4>Page {{ page.page }}</h4>

        <!-- Affichage des tableaux -->
        <div v-for="(table, tIndex) in page.tables" :key="tIndex" class="pdf-table">
          <p>Tableau {{ tIndex + 1 }}</p>
          <table v-if="table.rows && table.rows.length">
            <thead>
              <tr>
                <th v-for="(col, cIndex) in table.rows[0]" :key="cIndex">{{ col }}</th>
              </tr>
            </thead>
            <tbody>
              <tr v-for="(row, rIndex) in table.rows.slice(1)" :key="rIndex">
                <td v-for="(cell, cellIndex) in row" :key="cellIndex">{{ cell }}</td>
              </tr>
            </tbody>
          </table>
          <p v-else>Aucune donnée dans ce tableau</p>
        </div>

        <!-- Affichage du texte ligne par ligne -->
        <div class="pdf-text">
          <p v-for="(line, lIndex) in page.text_lines" :key="lIndex">{{ line.line }}</p>
        </div>
      </div>
    </div>


    <!-- JSON brut -->
  </div>
</template>

<script>
import { apiPost } from "@/utils/api-services";

export default {
  data() {
    return {
      file: null,
      result: null,
      parsedData: null, // Pour reconstruire le fichier
      fileType: null,
      loading: false
    };
  },
  methods: {
     handleFile(event, type) {
      this.file = event.target.files[0];
      this.fileType = type;
      this.parsedData = null;
    },
    handleDrop(event, type) {
      const droppedFile = event.dataTransfer.files[0];
      if (!droppedFile) return;
      this.file = droppedFile;
      this.fileType = type;
      this.parsedData = null;
    },
    // handleFile(event) {
    //   this.file = event.target.files[0];
    //   this.result = null;
    //   this.parsedData = null;
    // },
    async upload() {
      if (!this.file) return;
      this.loading = true;
      const form = new FormData();
      form.append("file", this.file);
      let endpoint = "";
        switch (this.fileType) {
          case "excel": endpoint = "/ocr/excel"; break;
          case "pdf": endpoint = "/ocr/pdf"; break;
          case "image": endpoint = "/ocr/image"; break;
          case "csv": endpoint = "/ocr/csv"; break;
        }

      try {
        const res = await apiPost(endpoint, form)

        this.result = JSON.stringify(res.data, null, 2);

        // Adaptation à la structure renvoyée par ton backend : [{sheet: "NomFeuille", rows: [...]}, ...]
        if (res.data?.data) {
          this.parsedData = JSON.parse(res.data.data);
          console.log(this.parsedData);
        }
      } catch (err) {
        this.result = err.message;
      }
      this.loading =false;
    },
  },
};
</script>

<style scoped>
.container {
  /* max-width: 900px; */
  /* margin: 40px auto; */
  /* padding: 25px; */
  font-family: Arial, sans-serif;
  color: #fff;
  /* background: #1a1a1a;
  border-radius: 16px;
  box-shadow: 0 10px 30px rgba(0,0,0,0.5); */
  transition: transform 0.3s;
}

/* .container:hover {
  transform: scale(1.01);
} */

.dropzones {
  display: flex;
  gap: 15px;
  margin-bottom: 15px;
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

.dropzone {
  flex: 1 1 45%;
  height: 120px;
  border: 2px dashed #555;
  border-radius: 12px;
  display: flex;
  justify-content: center;
  align-items: center;
  cursor: pointer;
  background: #222;
  transition: 0.3s;
  text-align: center;
}

.dropzone.excel:hover {
  border-color: #278333;
  background: rgba(141, 255, 79, 0.1);
}
.dropzone.pdf:hover {
  border-color: #ff4f4f;
  background: rgba(255, 126, 79, 0.1);
}
.dropzone.csv:hover {
  border-color: #4fa3ff;
  background: rgba(79,163,255,0.1);
}
.dropzone.image:hover {
  border-color: #e8ff4f;
  background: rgba(232, 255, 79, 0.1);
}

.hidden-input {
  display: none;
}

.upload-btn {
  padding: 10px 20px;
  background: #4fa3ff;
  border: none;
  border-radius: 8px;
  color: white;
  cursor: pointer;
}

.upload-btn:disabled {
  background: #666;
  cursor: not-allowed;
}

.preview {
  margin-top: 20px;
  background: #2c2c2c;
  padding: 15px;
  border-radius: 10px;
}

.title {
  color: #4fa3ff;
  margin-bottom: 25px;
  text-align: center;
  font-size: 28px;
}

.file-info {
  margin-top: 10px;
  padding: 10px 15px;
  background: #2c2c2c;
  border-radius: 10px;
  font-size: 14px;
  line-height: 1.4;
}

.upload-btn {
  margin-top: 15px;
  padding: 12px 25px;
  background: #4fa3ff;
  border: none;
  border-radius: 10px;
  color: white;
  font-weight: bold;
  cursor: pointer;
  transition: all 0.3s;
  box-shadow: 0 5px 15px rgba(79,163,255,0.3);
}

.upload-btn:hover:not(:disabled) {
  background: #3a8ee0;
  transform: translateY(-2px);
  box-shadow: 0 8px 20px rgba(79,163,255,0.4);
}

.upload-btn:disabled {
  background: #666;
  cursor: not-allowed;
}

.preview {
  margin-top: 50px;
  background: #2c2c2c;
  padding: 20px;
  border-radius: 12px;
  overflow-x: auto;
}

.sheet {
  margin-bottom: 25px;
  overflow-x: auto;
}

table {
  width: 100%;
  border-collapse: collapse;
  background: #333;
}

th, td {
  border: 1px solid #555;
  padding: 10px;
  text-align: center;
  transition: background 0.2s;
}

th {
  background: #4fa3ff;
  color: white;
}

tbody tr:hover {
  background: rgba(79,163,255,0.15);
}

pre {
  margin-top: 20px;
  padding: 15px;
  background: #222;
  border-radius: 10px;
  overflow-x: auto;
}

.pdf-page {
  margin-bottom: 30px;
  padding: 15px;
  margin-top: 25px;
  background: #2c2c2c;
  border-radius: 12px;
}

.pdf-table {
  margin-bottom: 15px;
  overflow-x: auto;
}

.pdf-text p {
  margin: 4px 0;
  line-height: 1.5;
}

</style>
