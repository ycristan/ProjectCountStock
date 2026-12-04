import { useEffect } from 'react'
import { createClient } from '@/lib/supabase-client'

const TABLES = ['team_count_records', 'team_flows', 'team_memberships', 'team_item_decisions', 'team_reconciliations', 'team_admin_reviews', 'team_confirmations']

// Keeps team screens live: Realtime on every team table, plus a 15 s, online and focus
// fallback that recovers missed events, including access revocation filtered by RLS.
// `refresh` must be stable (useCallback); reads are serialised so an older response
// cannot overwrite a newer snapshot. A change event names its team, so a multi-team screen
// re-reads only that team (load test 03/12: re-reading every team on every event exhausted
// the database pool); `undefined` means re-read every team.
export function useTeamLive(teamIds: string[], refresh: (teams?: string[]) => Promise<void>, setUnavailable: (lost: boolean) => void) {
  const key = teamIds.join(',')
  useEffect(() => {
    const db = createClient()
    let disposed = false
    let running = false
    let pending: Set<string> | null | undefined // undefined: nothing to read; null: every team
    const reload = async (team?: string) => {
      pending = team && pending !== null ? new Set(pending).add(team) : null
      if (running) return
      running = true
      while (pending !== undefined && !disposed) {
        const teams = pending
        pending = undefined
        await refresh(teams ? [...teams] : undefined)
      }
      running = false
    }
    const all = () => void reload()
    // A delete only carries the primary key: no team id, so it re-reads every team.
    const changed = (payload: { new?: { team_id?: string }; old?: { team_id?: string } }) => void reload(payload.new?.team_id ?? payload.old?.team_id)
    const filter = key.includes(',') ? 'team_id=in.(' + key + ')' : 'team_id=eq.' + key
    const channel = db.channel('team-count-' + key)
    for (const table of TABLES) channel.on('postgres_changes', { event: '*', schema: 'public', table, filter }, changed)
    void db.auth.getSession().then(({ data }) => {
      if (disposed) return
      void db.realtime.setAuth(data.session?.access_token).then(() => {
        if (!disposed) channel.subscribe(status => {
          if (status === 'SUBSCRIBED') all()
          else if (status === 'CHANNEL_ERROR' || status === 'TIMED_OUT') setUnavailable(true)
        })
      })
    })
    const timer = window.setInterval(all, 15000)
    window.addEventListener('online', all)
    window.addEventListener('focus', all)
    return () => {
      disposed = true
      window.clearInterval(timer)
      window.removeEventListener('online', all)
      window.removeEventListener('focus', all)
      void db.removeChannel(channel)
    }
  }, [key, refresh, setUnavailable])
}
