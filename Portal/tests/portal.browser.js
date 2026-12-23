import assert from 'node:assert/strict'
import { after, before, test } from 'node:test'
import { chromium } from 'playwright-core'
import { createServer } from 'vite'

let server
let browser

before(async () => {
  // Usamos los datos de demostración, sin consultar la API ni modificar la base del equipo.
  server = await createServer({
    envFile: false,
    cacheDir: 'node_modules/.vite-browser',
    define: {
      'import.meta.env.VITE_USE_MOCKS': '"true"',
      'import.meta.env.VITE_USE_FORECAST_FIXTURE': '"true"',
      'import.meta.env.VITE_API_URL': '"/api/v1"',
    },
    server: { host: '127.0.0.1', port: 0, strictPort: false, hmr: false },
  })
  await server.listen()
  const channel = process.env.BROWSER_CHANNEL || (process.platform === 'win32' ? 'msedge' : 'chrome')
  browser = await chromium.launch({ channel })
})

after(async () => {
  await browser?.close()
  await server?.close()
})

async function openPage(t, path) {
  const baseURL = server.resolvedUrls.local[0]
  const page = await browser.newPage({ baseURL, reducedMotion: 'reduce' })
  const errors = []
  t.after(async () => {
    await page.close()
    assert.deepEqual(errors, [])
  })
  page.setDefaultTimeout(10000)
  page.on('pageerror', error => errors.push(error.message))
  await page.route('**/*', route => {
    const url = new URL(route.request().url())
    if (url.origin !== new URL(baseURL).origin) return route.abort()
    if (url.pathname === '/api/v1/settings/contact') {
      return route.fulfill({ json: { email: 'grupo@example.org', instagram_url: 'https://www.instagram.com/grupo' } })
    }
    if (url.pathname.startsWith('/api/')) return route.fulfill({ status: 401, json: {} })
    return route.continue()
  })
  await page.goto(path)
  return page
}

async function checkWidths(page) {
  for (const width of [320, 375, 768, 1280]) {
    await page.setViewportSize({ width, height: 800 })
    const overflow = await page.evaluate(() => {
      // El encabezado para lectores de pantalla ocupa deliberadamente un solo píxel.
      const elements = document.querySelectorAll('html, main, .news-card-body, .news-detail, .news-form-editor, h1:not(.portal-sr-only), h2, h3, article p, dialog[open]')
      return [...elements].filter(el => el.scrollWidth > el.clientWidth + 1).map(el => el.className || el.tagName)
    })
    assert.deepEqual(overflow, [], `Desbordamiento en ${page.url()} a ${width}px: ${overflow}`)
  }
}

test('map opens on La Plata, follows the selection and can show all cities', async t => {
  const page = await openPage(t, '/')
  const map = page.locator('.forecast-city-map')
  await map.locator('.leaflet-marker-icon').first().waitFor({ state: 'attached' })
  const visibleCities = () => map.evaluate(container => {
    const bounds = container.getBoundingClientRect()
    return [...container.querySelectorAll('.leaflet-marker-icon')].filter(marker => {
      const { left, right, top, bottom } = marker.getBoundingClientRect()
      return left >= bounds.left && right <= bounds.right && top >= bounds.top && bottom <= bounds.bottom
    }).map(marker => marker.title)
  })
  assert.equal(await page.locator('#forecast-city option:checked').textContent(), 'La Plata')
  assert.deepEqual(await visibleCities(), ['La Plata'])
  await page.getByRole('button', { name: 'Ver todas las ciudades' }).click()
  assert.equal((await visibleCities()).length, 5)
  await page.selectOption('#forecast-city', { label: 'Mar del Plata' })
  assert.deepEqual(await visibleCities(), ['Mar del Plata'])
  await page.selectOption('#forecast-city', { label: 'La Plata' })
  assert.deepEqual(await visibleCities(), ['La Plata'])
})

test('public portal shows the forecasts, map, contact and paginated news', async t => {
  const page = await openPage(t, '/')
  await page.waitForSelector('.forecast-plate')
  await page.waitForSelector('.home-pinned')
  assert.equal(await page.locator('.leaflet-marker-icon').count(), 5)
  assert.equal(await page.locator('.forecast-alert a').getAttribute('href'), 'https://www.smn.gob.ar/alertas')
  const cities = await page.locator('#forecast-city option').allTextContents()
  assert.equal(cities.length, 5)
  for (const label of cities) {
    await page.selectOption('#forecast-city', { label })
    assert.equal(await page.locator('.forecast-plate-header h2').textContent(), label)
    assert.equal(await page.locator('.plate-day').count(), 4)
    assert.equal(await page.locator('.forecast-weather-symbol').count(), 11)
    await page.locator('.forecast-weather-symbol').evaluateAll(images => Promise.all(images.map(i => i.decode())))
  }
  await checkWidths(page)
  await page.locator('.portal-footer a[href="mailto:grupo@example.org"]').waitFor()
  await page.locator('.portal-header a[href="/institucional"]').click()
  await page.locator('main a[href="https://www.instagram.com/grupo"]').first().waitFor()
  await page.locator('.portal-news-link').click()
  await page.waitForSelector('.news-card')
  assert.equal(await page.locator('.news-card').count(), 15)
  await page.getByRole('link', { name: 'Siguiente' }).click()
  await page.getByRole('link', { name: 'Anterior' }).waitFor()
  assert.equal(await page.locator('.news-card').count(), 1)
  await page.locator('.news-card h2 a').click()
  await page.getByRole('link', { name: 'Volver a noticias' }).click()
  await page.waitForSelector('.news-card')
  assert.equal(new URL(page.url()).searchParams.get('page'), '2')
})

