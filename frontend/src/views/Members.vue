<template>
  <div>
    <div style="margin-bottom: 16px; display: flex; justify-content: flex-end;">
      <el-button type="primary" @click="openDialog()">+ 新增成员</el-button>
    </div>
    <el-table :data="members" border stripe>
      <el-table-column prop="avatar" label="头像" width="80" align="center">
        <template #default="{ row }">{{ row.avatar || '-' }}</template>
      </el-table-column>
      <el-table-column prop="name" label="名称" width="150" />
      <el-table-column label="颜色" width="120" align="center">
        <template #default="{ row }">
          <div :style="{ width: '24px', height: '24px', borderRadius: '50%', background: row.color, display: 'inline-block' }" />
        </template>
      </el-table-column>
      <el-table-column label="状态" width="100" align="center">
        <template #default="{ row }">
          <el-tag :type="row.is_active ? 'success' : 'info'">{{ row.is_active ? '启用' : '停用' }}</el-tag>
        </template>
      </el-table-column>
      <el-table-column label="操作" width="180">
        <template #default="{ row }">
          <el-button link type="primary" @click="openDialog(row)">编辑</el-button>
          <el-popconfirm title="确定停用该成员？" @confirm="handleDelete(row.id)">
            <template #reference>
              <el-button link type="danger">停用</el-button>
            </template>
          </el-popconfirm>
        </template>
      </el-table-column>
    </el-table>

    <el-dialog v-model="dialogVisible" :title="editingId ? '编辑成员' : '新增成员'" width="400px">
      <el-form :model="form" label-width="80px">
        <el-form-item label="名称">
          <el-input v-model="form.name" placeholder="如：爸爸" />
        </el-form-item>
        <el-form-item label="头像">
          <el-input v-model="form.avatar" placeholder="输入 Emoji，如：👨" />
        </el-form-item>
        <el-form-item label="颜色">
          <el-color-picker v-model="form.color" />
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="dialogVisible = false">取消</el-button>
        <el-button type="primary" @click="handleSubmit" :loading="loading">确定</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup lang="ts">
import { ref, onMounted } from 'vue'
import { listMembers, createMember, updateMember, deleteMember } from '../api/members'
import { ElMessage } from 'element-plus'

const members = ref<any[]>([])
const dialogVisible = ref(false)
const editingId = ref<number | null>(null)
const loading = ref(false)
const form = ref({ name: '', avatar: '', color: '#409EFF' })

async function fetchData() {
  const res = await listMembers(true)
  members.value = res.data
}

function openDialog(row?: any) {
  if (row) {
    editingId.value = row.id
    form.value = { name: row.name, avatar: row.avatar, color: row.color }
  } else {
    editingId.value = null
    form.value = { name: '', avatar: '', color: '#409EFF' }
  }
  dialogVisible.value = true
}

async function handleSubmit() {
  loading.value = true
  try {
    if (editingId.value) {
      await updateMember(editingId.value, form.value)
    } else {
      await createMember(form.value)
    }
    ElMessage.success('操作成功')
    dialogVisible.value = false
    await fetchData()
  } finally {
    loading.value = false
  }
}

async function handleDelete(id: number) {
  await deleteMember(id)
  ElMessage.success('已停用')
  await fetchData()
}

onMounted(fetchData)
</script>
