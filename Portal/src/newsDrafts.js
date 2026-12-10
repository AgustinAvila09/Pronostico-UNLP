import { reactive } from 'vue'
import { news } from './newsFixture.js'

export const newsDrafts = reactive(new Map())

export function watchDemoNews() {
  return Array.from(newsDrafts.values())
}

export function getDemoNews() {
  return [
    ...Array.from(newsDrafts.values()).filter(item => item.id !== 'new' && !news.some(sample => sample.id === item.id)),
    ...news.map(item => newsDrafts.get(item.id) ?? item),
  ].sort((first, second) => second.date.localeCompare(first.date))
}

export function updateDemoNewsFlags(id, changes) {
  const items = getDemoNews()
  const item = items.find(item => item.id === id)
  if (!item) return

  if (changes.pinned) {
    for (const other of items) {
      if (other.pinned && other.id !== id) {
        newsDrafts.set(other.id, { ...other, pinned: false })
      }
    }
  }
  newsDrafts.set(id, { ...item, ...changes })
}