test('new article toolbar reflects keyboard shortcuts and the selected text', async t => {
  const page = await openPage(t, '/dev/panel-noticias')
  const button = name => page.getByRole('button', { name, exact: true })
  await button('Entrar como pronosticador').click()
  await page.locator('a[href="/panel/noticias/nueva"]').click()
  await page.getByRole('link', { name: 'Gestión de noticias', exact: true }).waitFor()
  const editor = page.locator('.news-form-editor')
  await editor.fill('Pronóstico')
  await editor.press('End')
  await editor.press('ControlOrMeta+b')
  assert.equal(await button('Negrita').getAttribute('aria-pressed'), 'true')
  await page.keyboard.type(' UNLP')
  assert.equal((await editor.locator('b, strong').textContent()).trim(), 'UNLP')
  await editor.press('Home')
  await page.locator('button[aria-label="Negrita"][aria-pressed="false"]').waitFor()
  await editor.press('ControlOrMeta+a')
  await button('Quitar formato').click()
  for (const [label, tag] of [['Cursiva', 'i, em'], ['Subrayado', 'u'], ['Encabezado', 'h2'],
    ['Cita', 'blockquote'], ['Lista con viñetas', 'ul'], ['Lista numerada', 'ol']]) {
    await button(label).click()
    assert.equal(await button(label).getAttribute('aria-pressed'), 'true')
    assert.equal(await editor.locator(tag).count(), 1)
    await button('Quitar formato').click()
    assert.equal(await editor.locator(tag).count(), 0)
  }
  assert.equal((await editor.innerText()).replace(/\s+/g, ' ').trim(), 'Pronóstico UNLP')
  await checkWidths(page)
})

test('news editor keeps the crop, long words and combined emoji through publication', async t => {
  const page = await openPage(t, '/dev/noticias/formulario/1')
  const button = name => page.getByRole('button', { name, exact: true })
  const title = 'A'.repeat(200)
  const prefix = 'B'.repeat(68) + '🌧️'
  const body = prefix + 'C'.repeat(79) + '👩🏽‍🔬' + 'D'.repeat(200)
  await page.fill('#demo-news-title', title)
  await page.locator('.news-form-editor').fill(body)
  await checkWidths(page)
  const cover = page.locator('.news-form-preview')
  const original = await cover.getAttribute('src')
  const background = element => element.evaluate(el => getComputedStyle(el).backgroundColor)
  const navy = await background(page.locator('.news-form-actions a'))
  assert.equal(await background(button('Recortar imagen 1')), navy)
  assert.equal(await background(button('Quitar imagen 1')), navy)
  await button('Recortar portada').click()
  await button('Rotar 90°').click()
  assert.equal(await background(button('Aplicar recorte')), await background(button('Cancelar')))
  await page.keyboard.press('Escape')
  assert.equal(await cover.getAttribute('src'), original)
  await button('Recortar portada').click()
  await page.locator('.crop-frame canvas').waitFor()
  await page.locator('#crop-zoom').press('End')
  assert.equal(await page.inputValue('#crop-zoom'), '4')
  await page.locator('.crop-frame canvas').press('Shift+ArrowRight')
  await button('Rotar 90°').click()
  await checkWidths(page)
  await button('Aplicar recorte').click()
  await page.locator('dialog').waitFor({ state: 'detached' })
  const cropped = await cover.getAttribute('src')
  assert.notEqual(cropped, original)
  await button('Recortar imagen 1').click()
  await button('Rotar 90°').click()
  await button('Aplicar recorte').click()
  await page.locator('dialog').waitFor({ state: 'detached' })
  const gallery = await page.locator('.news-form-thumbs img').first().getAttribute('src')
  assert.match(gallery, /^data:image\/jpeg/)
  await button('Guardar').click()
  await page.getByText('Cambios guardados en esta sesión de prueba.').waitFor()
  await page.getByRole('link', { name: 'Noticias públicas' }).click()
  const card = page.locator('.news-card').filter({ hasText: title })
  assert.equal(await card.locator('p').first().textContent(), prefix + 'C'.repeat(79) + '👩🏽‍🔬…')
  await checkWidths(page)
  await card.locator('h2 a').click()
  assert.equal(await page.locator('.news-detail .news-cover img').getAttribute('src'), cropped)
  assert.equal(await page.locator('.news-gallery-row img').first().getAttribute('src'), gallery)
  assert.equal(await page.locator('.news-rich-body').textContent(), body)
  await checkWidths(page)
  await page.locator('.portal-header a[href="/"]').first().click()
  assert.equal(await page.locator('.home-featured p').textContent(), prefix + '…')
  await checkWidths(page)
})
