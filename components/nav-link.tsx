'use client'

import Link from 'next/link'
import { usePathname } from 'next/navigation'

// Header navigation link; marks the page the person is on (a section root also
// marks its inner pages, except the area home).
// `side`: the admin's left menu on laptops (Yuri, 07/12).
export function NavLink({ href, icon, side, children }: { href: string; icon?: React.ReactNode; side?: boolean; children: React.ReactNode }) {
  const path = usePathname()
  const current = path === href || (href.split('/').length > 2 && path.startsWith(href + '/'))
  return <Link href={href} aria-current={current ? 'page' : undefined}
    className={(side ? 'flex min-h-11 items-center gap-3 rounded-md px-3 text-[15px] no-underline ' : 'inline-flex min-h-10 items-center gap-1.5 rounded-md px-3 text-sm no-underline ')
      + (current ? 'bg-white/15 font-semibold text-white' : 'text-on-ink-2 hover:bg-white/10 hover:text-white')}>
    {icon}{children}
  </Link>
}
