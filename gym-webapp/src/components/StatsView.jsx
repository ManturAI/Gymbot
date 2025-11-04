import React from 'react'
import { sendData, initWebApp } from '../lib/telegram'
import Card from './ui/Card'
import Button from './ui/Button'

export default function StatsView() {
  React.useEffect(() => {
    initWebApp()
  }, [])

  const requestStats = () => {
    const ok = sendData({ action: 'get_stats' })
    if (ok) {
      alert('📈 Запрос отправлен. Статистика придет в чат Telegram.')
    }
  }

  return (
    <Card title="Статистика" desc="Итоги за период придут сообщением от бота в Telegram.">
      <div className="empty" role="status" aria-live="polite">
        <span className="icon">🫙</span>
        <div>
          <div className="mini">Пока нет локальных данных</div>
          <div className="mini">Нажмите «Запросить статистику» — бот пришлёт итоги.</div>
        </div>
      </div>
      <Button onClick={requestStats} type="button">📈 Запросить статистику</Button>
    </Card>
  )
}