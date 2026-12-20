import marDelPlata from './mar-del-plata.json'
import laPlata from './la-plata.json'
import junin from './junin.json'
import bahiaBlanca from './bahia-blanca.json'
import tandil from './tandil.json'

// Conservamos Mar del Plata al inicio y un ejemplo de invierno en Tandil.
const samples = [marDelPlata, laPlata, junin, bahiaBlanca, tandil]

export const cities = samples.flatMap(sample => sample.cities.items)
export const forecasts = samples.flatMap(sample => sample.forecasts.items)
