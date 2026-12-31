import Link from 'next/link'
import { logout } from '@/actions/auth'
import { Icon } from './icons'
import { BottomBar, type NavItem } from './bottom-bar'
import { NavLink } from './nav-link'

// Shared building blocks of the "warehouse floor" visual. Every screen uses these
// instead of its own classes, so buttons always look like buttons and screens match.

type Variant = 'primary' | 'outline' | 'success' | 'alert' | 'danger' | 'quiet'
type Size = 'lg' | 'md' | 'sm'

const VARIANT: Record<Variant, string> = {
  // The one main action of a screen: solid Yale Blue, darker edge and a soft shadow.
  primary: 'bg-brand text-white border border-brand-2 shadow-[0_1px_2px_rgba(16,24,32,.3),inset_0_1px_0_rgba(255,255,255,.12)] hover:bg-brand-2 active:translate-y-px',
  // Second choice: white with a visible edge, never flat.
  outline: 'bg-surface text-brand border border-line-2 shadow-[0_1px_2px_rgba(16,24,32,.08)] hover:bg-brand/5 active:translate-y-px',
  success: 'bg-ok text-white border border-[#08533b] shadow-[0_1px_2px_rgba(16,24,32,.3)] active:translate-y-px',
  alert: 'bg-alert text-white border border-[#8a1a12] shadow-[0_1px_2px_rgba(16,24,32,.3)] active:translate-y-px',
  danger: 'bg-surface text-alert border border-alert/60 shadow-[0_1px_2px_rgba(16,24,32,.08)] hover:bg-alert/5 active:translate-y-px',
  quiet: 'bg-transparent text-ink-2 border border-line-2 hover:bg-ground',
}
const SIZE: Record<Size, string> = {
  lg: 'min-h-14 px-5 text-lg',
  md: 'min-h-12 px-4 text-base',
  sm: 'min-h-11 px-3 text-[15px]',
}

export function buttonClass(variant: Variant = 'primary', size: Size = 'md', full = false) {
  return 'inline-flex items-center justify-center gap-2 rounded-md font-semibold '
    + 'transition-[transform,opacity] disabled:opacity-40 disabled:cursor-not-allowed disabled:shadow-none '
    + 'focus-visible:outline-3 focus-visible:outline-offset-2 focus-visible:outline-info '
    + VARIANT[variant] + ' ' + SIZE[size] + (full ? ' w-full' : '')
}

export function Button({ variant, size, full, className = '', ...props }:
  React.ButtonHTMLAttributes<HTMLButtonElement> & { variant?: Variant; size?: Size; full?: boolean }) {
  return <button {...props} className={buttonClass(variant, size, full) + ' ' + className} />
}

// Finish a count (team and Solo use the same flag).
export function FlagIcon() {
  return <svg aria-hidden="true" width="22" height="22" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2.4" strokeLinecap="square"><path d="M5 21V4h11l-2 4 2 4H5" /></svg>
}

type Tone = 'ok' | 'diff' | 'info' | 'alert' | 'brand' | 'dark' | 'neutral'
const TONE: Record<Tone, string> = {
  ok: 'bg-ok/10 text-ok', diff: 'bg-diff/10 text-diff', info: 'bg-info/10 text-info', alert: 'bg-alert/10 text-alert',
  brand: 'bg-brand/10 text-brand', dark: 'bg-ink/10 text-ink', neutral: 'bg-ground-2 text-ink-2',
}

// Shared plain pieces, so lists, forms and tables look the same on every screen.
export const cardClass = 'rounded-lg border border-line bg-surface shadow-[0_1px_2px_rgba(16,24,32,.05)]'
export const inputClass = 'min-h-12 w-full rounded-md border border-line-2 bg-surface px-3 text-base outline-none focus-visible:outline-3 focus-visible:outline-info placeholder:text-ink-3 disabled:bg-ground disabled:text-ink-3'
export const tableWrapClass = 'overflow-x-auto rounded-lg border border-line bg-surface shadow-[0_1px_2px_rgba(16,24,32,.05)]'
// Choose-one switch (Myself / Solo counter): wrap the buttons in `segmentGroupClass`.
export const segmentGroupClass = 'flex flex-wrap rounded-md bg-ground-2 p-[3px]'
export const segmentClass = (pressed: boolean) => 'min-h-11 rounded-sm border-2 px-3.5 text-sm ' + (pressed ? 'border-line-2 bg-surface font-semibold text-brand shadow-[0_1px_2px_rgba(16,24,32,.08)]' : 'border-transparent')
export const thClass = 'px-3 py-2.5 text-left text-[13px] font-semibold text-ink-2'

// Message banner: alert for errors, warn for things that need attention.
export function Notice({ tone = 'alert', children }: { tone?: 'alert' | 'warn'; children: React.ReactNode }) {
  return <p role={tone === 'alert' ? 'alert' : undefined}
    className={'m-0 rounded-md px-3 py-2 text-[15px] ' + (tone === 'alert' ? 'bg-alert font-medium text-white' : 'border border-diff/40 bg-diff/10 text-ink')}>{children}</p>
}

// Short status word on a colored plate (Equal, Different, Waiting...).
export function Tag({ tone = 'neutral', children }: { tone?: Tone; children: React.ReactNode }) {
  return <span className={'inline-flex items-center rounded-full px-2.5 py-0.5 text-[13px] font-semibold whitespace-nowrap ' + TONE[tone]}>
    {children}
  </span>
}

// Small caption above a field or a block.
export function Label({ children, className = '' }: { children: React.ReactNode; className?: string }) {
  return <span className={'text-[13px] font-semibold text-ink-2 ' + className}>{children}</span>
}

