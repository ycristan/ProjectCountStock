import { createClient } from '@/lib/supabase-server'
import { AppHeader, type NavItem } from '@/components/ui'

export default async function AdminLayout({ children }: { children: React.ReactNode }) {
  const supabase = await createClient()
  const { data: { user } } = await supabase.auth.getUser()
  const name = user?.user_metadata?.full_name ?? user?.email?.split('@')[0] ?? 'Admin'

  const items: NavItem[] = [
    { href: '/admin', label: 'Home', icon: 'home' },
    { href: '/admin/sessoes', label: 'Sessions', icon: 'live' },
    { href: '/admin/inventario', label: 'Inventory', icon: 'inventory' },
    ...(process.env.TEAM_SETUP_ENABLED === 'true' ? [{ href: '/admin/audit', label: 'Audit Count', icon: 'audit' } as const] : []),
    { href: '/admin/settings', label: 'Settings', icon: 'settings', more: true },
  ]

  // The menu column is also painted down the whole page, so full-page captures match the screen.
  return (
    <div className="min-h-screen bg-ground lg:bg-[linear-gradient(to_right,var(--color-brand)_15rem,var(--color-ground)_15rem)] lg:pl-60">
      <AppHeader name={name} detail="Admin" area="Admin" items={items} side />
      <main className="mx-auto max-w-7xl px-4 py-6 has-[[data-full-width]]:max-w-none">{children}</main>
    </div>
  )
}
