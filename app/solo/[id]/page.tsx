import { notFound } from 'next/navigation'
import { isSoloCounter } from '@/lib/authorization'
import { createAdminClient } from '@/lib/supabase-admin'
import { fetchAllRows } from '@/lib/fetch-all-rows'
import type { ItemBusca } from '@/actions/contagem'
import { AppHeader, Tag } from '@/components/ui'
import { SOLO_NAV } from '../nav'
import { SoloCounterClient } from './_components/SoloCounterClient'

export default async function SoloCounterPage({ params }: { params: Promise<{ id: string }> }) {
  const { id } = await params
  if (!(await isSoloCounter())) notFound()

  const admin = createAdminClient()
  const { data: session } = await admin
    .from('solo_sessions')
    .select('id, title, status, assigned_to_counter, restrict_to_list, counter_name, box_tare_g, warehouse_id')
    .eq('id', id)
    .single()

  if (!session || !session.assigned_to_counter || session.status !== 'open') notFound()

  const [inventory, entries, listItems] = await Promise.all([
    fetchAllRows<{ brand_code: string; brand_name: string; bpu: number; pallet_size: number; weight_avg: number | null; brand_active: boolean }>(
      (from, to) =>
        admin
          .from('inventory_items')
          .select('brand_code, brand_name, bpu, pallet_size, weight_avg, brand_active')
          .eq('warehouse_id', session.warehouse_id)
          .order('brand_code')
          .range(from, to)
    ),
    fetchAllRows<{ brand_code: string; pallets: number; cases: number; units: number }>((from, to) =>
      admin.from('solo_entries').select('brand_code, pallets, cases, units').eq('session_id', id).range(from, to)
    ),
    session.restrict_to_list
      ? fetchAllRows<{ brand_code: string }>((from, to) =>
          admin.from('solo_session_items').select('brand_code').eq('session_id', id).range(from, to)
        )
      : Promise.resolve([] as { brand_code: string }[]),
  ])

  const allowedCodes = session.restrict_to_list ? new Set(listItems.map((i) => i.brand_code)) : null
  const binRows = await fetchAllRows<{ brand_code: string; bin_location: string }>((from, to) => admin.from('item_bin_locations').select('brand_code, bin_location, inventory_items!inner(warehouse_id)').eq('inventory_items.warehouse_id', session.warehouse_id).range(from, to))
  const binsByCode: Record<string, string[]> = {}
  for (const row of binRows) (binsByCode[row.brand_code] ??= []).push(row.bin_location)
  const entryMap = Object.fromEntries(entries.map((e) => [e.brand_code, e]))

  const items: ItemBusca[] = inventory
    .filter((i) => !allowedCodes || allowedCodes.has(i.brand_code))
    .map((i) => {
      const e = entryMap[i.brand_code]
      return {
        brand_active: i.brand_active,
        brand_code: i.brand_code,
        brand_name: i.brand_name,
        bpu: i.bpu,
        pallet_size: i.pallet_size,
        weight_avg: i.weight_avg ?? 0,
        box_tare_g: session.box_tare_g,
        bins: binsByCode[i.brand_code] ?? [],
        jaContado: !!e,
        entryExistente: e ? { pallets: e.pallets, cases: e.cases, units: e.units } : null,
      }
    })

  return <>
    <AppHeader barInPage name={session.counter_name ?? 'Solo counter'} items={SOLO_NAV} detail={'Solo count, ' + session.title}
      status={<Tag tone="brand">Counting</Tag>} />
    <main className="mx-auto max-w-lg px-4 pt-4 pb-5">
      <SoloCounterClient
        sessionId={id}
        title={session.title}
        counterName={session.counter_name}
        items={items}
        restrictToList={session.restrict_to_list}
      />
    </main>
  </>
}
