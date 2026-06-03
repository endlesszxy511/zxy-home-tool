<template>
  <div>
    <div style="margin-bottom: 16px; display: flex; align-items: center; gap: 16px;">
      <el-date-picker v-model="selectedDate" type="month" value-format="YYYY-MM" placeholder="选择月份" style="width: 160px" @change="fetchData" />
    </div>

    <el-row :gutter="16" style="margin-bottom: 16px;">
      <el-col :span="8">
        <el-card shadow="hover">
          <div style="text-align: center;">
            <div style="color: #999; font-size: 14px;">本月收入</div>
            <div style="font-size: 28px; font-weight: bold; color: #67C23A; margin-top: 8px;">¥{{ formatNum(summary.total_income) }}</div>
          </div>
        </el-card>
      </el-col>
      <el-col :span="8">
        <el-card shadow="hover">
          <div style="text-align: center;">
            <div style="color: #999; font-size: 14px;">本月支出</div>
            <div style="font-size: 28px; font-weight: bold; color: #F56C6C; margin-top: 8px;">¥{{ formatNum(summary.total_expense) }}</div>
          </div>
        </el-card>
      </el-col>
      <el-col :span="8">
        <el-card shadow="hover">
          <div style="text-align: center;">
            <div style="color: #999; font-size: 14px;">本月结余</div>
            <div style="font-size: 28px; font-weight: bold; color: #409EFF; margin-top: 8px;">¥{{ formatNum(summary.balance) }}</div>
          </div>
        </el-card>
      </el-col>
    </el-row>

    <el-row :gutter="16" style="margin-bottom: 16px;">
      <el-col :span="12">
        <el-card>
          <template #header>支出分类占比</template>
          <div ref="pieChartRef" style="height: 320px;"></div>
        </el-card>
      </el-col>
      <el-col :span="12">
        <el-card>
          <template #header>日支出趋势</template>
          <div ref="lineChartRef" style="height: 320px;"></div>
        </el-card>
      </el-col>
    </el-row>

    <el-card>
      <template #header>最近收支记录</template>
      <el-table :data="recentTransactions" border stripe size="small">
        <el-table-column prop="date" label="日期" width="110" />
        <el-table-column label="类型" width="70" align="center">
          <template #default="{ row }">
            <el-tag :type="row.type === 'income' ? 'success' : 'danger'" size="small">
              {{ row.type === 'income' ? '收入' : '支出' }}
            </el-tag>
          </template>
        </el-table-column>
        <el-table-column label="分类" width="120">
          <template #default="{ row }">{{ getCategoryLabel(row.category_id) }}</template>
        </el-table-column>
        <el-table-column label="金额" width="110" align="right">
          <template #default="{ row }">
            <span :style="{ color: row.type === 'income' ? '#67C23A' : '#F56C6C' }">
              {{ row.type === 'income' ? '+' : '-' }}¥{{ Number(row.amount).toFixed(2) }}
            </span>
          </template>
        </el-table-column>
        <el-table-column prop="note" label="备注" show-overflow-tooltip />
      </el-table>
    </el-card>
  </div>
</template>

<script setup lang="ts">
import { ref, onMounted, onUnmounted, nextTick } from 'vue'
import * as echarts from 'echarts'
import { getSummary, getCategoryBreakdown, getTrend } from '../api/reports'
import { listTransactions } from '../api/transactions'
import { listCategories } from '../api/categories'
import dayjs from 'dayjs'

const selectedDate = ref(dayjs().format('YYYY-MM'))
const summary = ref({ total_income: '0', total_expense: '0', balance: '0', period: '' })
const recentTransactions = ref<any[]>([])
const categoryMap = ref<Record<number, any>>({})

const pieChartRef = ref<HTMLElement>()
const lineChartRef = ref<HTMLElement>()
let pieChart: echarts.ECharts | null = null
let lineChart: echarts.ECharts | null = null

function formatNum(val: string) {
  return Number(val).toLocaleString('zh-CN', { minimumFractionDigits: 2, maximumFractionDigits: 2 })
}

function getCategoryLabel(id: number) {
  const c = categoryMap.value[id]
  return c ? `${c.icon} ${c.name}` : '-'
}

async function fetchData() {
  const [year, month] = selectedDate.value.split('-').map(Number)

  const [summaryRes, breakdownRes, trendRes, transRes] = await Promise.all([
    getSummary(year, month),
    getCategoryBreakdown('expense', year, month),
    getTrend(year, month, 'daily'),
    listTransactions({ page: 1, page_size: 10 }),
  ])

  summary.value = summaryRes.data
  recentTransactions.value = transRes.data.items

  // Pie chart
  if (pieChartRef.value) {
    if (!pieChart) pieChart = echarts.init(pieChartRef.value)
    pieChart.setOption({
      tooltip: { trigger: 'item', formatter: '{b}: ¥{c} ({d}%)' },
      series: [{
        type: 'pie',
        radius: ['40%', '70%'],
        data: breakdownRes.data.items.map((item: any) => ({
          value: Number(item.amount),
          name: item.category_name,
          itemStyle: { color: item.color },
        })),
        emphasis: { itemStyle: { shadowBlur: 10, shadowColor: 'rgba(0,0,0,0.2)' } },
      }],
    })
  }

  // Line chart
  if (lineChartRef.value) {
    if (!lineChart) lineChart = echarts.init(lineChartRef.value)
    lineChart.setOption({
      tooltip: { trigger: 'axis' },
      xAxis: { type: 'category', data: trendRes.data.labels.map((l: string) => l.slice(8)), axisLabel: { rotate: 45 } },
      yAxis: { type: 'value', axisLabel: { formatter: '¥{value}' } },
      series: [{
        name: '支出',
        type: 'line',
        smooth: true,
        data: trendRes.data.expense.map((v: string) => Number(v)),
        areaStyle: { opacity: 0.15 },
        itemStyle: { color: '#F56C6C' },
      }, {
        name: '收入',
        type: 'line',
        smooth: true,
        data: trendRes.data.income.map((v: string) => Number(v)),
        areaStyle: { opacity: 0.15 },
        itemStyle: { color: '#67C23A' },
      }],
    })
  }
}

function handleResize() {
  pieChart?.resize()
  lineChart?.resize()
}

onMounted(async () => {
  const catRes = await listCategories()
  categoryMap.value = Object.fromEntries(catRes.data.map((c: any) => [c.id, c]))
  await nextTick()
  await fetchData()
  window.addEventListener('resize', handleResize)
})

onUnmounted(() => {
  window.removeEventListener('resize', handleResize)
  pieChart?.dispose()
  lineChart?.dispose()
})
</script>
