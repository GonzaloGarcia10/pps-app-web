import { describe, expect, it } from 'vitest'

import { canManage, formatDate, formatPrice } from './utils'

describe('canManage — permisos por rol', () => {
  it('permite al admin', () => {
    expect(canManage({ role: 'admin' })).toBe(true)
  })

  it('permite al gestor', () => {
    expect(canManage({ role: 'gestor' })).toBe(true)
  })

  it('no permite al cliente', () => {
    expect(canManage({ role: 'cliente' })).toBe(false)
  })

  it('no permite si no hay usuario (null / undefined)', () => {
    expect(canManage(null)).toBe(false)
    expect(canManage(undefined)).toBe(false)
  })
})

describe('formatPrice — precios en euros (es-ES)', () => {
  it('formatea un precio con dos decimales', () => {
    expect(formatPrice(12.5)).toMatch(/^12,50\s?€$/)
  })

  it('formatea precios altos (el separador de miles depende de ICU)', () => {
    expect(formatPrice(1000)).toMatch(/^1(\.)?000,00\s?€$/)
  })

  it('maneja valores vacíos como 0 €', () => {
    expect(formatPrice(null)).toMatch(/^0,00\s?€$/)
    expect(formatPrice(undefined)).toMatch(/^0,00\s?€$/)
  })
})

describe('formatDate — fechas en es-ES', () => {
  it('devuelve cadena vacía sin fecha', () => {
    expect(formatDate(null)).toBe('')
    expect(formatDate(undefined)).toBe('')
  })

  it('formatea una fecha válida (día mes año hora)', () => {
    expect(formatDate('2026-12-03T19:30:00')).toMatch(/03 dic 2026/)
  })
})
