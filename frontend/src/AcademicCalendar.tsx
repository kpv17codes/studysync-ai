import { useState } from 'react'
import './AcademicCalendar.css'

type CalendarTask = {
  id: number
  title: string
  course: string
  due_date: string
  priority: string
  difficulty: string
  estimated_hours: number
}

type CalendarProps = {
  tasks: CalendarTask[]
}

function dateKey(year: number, month: number, day: number) {
  return `${year}-${String(month + 1).padStart(2, '0')}-${String(day).padStart(2, '0')}`
}

function AcademicCalendar({ tasks }: CalendarProps) {
  const today = new Date()

  const [currentMonth, setCurrentMonth] = useState(
    new Date(today.getFullYear(), today.getMonth(), 1)
  )

  const [selectedDate, setSelectedDate] = useState(
    dateKey(today.getFullYear(), today.getMonth(), today.getDate())
  )

  const year = currentMonth.getFullYear()
  const month = currentMonth.getMonth()

  const firstDay = new Date(year, month, 1).getDay()
  const daysInMonth = new Date(year, month + 1, 0).getDate()

  const todayKey = dateKey(
    today.getFullYear(),
    today.getMonth(),
    today.getDate()
  )

  const monthLabel = currentMonth.toLocaleDateString('en-US', {
    month: 'long',
    year: 'numeric',
  })

  const weekdays = ['Sun', 'Mon', 'Tue', 'Wed', 'Thu', 'Fri', 'Sat']

  const cellCount = Math.ceil((firstDay + daysInMonth) / 7) * 7

  const selectedTasks = tasks.filter(
    (task) => task.due_date === selectedDate
  )

  function changeMonth(offset: number) {
    const next = new Date(year, month + offset, 1)
    setCurrentMonth(next)
    setSelectedDate(dateKey(next.getFullYear(), next.getMonth(), 1))
  }

  function goToToday() {
    setCurrentMonth(
      new Date(today.getFullYear(), today.getMonth(), 1)
    )
    setSelectedDate(todayKey)
  }

  return (
    <section className="academic-calendar">
      <h2>Academic Calendar</h2>

      <p>View your academic tasks and upcoming deadlines.</p>

      <div className="calendar-navigation">
        <button
          type="button"
          onClick={() => changeMonth(-1)}
          aria-label="Previous month"
        >
          &lt;
        </button>

        <h3 aria-live="polite">{monthLabel}</h3>

        <button
          type="button"
          onClick={() => changeMonth(1)}
          aria-label="Next month"
        >
          &gt;
        </button>

        <button type="button" onClick={goToToday}>
          Today
        </button>
      </div>

      <div className="calendar-legend">
        <span className="priority-high">High priority</span>
        <span className="priority-medium">Medium priority</span>
        <span className="priority-low">Low priority</span>
      </div>

      <div className="calendar-grid">
        {weekdays.map((weekday) => (
          <div className="calendar-weekday" key={weekday}>
            {weekday}
          </div>
        ))}

        {Array.from({ length: cellCount }, (_, index) => {
          const day = index - firstDay + 1

          if (day < 1 || day > daysInMonth) {
            return (
              <div
                key={`empty-${index}`}
                className="calendar-empty"
              />
            )
          }

          const date = dateKey(year, month, day)

          const dayTasks = tasks.filter(
            (task) => task.due_date === date
          )

          return (
            <button
              key={date}
              type="button"
              className={[
                'calendar-day',
                date === todayKey ? 'calendar-today' : '',
                date === selectedDate ? 'calendar-selected' : '',
              ].join(' ')}
              onClick={() => setSelectedDate(date)}
              aria-pressed={date === selectedDate}
              aria-label={`${date}, ${dayTasks.length} tasks`}
              aria-current={date === todayKey ? 'date' : undefined}
            >
              <span className="calendar-day-number">{day}</span>

              {dayTasks.slice(0, 2).map((task) => (
                <span
                  key={task.id}
                  className={`calendar-task priority-${task.priority.toLowerCase()}`}
                  title={`${task.title} - ${task.course}`}
                >
                  {task.title}
                </span>
              ))}

              {dayTasks.length > 2 && (
                <span className="calendar-more">
                  +{dayTasks.length - 2} more
                </span>
              )}
            </button>
          )
        })}
      </div>

      <div className="calendar-details" aria-live="polite">
        <h3>
          Tasks for{' '}
          {new Date(`${selectedDate}T00:00:00`).toLocaleDateString(
            'en-US',
            {
              month: 'long',
              day: 'numeric',
              year: 'numeric',
            }
          )}
        </h3>

        {selectedTasks.length === 0 ? (
          <p>No tasks due on this date.</p>
        ) : (
          <ul>
            {selectedTasks.map((task) => (
              <li key={task.id}>
                <strong>{task.title}</strong>
                <p>Course: {task.course}</p>
                <p>Priority: {task.priority}</p>
                <p>Difficulty: {task.difficulty}</p>
                <p>Estimated hours: {task.estimated_hours}</p>
              </li>
            ))}
          </ul>
        )}
      </div>
    </section>
  )
}

export default AcademicCalendar