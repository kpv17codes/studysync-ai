// @vitest-environment jsdom

import { afterEach, describe, expect, it, vi } from 'vitest'
import { cleanup, render, screen, fireEvent } from '@testing-library/react'
import '@testing-library/jest-dom/vitest'
import AcademicCalendar from './AcademicCalendar'

const tasks = [
  {
    id: 1,
    title: 'Software Engineering Final',
    course: 'COMP 425',
    due_date: '2026-12-06',
    priority: 'High',
    difficulty: 'Hard',
    estimated_hours: 3,
  },
  {
    id: 2,
    title: 'Machine Learning Project',
    course: 'DATA 434',
    due_date: '2026-12-07',
    priority: 'Medium',
    difficulty: 'Hard',
    estimated_hours: 4,
  },
  {
    id: 3,
    title: 'Capstone Report',
    course: 'COMP 493',
    due_date: '2026-12-08',
    priority: 'Low',
    difficulty: 'Medium',
    estimated_hours: 2,
  },
]

function renderCalendar(calendarTasks = tasks) {
  vi.useFakeTimers()
  vi.setSystemTime(new Date(2026, 11, 3, 12))
  return render(<AcademicCalendar tasks={calendarTasks} />)
}

afterEach(() => {
  cleanup()
  vi.useRealTimers()
})

describe('AcademicCalendar', () => {
  it('displays the current month', () => {
    renderCalendar()

    expect(screen.getByText('December 2026')).toBeInTheDocument()
  })

  it('highlights today', () => {
    renderCalendar()

    expect(
      screen.getByRole('button', {
        name: '2026-12-03, 0 tasks',
      })
    ).toHaveClass('calendar-today')
  })

  it('displays tasks on their correct due dates', () => {
    renderCalendar()

    expect(
      screen.getByRole('button', {
        name: '2026-12-06, 1 tasks',
      })
    ).toHaveTextContent('Software Engineering Final')
  })

  it('displays the correct priority colors', () => {
    renderCalendar()

    expect(
      screen.getByText('Software Engineering Final')
    ).toHaveClass('priority-high')

    expect(
      screen.getByText('Machine Learning Project')
    ).toHaveClass('priority-medium')

    expect(
      screen.getByText('Capstone Report')
    ).toHaveClass('priority-low')
  })

  it('displays task details when a date is selected', () => {
    renderCalendar()

    fireEvent.click(
      screen.getByRole('button', {
        name: '2026-12-06, 1 tasks',
      })
    )

    expect(screen.getByText('Course: COMP 425')).toBeInTheDocument()
    expect(screen.getByText('Priority: High')).toBeInTheDocument()
    expect(screen.getByText('Difficulty: Hard')).toBeInTheDocument()
    expect(screen.getByText('Estimated hours: 3')).toBeInTheDocument()
  })

  it('displays a message for dates without tasks', () => {
    renderCalendar()

    fireEvent.click(
      screen.getByRole('button', {
        name: '2026-12-10, 0 tasks',
      })
    )

    expect(
      screen.getByText('No tasks due on this date.')
    ).toBeInTheDocument()
  })

  it('navigates to the next month and year', () => {
    renderCalendar()

    fireEvent.click(
      screen.getByRole('button', { name: 'Next month' })
    )

    expect(screen.getByText('January 2027')).toBeInTheDocument()
  })

  it('navigates to the previous month', () => {
    renderCalendar()

    fireEvent.click(
      screen.getByRole('button', { name: 'Previous month' })
    )

    expect(screen.getByText('November 2026')).toBeInTheDocument()
  })

  it('returns to the current date', () => {
    renderCalendar()

    fireEvent.click(
      screen.getByRole('button', { name: 'Next month' })
    )

    fireEvent.click(
      screen.getByRole('button', { name: 'Today' })
    )

    expect(screen.getByText('December 2026')).toBeInTheDocument()

    expect(
      screen.getByRole('button', {
        name: '2026-12-03, 0 tasks',
      })
    ).toHaveAttribute('aria-pressed', 'true')
  })

  it('updates the calendar when a task is edited', () => {
    const { rerender } = renderCalendar()

    const updatedTasks = tasks.map(task =>
      task.id === 1
        ? { ...task, due_date: '2026-12-09', priority: 'Medium' }
        : task
    )

    rerender(<AcademicCalendar tasks={updatedTasks} />)

    expect(
      screen.getByRole('button', {
        name: '2026-12-06, 0 tasks',
      })
    ).toBeInTheDocument()

    expect(
      screen.getByRole('button', {
        name: '2026-12-09, 1 tasks',
      })
    ).toHaveTextContent('Software Engineering Final')

    expect(
      screen.getByText('Software Engineering Final')
    ).toHaveClass('priority-medium')
  })

  it('removes deleted tasks from the calendar', () => {
    const { rerender } = renderCalendar()

    rerender(
      <AcademicCalendar
        tasks={tasks.filter(task => task.id !== 3)}
      />
    )

    expect(screen.queryByText('Capstone Report')).not.toBeInTheDocument()
  })

  it('handles an empty task list', () => {
    renderCalendar([])

    expect(
      screen.getByText('No tasks due on this date.')
    ).toBeInTheDocument()
  })
})