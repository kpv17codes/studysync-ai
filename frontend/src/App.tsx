import { useEffect, useState } from 'react'
import './App.css'

type Task = {
  id: number
  title: string
  course: string
  due_date: string
}

const API_URL = 'http://localhost:8000'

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
  const [error, setError] = useState('')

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

        if (response.status === 401) {
          setToken('')
          setTasks([])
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

    void loadTasks()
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

  function logout() {
    setToken('')
    setTasks([])
    setEmail('')
    setPassword('')
    setTitle('')
    setCourse('')
    setDueDate('')
    setError('')
    setMessage('')
  }

  async function addTask(event: React.FormEvent<HTMLFormElement>) {
    event.preventDefault()
    setError('')

    if (!title.trim() || !course.trim() || !dueDate) {
      setError('Please complete all fields.')
      return
    }

    try {
      const response = await fetch(`${API_URL}/tasks/`, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
          Authorization: `Bearer ${token}`,
        },
        body: JSON.stringify({
          title: title.trim(),
          course: course.trim(),
          due_date: dueDate,
        }),
      })

      if (response.status === 401) {
        logout()
        setError('Session expired. Please log in again.')
        return
      }

      if (!response.ok) throw new Error('Could not save task')

      const newTask: Task = await response.json()
      setTasks((previous) => [...previous, newTask])
      setTitle('')
      setCourse('')
      setDueDate('')
    } catch {
      setError('Unable to save task. Please try again.')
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
        <h2>Add a Task</h2>

        <form onSubmit={addTask}>
          <label htmlFor="task-title">Task Title</label>
          <input
            id="task-title"
            value={title}
            onChange={(event) => setTitle(event.target.value)}
            placeholder="e.g. Finish networking assignment"
            required
          />

          <label htmlFor="task-course">Course</label>
          <input
            id="task-course"
            value={course}
            onChange={(event) => setCourse(event.target.value)}
            placeholder="e.g. COMP 343"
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

          <button type="submit">Add Task</button>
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
              </li>
            ))}
          </ul>
        )}
      </section>
    </main>
  )
}

export default App