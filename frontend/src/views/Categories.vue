<template>
  <div>
    <el-tabs v-model="activeType" @tab-change="fetchData">
      <el-tab-pane label="支出分类" name="expense" />
      <el-tab-pane label="收入分类" name="income" />
    </el-tabs>
    <div style="margin-bottom: 16px; display: flex; justify-content: flex-end;">
      <el-button type="primary" @click="openDialog()">+ 新增分类</el-button>
    </div>
    <el-table :data="categories" border stripe>
      <el-table-column prop="icon" label="图标" width="80" align="center">
        <template #default="{ row }">{{ row.icon || '-' }}</template>
      </el-table-column>
      <el-table-column prop="name" label="分类名称" />
      <el-table-column label="颜色" width="120" align="center">
        <template #default="{ row }">
          <div :style="{ width: '24px', height: '24px', borderRadius: '50%', background: row.color, display: 'inline-block' }" />
        </template>
      </el-table-column>
      <el-table-column label="状态" width="100" align="center">
        <template #default="{ row }">
          <el-tag :type="row.is_active ? 'success' : 'info'" size="small">{{ row.is_active ? '启用' : '停用' }}</el-tag>
        </template>
      </el-table-column>
      <el-table-column prop="sort_order" label="排序" width="80" align="center" />
      <el-table-column label="操作" width="180">
        <template #default="{ row }">
          <el-button link type="primary" @click="openDialog(row)">编辑</el-button>
          <el-popconfirm title="确定停用该分类？" @confirm="handleDelete(row.id)">
            <template #reference>
              <el-button link type="danger">停用</el-button>
            </template>
          </el-popconfirm>
        </template>
      </el-table-column>
    </el-table>

    <el-dialog v-model="dialogVisible" :title="editingId ? '编辑分类' : '新增分类'" width="400px">
      <el-form :model="form" label-width="80px">
        <el-form-item label="名称">
          <el-input v-model="form.name" placeholder="如：餐饮" />
        </el-form-item>
        <el-form-item label="图标">
          <el-input v-model="form.icon" placeholder="输入 Emoji，如：🍜" />
        </el-form-item>
        <el-form-item label="颜色">
          <el-color-picker v-model="form.color" />
        </el-form-item>
        <el-form-item label="排序">
          <el-input-number v-model="form.sort_order" :min="0" />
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
import { listCategories, createCategory, updateCategory, deleteCategory } from '../api/categories'
import { ElMessage } from 'element-plus'

const activeType = ref('expense')
const categories = ref<any[]>([])
const dialogVisible = ref(false)
const editingId = ref<number | null>(null)
const loading = ref(false)
const form = ref({ name: '', icon: '', color: '#909399', sort_order: 0 })

async function fetchData() {
  const res = await listCategories(activeType.value, true)
  categories.value = res.data
}

function openDialog(row?: any) {
  if (row) {
    editingId.value = row.id
    form.value = { name: row.name, icon: row.icon, color: row.color, sort_order: row.sort_order }
  } else {
    editingId.value = null
    form.value = { name: '', icon: '', color: '#909399', sort_order: 0 }
  }
  dialogVisible.value = true
}

async function handleSubmit() {
  loading.value = true
  try {
    if (editingId.value) {
      await updateCategory(editingId.value, form.value)
    } else {
      await createCategory({ ...form.value, type: activeType.value })
    }
    ElMessage.success('操作成功')
    dialogVisible.value = false
    await fetchData()
  } finally {
    loading.value = false
  }
}

async function handleDelete(id: number) {
  await deleteCategory(id)
  ElMessage.success('已停用')
  await fetchData()
}

onMounted(fetchData)
</script>
