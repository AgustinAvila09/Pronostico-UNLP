export const imageSize = 800

export function centeredCrop() {
  return { zoom: 1, rotation: 0, x: 0, y: 0 }
}

// Los desplazamientos se miden en píxeles de la imagen final, también en el celular.
export function cropBounds({ width, height }, { zoom, rotation }) {
  const scale = imageSize * zoom / Math.min(width, height)
  const rotated = rotation % 180 !== 0
  return {
    scale,
    x: Math.max(0, ((rotated ? height : width) * scale - imageSize) / 2),
    y: Math.max(0, ((rotated ? width : height) * scale - imageSize) / 2),
  }
}

export function drawCrop(canvas, bitmap, crop) {
  const bounds = cropBounds(bitmap, crop)
  const context = canvas.getContext('2d')
  context.save()
  context.fillStyle = 'white'
  context.fillRect(0, 0, imageSize, imageSize)
  context.translate(imageSize / 2 + crop.x, imageSize / 2 + crop.y)
  context.rotate(crop.rotation * Math.PI / 180)
  context.scale(bounds.scale, bounds.scale)
  context.imageSmoothingQuality = 'high'
  context.drawImage(bitmap, -bitmap.width / 2, -bitmap.height / 2)
  context.restore()
}

export async function previewImage(file) {
  if (!['image/jpeg', 'image/png', 'image/webp'].includes(file.type)) {
    throw new Error('Elegí una imagen JPG, PNG o WebP.')
  }
  if (file.size > 10 * 1024 * 1024) throw new Error('La imagen supera los 10 MiB.')
  const bitmap = await createImageBitmap(file)
  try {
    if (bitmap.width * bitmap.height > 25_000_000) throw new Error('La imagen supera los 25 megapíxeles.')
    const canvas = document.createElement('canvas')
    canvas.width = canvas.height = imageSize
    drawCrop(canvas, bitmap, centeredCrop())
    return { file, url: canvas.toDataURL('image/jpeg', 0.9), alt: file.name }
  } finally {
    bitmap.close()
  }
}
