import React from 'react'
import { sendData, initWebApp } from '../lib/telegram'
import Card from './ui/Card'
import FormRow from './ui/FormRow'
import Button from './ui/Button'

export default function AddWorkoutForm() {
  const [exercise, setExercise] = React.useState('Жим лежа')
  const [sets, setSets] = React.useState(3)
  const [reps, setReps] = React.useState(10)
  const [weight, setWeight] = React.useState(80)
  const [errors, setErrors] = React.useState({ exercise: '', weight: '', sets: '', reps: '' })

  React.useEffect(() => {
    initWebApp()
  }, [])

  const validate = () => {
    const next = { exercise: '', weight: '', sets: '', reps: '' }
    const trimmed = (exercise || '').trim()
    if (!trimmed || trimmed.length < 2) {
      next.exercise = 'Укажите название упражнения (не короче 2 символов)'
    }
    if (!(Number(weight) > 0)) {
      next.weight = 'Вес должен быть больше 0'
    }
    if (!(Number(sets) >= 1)) {
      next.sets = 'Подходы должны быть не меньше 1'
    }
    if (!(Number(reps) >= 1)) {
      next.reps = 'Повторения должны быть не меньше 1'
    }
    setErrors(next)
    return !next.exercise && !next.weight && !next.sets && !next.reps
  }

  const onSubmit = (e) => {
    e.preventDefault()
    const okLocal = validate()
    if (!okLocal) return
    const ok = sendData({
      action: 'add_workout',
      exercise,
      sets,
      reps,
      weight,
    })
    if (ok) {
      alert('✅ Отправлено в бота. Ответ смотри в чате Telegram.')
    }
  }

  return (
    <Card title="Добавить тренировку">
      <form className="form" onSubmit={onSubmit}>
        <FormRow>
          <label htmlFor="exercise">🏷️ Упражнение</label>
          <input
            id="exercise"
            name="exercise"
            type="text"
            placeholder="Например: Жим лежа"
            value={exercise}
            onChange={(e) => { setExercise(e.target.value); if (errors.exercise) setErrors({ ...errors, exercise: '' }) }}
            onBlur={() => { if (!exercise.trim() || exercise.trim().length < 2) setErrors({ ...errors, exercise: 'Укажите название упражнения (не короче 2 символов)' }) }}
            required
            autoFocus
            autoComplete="off"
            aria-invalid={Boolean(errors.exercise)}
            aria-describedby="exercise-error"
            className={errors.exercise ? 'invalid' : ''}
          />
          {errors.exercise && <div id="exercise-error" className="error-msg">{errors.exercise}</div>}
          {!errors.exercise && <div className="helper mini">Ввод: {String(exercise || '').length} символов</div>}
        </FormRow>

        <FormRow>
          <label htmlFor="weight">🏋️ Вес (кг)</label>
          <input
            id="weight"
            name="weight"
            type="number"
            inputMode="decimal"
            min="0"
            step="1"
            placeholder="Например: 80"
            value={weight}
            onChange={(e) => { setWeight(parseInt(e.target.value || '0')); if (errors.weight) setErrors({ ...errors, weight: '' }) }}
            onBlur={() => { if (!(Number(weight) > 0)) setErrors({ ...errors, weight: 'Вес должен быть больше 0' }) }}
            required
            autoComplete="off"
            aria-invalid={Boolean(errors.weight)}
            aria-describedby="weight-error"
            className={errors.weight ? 'invalid' : ''}
          />
          {errors.weight && <div id="weight-error" className="error-msg">{errors.weight}</div>}
          {!errors.weight && <div className="helper mini">Указывайте рабочий вес одного подхода</div>}
        </FormRow>

        <FormRow>
          <label htmlFor="sets">📦 Подходы</label>
          <input
            id="sets"
            name="sets"
            type="number"
            inputMode="numeric"
            min="1"
            step="1"
            placeholder="Например: 3"
            value={sets}
            onChange={(e) => { setSets(parseInt(e.target.value || '0')); if (errors.sets) setErrors({ ...errors, sets: '' }) }}
            onBlur={() => { if (!(Number(sets) >= 1)) setErrors({ ...errors, sets: 'Подходы должны быть не меньше 1' }) }}
            required
            autoComplete="off"
            aria-invalid={Boolean(errors.sets)}
            aria-describedby="sets-error"
            className={errors.sets ? 'invalid' : ''}
          />
          {errors.sets && <div id="sets-error" className="error-msg">{errors.sets}</div>}
        </FormRow>

        <FormRow>
          <label htmlFor="reps">🔁 Повторения</label>
          <input
            id="reps"
            name="reps"
            type="number"
            inputMode="numeric"
            min="1"
            step="1"
            placeholder="Например: 10"
            value={reps}
            onChange={(e) => { setReps(parseInt(e.target.value || '0')); if (errors.reps) setErrors({ ...errors, reps: '' }) }}
            onBlur={() => { if (!(Number(reps) >= 1)) setErrors({ ...errors, reps: 'Повторения должны быть не меньше 1' }) }}
            required
            autoComplete="off"
            aria-invalid={Boolean(errors.reps)}
            aria-describedby="reps-error"
            className={errors.reps ? 'invalid' : ''}
          />
          {errors.reps && <div id="reps-error" className="error-msg">{errors.reps}</div>}
        </FormRow>

        <Button type="submit">📤 Отправить в бота</Button>
      </form>
    </Card>
  )
}