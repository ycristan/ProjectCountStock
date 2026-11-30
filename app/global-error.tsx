'use client'

import { useEffect } from 'react'
import * as Sentry from '@sentry/nextjs'

type GlobalErrorProps = {
  error: Error & { digest?: string }
  reset: () => void
}

export default function GlobalError({ error, reset }: GlobalErrorProps) {
  useEffect(() => {
    Sentry.captureException(error)
  }, [error])

  return (
    <html lang="en-GB">
      <body
        style={{
          margin: 0,
          fontFamily: 'Arial, sans-serif',
          background: '#F1F3F3',
        }}
      >
        <main
          style={{
            display: 'grid',
            minHeight: '100vh',
            placeItems: 'center',
            padding: '24px',
          }}
        >
          <section
            style={{
              width: 'min(100%, 480px)',
              border: '1px solid #D9D9D9',
              borderRadius: '12px',
              padding: '32px',
              background: '#ffffff',
              textAlign: 'center',
            }}
          >
            <h1 style={{ margin: 0, color: '#353535', fontSize: '24px' }}>
              An unexpected problem occurred
            </h1>
            <p style={{ color: '#4D4D4D', lineHeight: 1.5 }}>
              The problem has been recorded for review. You can try again.
            </p>
            <button
              type="button"
              onClick={reset}
              style={{
                border: 0,
                borderRadius: '8px',
                padding: '10px 16px',
                background: '#353535',
                color: '#ffffff',
                cursor: 'pointer',
                fontWeight: 600,
              }}
            >
              Try again
            </button>
          </section>
        </main>
      </body>
    </html>
  )
}
