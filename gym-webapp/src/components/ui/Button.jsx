import React from 'react'

export default function Button({ children, className = '', type = 'button', disabled = false, onClick, ...props }) {
  const cls = ['send-btn', className].filter(Boolean).join(' ')
  return (
    <button type={type} className={cls} disabled={disabled} onClick={onClick} {...props}>
      {children}
    </button>
  )
}