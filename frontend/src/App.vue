<template>
  <el-container style="height: 100vh">
    <el-aside :width="isCollapsed ? '64px' : '220px'" style="transition: width 0.3s; background: #304156;">
      <div style="height: 60px; display: flex; align-items: center; justify-content: center; color: #fff; font-size: 18px; font-weight: bold; border-bottom: 1px solid #3d4a5a;">
        <span v-if="!isCollapsed">🏠 家庭工具</span>
        <span v-else>🏠</span>
      </div>
      <el-menu
        :default-active="$route.path"
        :collapse="isCollapsed"
        :router="true"
        background-color="#304156"
        text-color="#bfcbd9"
        active-text-color="#409EFF"
      >
        <el-menu-item index="/">
          <el-icon><DataAnalysis /></el-icon>
          <template #title>仪表盘</template>
        </el-menu-item>
        <el-menu-item index="/transactions">
          <el-icon><Edit /></el-icon>
          <template #title>收支记录</template>
        </el-menu-item>
        <el-menu-item index="/reports">
          <el-icon><TrendCharts /></el-icon>
          <template #title>数据报表</template>
        </el-menu-item>
        <el-menu-item index="/budgets">
          <el-icon><Wallet /></el-icon>
          <template #title>预算管理</template>
        </el-menu-item>
        <el-menu-item index="/members">
          <el-icon><User /></el-icon>
          <template #title>成员管理</template>
        </el-menu-item>
        <el-menu-item index="/categories">
          <el-icon><Folder /></el-icon>
          <template #title>分类管理</template>
        </el-menu-item>
      </el-menu>
    </el-aside>
    <el-container>
      <el-header style="display: flex; align-items: center; background: #fff; box-shadow: 0 1px 4px rgba(0,21,41,.08); padding: 0 20px;">
        <el-icon style="cursor: pointer; font-size: 20px;" @click="isCollapsed = !isCollapsed">
          <Fold v-if="!isCollapsed" />
          <Expand v-else />
        </el-icon>
        <span style="margin-left: 16px; font-size: 16px; color: #333;">{{ pageTitle }}</span>
        <span style="margin-left: auto; color: #999; font-size: 14px;">{{ today }}</span>
      </el-header>
      <el-main style="background: #f0f2f5; padding: 20px;">
        <router-view />
      </el-main>
    </el-container>
  </el-container>
</template>

<script setup lang="ts">
import { ref, computed } from 'vue'
import { useRoute } from 'vue-router'
import dayjs from 'dayjs'

const isCollapsed = ref(false)
const route = useRoute()

const titleMap: Record<string, string> = {
  '/': '仪表盘',
  '/transactions': '收支记录',
  '/reports': '数据报表',
  '/budgets': '预算管理',
  '/members': '成员管理',
  '/categories': '分类管理',
}

const pageTitle = computed(() => titleMap[route.path] || '')
const today = dayjs().format('YYYY-MM-DD dddd')
</script>
