import Link from 'next/link'
import { createClient } from '@/lib/supabase-server'
import { liveHref } from '@/lib/session-href'
import { readTeamCount, readTeamInventory } from '@/actions/team-count'
import { PHASE_LABEL, type TeamCountState } from '@/lib/team-count-types'
import { buttonClass, Tag, tableWrapClass, thClass } from '@/components/ui'
import { Icon, type IconName } from '@/components/icons'
import { LocalTime } from '@/components/local-time'

// A navigation card: icon, name, one line of what it does, and a live figure.
function Sign({ href, icon, title, text, figure, unit }: {
  href: string; icon: IconName; title: string; text: string; figure?: number | null; unit?: string
}) {
  return <Link href={href} className="flex items-center gap-3.5 rounded-lg border border-line bg-surface p-3.5 text-ink no-underline shadow-[0_1px_2px_rgba(16,24,32,.05)] hover:border-line-2 hover:bg-ground focus-visible:outline-3 focus-visible:outline-offset-2 focus-visible:outline-info">
    <span className="flex size-11 shrink-0 items-center justify-center rounded-md bg-brand/10 text-brand"><Icon name={icon} size={22} /></span>
    <span className="flex min-w-0 flex-grow flex-col gap-0.5">
      <span className="text-[17px] leading-tight font-semibold">{title}</span>
      <span className="text-sm text-ink-2">{text}</span>
    </span>
    {figure !== undefined && <span className="flex flex-col items-end">
      <span className="text-2xl leading-none font-semibold tabular-nums">{figure ?? '—'}</span>
      <span className="text-xs text-ink-2">{unit}</span>
    </span>}
  </Link>
}

const PHASE_TONE: Record<string, 'ok' | 'diff' | 'info' | 'brand' | 'neutral'> = {
  setup: 'neutral', counting: 'info', reconciling: 'diff', admin_review: 'brand', signing: 'brand', closed: 'ok',
}

// Per team: products counted by anyone, and of those counted by every counter, how many match.
// Same reads as the live count screen (read_team_count), so the Home shows nothing new.
function teamTally(state: TeamCountState) {
  const counters = state.members.filter(m => m.role === 'counter' && !m.departed)
  const byProduct = new Map<string, Map<string, string>>()
  for (const r of state.records) {
    if (!byProduct.has(r.brandCode)) byProduct.set(r.brandCode, new Map())
    byProduct.get(r.brandCode)!.set(r.membershipId, r.quantity)
  }
  let equal = 0, different = 0
  for (const q of byProduct.values()) {
    if (!counters.every(c => q.has(c.id))) continue
    if (new Set(counters.map(c => q.get(c.id))).size === 1) equal++; else different++
  }
  return { counters: counters.length, counted: byProduct.size, equal, different }
}

