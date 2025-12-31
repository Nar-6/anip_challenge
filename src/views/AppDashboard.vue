<template>
  <div class="dashboard">
    <h1>Dashboard</h1>
    <div class="tabs">
      <button @click="active='ocr'">OCR</button>
      <button @click="active='face'">Reconnaissance faciale</button>
      <button @click="active='age'">Estimation âge</button>
      <button @click="active='spoof'">Anti-spoofing</button>
    </div>

    <div class="content">
      <UploadDoc v-if="active==='ocr'" />
      <FaceCompare v-if="active==='face'" />
      <AgeEstimation v-if="active==='age'" />
      <AntiSpoof v-if="active==='spoof'" />
    </div>
  </div>
</template>

<script>
import UploadDoc from '../components/UploadDoc.vue';
import FaceCompare from '../components/FaceCompare.vue';
import AgeEstimation from '../components/AgeEstimation.vue';
import AntiSpoof from '../components/AntiSpoof.vue';

export default {
  components: { UploadDoc, FaceCompare, AgeEstimation, AntiSpoof },
  data() {
    return { active: 'ocr' };
  },
};
</script>

<style scoped>
.dashboard {
    padding: 20px;
}
.tabs {
    display: flex;
    gap: 10px;
    margin-bottom: 20px;
}
.content {
    background-color: #1a1a1a;
    padding: 20px;
    border-radius: 8px;
}
</style>
