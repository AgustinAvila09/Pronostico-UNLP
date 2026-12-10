import { h } from 'vue'

const supported = new Set([
  'p', 'div', 'br', 'b', 'strong', 'i', 'em', 'u', 'h2', 'ul', 'ol', 'li', 'blockquote',
])
const ignored = new Set(['script', 'style', 'iframe', 'object', 'svg', 'template'])

function renderNode(node) {
  if (node.nodeType === Node.TEXT_NODE) return node.textContent
  if (node.nodeType !== Node.ELEMENT_NODE || ignored.has(node.localName)) return null
  const children = Array.from(node.childNodes, renderNode)
  return supported.has(node.localName) ? h(node.localName, children) : children
}

export default {
  props: { html: { type: String, required: true } },
  setup(props) {
    return () => {
      const template = document.createElement('template')
      template.innerHTML = props.html
      return h('div', { class: 'news-rich-body' }, Array.from(template.content.childNodes, renderNode))
    }
  },
}
