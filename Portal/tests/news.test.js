import assert from 'node:assert/strict'
import test from 'node:test'
import { centeredCrop, cropBounds, previewImage } from '../src/newsCrop.js'
import { summarizeNews } from '../src/newsFixture.js'

for (const limit of [70, 150]) {
  test(`summaries preserve graphemes at the ${limit}-character boundary`, () => {
    for (const symbol of ['🌧️', '🇦🇷', '👩🏽‍🔬', 'a\u0301']) {
      const exact = 'a'.repeat(limit - 1) + symbol
      assert.equal(summarizeNews(exact, limit), exact)
      assert.equal(summarizeNews(exact + 'b', limit), 'a'.repeat(limit - 1) + '…')
      const prefix = 'a'.repeat(limit - 2) + symbol
      assert.equal(summarizeNews(prefix + 'bc', limit), prefix + '…')
    }
  })
}

test('summaries normalize whitespace and trim before the ellipsis', () => {
  assert.equal(summarizeNews('  Lluvia\n  intensa  ', 70), 'Lluvia intensa')
  assert.equal(summarizeNews('Lluvia intensa', 8), 'Lluvia…')
})

test('centered crops fit landscape, portrait and square images without empty edges', () => {
  const crop = centeredCrop()
  assert.deepEqual(cropBounds({ width: 1600, height: 800 }, crop), { scale: 1, x: 400, y: 0 })
  assert.deepEqual(cropBounds({ width: 400, height: 800 }, crop), { scale: 2, x: 0, y: 400 })
  assert.deepEqual(cropBounds({ width: 800, height: 800 }, crop), { scale: 1, x: 0, y: 0 })
})

test('zoom and quarter turns adjust the available drag distance', () => {
  const image = { width: 1600, height: 800 }
  for (const rotation of [90, 270]) {
    assert.deepEqual(cropBounds(image, { zoom: 2, rotation }), { scale: 2, x: 400, y: 1200 })
  }
  assert.deepEqual(cropBounds(image, { zoom: 2, rotation: 180 }), { scale: 2, x: 1200, y: 400 })
})

test('unsupported and oversized files are rejected before decoding', async () => {
  await assert.rejects(previewImage({ type: 'image/gif' }), /JPG, PNG o WebP/)
  await assert.rejects(previewImage({ type: 'image/png', size: 10 * 1024 ** 2 + 1 }), /10 MiB/)
})
