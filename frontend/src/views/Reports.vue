<template>
  <div>
    <el-card>
      <div style="display: flex; align-items: center; gap: 16px; margin-bottom: 16px;">
        <el-date-picker v-model="selectedDate" type="month" value-format="YYYY-MM" placeholder="选择月份" style="width: 160px" @change="fetchData" />
        <el-select v-model="reportType" style="width: 100px" @change="fetchData">
          <el-option label="支出" value="expense" />
          <el-option label="收入" value="income" />
        </el-select>
      </div>

      <el-tabs v-model="activeTab" @tab-change="fetchData">
        <el-tab-pane label="分类分析" name="category">
          <div ref="categoryChartRef" style="height: 400px;"></div>
          <el-table :data="categoryData" border stripe size="small" style="margin-top: 16px;">
            <el-table-column label="分类" width="160">
              <template #default="{ row }">
                <span :style="{ color: row.color }">●</span> {{ row.category_name }}
              </template>
            </el-table-column>
            <el-table-column label="金额" width="140" align="right">
              <template #default="{ row }">¥{{ Number(row.amount).toFixed(2) }}</template>
            </el-table-column>
            <el-table-column label="占比" width="140" align="right">
              <template #default="{ row }">{{ row.percentage }}%</template>
            </el-table-column>
          </el-table>
        </el-tab-pane>

        <el-tab-pane label="趋势分析" name="trend">
          <div style="margin-bottom: 12px;">
            <el-radio-group v-model="granularity" size="small" @change="fetchData">
              <el-radio-button value="daily">按日</el-radio-button>
              <el-radio-button value="monthly">按月</el-radio-button>
            </el-radio-group>
          </div>
          <div ref="trendChartRef" style="height: 400px;"></div>
        </el-tab-pane>

        <el-tab-pane label="预算对比" name="budget">
          <div ref="budgetChartRef" style="height: 400px;"></div>
        </el-tab-pane>

        <el-tab-pane label="成员分析" name="member">
          <div ref="memberChartRef" style="height: 400px;"></div>
          <el-table :data="memberData" border stripe size="small" style="margin-top: 16px;">
            <el-table-column label="成员" width="160">
              <template #default="{ row }">
                <span :style="{ color: row.color }">●</span> {{ row.member_name }}
              </template>
            </el-table-column>
            <el-table-column label="金额" width="140" align="right">
              <template #default="{ row }">¥{{ Number(row.amount).toFixed(2) }}</template>
            </el-table-column>
            <el-table-column label="占比" width="140" align="right">
              <template #default="{ row }">{{ row.percentage }}%</template>
            </el-table-column>
          </el-table>
        </el-tab-pane>

        <el-tab-pane label="年度汇总" name="yearly">
          <div ref="yearlyChartRef" style="height: 400px;"></div>
        </el-tab-pane>
      </el-tabs>
    </el-card>
  </div>
</template>

<script setup lang="ts">
import { ref, onMounted, onUnmounted, nextTick } from 'vue'
import * as echarts from 'echarts'
import { getCategoryBreakdown, getTrend, getBudgetComparison, getMemberBreakdown, getSummary } from '../api/reports'
import dayjs from 'dayjs'

const selectedDate = ref(dayjs().format('YYYY-MM'))
const reportType = ref('expense')
const activeTab = ref('category')
const granularity = ref('daily')

const categoryData = ref<any[]>([])
const memberData = ref<any[]>([])

const categoryChartRef = ref<HTMLElement>()
const trendChartRef = ref<HTMLElement>()
const budgetChartRef = ref<HTMLElement>()
const memberChartRef = ref<HTMLElement>()
const yearlyChartRef = ref<HTMLElement>()

let charts: echarts.ECharts[] = []

function disposeCharts() {
  charts.forEach(c => c.dispose())
  charts = []
}

function handleResize() {
  charts.forEach(c => c.resize())
}