export function initials(name: string) {
  return name.split(/\s+/).filter(Boolean).slice(0, 2).map(w => w[0]!.toUpperCase()).join('') || '?'
}

// Header of every signed-in area. From md up: brand, menu, who is signed in and Log out.
// On phones the header only shows who is signed in; the menu and Log out move to the
// bottom bar (proposal B, 02/11).
// `side`: from lg up the menu is a left column instead of the top bar (admin, Yuri 07/12);
// the page wraps its content in `lg:pl-60`.
// `barInPage`: see BottomBar.
export function AppHeader({ name, detail, items = [], area, status, side, barInPage }: {
  name: string; detail?: string; items?: NavItem[]; area?: string; status?: React.ReactNode; side?: boolean; barInPage?: boolean
}) {
  // A PIN login is 8 digits (team PIN + personal PIN); it must never be shown as a name.
  const shown = /^\d{8}$/.test(name.trim()) ? 'Counter' : name
  return <>
    {side && <aside className="fixed inset-y-0 left-0 z-50 hidden w-60 flex-col gap-1 bg-brand px-3 py-5 text-white lg:flex">
      <Link href="/" className="mb-5 flex items-center gap-2.5 px-2 text-white no-underline">
        <span aria-hidden="true" className="flex size-8 items-center justify-center rounded-md bg-white text-sm font-semibold text-brand">CS</span>
        <span className="text-lg font-semibold">Count Stock</span>
      </Link>
      <nav className="flex flex-col gap-1">
        {items.map(i => <NavLink key={i.href} side href={i.href} icon={<Icon name={i.icon} />}>{i.label}</NavLink>)}
      </nav>
      <div className="mt-auto flex items-center gap-3 border-t border-white/15 px-2 pt-4">
        <span aria-hidden="true" className="flex size-9 shrink-0 items-center justify-center rounded-full bg-accent text-sm font-semibold">{initials(shown)}</span>
        <span className="flex min-w-0 flex-grow flex-col leading-tight">
          <span className="truncate font-semibold">{shown}</span>
          {detail && <span className="truncate text-[13px] text-on-ink-2">{detail}</span>}
        </span>
        <form action={logout}>
          <button type="submit" aria-label="Log out" title="Log out" className="flex size-10 items-center justify-center rounded-md border border-white/40 text-white hover:bg-white/10 focus-visible:outline-3 focus-visible:outline-white">
            <Icon name="logout" size={18} />
          </button>
        </form>
      </div>
    </aside>}
    <header className={'sticky top-0 z-50 bg-brand text-white' + (side ? ' lg:hidden' : '')}>
      <div className="mx-auto flex max-w-7xl items-center gap-3 px-4 py-2.5 md:py-3">
        <Link href="/" className="hidden items-center gap-2 text-white no-underline md:flex">
          <span aria-hidden="true" className="flex size-8 items-center justify-center rounded-md bg-white text-sm font-semibold text-brand">CS</span>
          <span className="text-lg font-semibold whitespace-nowrap max-lg:hidden">Count Stock{area ? ' · ' + area : ''}</span>
        </Link>
        {items.length > 0 && <nav className="hidden flex-wrap gap-1 md:ml-4 md:flex">
          {items.map(i => <NavLink key={i.href} href={i.href} icon={<Icon name={i.icon} />}>{i.label}</NavLink>)}
        </nav>}
        <div className="flex min-w-0 flex-grow items-center gap-3 md:ml-auto md:flex-grow-0">
          <span aria-hidden="true" className="flex size-10 shrink-0 items-center justify-center rounded-full bg-accent text-base font-semibold text-white">{initials(shown)}</span>
          <span className={'flex min-w-0 flex-grow flex-col leading-tight' + (items.length > 2 ? ' md:max-lg:hidden' : '')}>
            <span className="truncate text-base font-semibold">Hello, {shown}</span>
            {detail && <span className="truncate text-[13px] text-on-ink-2">{detail}</span>}
          </span>
          {status}
        </div>
        <form action={logout} className="hidden md:block">
          <button type="submit" className="inline-flex min-h-10 items-center gap-1.5 whitespace-nowrap rounded-md border border-white/60 px-3 text-sm font-semibold text-white hover:bg-white/10 focus-visible:outline-3 focus-visible:outline-offset-2 focus-visible:outline-white">
            <Icon name="logout" size={16} />
            Log out
          </button>
        </form>
      </div>
    </header>
    <BottomBar items={items} name={shown} detail={detail} initials={initials(shown)} inPage={barInPage} />
  </>
}

export { NavLink }
export type { NavItem }

// Top of every inner screen, always in the same place: back link on the left
// (where it leads, in words), then the title, with secondary actions on the right.
export function PageTop({ back, title, kicker, actions }: {
  back?: { href: string; label: string }; title: React.ReactNode; kicker?: React.ReactNode; actions?: React.ReactNode
}) {
  return <div className="mb-4 flex flex-col gap-2">
    {back && <Link href={back.href} className="inline-flex min-h-11 w-fit items-center gap-1 text-[15px] font-medium text-ink no-underline">
      <svg aria-hidden="true" width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2.2"><path d="M15 5l-7 7 7 7" /></svg>
      {back.label}
    </Link>}
    <div className="flex flex-wrap items-end gap-3">
      <div className="flex min-w-0 flex-grow flex-col gap-1">
        <h1 className="m-0 text-2xl leading-tight font-semibold">{title}</h1>
        {kicker && <p className="m-0 text-[15px] text-ink-2">{kicker}</p>}
      </div>
      {actions && <div className="flex flex-wrap gap-2">{actions}</div>}
    </div>
  </div>
}
