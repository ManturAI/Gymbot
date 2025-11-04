import React from 'react'
import './App.css'
import { initWebApp } from './lib/telegram'
import AddWorkoutForm from './components/AddWorkoutForm'
import WorkoutsList from './components/WorkoutsList'
import StatsView from './components/StatsView'

function App() {
  const [view, setView] = React.useState('add')

  React.useEffect(() => {
    initWebApp()
  }, [])

  const botUsernameRaw = import.meta.env.VITE_BOT_USERNAME || 'GymDiaryBot'
  const botUsername = String(botUsernameRaw).replace(/^@+/, '')

  return (
    <div className={"container"}>
      <header className="header">
        <div className="header-row">
          <div className="title">
            <h1>Gym Diary</h1>
            <span className="badge">@{botUsername}</span>
          </div>
        </div>
        <div className="header-row" aria-hidden="true">
          <p className="subtitle">Дневник тренировок — быстро, красиво, в Telegram</p>
        </div>
        <nav className="nav" aria-label="Навигация по разделам">
          <button
            className={view==='add'? 'tab active':'tab'}
            onClick={() => setView('add')}
          >
            📝 Добавить
          </button>
          <button
            className={view==='workouts'? 'tab active':'tab'}
            onClick={() => setView('workouts')}
          >
            🏋️ Тренировки
          </button>
          <button
            className={view==='stats'? 'tab active':'tab'}
            onClick={() => setView('stats')}
          >
            📊 Статистика
          </button>
          <div className="spacer" />
        </nav>
      </header>

      <div className={'content center'}>
        {view === 'add' && <AddWorkoutForm />}
        {view === 'workouts' && <WorkoutsList />}
        {view === 'stats' && <StatsView />}
      </div>
    </div>
  )
}

export default App
