import AcademicCalendar from './AcademicCalendar'
import { useEffect, useState, useRef } from 'react'
import './App.css'

type Task = {
  id: number
  title: string
  course: string
  due_date: string
  priority: string
  difficulty: string
  estimated_hours: number
}

type AvailabilityPeriod = {
  date: string
  start_time: string
  end_time: string
}

const emptyPeriod = (): AvailabilityPeriod => ({
  date: "", start_time: "09:00", end_time: "10:00",
})

type StudyPlan = {
  id: number
  created_at: string
  available_minutes: number
  availability_periods: AvailabilityPeriod[]
  plan: string
  source: string
}

const API_URL = import.meta.env.VITE_API_URL ?? 'http://localhost:8000'

function App() {
  const [token, setToken] = useState('')
  const [email, setEmail] = useState('')
  const [password, setPassword] = useState('')
  const [isRegistering, setIsRegistering] = useState(false)
  const [message, setMessage] = useState('')
  const [tasks, setTasks] = useState<Task[]>([])
  const [title, setTitle] = useState('')
  const [course, setCourse] = useState('')
  const [dueDate, setDueDate] = useState('')
  const [priority, setPriority] = useState('Medium')
  const [difficulty, setDifficulty] = useState('Medium')
  const [estimatedHours, setEstimatedHours] = useState('1')
  const [editingId, setEditingId] = useState<number | null>(null)
  const [isSaving, setIsSaving] = useState(false)
  const [error, setError] = useState('')

  const [periods, setPeriods] = useState<AvailabilityPeriod[]>([emptyPeriod()])
  const [savedPlans, setSavedPlans] = useState<StudyPlan[]>([])
  const [historyError, setHistoryError] = useState('')
  const [loadingHistory, setLoadingHistory] = useState(false)
  const [studyPlan, setStudyPlan] = useState<StudyPlan | null>(null)
  const [isGenerating, setIsGenerating] = useState(false)
  const [planError, setPlanError] = useState('')
  const planRequest = useRef<AbortController | null>(null)
  const taskRequest = useRef<AbortController | null>(null)

  useEffect(() => {
    if (!token) return

    const controller = new AbortController()

    async function loadTasks() {
      try {
        const response = await fetch(`${API_URL}/tasks/`, {
          headers: {
            Authorization: `Bearer ${token}`,
          },
          signal: controller.signal,
        })

        if (controller.signal.aborted) return

        if (response.status === 401) {
          planRequest.current?.abort()
          taskRequest.current?.abort()
          setToken('')
          setTasks([])
          setSavedPlans([])
          setPeriods([emptyPeriod()])
          setLoadingHistory(false)
          setHistoryError('')
          setStudyPlan(null)
          setIsGenerating(false)
          setIsSaving(false)
          setPlanError('')
          setEditingId(null)
          setTitle('')
          setCourse('')
          setDueDate('')
          setPriority('Medium')
          setDifficulty('Medium')
          setEstimatedHours('1')
          setError('Session expired. Please log in again.')
          return
        }

        if (!response.ok) throw new Error('Could not load tasks')

        const data = await response.json()
        if (!controller.signal.aborted) setTasks(data)
      } catch {
        if (!controller.signal.aborted) {
          setError('Unable to load tasks. Please try again.')
        }
      }
    }

    async function loadHistory() {
      setLoadingHistory(true)
      setHistoryError('')
      try {
        const response = await fetch(`${API_URL}/study-plans/`, {
          headers: { Authorization: `Bearer ${token}` },
          signal: controller.signal,
        })
        if (!response.ok) throw new Error('Could not load saved plans.')
        const data: StudyPlan[] = await response.json()
        if (!controller.signal.aborted) setSavedPlans(data)
      } catch {
        if (!controller.signal.aborted) setHistoryError('Unable to load saved plans. Log in again to retry.')
      } finally {
        if (!controller.signal.aborted) setLoadingHistory(false)
      }
    }

    void loadTasks()
    void loadHistory()
    return () => controller.abort()
  }, [token])

  async function authenticate(
    event: React.FormEvent<HTMLFormElement>
  ) {
    event.preventDefault()
    setError('')
    setMessage('')

    const endpoint = isRegistering ? 'register' : 'login'

    try {
      const response = await fetch(`${API_URL}/auth/${endpoint}`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ email, password }),
      })

      const data = await response.json()

      if (!response.ok) {
        throw new Error(
          typeof data.detail === 'string'
            ? data.detail
            : 'Please check your email and password.'
        )
      }

      if (isRegistering) {
        setIsRegistering(false)
        setMessage('Account created. You can now log in.')
      } else {
        setToken(data.access_token)
      }

      setPassword('')
    } catch (err) {
      setError(
        err instanceof Error ? err.message : 'Authentication failed.'
      )
    }
  }

  function resetTaskForm() {
    setTitle('')
    setCourse('')
    setDueDate('')
    setPriority('Medium')
    setDifficulty('Medium')
    setEstimatedHours('1')
    setEditingId(null)
  }

  function clearStudyPlan() {
    planRequest.current?.abort()
    planRequest.current = null
    setStudyPlan(null)
    setPlanError('')
    setIsGenerating(false)
  }

  function logout() {
    taskRequest.current?.abort()
    taskRequest.current = null
    clearStudyPlan()
    setToken('')
    setTasks([])
    setEmail('')
    setPassword('')
    resetTaskForm()
    setError('')
    setMessage('')
    setIsSaving(false)
    setPeriods([emptyPeriod()])
    setSavedPlans([])
    setHistoryError('')
    setLoadingHistory(false)
  }

  function editTask(task: Task) {
    setEditingId(task.id)
    setTitle(task.title)
    setCourse(task.course)
    setDueDate(task.due_date)
    setPriority(task.priority)
    setDifficulty(task.difficulty)
    setEstimatedHours(String(task.estimated_hours))
    setError('')
    document.getElementById('task-title')?.focus()
  }

  async function saveTask(
    event: React.FormEvent<HTMLFormElement>
  ) {
    event.preventDefault()
    setError('')

    if (isSaving) return

    const hours = Number(estimatedHours)

    if (!title.trim() || !course.trim() || !dueDate) {
      setError('Please complete all fields.')
      return
    }

    if (!Number.isFinite(hours) || hours <= 0) {
      setError('Estimated study hours must be greater than zero.')
      return
    }

    const controller = new AbortController()
    taskRequest.current = controller
    setIsSaving(true)

    const isEditing = editingId !== null

    const endpoint = isEditing
      ? `${API_URL}/tasks/${editingId}`
      : `${API_URL}/tasks/`

    try {
      const response = await fetch(endpoint, {
        method: isEditing ? 'PUT' : 'POST',
        headers: {
          'Content-Type': 'application/json',
          Authorization: `Bearer ${token}`,
        },
        body: JSON.stringify({
          title: title.trim(),
          course: course.trim(),
          due_date: dueDate,
          priority,
          difficulty,
          estimated_hours: hours,
        }),
        signal: controller.signal,
      })

      if (controller.signal.aborted) return

      if (response.status === 401) {
        logout()
        setError('Session expired. Please log in again.')
        return
      }

      if (!response.ok) throw new Error('Could not save task')

      const savedTask: Task = await response.json()

      if (controller.signal.aborted) return

      if (isEditing) {
        setTasks((previous) =>
          previous.map((task) =>
            task.id === savedTask.id ? savedTask : task
          )
        )
      } else {
        setTasks((previous) => [...previous, savedTask])
      }

      resetTaskForm()
      clearStudyPlan()
    } catch {
      if (!controller.signal.aborted) {
        setError('Unable to save task. Please try again.')
      }
    } finally {
      if (!controller.signal.aborted) {
        setIsSaving(false)
        taskRequest.current = null
      }
    }
  }

  async function deleteTask(taskId: number) {
    if (isSaving) return

    if (!window.confirm('Are you sure you want to delete this task?')) {
      return
    }

    setError('')
    setIsSaving(true)

    const controller = new AbortController()
    taskRequest.current = controller

    try {
      const response = await fetch(
        `${API_URL}/tasks/${taskId}`,
        {
          method: 'DELETE',
          headers: {
            Authorization: `Bearer ${token}`,
          },
          signal: controller.signal,
        }
      )

      if (controller.signal.aborted) return

      if (response.status === 401) {
        logout()
        setError('Session expired. Please log in again.')
        return
      }

      if (!response.ok) throw new Error('Could not delete task')

      setTasks((previous) =>
        previous.filter((task) => task.id !== taskId)
      )

      if (editingId === taskId) {
        resetTaskForm()
      }

      clearStudyPlan()
    } catch {
      if (!controller.signal.aborted) {
        setError('Unable to delete task. Please try again.')
      }
    } finally {
      if (!controller.signal.aborted) {
        setIsSaving(false)
        taskRequest.current = null
      }
    }
  }

  async function generatePlan(
    event: React.FormEvent<HTMLFormElement>
  ) {
    event.preventDefault()
    setPlanError('')

    const toMinutes = (value: string) => {
      const [hours, minutes] = value.split(':').map(Number)
      return hours * 60 + minutes
    }
    if (periods.some(p => !p.date || !p.start_time || !p.end_time || p.start_time >= p.end_time)) {
      setPlanError('Enter a date and an end time after the start time for every period.')
      return
    }
    const ordered = [...periods].sort((a, b) =>
      `${a.date} ${a.start_time}`.localeCompare(`${b.date} ${b.start_time}`)
    )
    if (ordered.some((p, i) => i > 0 && p.date === ordered[i - 1].date && p.start_time < ordered[i - 1].end_time)) {
      setPlanError('Availability periods cannot overlap.')
      return
    }
    const total = periods.reduce((sum, p) => sum + toMinutes(p.end_time) - toMinutes(p.start_time), 0)
    if (total < 15 || total > 720) {
      setPlanError('Total study time must be between 15 and 720 minutes.')
      return
    }

    if (tasks.length === 0) {
      setPlanError('Add at least one academic task first.')
      return
    }

    planRequest.current?.abort()

    const controller = new AbortController()
    planRequest.current = controller

    setIsGenerating(true)

    try {
      const response = await fetch(
        `${API_URL}/study-plans/generate`,
        {
          method: 'POST',
          headers: {
            'Content-Type': 'application/json',
            Authorization: `Bearer ${token}`,
          },
          body: JSON.stringify({
            availability_periods: ordered,
          }),
          signal: controller.signal,
        }
      )

      if (controller.signal.aborted) return

      if (response.status === 401) {
        logout()
        setError('Session expired. Please log in again.')
        return
      }

      const data = await response.json()

      if (!response.ok) {
        throw new Error(
          typeof data.detail === 'string'
            ? data.detail
            : 'Could not generate study plan.'
        )
      }

      if (!controller.signal.aborted) {
        setStudyPlan(data)
        setSavedPlans(previous => [data, ...previous.filter(p => p.id !== data.id)])
      }
    } catch (err) {
      if (!controller.signal.aborted) {
        setPlanError(
          err instanceof Error
            ? err.message
            : 'Unable to generate study plan.'
        )
      }
    } finally {
      if (!controller.signal.aborted) {
        setIsGenerating(false)
        planRequest.current = null
      }
    }
  }

  if (!token) {
    return (
      <main className="dashboard">
        <header>
          <h1>StudySync AI</h1>
          <p>Your academic tasks, all in one place.</p>
        </header>

        <section>
          <h2>{isRegistering ? 'Create Account' : 'Log In'}</h2>

          <form onSubmit={authenticate}>
            <label htmlFor="email">Email</label>
            <input
              id="email"
              type="email"
              value={email}
              onChange={(event) => setEmail(event.target.value)}
              placeholder="Enter your email"
              required
            />

            <label htmlFor="password">Password</label>
            <input
              id="password"
              type="password"
              value={password}
              onChange={(event) => setPassword(event.target.value)}
              placeholder="Enter your password"
              minLength={8}
              required
            />

            <button type="submit">
              {isRegistering ? 'Register' : 'Log In'}
            </button>
          </form>

          {error && <p role="alert">{error}</p>}
          {message && <p role="status">{message}</p>}

          <button
            type="button"
            onClick={() => {
              setIsRegistering(!isRegistering)
              setError('')
              setMessage('')
              setPassword('')
            }}
          >
            {isRegistering
              ? 'Already have an account? Log in'
              : "Don't have an account? Register"}
          </button>
        </section>
      </main>
    )
  }

  return (
    <main className="dashboard">
      <header>
        <h1>StudySync AI</h1>
        <p>Your academic tasks, all in one place.</p>
        <p>Logged in as {email}</p>
        <button onClick={logout}>Log Out</button>
      </header>

      <section>
        <h2>{editingId !== null ? 'Edit Task' : 'Add a Task'}</h2>

        <form onSubmit={saveTask}>
          <label htmlFor="task-title">Task Title</label>
          <input
            id="task-title"
            value={title}
            onChange={(event) => setTitle(event.target.value)}
            placeholder="e.g. Finish networking assignment"
            maxLength={255}
            required
          />

          <label htmlFor="task-course">Course</label>
          <input
            id="task-course"
            value={course}
            onChange={(event) => setCourse(event.target.value)}
            placeholder="e.g. COMP 343"
            maxLength={255}
            required
          />

          <label htmlFor="task-date">Due Date</label>
          <input
            id="task-date"
            type="date"
            value={dueDate}
            onChange={(event) => setDueDate(event.target.value)}
            required
          />

          <label htmlFor="task-priority">Priority</label>
          <select
            id="task-priority"
            value={priority}
            onChange={(event) => setPriority(event.target.value)}
          >
            <option value="Low">Low</option>
            <option value="Medium">Medium</option>
            <option value="High">High</option>
          </select>

          <label htmlFor="task-difficulty">Difficulty</label>
          <select
            id="task-difficulty"
            value={difficulty}
            onChange={(event) => setDifficulty(event.target.value)}
          >
            <option value="Easy">Easy</option>
            <option value="Medium">Medium</option>
            <option value="Hard">Hard</option>
          </select>

          <label htmlFor="task-hours">Estimated Study Hours</label>
          <input
            id="task-hours"
            type="number"
            min={0.1}
            step="any"
            value={estimatedHours}
            onChange={(event) =>
              setEstimatedHours(event.target.value)
            }
            required
          />

          <button type="submit" disabled={isSaving || isGenerating}>
            {isSaving
              ? 'Saving...'
              : editingId !== null
                ? 'Save Changes'
                : 'Add Task'}
          </button>

          {editingId !== null && (
            <button
              type="button"
              disabled={isSaving || isGenerating}
              onClick={() => {
                resetTaskForm()
                setError('')
              }}
            >
              Cancel Editing
            </button>
          )}
        </form>

        {error && <p role="alert">{error}</p>}
      </section>

      <section>
        <h2>My Tasks ({tasks.length})</h2>

        {tasks.length === 0 ? (
          <p>No tasks yet. Add your first task above!</p>
        ) : (
          <ul>
            {tasks.map((task) => (
              <li key={task.id}>
                <strong>{task.title}</strong>
                <p>{task.course} - Due: {task.due_date}</p>
                <p>Priority: {task.priority}</p>
                <p>Difficulty: {task.difficulty}</p>
                <p>Estimated hours: {task.estimated_hours}</p>

                <button
                  type="button"
                  disabled={isSaving || isGenerating}
                  onClick={() => editTask(task)}
                >
                  Edit
                </button>

                <button
                  type="button"
                  disabled={isSaving || isGenerating}
                  onClick={() => void deleteTask(task.id)}
                >
                  Delete
                </button>
              </li>
            ))}
          </ul>
        )}
            </section>

      <AcademicCalendar tasks={tasks} />

      <section id="study-planner">
        <h2>AI Study Planner</h2>

        <p>
          Generate a personalized study schedule based on
          your tasks, deadlines, and available time.
        </p>

        <form onSubmit={generatePlan}>
          {periods.map((period, index) => (
            <fieldset key={index} disabled={isGenerating}>
              <legend>Availability period {index + 1}</legend>
              {(['date', 'start_time', 'end_time'] as const).map(field => (
                <div key={field}>
                  <label htmlFor={`period-${index}-${field}`}>
                    {field === 'date' ? 'Date' : field === 'start_time' ? 'Start time' : 'End time'}
                  </label>
                  <input
                    id={`period-${index}-${field}`}
                    type={field === 'date' ? 'date' : 'time'}
                    value={period[field]}
                    onChange={event => setPeriods(previous => previous.map((p, i) =>
                      i === index ? { ...p, [field]: event.target.value } : p
                    ))}
                    required
                  />
                </div>
              ))}
              <button type="button" disabled={periods.length === 1}
                onClick={() => setPeriods(previous => previous.filter((_, i) => i !== index))}>
                Remove period
              </button>
            </fieldset>
          ))}
          <button type="button" disabled={isGenerating}
            onClick={() => setPeriods(previous => [...previous, emptyPeriod()])}>
            Add availability period
          </button>

          <button
            type="submit"
            disabled={
              isGenerating || isSaving || loadingHistory || tasks.length === 0
            }
          >
            {isGenerating
              ? 'Generating Study Plan...'
              : 'Generate Study Plan'}
          </button>
        </form>

        {planError && <p role="alert">{planError}</p>}

        {studyPlan && (
          <div id="study-plan-result" aria-live="polite">
            <h3>Your Study Plan</h3>
            <p>Saved plan · {studyPlan.available_minutes} available minutes</p>

            <p>
              {studyPlan.source === 'ai'
                ? 'AI-generated task priorities'
                : 'AI unavailable. Using deadline-based scheduling.'}
            </p>

            <ul>
              {studyPlan.plan
                .split('\n')
                .filter((line) => line.trim())
                .map((line, index) => (
                  <li key={index}>
                    {line.replace(/^-\s*/, '')}
                  </li>
                ))}
            </ul>
          </div>
        )}
      </section>
      <section>
        <h2>Saved Study Plans ({savedPlans.length})</h2>
        {historyError && <p role="alert">{historyError}</p>}
        {loadingHistory ? <p>Loading saved plans...</p> : savedPlans.length === 0 ? (
          <p>No saved plans yet.</p>
        ) : (
          <ul>
            {savedPlans.map(plan => (
              <li key={plan.id}>
                <strong>{new Date(plan.created_at).toLocaleString()}</strong>
                <p>{plan.available_minutes} minutes · {plan.source === 'ai' ? 'AI-assisted' : 'Fallback'}</p>
                <button type="button" disabled={isGenerating} onClick={() => {
                  setStudyPlan(plan)
                  document.getElementById('study-planner')?.scrollIntoView({ behavior: 'smooth' })
                }}>View plan</button>
              </li>
            ))}
          </ul>
        )}
      </section>
    </main>
  )
}

export default App