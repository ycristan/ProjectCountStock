'use client'

import { useRef, useState } from 'react'
import { cancelTeamSigning, confirmTeamClose, formalizeCounterAbsence, recordIndependentAbsence, signWithPin, witnessIndependentAbsence } from '@/actions/team-signing'
import type { TeamSigning } from '@/lib/team-count-types'
import { Button, Label } from '@/components/ui'
import { Modal, useConfirm } from '@/components/confirm'

type Run = (action: () => Promise<{ error?: string }>, done: string) => void
type Form = { membershipId: string; mode: 'sign' | 'absent' | 'witness' }

// R11 (revised 2026-11-02): each person signs on their own device with their personal PIN;
// a device shows the signing button only for whoever is signed in there. The others show
// "Waiting signature...". Absent is for the Independent (counters) and the admin (the
// Independent). The server refuses a PIN used from someone else's session; the database
// enforces the order: counters first, the Independent last.
export function SigningPanel({ teamId, signing, isAdmin, viewer, pending, run }: {
  teamId: string; signing: TeamSigning; isAdmin: boolean; viewer: { membershipId: string | null; role: string }
  pending: boolean; run: Run
}) {
  const [form, setForm] = useState<Form | null>(null)
  const [confirm, confirmDialog] = useConfirm()
  const [pin, setPin] = useState('')
  const [reason, setReason] = useState('')
  const [error, setError] = useState('')
  // A retry of the same confirmation reuses its command; the database returns the original receipt.
  const commands = useRef(new Map<string, string>())
  const command = (key: string) => {
    const full = signing.versionId + ':' + key
    if (!commands.current.has(full)) commands.current.set(full, crypto.randomUUID())
    return commands.current.get(full)!
  }
  const independent = signing.participants.find(p => p.role === 'independent')!
  const presentCounters = signing.participants.filter(p => p.role === 'counter' && !p.departed)
  // Only a present counter, on their own device, can witness the Independent's absence.
  const witnessSelf = viewer.role === 'counter' && presentCounters.some(w => w.membershipId === viewer.membershipId)
    ? viewer.membershipId : null
  const ordered = [...signing.participants].sort((a, b) =>
    Number(a.role === 'independent') - Number(b.role === 'independent') || a.order - b.order)
  const countersDone = signing.participants.every(p => p.role === 'independent' || p.confirmation)
  const complete = countersDone && !!independent.confirmation
    && (independent.confirmation.kind === 'pin' || independent.confirmation.witnessed)
  // Yuri, 18/12: when it is this person's turn, the signing pop-up opens by itself, wherever the
  // screen is scrolled. Cancel (or a signature) closes it for good; the button below reopens it.
  const me = signing.participants.find(p => p.membershipId === viewer.membershipId)
  const myTurn = !!me && !me.confirmation && !me.departed && (me.role !== 'independent' || countersDone)
  const turnKey = signing.versionId + ':' + me?.membershipId
  const [declined, setDeclined] = useState<string | null>(null)
  const shown: Form | null = form ?? (myTurn && declined !== turnKey ? { membershipId: me.membershipId, mode: 'sign' } : null)
  const open = (next: Form | null) => {
    if (!next && shown?.mode === 'sign') setDeclined(turnKey)
    setForm(next); setPin(''); setReason(''); setError('')
  }
  const done = (action: () => Promise<{ error?: string }>, message: string) =>
    run(async () => { const result = await action(); if (result.error) setError(result.error); else open(null); return result }, message)
  const pinInput = (label: string) => <label className="flex flex-col gap-1.5"><Label>{label}</Label>
    <input type="password" inputMode="numeric" autoComplete="off" maxLength={4} value={pin}
      onChange={e => setPin(e.target.value.replace(/\D/g, ''))}
      className="w-full rounded-lg border border-line-2 bg-surface py-2.5 text-center font-mono text-[28px] font-semibold tracking-[0.5em] outline-none focus:outline-3 focus:outline-info" />
  </label>
  const reasonInput = <label className="flex flex-col gap-1.5"><Label>Reason</Label>
    <input value={reason} onChange={e => setReason(e.target.value)}
      className="w-full rounded-lg border border-line-2 bg-surface px-3 py-2.5 text-[17px] outline-none focus:outline-3 focus:outline-info" />
  </label>

  return <div className="flex flex-col gap-3" data-signing={signing.versionId}>
    {confirmDialog}
    <h2 className="m-0 text-lg font-semibold">Sign the result</h2>
    <p className="m-0 text-[15px] leading-snug text-ink-2">{signing.frozen
      ? 'Result frozen: a confirmation was received. Only the remaining confirmations can be completed.'
      : 'Each person signs on their own device with their personal PIN.'} Counters sign first, the Independent last;
      then the admin closes the team.</p>
    {ordered.map(p => {
      const c = p.confirmation
      const mine = p.membershipId === viewer.membershipId
      // Absent: the Independent marks a counter; only the admin marks the Independent.
      const canMarkAbsent = p.role === 'counter' ? viewer.role === 'independent' : isAdmin
      const status = !c ? (mine ? 'Pending' : 'Waiting signature...') : c.kind === 'pin' ? 'Signed by PIN'
        : p.role === 'independent' && !c.witnessed ? 'Absent: ' + c.reason + ' — waiting for a witness' : 'Absent: ' + c.reason
      const active = shown?.membershipId === p.membershipId ? shown.mode : null
      const reasonKey = reason.trim()
      const waiting = p.role === 'independent' && !countersDone
      const signed = c && (c.kind === 'pin' || p.role === 'counter' || c.witnessed)
      return <div key={p.membershipId} data-participant={p.name} data-status={status}
        className={'flex flex-col gap-3 rounded-md p-3 ' + (active ? 'border border-line-2 bg-surface'
          : waiting && !c ? 'border border-dashed border-line-2 bg-ground-2' : 'border border-line bg-surface')}>
        <div className="flex items-center gap-3">
          <span aria-hidden="true" className={'flex size-8 shrink-0 items-center justify-center rounded-full font-display font-semibold '
            + (signed ? 'bg-ok text-white' : c ? 'bg-info text-white' : waiting ? 'border border-line-2 bg-surface text-ink-2' : 'bg-brand text-white')}>
            {signed ? <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="3"><path d="M5 12l5 5 9-10" /></svg>
              : p.role === 'independent' ? 'I' : p.order}
          </span>
          <span className="flex min-w-0 flex-col">
            <span className="text-[15px] font-semibold">{p.role === 'independent' ? 'Independent' : 'Counter ' + p.order} — {p.name}</span>
            <span className="text-[13px] text-ink-2">{status}</span>
          </span>
        </div>
        {!c && waiting && <p className="m-0 text-sm text-ink-2">Signs after every counter.</p>}
        {!c && !active && !waiting && <div className="flex flex-wrap gap-2">
          {mine && !p.departed && <Button variant="primary" size="md" disabled={pending}
            onClick={() => open({ membershipId: p.membershipId, mode: 'sign' })}>SIGN WITH PERSONAL PIN CODE</Button>}
          {canMarkAbsent && <Button variant="danger" size="sm" disabled={pending}
            onClick={() => open({ membershipId: p.membershipId, mode: 'absent' })}>Absent</Button>}
        </div>}
        {c && p.role === 'independent' && c.kind === 'absence' && !c.witnessed && !active && <div className="flex flex-wrap gap-2">
          {witnessSelf && <Button variant="quiet" size="sm" disabled={pending}
            onClick={() => open({ membershipId: p.membershipId, mode: 'witness' })}>Witness by counter PIN</Button>}
          {isAdmin && <Button variant="quiet" size="sm" disabled={pending} onClick={async () => {
            if (await confirm({ title: 'Witness the absence?', text: 'Confirm as witness that the Independent is absent?', confirm: 'Confirm as witness' }))
              done(() => witnessIndependentAbsence(teamId, signing.versionId, command('witness:admin'), null), 'Absence witnessed.')
          }}>Witness as admin</Button>}
        </div>}
        {active && <Modal title={(active === 'sign' ? 'Sign: ' : active === 'absent' ? 'Absent: ' : 'Witness absence: ') + p.name}
          onClose={() => { if (!pending) open(null) }}>
        {active === 'sign' && <div className="flex flex-col gap-2">
          {pinInput('Your personal PIN')}
          <Button variant="primary" size="md" disabled={pending || pin.length !== 4}
            onClick={() => done(() => signWithPin(teamId, p.membershipId, pin, signing.versionId, command('sign:' + p.membershipId)),
              'Signed: ' + p.name + '.')}>Confirm signature</Button>
          <Button variant="outline" size="md" onClick={() => open(null)}>Cancel</Button>
        </div>}
        {active === 'absent' && <div className="flex flex-col gap-2">
          {reasonInput}
          {p.role === 'counter' && pinInput('Your personal PIN')}
          <Button variant="primary" size="md" disabled={pending || !reasonKey || (p.role === 'counter' && pin.length !== 4)}
            onClick={() => done(() => p.role === 'counter'
              ? formalizeCounterAbsence(teamId, p.membershipId, reasonKey, independent.membershipId, pin, signing.versionId,
                command('absent:' + p.membershipId + ':' + reasonKey))
              : recordIndependentAbsence(teamId, reasonKey, signing.versionId, command('absent:independent:' + reasonKey)),
              'Absence recorded: ' + p.name + '.')}>Record absence</Button>
          <Button variant="outline" size="md" onClick={() => open(null)}>Cancel</Button>
        </div>}
        {active === 'witness' && <div className="flex flex-col gap-2">
          {pinInput('Your personal PIN')}
          <Button variant="primary" size="md" disabled={pending || pin.length !== 4 || !witnessSelf}
            onClick={() => done(() => witnessIndependentAbsence(teamId, signing.versionId, command('witness:' + witnessSelf),
              { membershipId: witnessSelf!, pin }), 'Absence witnessed.')}>Confirm as witness</Button>
          <Button variant="outline" size="md" onClick={() => open(null)}>Cancel</Button>
        </div>}
        {error && <p role="alert" className="m-0 mt-2 rounded-md bg-alert px-3 py-2 text-sm font-medium text-white">{error}</p>}
        </Modal>}
      </div>
    })}
    {complete && !isAdmin && <p role="status" className="m-0 rounded-xl bg-ok p-4 text-[17px] font-medium text-white">All signatures received. Waiting for the admin to close the team.</p>}
    {complete && isAdmin && <Button variant="primary" size="lg" full disabled={pending}
      onClick={async () => {
        if (await confirm({ title: 'Close this team?', text: 'Its results become permanent and every team login stops working.', confirm: 'Close team' }))
          run(() => confirmTeamClose(teamId, signing.versionId, command('close')), 'Team closed.')
      }}>Confirm and close team</Button>}
    {isAdmin && !signing.frozen && <Button variant="outline" size="md" full disabled={pending}
      onClick={async () => {
        if (await confirm({ title: 'Cancel signature collection?', text: 'The result goes back to admin review.', confirm: 'Cancel collection', tone: 'alert' }))
          run(() => cancelTeamSigning(teamId, signing.versionId, command('cancel')), 'Signature collection cancelled.')
      }}>Cancel signature collection</Button>}
  </div>
}
