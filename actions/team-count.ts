'use server'

import { createClient } from '@/lib/supabase-server'
import { reportTeamContextError } from '@/lib/report-team-context-error'
import { asMember } from '@/lib/team-member-pin'
import type { ItemBusca, LancarContagemPayload, LancarContagemResult } from '@/actions/contagem'
import type { TeamComparisonItem, TeamCountState, TeamReview } from '@/lib/team-count-types'

export async function readTeamCount(teamId: string): Promise<TeamCountState | null> {
  if (process.env.TEAM_SETUP_ENABLED !== 'true') return null
  const db = await createClient()
  const { data, error } = await db.rpc('read_team_count', { p_team: teamId })
  if (error) {
    if (error.code !== '42501') await reportTeamContextError('team.count')
    return null
  }
  return data as TeamCountState
}

export async function readTeamInventory(teamId: string): Promise<ItemBusca[] | null> {
  if (process.env.TEAM_SETUP_ENABLED !== 'true') return null
  const db = await createClient()
  const { data, error } = await db.rpc('read_team_inventory', { p_team: teamId })
  if (error) {
    if (error.code !== '42501') await reportTeamContextError('team.count')
    return null
  }
  return (data as Omit<ItemBusca, 'jaContado' | 'entryExistente'>[])
    .map(item => ({ ...item, jaContado: false, entryExistente: null }))
}

// Last finish event of the signed-in counter; RLS shows a counter only their own events.
export async function readLastFinishAction(teamId: string, membershipId: string): Promise<string | null> {
  if (process.env.TEAM_SETUP_ENABLED !== 'true') return null
  const db = await createClient()
  const { data } = await db.from('team_finish_events').select('action')
    .eq('team_id', teamId).eq('subject_membership_id', membershipId)
    .order('resulting_revision', { ascending: false }).limit(1).maybeSingle()
  return data?.action ?? null
}

// Individual finish (R03): the database checks identity, role, phase and revision.
async function finishCommand(rpc: 'request_team_finish' | 'decide_team_finish', args: Record<string, unknown>) {
  if (process.env.TEAM_SETUP_ENABLED !== 'true') return { error: 'Team access unavailable.' }
  const db = await createClient()
  const { error } = await db.rpc(rpc, args)
  if (!error) return {}
  if (!['40001', '42501', 'P0001'].includes(error.code)) await reportTeamContextError('team.count')
  // conflict: another team action won the same revision; nothing was saved, so a retry is safe.
  return error.code === '40001' ? { error: 'The team changed. Refresh and try again.', conflict: true }
    : { error: 'Not confirmed. Refresh and try again.' }
}

export async function requestTeamFinish(teamId: string, membershipId: string, revision: string, command: string) {
  return finishCommand('request_team_finish',
    { p_team: teamId, p_membership: membershipId, p_expected_revision: revision, p_command: command })
}

export async function decideTeamFinish(teamId: string, membershipId: string, accept: boolean, revision: string, command: string) {
  return finishCommand('decide_team_finish',
    { p_team: teamId, p_membership: membershipId, p_accept: accept, p_expected_revision: revision, p_command: command })
}

// Block 6: comparison is read by the Independent/admin only; counters stay blind.
export async function readTeamComparison(teamId: string): Promise<TeamComparisonItem[] | null> {
  if (process.env.TEAM_SETUP_ENABLED !== 'true') return null
  const db = await createClient()
  const { data, error } = await db.rpc('read_team_comparison', { p_team: teamId })
  if (error) {
    if (error.code !== '42501') await reportTeamContextError('team.count')
    return null
  }
  return data as TeamComparisonItem[]
}

// recordId = chosen count inside weight tolerance; null = send to reconciliation.
export async function decideTeamItem(teamId: string, brand: string, recordId: string | null, revision: string, command: string) {
  if (process.env.TEAM_SETUP_ENABLED !== 'true') return { error: 'Team access unavailable.' }
  const db = await createClient()
  const { error } = await db.rpc('decide_team_item', {
    p_team: teamId, p_brand: brand, p_record: recordId, p_expected_revision: revision, p_command: command,
  })
  if (!error) return {}
  if (!['40001', '42501', '22023', 'P0001'].includes(error.code)) await reportTeamContextError('team.count')
  return { error: error.code === '40001' ? 'The team changed. Refresh and try again.' : 'Not confirmed. Refresh and try again.' }
}

export async function startTeamCount(teamId: string, revision: string) {
  if (process.env.TEAM_SETUP_ENABLED !== 'true') return { error: 'Team access unavailable.' }
  const db = await createClient()
  const { error } = await db.rpc('start_team_count', { p_team: teamId, p_revision: revision })
  if (error) return { error: 'Unable to start. Refresh and retry.' }
  return {}
}

