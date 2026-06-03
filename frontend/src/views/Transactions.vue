<template>
  <div>
    <el-card style="margin-bottom: 16px;">
      <el-form :inline="true" :model="filters">
        <el-form-item label="类型">
          <el-select v-model="filters.type" placeholder="全部" clearable style="width: 100px">
            <el-option label="收入" value="income" />
            <el-option label="支出" value="expense" />
          </el-select>
        </el-form-item>
        <el-form-item label="分类">
          <el-select v-model="filters.category_id" placeholder="全部" clearable style="width: 130px">
            <el-option v-for="c in categoryOptions" :key="c.id" :label="`${c.icon} ${c.name}`" :value="c.id" />
          </el-select>
        </el-form-item>
        <el-form-item label="成员">
          <el-select v-model="filters.member_id" placeholder="全部" clearable style="width: 120px">
            <el-option v-for="m in memberOptions" :key="m.id" :label="`${m.avatar} ${m.name}`" :value="m.id" />
          </el-select>
        </el-form-item>
        <el-form-item label="日期">
          <el-date-picker v-model="dateRange" type="daterange" range-separator="至" start-placeholder="开始" end-placeholder="结束" value-format="YYYY-MM-DD" style="width: 260px" />
        </el-form-item>
        <el-form-item label="关键词">
          <el-input v-model="filters.keyword" placeholder="搜索备注" clearable style="width: 140px" />
        </el-form-item>
        <el-form-item>
          <el-button type="primary" @click="fetchData">搜索</el-button>
          <el-button @click="resetFilters">重置</el-button>
        </el-form-item>
      </el-form>
    </el-card>

    <el-card>
      <div style="display: flex; justify-content: space-between; margin-bottom: 16px;">
        <span style="font-size: 14px; color: #666;">共 {{ total }} 条记录</span>
        <div>
          <el-button type="success" @click="handleExport" :loading="exporting">导出 Excel</el-button>
          <el-button type="primary" @click="openDialog()">+ 新增记录</el-button>
        </div>
      </div>

      <el-table :data="transactions" border stripe v-loading="loading">
        <el-table-column prop="date" label="日期" width="120" />
        <el-table-column label="类型" width="80" align="center">
          <template #default="{ row }">
            <el-tag :type="row.type === 'income' ? 'success' : 'danger'" size="small">
              {{ row.type === 'income' ? '收入' : '支出' }}
            </el-tag>
          </template>
        </el-table-column>
        <el-table-column label="分类" width="130">
          <template #default="{ row }">{{ getCategoryLabel(row.category_id) }}</template>
        </el-table-column>
        <el-table-column label="金额" width="120" align="right">
          <template #default="{ row }">
            <span :style="{ color: row.type === 'income' ? '#67C23A' : '#F56C6C', fontWeight: 'bold' }">
              {{ row.type === 'income' ? '+' : '-' }}¥{{ Number(row.amount).toFixed(2) }}
            </span>
          </template>
        </el-table-column>
        <el-table-column label="成员" width="100">
          <template #default="{ row }">{{ getMemberLabel(row.member_id) }}</template>
        </el-table-column>
        <el-table-column prop="note" label="备注" show-overflow-tooltip />
        <el-table-column label="操作" width="140" fixed="right">
          <template #default="{ row }">
            <el-button link type="primary" @click="openDialog(row)">编辑</el-button>
            <el-popconfirm title="确定删除？" @confirm="handleDelete(row.id)">
              <template #reference>
                <el-button link type="danger">删除</el-button>
              </template>
            </el-popconfirm>
          </template>
        </el-table-column>
      </el-table>

      <el-pagination
        v-if="total > 0"
        style="margin-top: 16px; justify-content: flex-end;"
        background
        layout="total, prev, pager, next, sizes"
        :total="total"
        v-model:current-page="page"
        v-model:page-size="pageSize"
        :page-sizes="[10, 20, 50]"
        @current-change="fetchData"
        @size-change="fetchData"
      />
    </el-card>

    <el-dialog v-model="dialogVisible" :title="editingId ? '编辑记录' : '新增记录'" width="480px">
      <el-form :model="form" label-width="80px">
        <el-form-item label="类型">
          <el-radio-group v-model="form.type">
            <el-radio value="expense">支出</el-radio>
            <el-radio value="income">收入</el-radio>
          </el-radio-group>
        </el-form-item>
        <el-form-item label="金额">
          <el-input-number v-model="form.amount" :min="0.01" :precision="2" :step="10" style="width: 100%" />
        </el-form-item>
        <el-form-item label="分类">
          <el-select v-model="form.category_id" placeholder="请选择分类" style="width: 100%">
            <el-option v-for="c in filteredCategories" :key="c.id" :label="`${c.icon} ${c.name}`" :value="c.id" />
          </el-select>
        </el-form-item>
        <el-form-item label="成员">
          <el-select v-model="form.member_id" placeholder="可选" clearable style="width: 100%">
            <el-option v-for="m in memberOptions" :key="m.id" :label="`${m.avatar} ${m.name}`" :value="m.id" />
          </el-select>
        </el-form-item>
        <el-form-item label="日期">
          <el-date-picker v-model="form.date" type="date" value-format="YYYY-MM-DD" placeholder="选择日期" style="width: 100%" />
        </el-form-item>
        <el-form-item label="备注">
          <el-input v-model="form.note" type="textarea" :rows="2" placeholder="可选备注" />
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="dialogVisible = false">取消</el-button>
        <el-button type="primary" @click="handleSubmit" :loading="submitLoading">确定</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup lang="ts">
