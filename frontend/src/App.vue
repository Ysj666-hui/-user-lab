<script setup>
import { ref, onMounted } from 'vue'
import axios from 'axios'

const api = axios.create({ baseURL: 'http://localhost:8080/api/users' })

const users = ref([])
const form = ref({ name: '', email: '' })
const editingId = ref(null)
const error = ref('')

function reset() { editingId.value = null; form.value = { name: '', email: '' } }

function showError(e) { error.value = `请求失败：${e.response?.status ?? '网络错误'}，请检查输入和服务状态` }

async function load() {
  try { users.value = (await api.get('')).data; error.value = '' }
  catch (e) { showError(e) }
}

function edit(u) { editingId.value = u.id; form.value = { name: u.name, email: u.email } }

async function save() {
  try {
    if (editingId.value === null) await api.post('', form.value)
    else await api.put(`/${editingId.value}`, form.value)
    reset(); await load()
  } catch (e) { showError(e) }
}

async function remove(id) {
  if (!confirm('确定删除该用户吗？')) return
  try { await api.delete(`/${id}`); if (editingId.value === id) reset(); await load() }
  catch (e) { showError(e) }
}

onMounted(load)
</script>

<template>
  <main>
    <h1>用户管理</h1>
    <p class="page-desc">在此维护用户信息</p>
    <p v-if="error" role="alert">{{ error }}</p>
    <form @submit.prevent="save">
      <label>姓名 <input v-model.trim="form.name" maxlength="50" required></label>
      <label>邮箱 <input v-model.trim="form.email" type="email" maxlength="100" required></label>
      <button type="submit">{{ editingId === null ? '新增' : '保存修改' }}</button>
      <button type="button" @click="reset">清空</button>
    </form>
    <table>
      <thead><tr><th>ID</th><th>姓名</th><th>邮箱</th><th>操作</th></tr></thead>
      <tbody><tr v-for="u in users" :key="u.id">
        <td>{{ u.id }}</td><td>{{ u.name }}</td><td>{{ u.email }}</td>
        <td><button @click="edit(u)">编辑</button><button @click="remove(u.id)">删除</button></td>
      </tr></tbody>
    </table>
  </main>
</template>

<style scoped>
main { max-width: 850px; margin: 2rem auto; font-family: sans-serif; }
.page-desc { margin: -.6rem 0 1rem; color: #555; }
form { display: flex; flex-wrap: wrap; gap: .7rem; margin-bottom: 1rem; }
table { border-collapse: collapse; width: 100%; }
th, td { border: 1px solid #ccc; padding: .5rem; text-align: left; }
button { margin-right: .3rem; }
</style>