async function fetchData() {
  const [year, month] = selectedDate.value.split('-').map(Number)
  await nextTick()

  disposeCharts()

  if (activeTab.value === 'category') {
    const res = await getCategoryBreakdown(reportType.value, year, month)
    categoryData.value = res.data.items
    if (categoryChartRef.value) {
      const chart = echarts.init(categoryChartRef.value)
      charts.push(chart)
      chart.setOption({
        tooltip: { trigger: 'item', formatter: '{b}: ¥{c} ({d}%)' },
        series: [{
          type: 'pie', radius: ['35%', '65%'],
          data: res.data.items.map((item: any) => ({
            value: Number(item.amount), name: item.category_name,
            itemStyle: { color: item.color },
          })),
        }],
      })
    }
  } else if (activeTab.value === 'trend') {
    const m = granularity.value === 'monthly' ? undefined : month
    const res = await getTrend(year, m, granularity.value)
    if (trendChartRef.value) {
      const chart = echarts.init(trendChartRef.value)
      charts.push(chart)
      chart.setOption({
        tooltip: { trigger: 'axis' },
        legend: { data: ['收入', '支出'] },
        xAxis: { type: 'category', data: res.data.labels, axisLabel: { rotate: 30 } },
        yAxis: { type: 'value', axisLabel: { formatter: '¥{value}' } },
        series: [
          { name: '收入', type: 'line', smooth: true, data: res.data.income.map(Number), itemStyle: { color: '#67C23A' } },
          { name: '支出', type: 'line', smooth: true, data: res.data.expense.map(Number), itemStyle: { color: '#F56C6C' } },
        ],
      })
    }
  } else if (activeTab.value === 'budget') {
    const res = await getBudgetComparison(year, month)
    if (budgetChartRef.value) {
      const chart = echarts.init(budgetChartRef.value)
      charts.push(chart)
      const names = res.data.items.map((i: any) => i.category_name)
      chart.setOption({
        tooltip: { trigger: 'axis' },
        legend: { data: ['预算', '实际'] },
        xAxis: { type: 'category', data: names, axisLabel: { rotate: 30 } },
        yAxis: { type: 'value', axisLabel: { formatter: '¥{value}' } },
        series: [
          { name: '预算', type: 'bar', data: res.data.items.map((i: any) => Number(i.budget)), itemStyle: { color: '#409EFF' } },
          { name: '实际', type: 'bar', data: res.data.items.map((i: any) => Number(i.actual)), itemStyle: { color: '#F56C6C' } },
        ],
      })
    }
  } else if (activeTab.value === 'member') {
    const res = await getMemberBreakdown(year, month, reportType.value)
    memberData.value = res.data.items
    if (memberChartRef.value) {
      const chart = echarts.init(memberChartRef.value)
      charts.push(chart)
      chart.setOption({
        tooltip: { trigger: 'item', formatter: '{b}: ¥{c} ({d}%)' },
        series: [{
          type: 'pie', radius: ['35%', '65%'],
          data: res.data.items.map((item: any) => ({
            value: Number(item.amount), name: item.member_name,
            itemStyle: { color: item.color },
          })),
        }],
      })
    }
  } else if (activeTab.value === 'yearly') {
    const res = await getTrend(year, undefined, 'monthly')
    if (yearlyChartRef.value) {
      const chart = echarts.init(yearlyChartRef.value)
      charts.push(chart)
      const months = res.data.labels.map((l: string) => l.slice(5) + '月')
      chart.setOption({
        tooltip: { trigger: 'axis' },
        legend: { data: ['收入', '支出'] },
        xAxis: { type: 'category', data: months },
        yAxis: { type: 'value', axisLabel: { formatter: '¥{value}' } },
        series: [
          { name: '收入', type: 'bar', data: res.data.income.map(Number), itemStyle: { color: '#67C23A' } },
          { name: '支出', type: 'bar', data: res.data.expense.map(Number), itemStyle: { color: '#F56C6C' } },
        ],
      })
    }
  }
}

onMounted(async () => {
  await nextTick()
  await fetchData()
  window.addEventListener('resize', handleResize)
})

onUnmounted(() => {
  window.removeEventListener('resize', handleResize)
  disposeCharts()
})
</script>
