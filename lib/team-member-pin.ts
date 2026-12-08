import 'server-only'
import { createClient as createSupabaseClient, type SupabaseClient } from '@supabase/supabase-js'
import { createClient } from '@/lib/supabase-server'
import { createAdminClient } from '@/lib/supabase-admin'
import { pinPassword } from '@/lib/pin-credentials'

// Kept out of the 'use server' files: an exported function there would be callable from the browser.
// R11: the signer proves identity with their own PIN. The server signs in as that
// person and the database records the signature under their session, never the
// screen owner's. The caller must already see the team. PINs are never logged.
export async function asMember<T>(teamId: string, membershipId: string, pin: string, role: 'counter' | 'independent' | null,
  action: (db: SupabaseClient) => PromiseLike<{ data: T | null; error: { code?: string; message?: string } | null }>,
): Promise<{ data?: T; error?: { code?: string; message?: string }; denied?: string }> {
  if (!/^\d{4}$/.test(pin)) return { denied: 'Enter the 4-digit PIN.' }
  const caller = await createClient()
  const { error: visible } = await caller.rpc('read_team_signing', { p_team: teamId })
  if (visible) return { denied: 'Team access unavailable.' }
  const { data: { user: callerUser } } = await caller.auth.getUser()
  const admin = createAdminClient()
  const [{ data: team }, { data: member }] = await Promise.all([
    admin.from('teams').select('team_pin').eq('id', teamId).single(),
    admin.from('team_memberships').select('user_id,role').eq('team_id', teamId).eq('id', membershipId).single(),
  ])
  if (!team?.team_pin || !member || (role && member.role !== role)) return { denied: 'Person not found in this team.' }
  // R11 (2026-11-02): a personal PIN is only used from that person's own signed-in device.
  if (!callerUser || callerUser.id !== member.user_id) return { denied: 'Each person signs on their own device.' }
  const db = createSupabaseClient(process.env.NEXT_PUBLIC_SUPABASE_URL!, process.env.NEXT_PUBLIC_SUPABASE_ANON_KEY!,
    { auth: { persistSession: false, autoRefreshToken: false } })
  const { data: login } = await db.auth.signInWithPassword({
    email: team.team_pin + pin + '@count.local', password: pinPassword(team.team_pin, pin) })
  if (!login.session || login.user?.id !== member.user_id) {
    if (login.session) await admin.auth.admin.signOut(login.session.access_token, 'local')
    return { denied: 'PIN does not match this person.' }
  }
  try {
    const { data, error } = await action(db)
    return error ? { error } : { data: data ?? undefined }
  } finally {
    // This one-off session ends here; the person's own device stays signed in.
    await admin.auth.admin.signOut(login.session.access_token, 'local')
  }
}
