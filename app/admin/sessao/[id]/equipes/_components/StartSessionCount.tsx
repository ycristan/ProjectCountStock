'use client'

import { useState, useTransition } from 'react'
import { useRouter } from 'next/navigation'
import { Button } from '@/components/ui'
import { useConfirm } from '@/components/confirm'
import { startSessionCount } from '@/actions/team-session'

// One button for the whole session (Yuri, 02/11). Teams added later still start one by one.
// It stays mounted after the start so the result notice is not lost when the button goes away.
export function StartSessionCount({ sessionId, waiting }: { sessionId: string; waiting: number }) {
  const [notice, setNotice] = useState('')
  const [pending, startTransition] = useTransition()
  const [confirm, confirmDialog] = useConfirm()
  const router = useRouter()
  if (!waiting && !notice) return null
  return <div className="mt-4 flex flex-col gap-2">
    {confirmDialog}
    {waiting > 0 && <Button variant="primary" size="lg" full disabled={pending} onClick={async () => {
      if (!(await confirm({ title: 'Start session count?', confirm: 'Start count',
        text: 'Counting starts now for ' + waiting + (waiting === 1 ? ' team' : ' teams') + '. Counters can enter counts straight away.' }))) return
      startTransition(async () => {
        const result = await startSessionCount(sessionId)
        setNotice('error' in result ? result.error ?? '' : result.started === 0 ? 'Counting had already started.'
          : 'Counting started for ' + result.started + (result.started === 1 ? ' team.' : ' teams.'))
        router.refresh()
      })
    }}>{pending ? 'Starting...' : 'Start session count'}</Button>}
    {notice && <p role="status" className="m-0 rounded-md border border-line-2 bg-surface px-3 py-2 text-[15px] font-medium">{notice}</p>}
  </div>
}
