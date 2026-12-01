// Minimal, safe markdown for copilot answers.
//
// Model text is untrusted, so every character is HTML-escaped FIRST and only
// then are a few known patterns turned into tags: paragraphs, line breaks,
// **bold**, "- " bullet lists, and pipe tables. Nothing the model writes can
// produce a tag this file does not emit itself, which is what makes the
// result safe for v-html.

const ESCAPES = {
  '&': '&amp;',
  '<': '&lt;',
  '>': '&gt;',
  '"': '&quot;',
  "'": '&#39;'
}

export function escapeHtml(text) {
  return String(text).replace(/[&<>"']/g, (ch) => ESCAPES[ch])
}

// Runs on already-escaped text; `*` is not an escaped character, so the
// pattern still matches, and the captured content is already safe.
function formatInline(escaped) {
  return escaped
    .replace(/\*\*(.+?)\*\*/g, '<strong>$1</strong>')
    .replace(/`([^`]+)`/g, '<code>$1</code>')
}

const TABLE_LINE = /^\s*\|.*\|\s*$/
// The |---|:--:| row under a table header
const TABLE_SEPARATOR = /^\s*\|(\s*:?-{3,}:?\s*\|)+\s*$/
const BULLET_LINE = /^\s*[-*]\s+(.*)$/
const HEADING_LINE = /^\s*#{1,6}\s+(.*)$/

function splitRow(line) {
  return line.trim().replace(/^\|/, '').replace(/\|$/, '').split('|').map((cell) => cell.trim())
}

// A number-like cell ($1,234.50, 42, 12%) is right-aligned like the app's tables
const NUMERIC_CELL = /^[-+]?[$¥]?[\d,]+(\.\d+)?%?$/

function renderTable(lines) {
  const hasHeader = lines.length > 1 && TABLE_SEPARATOR.test(lines[1])
  const header = hasHeader ? splitRow(lines[0]) : null
  const body = (hasHeader ? lines.slice(2) : lines)
    .filter((line) => !TABLE_SEPARATOR.test(line))
    .map(splitRow)

  const cell = (tag, text) => {
    const cls = NUMERIC_CELL.test(text) ? ' class="num"' : ''
    return `<${tag}${cls}>${formatInline(escapeHtml(text))}</${tag}>`
  }

  let html = '<div class="md-table-wrap"><table>'
  if (header) {
    html += '<thead><tr>' + header.map((h) => cell('th', h)).join('') + '</tr></thead>'
  }
  html += '<tbody>' + body.map((row) => '<tr>' + row.map((c) => cell('td', c)).join('') + '</tr>').join('') + '</tbody>'
  html += '</table></div>'
  return html
}

export function renderMarkdown(text) {
  if (!text) return ''
  const lines = String(text).replace(/\r\n?/g, '\n').split('\n')
  const out = []
  let paragraph = []
  let list = []

  const flushParagraph = () => {
    if (paragraph.length) {
      out.push('<p>' + paragraph.map((l) => formatInline(escapeHtml(l))).join('<br>') + '</p>')
      paragraph = []
    }
  }
  const flushList = () => {
    if (list.length) {
      out.push('<ul>' + list.map((l) => '<li>' + formatInline(escapeHtml(l)) + '</li>').join('') + '</ul>')
      list = []
    }
  }

  let i = 0
  while (i < lines.length) {
    const line = lines[i]

    if (TABLE_LINE.test(line)) {
      flushParagraph()
      flushList()
      const tableLines = []
      while (i < lines.length && TABLE_LINE.test(lines[i])) {
        tableLines.push(lines[i])
        i++
      }
      out.push(renderTable(tableLines))
      continue
    }

    if (!line.trim()) {
      flushParagraph()
      flushList()
    } else if (HEADING_LINE.test(line)) {
      // Headings render as a bold paragraph; the panel is too small for h-levels
      flushParagraph()
      flushList()
      out.push('<p><strong>' + escapeHtml(line.match(HEADING_LINE)[1]) + '</strong></p>')
    } else if (BULLET_LINE.test(line)) {
      flushParagraph()
      list.push(line.match(BULLET_LINE)[1])
    } else {
      flushList()
      paragraph.push(line.trim())
    }
    i++
  }
  flushParagraph()
  flushList()
  return out.join('')
}
