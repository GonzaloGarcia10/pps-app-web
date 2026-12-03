import { describe, expect, it } from 'vitest'

import { render, screen } from '@testing-library/react'
import { MemoryRouter } from 'react-router-dom'

import EventCard from './EventCard'

const event = {
  id: 7,
  title: 'Hamlet',
  event_type: 'teatro',
  start_time: '2026-12-03T19:30:00',
  base_price: 12.5,
}

function renderCard(e = event) {
  return render(
    <MemoryRouter>
      <EventCard event={e} />
    </MemoryRouter>,
  )
}

describe('EventCard — tarjeta de evento', () => {
  it('muestra título, tipo, precio y fecha', () => {
    renderCard()
    expect(screen.getByText('Hamlet')).toBeInTheDocument()
    expect(screen.getByText('teatro')).toBeInTheDocument()
    expect(screen.getByText(/Desde 12,50/)).toBeInTheDocument()
    expect(screen.getByText(/03 dic 2026/)).toBeInTheDocument()
  })

  it('enlaza al detalle del evento (/events/{id})', () => {
    renderCard()
    const link = screen.getByRole('link', { name: 'Ver butacas' })
    expect(link).toHaveAttribute('href', '/events/7')
  })

  it('usa el icono del tipo de evento', () => {
    renderCard()
    expect(screen.getByText('🎭')).toBeInTheDocument()
  })

  it('usa el icono genérico si el tipo es desconocido', () => {
    renderCard({ ...event, event_type: 'desconocido' })
    expect(screen.getByText('🎟️')).toBeInTheDocument()
  })
})
