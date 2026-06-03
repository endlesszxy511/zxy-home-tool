<template>
  <div>
    <el-card>
      <div style="display: flex; align-items: center; justify-content: space-between; margin-bottom: 16px;">
        <div>
          <el-date-picker v-model="selectedDate" type="month" value-format="YYYY-MM" placeholder="选择月份" style="width: 160px" @change="fetchData" />
        </div>
        <el-button type="primary" @click="openBatchDialog">批量设置预算</el-button>
      </div>

      <el-table :data="budgetList" border stripe v-loading="loading">
        <el-table-column label="分类" width="160">
          <template #default="{ row }">{{ row.category_icon }} {{ row.category_name }}</template>
        </el-table-column>
        <el-table-column label="预算金额" width="160">
          <template #default="{ row }">
            <el-input-number v-if="row.editing" v-model="row.editAmount" :min="0" :precision="2" size="small" style="width: 120px" />
            <span v-else>¥{{ Number(row.budget_amount).toFixed(2) }}</span>
          </template>
        </el-table-column>
        <el-table-column label="已花费" width="120">
          <template #default="{ row }">
            <span :style="{ color: Number(row.actual) > Number(row.budget_amount) ? '#F56C6C' : '#333' }">
              ¥{{ Number(row.actual).toFixed(2) }}
            </span>
          </template>
        </el-table-column>
        <el-table-column label="剩余" width="120">
          <template #default="{ row }">
            <span :style="{ color: Number(row.remaining) < 0 ? '#F56C6C' : '#67C23A' }">
              ¥{{ Number(row.remaining).toFixed(2) }}
            </span>
          </template>
        </el-table-column>
        <el-table-column label="使用率" min-width="200">
          <template #default="{ row }">
            <el-progress :percentage="Math.min(row.usage_rate, 100)" :status="getProgressStatus(row.usage_rate)" />
          </template>
        </el-table-column>
        <el-table-column label="操作" width="150">
          <template #default="{ row }">
            <template v-if="row.editing">
              <el-button link type="primary" @click="saveBudget(row)">保存</el-button>
              <el-button link @click="row.editing = false">取消</el-button>
            </template>
            <template v-else>
              <el-button link type="primary" @click="startEdit(row)">编辑</el-button>
              <el-popconfirm title="确定删除？" @confirm="handleDelete(row.budget_id)">
                <template #reference>
                  <el-button link type="danger">删除</el-button>
                </template>
              </el-popconfirm>
            </template>
          </template>
        </el-table-column>
      </el-table>
    </el-card>

    <el-dialog v-model="batchDialogVisible" title="批量设置预算" width="500px">
      <el-form label-width="120px">
        <el-form-item v-for="cat in expenseCategories" :key="cat.id" :label="`${cat.icon} ${cat.name}`">
          <el-input-number v-model="batchForm[cat.id]" :min="0" :precision="2" placeholder="月预算" style="width: 200px" />
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="batchDialogVisible = false">取消</el-button>
        <el-button type="primary" @click="submitBatch" :loading="batchLoading">确定</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup lang="ts">
import { ref, onMounted } from 'vue'
import { listBudgets, updateBudget, deleteBudget, batchSetBudgets } from '../api/budgets'
import { listCategories } from '../api/categories'
import { getCategoryBreakdown } from '../api/reports'
import { ElMessage } from 'element-plus'
import dayjs from 'dayjs'

const selectedDate = ref(dayjs().format('YYYY-MM'))
const budgetList = ref<any[]>([])
const loading = ref(false)
const expenseCategories = ref<any[]>([])
const batchDialogVisible = ref(false)
const batchLoading = ref(false)
const batchForm = ref<Record<number, number>>({})

function getProgressStatus(rate: number) {
  if (rate >= 80) return 'exception'
  if (rate >= 60) return 'warning'
  return 'success'
}

async function fetchData() {
  loading.value = true
  try {
    const [year, month] = selectedDate.value.split('-').map(Number)
    const [budgetRes, breakdownRes] = await Promise.all([
      listBudgets(year, month),
      getCategoryBreakdown('expense', year, month),
    ])

    const actualMap: Record<number, number> = {}
    for (const item of breakdownRes.data.items) {
      actualMap[item.category_id] = Number(item.amount)
    }

    const budgetMap: Record<number, any> = {}
    for (const b of budgetRes.data) {
      budgetMap[b.category_id] = b
    }

    budgetList.value = expenseCategories.value
      .filter(c => c.is_active)
      .map(c => {
        const budget = budgetMap[c.id]
        const budgetAmount = budget ? Number(budget.amount) : 0
        const actual = actualMap[c.id] || 0
        return {
          category_id: c.id,
          category_name: c.name,
          category_icon: c.icon,
          category_color: c.color,
          budget_amount: budgetAmount,
          actual,
          remaining: budgetAmount - actual,
          usage_rate: budgetAmount > 0 ? Math.round((actual / budgetAmount) * 1000) / 10 : 0,
          budget_id: budget?.id || null,
          editing: false,
          editAmount: budgetAmount,
        }
      })
  } finally {
    loading.value = false
  }
}

function startEdit(row: any) {
  row.editAmount = row.budget_amount
  row.editing = true
}

async function saveBudget(row: any) {
  if (row.budget_id) {
    await updateBudget(row.budget_id, { amount: row.editAmount })
  } else {
    const [year, month] = selectedDate.value.split('-').map(Number)
    const { createBudget } = await import('../api/budgets')
    await createBudget({ category_id: row.category_id, amount: row.editAmount, year, month })
  }
  ElMessage.success('已保存')
  row.editing = false
  await fetchData()
}

async function handleDelete(id: number | null) {
  if (!id) return
  await deleteBudget(id)
  ElMessage.success('已删除')
  await fetchData()
}

function openBatchDialog() {
  batchForm.value = {}
  for (const c of expenseCategories.value.filter((c: any) => c.is_active)) {
    const existing = budgetList.value.find(b => b.category_id === c.id)
    batchForm.value[c.id] = existing?.budget_amount || 0
  }
  batchDialogVisible.value = true
}

async function submitBatch() {
  batchLoading.value = true
  try {
    const [year, month] = selectedDate.value.split('-').map(Number)
    const items = Object.entries(batchForm.value)
      .filter(([_, amount]) => amount > 0)
      .map(([catId, amount]) => ({ category_id: Number(catId), amount }))
    await batchSetBudgets({ year, month, items })
    ElMessage.success('批量设置成功')
    batchDialogVisible.value = false
    await fetchData()
  } finally {
    batchLoading.value = false
  }
}

onMounted(async () => {
  const res = await listCategories('expense')
  expenseCategories.value = res.data
  await fetchData()
})
</script>
