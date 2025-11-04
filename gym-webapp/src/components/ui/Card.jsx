import React from 'react'

export default function Card({ title, desc, children, className = '' }) {
  const cls = ['card', className].filter(Boolean).join(' ')
  return (
    <div className={cls}>
      {title && <h2>{title}</h2>}
      {desc && <p className="desc">{desc}</p>}
      {children}
    </div>
  )
}