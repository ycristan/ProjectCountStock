import Link from 'next/link'
import { createClient } from '@/lib/supabase-server'
import { readTeamSetup } from '@/actions/team-setup'
import { TeamSetupForm } from './_components/TeamSetupForm'
import { TeamSessionClosing } from './_components/TeamSessionClosing'
import { readTeamSessionClosing } from '@/actions/team-session'
import { listarEquipes } from '@/actions/sessao'
import { readAuditorAccess } from '@/actions/auditor'
import { AuditorAccess } from './_components/AuditorAccess'
import { StartSessionCount } from './_components/StartSessionCount'
import { EquipesForm } from './_components/EquipesForm'
import { EquipesGerenciar } from './_components/EquipesGerenciar'
import { Notice, buttonClass } from '@/components/ui'
import { Icon } from '@/components/icons'

export default async function EquipesPage({
  params,
  searchParams,
}: {
  params: Promise<{ id: string }>
  searchParams: Promise<{ n?: string; flow?: string }>
}) {
  const { id } = await params
  const { n, flow } = await searchParams
  const numEquipes = Math.max(1, parseInt(n ?? '1'))

  const db = await createClient()
  const { data: session } = await db.from('count_sessions').select('title').eq('id', id).maybeSingle()
  const { data: allTeams, error } = await db.from('teams').select('id,team_name,team_flows(team_id,phase)').eq('session_id', id)
  if (error || !allTeams) return <Notice>Teams are unavailable. Please reload.</Notice>
  const teams = allTeams.filter(t => t.team_flows)
  // New sessions use only the new flow while it is enabled; sessions with legacy teams stay legacy.
  // flow=1 keeps the legacy form reachable for its browser test.
  if (process.env.TEAM_SETUP_ENABLED === 'true' && flow !== '1' && teams.length === allTeams.length) {
    const saved = await readTeamSetup(id)
    if (saved.error) return <Notice>{saved.error}</Notice>
    const closing = teams.length ? await readTeamSessionClosing(id) : null
    const auditor = teams.length ? await readAuditorAccess(id) : null
    const waiting = teams.filter(t => (t.team_flows as unknown as { phase: string }).phase === 'setup').length
    return <>
      {session?.title && <h1 className="m-0 mb-4 font-display text-[28px] leading-tight font-bold uppercase">{session.title}</h1>}
      <TeamSetupForm sessionId={id} numberOfTeams={Number.isFinite(numEquipes) ? numEquipes : 1}
        savedDraft={saved.draft} credentials={saved.credenciais} />
      {teams.length > 0 && <StartSessionCount sessionId={id} waiting={waiting} />}
      {teams.length > 0 && <Link href={'/admin/sessao/' + id + '/ao-vivo'} className={buttonClass('primary', 'md') + ' mt-4 no-underline'}>
        <Icon name="live" size={20} />Live count — all teams</Link>}
      <nav className="mt-4 flex flex-wrap gap-2" aria-label="Team counting monitors">
        {teams.map(team => <Link key={team.id} href={'/team/' + team.id} className={buttonClass('outline', 'sm') + ' no-underline'}>Open monitor — {team.team_name}</Link>)}
      </nav>
      {teams.length > 0 && <AuditorAccess sessionId={id} initial={auditor} />}
      {closing && <TeamSessionClosing sessionId={id} initial={closing} />}
    </>
  }

  const contadores = await listarEquipes(id)

  if (contadores.length === 0) {
    return <EquipesForm sessaoId={id} numEquipes={numEquipes} />
  }

  return <EquipesGerenciar sessaoId={id} contadores={contadores} />
}