import { ref, computed, onMounted, watch } from 'vue'
import { listTransactions, createTransaction, updateTransaction, deleteTransaction, exportTransactions } from '../api/transactions'
import { listCategories } from '../api/categories'
import { listMembers } from '../api/members'
import { ElMessage } from 'element-plus'
import dayjs from 'dayjs'

const transactions = ref<any[]>([])
const total = ref(0)
const page = ref(1)
const pageSize = ref(20)
const loading = ref(false)
const categoryOptions = ref<any[]>([])
const memberOptions = ref<any[]>([])
const dateRange = ref<[string, string] | null>(null)

const filters = ref({
  type: '',
  category_id: null as number | null,
  member_id: null as number | null,
  keyword: '',
})

const dialogVisible = ref(false)
const editingId = ref<number | null>(null)
const submitLoading = ref(false)
const exporting = ref(false)
const form = ref({
  type: 'expense',
  amount: 0,
  category_id: null as number | null,
  member_id: null as number | null,
  date: dayjs().format('YYYY-MM-DD'),
  note: '',
})

const filteredCategories = computed(() => {
  return categoryOptions.value.filter(c => c.type === form.value.type && c.is_active)
})

function getCategoryLabel(id: number) {
  const c = categoryOptions.value.find((c: any) => c.id === id)
  return c ? `${c.icon} ${c.name}` : '-'
}

function getMemberLabel(id: number | null) {
  if (!id) return '-'
  const m = memberOptions.value.find((m: any) => m.id === id)
  return m ? `${m.avatar} ${m.name}` : '-'
}

function buildParams() {
  const params: any = { page: page.value, page_size: pageSize.value }
  if (filters.value.type) params.type = filters.value.type
  if (filters.value.category_id) params.category_id = filters.value.category_id
  if (filters.value.member_id) params.member_id = filters.value.member_id
  if (filters.value.keyword) params.keyword = filters.value.keyword
  if (dateRange.value) {
    params.start_date = dateRange.value[0]
    params.end_date = dateRange.value[1]
  }
  return params
}

async function fetchData() {
  loading.value = true
  try {
    const res = await listTransactions(buildParams())
    transactions.value = res.data.items
    total.value = res.data.total
  } finally {
    loading.value = false
  }
}

function resetFilters() {
  filters.value = { type: '', category_id: null, member_id: null, keyword: '' }
  dateRange.value = null
  page.value = 1
  fetchData()
}

function openDialog(row?: any) {
  if (row) {
    editingId.value = row.id
    form.value = { type: row.type, amount: Number(row.amount), category_id: row.category_id, member_id: row.member_id, date: row.date, note: row.note }
  } else {
    editingId.value = null
    form.value = { type: 'expense', amount: 0, category_id: null, member_id: null, date: dayjs().format('YYYY-MM-DD'), note: '' }
  }
  dialogVisible.value = true
}

async function handleSubmit() {
  if (!form.value.category_id || !form.value.date) {
    ElMessage.warning('请填写完整信息')
    return
  }
  submitLoading.value = true
  try {
    const data = { ...form.value, member_id: form.value.member_id || null }
    if (editingId.value) {
      await updateTransaction(editingId.value, data)
    } else {
      await createTransaction(data)
    }
    ElMessage.success('操作成功')
    dialogVisible.value = false
    await fetchData()
  } finally {
    submitLoading.value = false
  }
}

async function handleDelete(id: number) {
  await deleteTransaction(id)
  ElMessage.success('已删除')
  await fetchData()
}

async function handleExport() {
  exporting.value = true
  try {
    const res = await exportTransactions(buildParams())
    const blob = new Blob([res.data])
    const url = URL.createObjectURL(blob)
    const a = document.createElement('a')
    a.href = url
    a.download = `transactions_${dayjs().format('YYYYMMDD')}.xlsx`
    a.click()
    URL.revokeObjectURL(url)
  } finally {
    exporting.value = false
  }
}

async function loadOptions() {
  const [catRes, memRes] = await Promise.all([listCategories(), listMembers()])
  categoryOptions.value = catRes.data
  memberOptions.value = memRes.data
}

watch(() => form.value.type, () => {
  form.value.category_id = null
})

onMounted(async () => {
  await loadOptions()
  await fetchData()
})
</script>
