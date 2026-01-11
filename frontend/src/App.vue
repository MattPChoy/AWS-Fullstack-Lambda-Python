<script setup lang="ts">
import Button from 'primevue/button'
import Card from 'primevue/card'
</script>

<template>
  <div class="app-container">
    <Card>
      <template #title>
        AWS Full Stack Application
      </template>
      <template #subtitle>
        Vue 3 + TypeScript + PrimeVue + Python + AWS CDK
      </template>
      <template #content>
        <p>Welcome to your new full-stack application!</p>
        <Button label="Get Started" icon="pi pi-check" class="p-button-success" />
      </template>
    </Card>
  </div>
</template>

<style scoped>
.app-container {
  padding: 2rem;
  max-width: 1200px;
  margin: 0 auto;
}
</style>
