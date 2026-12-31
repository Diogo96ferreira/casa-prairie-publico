/** Posição solar (algoritmo NOAA/Meeus). Azimute a partir do Norte, sentido horário; ângulos em graus. */
const R = Math.PI / 180
export function posSol(t: Date, lat: number, lon: number) {
  const jd = +t / 864e5 + 2440587.5, T = (jd - 2451545) / 36525
  const L0 = (280.46646 + T * (36000.76983 + .0003032 * T)) % 360, M = 357.52911 + T * (35999.05029 - .0001537 * T), e = .016708634 - T * (.000042037 + .0000001267 * T)
  const C = Math.sin(M * R) * (1.914602 - T * (.004817 + .000014 * T)) + Math.sin(2 * M * R) * (.019993 - .000101 * T) + Math.sin(3 * M * R) * .000289
  const om = 125.04 - 1934.136 * T, lam = L0 + C - .00569 - .00478 * Math.sin(om * R), eps = 23 + (26 + (21.448 - T * (46.815 + T * (.00059 - T * .001813))) / 60) / 60 + .00256 * Math.cos(om * R)
  const dec = Math.asin(Math.sin(eps * R) * Math.sin(lam * R)), y = Math.tan(eps * R / 2) ** 2
  const eq = 4 / R * (y * Math.sin(2 * L0 * R) - 2 * e * Math.sin(M * R) + 4 * e * y * Math.sin(M * R) * Math.cos(2 * L0 * R) - .5 * y * y * Math.sin(4 * L0 * R) - 1.25 * e * e * Math.sin(2 * M * R))
  const min = t.getUTCHours() * 60 + t.getUTCMinutes() + t.getUTCSeconds() / 60, ha = ((min + eq + 4 * lon) / 4 - 180) * R, f = lat * R
  const cz = Math.sin(f) * Math.sin(dec) + Math.cos(f) * Math.cos(dec) * Math.cos(ha), h = 90 - Math.acos(Math.max(-1, Math.min(1, cz))) / R
  const az = (Math.atan2(Math.sin(ha), Math.cos(ha) * Math.sin(f) - Math.tan(dec) * Math.cos(f)) / R + 180 + 360) % 360
  const ref = h > 85 ? 0 : h > 5 ? (58.1 / Math.tan(h * R) - .07 / Math.tan(h * R) ** 3) / 3600 : h > -.575 ? (1735 + h * (-518.2 + h * (103.4 + h * (-12.79 + h * .711)))) / 3600 : 0
  return { az, h: h + ref }
}
/** hora legal de Portugal continental (UTC+0/+1) para instante UTC */
export function horaLegal(ano: number, dia: number, hora: number): Date { const d = new Date(Date.UTC(ano, 0, dia)), ult = (m: number) => { const x = new Date(Date.UTC(ano, m + 1, 0)); return new Date(Date.UTC(ano, m, x.getUTCDate() - x.getUTCDay())) }; const verao = d >= ult(2) && d < ult(9); return new Date(+d + (hora - (verao ? 1 : 0)) * 36e5) }
export const diaDoAno = (iso: string) => { const d = new Date(iso + 'T00:00:00Z'); return Math.round((+d - Date.UTC(d.getUTCFullYear(), 0, 1)) / 864e5) + 1 }
/** direção para o sol em coordenadas da planta (x Este, y Sul, z cima) */
export const vetor = (az: number, h: number) => [Math.sin(az * R) * Math.cos(h * R), -Math.cos(az * R) * Math.cos(h * R), Math.sin(h * R)] as [number, number, number]
export function nascerOcaso(ano: number, dia: number, lat: number, lon: number) { let a = 0, b = 0, ant = -1; for (let m = 0; m <= 1440; m += 2) { const h = posSol(horaLegal(ano, dia, m / 60), lat, lon).h; if (ant < 0 && h >= 0 && !a) a = m / 60; if (ant >= 0 && h < 0) b = m / 60; ant = h } return [a, b] }
