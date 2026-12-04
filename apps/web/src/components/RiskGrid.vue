<script setup lang="ts">
import { computed } from 'vue'
import type { RiskField } from '../types'

const props = defineProps<{ risk: RiskField }>()

const xs = computed(() => [...new Set(props.risk.grid.map((c) => c.x))].sort((a, b) => a - b))
const ys = computed(() => [...new Set(props.risk.grid.map((c) => c.y))].sort((a, b) => a - b))

function cellAt(x: number, y: number) {
  return props.risk.grid.find((c) => c.x === x && c.y === y)
}

function color(risk: number) {
  const hue = 48 - 48 * risk
  return `hsl(${hue} 95% ${34 + 22 * risk}% / ${0.2 + 0.75 * risk})`
}
</script>

<template>
  <div class="heatmap-wrap">
    <div class="heatmap" :style="{ gridTemplateColumns: `repeat(${xs.length}, 22px)` }">
      <template v-for="y in [...ys].reverse()" :key="y">
        <div
          v-for="x in xs"
          :key="`${x}-${y}`"
          class="heat-cell"
          :style="{ background: cellAt(x, y) ? color(cellAt(x, y)!.risk) : 'transparent' }"
          :title="cellAt(x, y) ? `x=${x}, y=${y}, risk=${cellAt(x, y)!.risk}` : ''"
        />
      </template>
    </div>
    <div class="axis-note">
      地面网格：x {{ xs[0] }}–{{ xs[xs.length - 1] }} m，y {{ ys[0] }}–{{ ys[ys.length - 1] }} m；
      颜色越红风险指数越高，不代表事故概率。
    </div>
  </div>
</template>
