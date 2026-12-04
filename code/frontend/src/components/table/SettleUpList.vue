<script setup lang="ts">
import { ArrowRight } from 'lucide-vue-next'

import type { SettleTransfer } from '../../types'

/**
 * 整场结清清单（最大债务抵扣）：后端算好「谁付给谁」，这里只负责显示。
 * 桌面整场结算、手机整场结算、桌面/手机战绩详情共用一个组件，口径与排版保持一致。
 *
 * `transfers` 为 `undefined/null`（旧服务端、旧接口）时整块不渲染；
 * 空数组表示四家净分全 0（例如还没打过一局就收场），给一句友好提示。
 */
withDefaults(
  defineProps<{
    transfers?: SettleTransfer[] | null
    /** 手机端：字号与间距收一档 */
    compact?: boolean
  }>(),
  { transfers: null, compact: false }
)
</script>

<template>
  <div
    v-if="transfers"
    class="rounded-xl border border-gold-400/20 bg-gold-400/[0.05] text-left"
    :class="compact ? 'mt-3 p-2.5' : 'mt-4 p-3'"
  >
    <p class="text-gold-300/85" :class="compact ? 'text-[10px] tracking-[0.1em]' : 'text-[11px] tracking-[0.12em]'">
      怎么结清（最大抵扣）
    </p>

    <p v-if="!transfers.length" class="mt-1.5 text-ink-300/65" :class="compact ? 'text-[11px]' : 'text-xs'">
      本场无人输赢，不用转账
    </p>

    <div v-else class="mt-1.5" :class="compact ? 'space-y-1' : 'space-y-1.5'">
      <div
        v-for="(item, index) in transfers"
        :key="`${item.from_seat}-${item.to_seat}-${index}`"
        class="flex items-center justify-between gap-2 rounded-lg bg-felt-950/45 px-2.5 py-1.5"
      >
        <span class="flex min-w-0 items-center gap-1">
          <span class="truncate text-vermilion-400" :class="compact ? 'text-[11px]' : 'text-[13px]'">
            {{ item.from_name }}
          </span>
          <ArrowRight class="h-3 w-3 shrink-0 text-ink-300/45" />
          <span class="truncate text-jade-400" :class="compact ? 'text-[11px]' : 'text-[13px]'">
            {{ item.to_name }}
          </span>
        </span>
        <span class="shrink-0 font-num font-semibold text-cream-100" :class="compact ? 'text-[13px]' : 'text-sm'">
          {{ item.amount }}<span class="ml-0.5 font-normal text-ink-300/55">分</span>
        </span>
      </div>
    </div>

    <p v-if="transfers.length" class="mt-1.5 text-ink-300/50" :class="compact ? 'text-[10px]' : 'text-[11px]'">
      赢家从大到小收，欠分少的先结清；照上面几笔转账即可
    </p>
  </div>
</template>
