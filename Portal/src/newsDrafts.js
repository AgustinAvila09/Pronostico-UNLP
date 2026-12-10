import { reactive } from 'vue'
import { news } from './newsFixture.js'

export const newsDrafts = reactive(new Map())

export function getDemoNews() {
  return [
    ...Array.from(newsDrafts.values()).filter(item => item.id !== 'new' && !news.some(sample => sample.id === item.id)),
    ...news.map(item => newsDrafts.get(item.id) ?? item),
  ].sort((first, second) => second.date.localeCompare(first.date))
}
