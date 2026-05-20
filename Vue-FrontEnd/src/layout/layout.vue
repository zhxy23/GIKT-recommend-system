<!-- 整个页面的布局 -->
<template>
  <div class="layout-container">
    <!--    头部 - 固定顶部 -->
    <Header class="header-fixed" />
    <!--    主体 - 占据剩余空间 -->
    <div class="main-container">
      <!--      侧边栏 - 固定左侧 -->
      <Aside class="aside-fixed" />
      <!--      内容区域 - 可滚动 -->
      <div class="content-container">
        <router-view />
      </div>
    </div>
  </div>
</template>

<script>

import Header from "@/components/Header";
import Aside from "@/components/Aside";
export default {
  name: "layout",
  components: {
    Header,
    Aside
  }
}
</script>

<style scoped>
.layout-container {
  height: 100vh;
  display: flex;
  flex-direction: column;
  overflow: hidden;
}

.header-fixed {
  flex-shrink: 0;
  height: 80px;
}

.main-container {
  flex: 1;
  display: flex;
  overflow: hidden;
}

.aside-fixed {
  flex-shrink: 0;
}

.content-container {
  flex: 1;
  overflow-y: auto;
  background-color: #ffffff;
  padding: 20px;
}
</style>