export async function saveTeamCount(teamId: string, command: string, revision: string | null,
  item: ItemBusca, payload: LancarContagemPayload): Promise<LancarContagemResult> {
  if (process.env.TEAM_SETUP_ENABLED !== 'true') return { error: 'Team access unavailable.' }
  const db = await createClient()
  const { data, error } = await db.rpc('save_team_count', {
    p_team: teamId, p_command: command, p_brand: payload.brand_code, p_revision: revision, p_parcel: payload.parcel_id ?? null,
    p_pallets: payload.pallets, p_cases: payload.cases, p_units: payload.units,
    p_weight: payload.is_weight_count ?? false, p_bpu: item.bpu, p_pallet_size: item.pallet_size,
    p_weight_avg: item.weight_avg, p_tare: item.box_tare_g, p_weighing: payload.weighing ?? null,
  })
  if (error) {
    if (!['40001', '42501', '22023'].includes(error.code)) await reportTeamContextError('team.count')
    return { error: error.code === '40001'
      ? 'Count or product changed. Close this form, refresh and retry.'
      : 'Count was not confirmed. Check access and retry.' }
  }
  return data as LancarContagemResult
}

// Count parcels (Yuri, 08/12): excluding a parcel needs the counter's own personal PIN,
// checked like a signature (R11). The database ends the parcel; the last one leaves the item not counted.
export async function excludeTeamCountParcel(teamId: string, membershipId: string, pin: string, command: string,
  revision: string, brand: string, parcelId: string): Promise<{ error?: string; revision?: string; excluded?: boolean }> {
  if (process.env.TEAM_SETUP_ENABLED !== 'true') return { error: 'Team access unavailable.' }
  const r = await asMember<{ revision: string; excluded: boolean }>(teamId, membershipId, pin, 'counter', db => db.rpc('exclude_team_count_parcel', {
    p_team: teamId, p_command: command, p_brand: brand, p_revision: revision, p_parcel: parcelId }))
  if (r.denied) return { error: r.denied }
  if (r.error) {
    if (!['40001', '42501', '22023'].includes(r.error.code ?? '')) await reportTeamContextError('team.count')
    return { error: r.error.code === '40001' ? 'Count changed. Close this form, refresh and retry.'
      : 'Count was not excluded. Check access and retry.' }
  }
  return { revision: r.data?.revision, excluded: r.data?.excluded }
}

// Block 7 (R06): reconciled count by the Independent, same form and checks as a count.
export async function saveTeamReconciliation(teamId: string, command: string, revision: string,
  item: ItemBusca, payload: LancarContagemPayload): Promise<LancarContagemResult> {
  if (process.env.TEAM_SETUP_ENABLED !== 'true') return { error: 'Team access unavailable.' }
  const db = await createClient()
  const { data, error } = await db.rpc('save_team_reconciliation', {
    p_team: teamId, p_command: command, p_brand: payload.brand_code, p_expected_revision: revision,
    p_pallets: payload.pallets, p_cases: payload.cases, p_units: payload.units,
    p_weight: payload.is_weight_count ?? false, p_bpu: item.bpu, p_pallet_size: item.pallet_size,
    p_weight_avg: item.weight_avg, p_tare: item.box_tare_g, p_weighing: payload.weighing ?? null,
  })
  if (error) {
    if (!['40001', '42501', '22023', 'P0001'].includes(error.code)) await reportTeamContextError('team.count')
    return { error: error.code === '40001'
      ? 'The team or product changed. Close this form, refresh and retry.'
      : 'Reconciliation was not confirmed. Refresh and retry.' }
  }
  return data as LancarContagemResult
}

// R07: every counted product must be resolved; the database seals the result for the admin.
export async function submitTeamReconciliation(teamId: string, revision: string, command: string) {
  if (process.env.TEAM_SETUP_ENABLED !== 'true') return { error: 'Team access unavailable.' }
  const db = await createClient()
  const { error } = await db.rpc('submit_team_reconciliation',
    { p_team: teamId, p_expected_revision: revision, p_command: command })
  if (!error) return {}
  if (!['40001', '42501', '22023', 'P0001'].includes(error.code)) await reportTeamContextError('team.count')
  return { error: error.code === '40001' ? 'The team changed. Refresh and try again.'
    : error.message === 'Every item must be resolved before submitting'
      ? 'Every item must be resolved before submitting.' : 'Not submitted. Refresh and try again.' }
}

// R07: the admin accepts the sealed result or returns selected counted products for recount.
export async function reviewTeamResult(teamId: string, revision: string, command: string, accept: boolean, brands: string[]) {
  if (process.env.TEAM_SETUP_ENABLED !== 'true') return { error: 'Team access unavailable.' }
  const db = await createClient()
  const { error } = await db.rpc('review_team_result', {
    p_team: teamId, p_expected_revision: revision, p_command: command, p_accept: accept, p_brands: accept ? null : brands,
  })
  if (!error) return {}
  if (!['40001', '42501', '22023', 'P0001'].includes(error.code)) await reportTeamContextError('team.count')
  return { error: error.code === '40001' || error.code === 'P0001'
    ? 'The team changed, possibly by another admin. Refresh and review again.' : 'Not confirmed. Refresh and try again.' }
}

export async function readTeamReviews(teamId: string): Promise<TeamReview[] | null> {
  if (process.env.TEAM_SETUP_ENABLED !== 'true') return null
  const db = await createClient()
  const { data, error } = await db.rpc('read_team_reviews', { p_team: teamId })
  if (error) {
    if (error.code !== '42501') await reportTeamContextError('team.count')
    return null
  }
  return data as TeamReview[]
}
