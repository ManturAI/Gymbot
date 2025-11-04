import React from 'react'
import { sendData, initWebApp } from '../lib/telegram'
import Card from './ui/Card'
import Button from './ui/Button'

export default function WorkoutsList() {
  React.useEffect(() => {
    initWebApp()
  }, [])

  const requestWorkouts = () => {
    const ok = sendData({ action: 'get_workouts' })
    if (ok) {
      alert('📊 Запрос отправлен. Список придет в чат Telegram.')
    }
  }

  return (
    <Card title="Мои тренировки" desc="Список придёт в чат с ботом. Откройте диалог для просмотра.">
      <div className="empty" role="status" aria-live="polite">
        <span className="icon">📭</span>
        <div>
          <div className="mini">Пока нет локальных данных</div>
          <div className="mini">Нажмите «Запросить тренировки» — бот отправит список.</div>
        </div>
      </div>
      <Button onClick={requestWorkouts} type="button">📬 Запросить тренировки</Button>
    </Card>
  )
}