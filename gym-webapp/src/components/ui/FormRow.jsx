import React from 'react'

export default function FormRow({ children, className = '' }) {
  const cls = ['form-row', className].filter(Boolean).join(' ')
  return <div className={cls}>{children}</div>
}