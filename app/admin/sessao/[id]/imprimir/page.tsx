import { listarEquipes } from '@/actions/sessao'
import { readTeamSetup } from '@/actions/team-setup'
import { readAuditorAccess } from '@/actions/auditor'
import { headers } from 'next/headers'
import qrcode from 'qrcode'
import Link from 'next/link'
import { buttonClass, segmentClass, segmentGroupClass } from '@/components/ui'
import { PrintButton } from './_components/PrintButton'

// Labels shrink long text instead of cutting it: two teams that differ only at the end must stay distinguishable.
const fit = (text: string, steps: [number, number][], smallest: number) => (steps.find(([chars]) => text.length <= chars)?.[1] ?? smallest) + 'pt'

type Card = { key: string; team: string; role: string; name: string; team_pin: string; user_pin: string }

const ROLE_LABEL: Record<string, string> = {
  contador_1: 'Counter 1',
  contador_2: 'Counter 2',
  independente: 'Independent',
}

export default async function ImprimirPage({
  params,
  searchParams,
}: {
  params: Promise<{ id: string }>
  searchParams: Promise<{ only?: string; format?: string }>
}) {
  const { id } = await params
  const query = await searchParams
  // ?only=auditor prints just the Auditor card (one per session, no card per team).
  const onlyAuditor = query.only === 'auditor'
  // Default: one card per 101 × 51 mm label (Zebra ZD420, Yuri 16/12). ?format=a4 keeps the A4 sheet as a fallback.
  const a4 = query.format === 'a4'
  const formatHref = (f: 'label' | 'a4') => `/admin/sessao/${id}/imprimir?` +
    new URLSearchParams({ ...(onlyAuditor ? { only: 'auditor' } : {}), ...(f === 'a4' ? { format: 'a4' } : {}) })
  const auditorAccess = await readAuditorAccess(id)
  const auditor = auditorAccess && !auditorAccess.revoked ? auditorAccess : null
  // New-flow sessions keep their credentials in the setup job; legacy ones in counter_accounts.
  const setup = process.env.TEAM_SETUP_ENABLED === 'true' ? await readTeamSetup(id) : null
  const contadores: Card[] = setup?.credenciais
    ? setup.credenciais.map(c => ({ key: c.team + ':' + c.role, team: c.team, role: c.role, name: c.name,
      team_pin: c.team_pin, user_pin: c.user_pin }))
    : (await listarEquipes(id)).map(c => ({ key: c.auth_user_id, team: c.team_name, role: ROLE_LABEL[c.role] ?? c.role,
      name: c.full_name, team_pin: c.team_pin, user_pin: c.user_pin }))

  const h = await headers()
  const host = h.get('host') ?? 'localhost:3000'
  const isLocal = host.startsWith('localhost') || host.startsWith('127.')
  const appUrl = `${isLocal ? 'http' : 'https'}://${host}`

  const qrRaw = await qrcode.toString(appUrl, { type: 'svg', margin: 1, width: 128 })
  // strip XML declaration so SVG embeds cleanly inline
  const qrSvg = qrRaw.replace(/^<\?xml[^>]*\?>\s*/, '')

  const teamMap = new Map<string, Card[]>()
  for (const c of contadores) {
    if (!teamMap.has(c.team)) teamMap.set(c.team, [])
    teamMap.get(c.team)!.push(c)
  }
  // Counters in order, Independent last.
  const teams = (onlyAuditor ? [] : [...teamMap.values()].sort((a, b) => a[0].team.localeCompare(b[0].team)))
    .map(grupo => [...grupo].sort((a, b) =>
      Number(a.role === 'Independent') - Number(b.role === 'Independent') || a.role.localeCompare(b.role, undefined, { numeric: true })))
  // Every label names its team: loose labels must never get mixed between teams.
  const labels: Card[] = [...teams.flat(), ...(auditor ? [{ key: 'auditor', team: 'Auditor', role: 'Auditor',
    name: 'Live count only (read-only)', team_pin: auditor.team_code, user_pin: auditor.pin }] : [])]

  return (
    <>
      <style>{`
        @media print {
          .no-print { display: none !important; }
          .page-break { break-after: page; }
        }
        @page { size: A4 portrait; margin: 1.5cm; }
      `}</style>
      {!a4 && <style>{`
        @page { size: 101mm 51mm; margin: 0; }
        .zl-list { display: flex; flex-wrap: wrap; gap: 6mm; padding: 8mm 6mm; }
        .zl { width: 101mm; height: 51mm; padding: 2.5mm; box-sizing: border-box; overflow: hidden; display: grid; grid-template-columns: minmax(0, 1fr) 40mm; gap: 3mm;
          background: #fff; color: #000; font-family: Arial, Helvetica, sans-serif; box-shadow: 0 0 0 1px #9aa3ad; }
        .zl-left { display: flex; flex-direction: column; min-width: 0; }
        .zl-team { margin: 0; font-weight: 900; line-height: 1.05; padding-bottom: 1.2mm; border-bottom: 0.5mm solid #000; overflow-wrap: anywhere; }
        .zl-who { margin-top: 1.5mm; line-height: 1.15; overflow-wrap: anywhere; }
        .zl-role { font-size: 10.5pt; font-weight: 700; }
        .zl-pins { margin-top: auto; display: grid; grid-template-columns: auto auto; justify-content: start; gap: 2mm; }
        .zl-pin { border: 0.5mm solid #000; border-radius: 1.5mm; padding: 0.8mm 1.5mm; }
        .zl-cap { font-size: 6.5pt; font-weight: 700; letter-spacing: 0.06em; text-transform: uppercase; }
        .zl-num { font-family: 'Courier New', monospace; font-size: 18pt; font-weight: 900; letter-spacing: 0.06em; line-height: 1.1; }
        .zl-right { display: flex; flex-direction: column; align-items: center; justify-content: center; gap: 1mm; border-left: 0.5mm solid #000; padding-left: 2mm; }
        .zl-qr svg { width: 36mm; height: 36mm; display: block; }
        @media print {
          /* Only the labels reach the printer: no app header, menu or page padding, and no blank label at the end. */
          header, aside, .bottom-bar { display: none !important; }
          html, body, body > div, main { margin: 0 !important; padding: 0 !important; max-width: none !important; min-height: 0 !important; background: #fff !important; }
          .zl-list { display: block; padding: 0; }
          .zl { box-shadow: none; break-after: page; }
          .zl:last-child { break-after: auto; }
        }
      `}</style>}

      <div className="no-print sticky top-0 z-10 flex flex-wrap items-center gap-3 border-b border-line bg-surface px-4 py-3">
        <Link href={`/admin/sessao/${id}/equipes`} className={buttonClass('outline', 'sm') + ' no-underline'}>← Teams</Link>
        <PrintButton />
        <nav aria-label="Print format" className={segmentGroupClass}>
          <Link href={formatHref('label')} aria-current={!a4 ? 'page' : undefined} className={segmentClass(!a4) + ' inline-flex items-center no-underline text-ink'}>Zebra label 101 × 51 mm</Link>
          <Link href={formatHref('a4')} aria-current={a4 ? 'page' : undefined} className={segmentClass(a4) + ' inline-flex items-center no-underline text-ink'}>A4 sheet</Link>
        </nav>
        <span className="text-[13px] text-ink-2">
          {onlyAuditor ? '1 card' : <>{teams.length} team{teams.length !== 1 ? 's' : ''} · {contadores.length + (auditor ? 1 : 0)} cards</>}
        </span>
        {!a4 && <p className="m-0 basis-full text-[13px] text-ink-2">
          Printer: paper 101 × 51 mm, scale 100% (not &quot;Fit to page&quot;), margins none, headers and footers off. One card per label.
        </p>}
      </div>

      {!a4 ? (
        <div className="zl-list">
          {labels.map(c => (
            <div key={c.key} className="zl">
              <div className="zl-left">
                <h2 className="zl-team" style={{ fontSize: fit(c.team, [[12, 19], [22, 14], [36, 11]], 9) }}>{c.team}</h2>
                {/* Role on its own line, the person's name below it (Yuri, 16/12). */}
                <div className="zl-who">
                  <div className="zl-role">{c.role}</div>
                  {c.name && <div className="zl-name" style={{ fontSize: fit(c.name, [[28, 10.5], [45, 9]], 8) }}>{c.name}</div>}
                </div>
                <div className="zl-pins">
                  <div className="zl-pin"><div className="zl-cap">Team PIN</div><div className="zl-num">{c.team_pin}</div></div>
                  <div className="zl-pin"><div className="zl-cap">Personal PIN</div><div className="zl-num">{c.user_pin}</div></div>
                </div>
              </div>
              <div className="zl-right">
                <div className="zl-qr" dangerouslySetInnerHTML={{ __html: qrSvg }} />
                <div className="zl-cap">Scan to log in</div>
              </div>
            </div>
          ))}
          {labels.length === 0 && <p className="text-center text-ink-3 py-20">{onlyAuditor ? 'No active Auditor access.' : 'No teams found.'}</p>}
        </div>
      ) : (
      <div className="px-6 py-8 space-y-12 bg-white min-h-screen">
        {teams.map((grupo, ti) => {
          const first = grupo[0]
          const sorted = grupo
          return (
            <div key={first.team} className={ti < teams.length - 1 || auditor ? 'page-break' : ''}>
              <h1
                className="text-center mb-5 font-black uppercase tracking-widest"
                style={{ fontSize: '2.4rem', letterSpacing: '0.12em' }}
              >
                {first.team}
              </h1>

              <div className="border-[3px] border-black">
                {sorted.map((c, ci) => (
                  <div
                    key={c.key}
                    className={`flex${ci < sorted.length - 1 ? ' border-b-[3px] border-black' : ''}`}
                  >
                    {/* Credentials */}
                    <div className="flex-1 p-5 border-r-[3px] border-black">
                      <div className="font-black uppercase tracking-wide" style={{ fontSize: '1.1rem' }}>
                        {c.role}
                      </div>
                      <div className="font-bold mt-1" style={{ fontSize: '1.2rem' }}>
                        {c.name || '—'}
                      </div>
                      <div className="flex gap-4 mt-4">
                        <div className="border-2 border-line-2 rounded-lg px-4 py-2 bg-ground">
                          <div className="text-[10px] font-bold text-ink-3 uppercase tracking-widest mb-1">
                            Team PIN
                          </div>
                          <div className="font-black font-mono tracking-[0.25em]" style={{ fontSize: '1.6rem' }}>
                            {c.team_pin}
                          </div>
                        </div>
                        <div className="border-2 border-line-2 rounded-lg px-4 py-2 bg-ground">
                          <div className="text-[10px] font-bold text-ink-3 uppercase tracking-widest mb-1">
                            Personal PIN
                          </div>
                          <div className="font-black font-mono tracking-[0.25em]" style={{ fontSize: '1.6rem' }}>
                            {c.user_pin}
                          </div>
                        </div>
                      </div>
                    </div>

                    {/* QR code */}
                    <div className="flex items-center justify-center gap-2 px-5 bg-black" style={{ minWidth: '168px' }}>
                      <div
                        className="bg-white rounded p-1"
                        dangerouslySetInnerHTML={{ __html: qrSvg }}
                      />
                      <div
                        className="text-white font-black uppercase text-xs tracking-[0.35em]"
                        style={{
                          writingMode: 'vertical-rl',
                          textOrientation: 'mixed',
                          transform: 'rotate(180deg)',
                        }}
                      >
                        Scan Me
                      </div>
                    </div>
                  </div>
                ))}
              </div>
            </div>
          )
        })}

        {auditor && (
          <div>
            <h1 className="text-center mb-5 font-black uppercase tracking-widest" style={{ fontSize: '2.4rem', letterSpacing: '0.12em' }}>
              Auditor
            </h1>
            <div className="border-[3px] border-black">
              <div className="flex">
                <div className="flex-1 p-5 border-r-[3px] border-black">
                  <div className="font-black uppercase tracking-wide" style={{ fontSize: '1.1rem' }}>Auditor</div>
                  <div className="font-bold mt-1" style={{ fontSize: '1.2rem' }}>Live count only (read-only)</div>
                  <div className="flex gap-4 mt-4">
                    <div className="border-2 border-line-2 rounded-lg px-4 py-2 bg-ground">
                      <div className="text-[10px] font-bold text-ink-3 uppercase tracking-widest mb-1">Team PIN</div>
                      <div className="font-black font-mono tracking-[0.25em]" style={{ fontSize: '1.6rem' }}>{auditor.team_code}</div>
                    </div>
                    <div className="border-2 border-line-2 rounded-lg px-4 py-2 bg-ground">
                      <div className="text-[10px] font-bold text-ink-3 uppercase tracking-widest mb-1">Personal PIN</div>
                      <div className="font-black font-mono tracking-[0.25em]" style={{ fontSize: '1.6rem' }}>{auditor.pin}</div>
                    </div>
                  </div>
                </div>
                <div className="flex items-center justify-center gap-2 px-5 bg-black" style={{ minWidth: '168px' }}>
                  <div className="bg-white rounded p-1" dangerouslySetInnerHTML={{ __html: qrSvg }} />
                  <div className="text-white font-black uppercase text-xs tracking-[0.35em]"
                    style={{ writingMode: 'vertical-rl', textOrientation: 'mixed', transform: 'rotate(180deg)' }}>
                    Scan Me
                  </div>
                </div>
              </div>
            </div>
          </div>
        )}

        {teams.length === 0 && !auditor && (
          <p className="text-center text-ink-3 py-20">{onlyAuditor ? 'No active Auditor access.' : 'No teams found.'}</p>
        )}
      </div>
      )}
    </>
  )
}
