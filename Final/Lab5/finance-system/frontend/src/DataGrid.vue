<script setup>
defineProps({
  columns: { type: Array, required: true },
  rows: { type: Array, required: true },
  empty: { type: String, default: '暂无符合条件的记录。' },
  rowKey: { type: String, default: 'id' },
})
</script>

<template>
  <div v-if="rows.length" class="table-scroll">
    <table>
      <thead>
        <tr>
          <th v-for="column in columns" :key="column.key" :class="{ numeric: column.numeric }" scope="col">
            {{ column.label }}
          </th>
          <th v-if="$slots.actions" scope="col" class="table-actions">操作</th>
        </tr>
      </thead>
      <tbody>
        <tr v-for="row in rows" :key="row[rowKey]">
          <td v-for="column in columns" :key="column.key" :class="{ numeric: column.numeric, mono: column.mono }">
            <slot :name="column.key" :row="row">
              {{ column.format ? column.format(row[column.key], row) : (row[column.key] ?? '—') }}
            </slot>
          </td>
          <td v-if="$slots.actions" class="table-actions">
            <slot name="actions" :row="row" />
          </td>
        </tr>
      </tbody>
    </table>
  </div>
  <div v-else class="empty">{{ empty }}</div>
</template>
