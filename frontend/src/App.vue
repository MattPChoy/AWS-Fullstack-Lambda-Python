<script setup lang="ts">
import { ref, onMounted } from 'vue'
import Button from 'primevue/button'
import Card from 'primevue/card'
import Message from 'primevue/message'

interface Item {
  id: number
  name: string
  description: string
}

interface Config {
  apiEndpoint: string
}

const items = ref<Item[]>([])
const loading = ref(false)
const error = ref<string | null>(null)
const apiEndpoint = ref<string>('')

// Fetch runtime configuration
const loadConfig = async () => {
  try {
    const response = await fetch('/config.json')
    if (!response.ok) {
      throw new Error('Failed to load config')
    }
    const config: Config = await response.json()
    apiEndpoint.value = config.apiEndpoint
  } catch (e) {
    // Fallback to environment variable for local development
    apiEndpoint.value = import.meta.env.VITE_API_ENDPOINT || 'http://localhost:8000'
    console.warn('Using fallback API endpoint:', apiEndpoint.value)
  }
}

const fetchItems = async () => {
  if (!apiEndpoint.value) {
    error.value = 'API endpoint not configured'
    return
  }

  loading.value = true
  error.value = null

  try {
    const response = await fetch(`${apiEndpoint.value}/api/items`)

    if (!response.ok) {
      throw new Error(`HTTP error! status: ${response.status}`)
    }

    const data = await response.json()
    items.value = data
  } catch (e) {
    error.value = e instanceof Error ? e.message : 'Failed to fetch items'
    console.error('Error fetching items:', e)
  } finally {
    loading.value = false
  }
}

onMounted(() => {
  loadConfig()
})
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

        <div class="button-container">
          <Button
            label="Fetch Data from Backend"
            icon="pi pi-download"
            class="p-button-success"
            :loading="loading"
            @click="fetchItems"
          />
        </div>

        <Message v-if="error" severity="error" :closable="false">
          {{ error }}
        </Message>

        <div v-if="items.length > 0" class="items-container">
          <h3>Items from Backend:</h3>
          <Card v-for="item in items" :key="item.id" class="item-card">
            <template #title>{{ item.name }}</template>
            <template #content>
              <p><strong>ID:</strong> {{ item.id }}</p>
              <p><strong>Description:</strong> {{ item.description }}</p>
            </template>
          </Card>
        </div>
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

.button-container {
  margin: 1.5rem 0;
}

.items-container {
  margin-top: 2rem;
}

.items-container h3 {
  margin-bottom: 1rem;
  color: #495057;
}

.item-card {
  margin-bottom: 1rem;
}
</style>