export default async function AdminPage() {
  const supabase = await createClient()
  const [open, closed, solo, items, warehouses] = await Promise.all([
    supabase.from('count_sessions').select('id, created_at, title, warehouses(name), teams(id, team_flows(team_id))')
      .neq('status', 'fechada').order('created_at', { ascending: false }),
    supabase.from('count_sessions').select('id', { count: 'exact', head: true }).eq('status', 'fechada'),
    supabase.from('solo_sessions').select('id', { count: 'exact', head: true }).eq('status', 'open'),
    supabase.from('inventory_items').select('brand_code', { count: 'exact', head: true }),
    supabase.from('warehouses').select('id', { count: 'exact', head: true }),
  ])
  const sessions = open.data ?? []
  const live = sessions[0]
  const liveTeams = live?.teams.length ?? 0
  const audit = process.env.TEAM_SETUP_ENABLED === 'true'
  // Teams of the live session, read like the live count screen; a closed team has no live read.
  const liveTeamIds = audit && live ? live.teams.filter(t => t.team_flows).map(t => t.id) : []
  const teamStates = await Promise.all(liveTeamIds.map(readTeamCount))
  let total = 0
  for (const id of liveTeamIds) { const inv = await readTeamInventory(id); if (inv) { total = inv.length; break } }
  const teams = teamStates.filter((t): t is TeamCountState => !!t).map(t => ({ state: t, ...teamTally(t) }))
  const sum = teams.reduce((a, t) => ({ counted: a.counted + t.counted, equal: a.equal + t.equal, different: a.different + t.different }), { counted: 0, equal: 0, different: 0 })
  const goal = total * teams.length
  const pct = (n: number) => goal ? Math.min(100, Math.round(n / goal * 100)) : 0

  return <div className="flex flex-col gap-7">
    <h1 className="m-0 text-2xl leading-tight font-semibold">Home</h1>

    {live ? <section aria-label="Count in progress" className="overflow-hidden rounded-lg border border-line bg-surface shadow-[0_1px_2px_rgba(16,24,32,.05)]">
      <div className="flex flex-wrap items-center gap-x-7 gap-y-4 p-5">
        <div className="flex min-w-64 flex-grow flex-col gap-1">
          <span className="flex w-fit items-center gap-2 rounded-full bg-ok/10 px-2.5 py-0.5 text-[13px] font-semibold text-ok"><span className="cs-live size-2 rounded-full bg-ok" />Count in progress</span>
          <strong className="mt-1 text-xl leading-tight font-semibold">
            {/* many-to-one: one warehouse object, typed as array by the client */}
            {live.title ?? (live.warehouses as unknown as { name: string } | null)?.name ?? 'Session'}, started <LocalTime iso={live.created_at} />
          </strong>
          {sessions.length > 1 && <span className="text-[15px] text-ink-2">{sessions.length - 1} more session{sessions.length > 2 ? 's' : ''} in progress.</span>}
        </div>
        {goal > 0 && <div className="flex w-full max-w-80 flex-col gap-1.5" aria-label="Session progress">
          <div className="flex justify-between text-[13px] text-ink-2"><span>{sum.counted} of {goal} products counted</span><b className="tabular-nums">{pct(sum.counted)}%</b></div>
          <div className="flex h-2 overflow-hidden rounded-full bg-ground-2">
            <span className="bg-ok" style={{ width: pct(sum.equal) + '%' }} />
            <span className="bg-diff" style={{ width: pct(sum.different) + '%' }} />
            <span className="bg-line-2" style={{ width: Math.max(0, pct(sum.counted) - pct(sum.equal) - pct(sum.different)) + '%' }} />
          </div>
          <div className="flex gap-4 text-[13px] text-ink-2">
            <span className="flex items-center gap-1.5"><span className="size-2 rounded-full bg-ok" />{sum.equal} equal</span>
            <span className="flex items-center gap-1.5"><span className="size-2 rounded-full bg-diff" />{sum.different} different</span>
          </div>
        </div>}
        <div className="flex flex-col">
          <span className="text-2xl leading-none font-semibold tabular-nums">{liveTeams}</span>
          <span className="text-[13px] text-ink-2">team{liveTeams === 1 ? '' : 's'}</span>
        </div>
        <Link href={liveHref(live.id, live.teams)} className={buttonClass('primary', 'md') + ' no-underline'}><Icon name="live" size={20} />Open live count</Link>
      </div>
    </section> : <section aria-label="No count in progress" className="flex flex-wrap items-center gap-4 rounded-lg border border-line bg-surface p-5 shadow-[0_1px_2px_rgba(16,24,32,.05)]">
      <span className="flex-grow text-[15px] text-ink-2">No team count in progress.</span>
      <Link href="/admin/sessao" className={buttonClass('primary', 'md') + ' no-underline'}><Icon name="newSession" size={20} />New session</Link>
    </section>}

    {teams.length > 0 && <section aria-label="Teams in this session" className="flex flex-col gap-3">
      <h2 className="m-0 text-base font-semibold text-ink-2">Teams in this session</h2>
      <div className={tableWrapClass}>
        <table className="w-full border-collapse text-[15px]">
          <thead><tr className="border-b border-line bg-ground text-ink-2">
            <th className={thClass}>Team</th><th className={thClass}>Counters</th><th className={thClass}>Phase</th>
            <th className={thClass + ' text-right'}>Counted</th><th className={thClass + ' text-right'}>Different</th>
          </tr></thead>
          <tbody>{teams.map(({ state, counters, counted, different }) => <tr key={state.teamId} className="border-b border-line last:border-0">
            <td className="px-3 py-2.5 font-semibold"><Link href={'/team/' + state.teamId} className="text-ink">{state.teamName}</Link></td>
            <td className="px-3 py-2.5 tabular-nums">{counters}</td>
            <td className="px-3 py-2.5"><Tag tone={PHASE_TONE[state.phase] ?? 'neutral'}>{PHASE_LABEL[state.phase] ?? state.phase}</Tag></td>
            <td className="px-3 py-2.5 text-right tabular-nums">{counted}{total ? ' / ' + total : ''}</td>
            <td className={'px-3 py-2.5 text-right tabular-nums ' + (different ? 'font-semibold text-diff' : 'text-ink-3')}>{different}</td>
          </tr>)}</tbody>
        </table>
      </div>
    </section>}

    <div className="grid gap-7 md:grid-cols-2">
      <section className="flex flex-col gap-3">
        <h2 className="m-0 text-base font-semibold text-ink-2">Counting</h2>
        <Sign href="/admin/sessao" icon="newSession" title="New session" text="Team count or solo count" />
        <Sign href="/admin/sessoes" icon="live" title="Sessions" text="Follow, close or delete sessions" figure={open.error ? null : sessions.length} unit="in progress" />
        <Sign href={live ? `/admin/sessao/${live.id}/equipes` : '/admin/sessao'} icon="teams" title="Teams" text="Counters, PIN cards, rename" figure={live ? liveTeams : undefined} unit="this session" />
        <Sign href="/admin/solo" icon="solo" title="Solo count" text="Counts by one person" figure={solo.count} unit="open" />
      </section>
      <section className="flex flex-col gap-3">
        <h2 className="m-0 text-base font-semibold text-ink-2">Inventory</h2>
        <Sign href="/admin/inventario" icon="inventory" title="Products" text="Search, edit BINs, activate or deactivate"
          figure={items.count} unit={warehouses.count == null ? 'items' : `items in ${warehouses.count} warehouse${warehouses.count === 1 ? '' : 's'}`} />
        <Sign href="/admin/upload" icon="spreadsheet" title="Import spreadsheet" text="Check an .xlsx, then confirm the import" />
        {audit && <Sign href="/admin/audit" icon="audit" title="Audit Count" text="Final Excel and audit report per session" figure={closed.count} unit="closed sessions" />}
      </section>
    </div>
  </div>
}
