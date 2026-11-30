import { notFound } from 'next/navigation'
import { isAdmin } from '@/lib/authorization'
import { createClient } from '@/lib/supabase-server'
import { fetchAllRows } from '@/lib/fetch-all-rows'
import type { ItemBusca } from '@/actions/contagem'
import { PageTop } from '@/components/ui'
import { RecoverySearch } from './RecoverySearch'

export const dynamic = 'force-dynamic'

type InventoryRow = {
  brand_code: string; brand_name: string; bpu: number; pallet_size: number;
  weight_avg: number | null; brand_active: boolean; warehouse_id: string
}
const uuid = /^[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}$/i

export default async function RecoveryPreview({ searchParams }: {
  searchParams: Promise<{ source?: string; target?: string }>
}) {
  if (process.env.VERCEL_ENV !== 'preview' || !(await isAdmin())) notFound()
  const params = await searchParams
  // Explicit incident IDs, not guessed aliases or warehouse-name matching.
  const source = params.source ?? 'ff60b6ce-edb1-4050-b1a5-b3d40f88d765'
  const target = params.target ?? 'fe6ca6fc-cd9b-4a2e-abb9-046196ab4cfd'
  if (!uuid.test(source) || !uuid.test(target) || source === target) notFound()
  const db = await createClient()
  const { data: warehouses, error } = await db.from('warehouses').select('id, name').in('id', [source, target])
  if (error) throw new Error('The warehouses could not be read.')
  const origin = warehouses?.find(row => row.id === source)
  const destination = warehouses?.find(row => row.id === target)
  if (!origin || !destination) notFound()
  const [rows, bins] = await Promise.all([
    fetchAllRows<InventoryRow>((from, to) => db.from('inventory_items')
      .select('brand_code, brand_name, bpu, pallet_size, weight_avg, brand_active, warehouse_id')
      .in('warehouse_id', [source, target]).order('brand_code').range(from, to)),
    fetchAllRows<{ brand_code: string; bin_location: string }>((from, to) => db.from('item_bin_locations')
      .select('brand_code, bin_location, inventory_items!inner(warehouse_id)')
      .in('inventory_items.warehouse_id', [source, target]).order('brand_code').order('bin_location').range(from, to)),
  ])
  const binsByCode = new Map<string, string[]>()
  for (const bin of bins) binsByCode.set(bin.brand_code, [...(binsByCode.get(bin.brand_code) ?? []), bin.bin_location])
  const items: ItemBusca[] = rows.map(row => ({
    ...row, weight_avg: row.weight_avg ?? 0, box_tare_g: 0,
    bins: binsByCode.get(row.brand_code) ?? [], jaContado: false, entryExistente: null,
  }))
  const moving = rows.filter(row => row.warehouse_id === source)
  return <div>
    <PageTop back={{ href: '/admin/inventario', label: 'Inventory' }} title="Inventory recovery check" />
    <div className="mb-5 flex flex-col gap-2 rounded-md border-2 border-ink bg-diff/10 p-4 text-[15px]">
      <strong className="font-display text-xl font-bold uppercase">READ-ONLY PREVIEW — NOT APPLIED</strong>
      <p className="m-0">This screen reads the real data and projects the recovery. It does not create sessions, record counts or change the database.</p>
      <p className="m-0">{origin.name} → {destination.name}: {moving.length} products would be gathered in the destination; {moving.filter(row => row.brand_active).length} active products from the source would become inactive.</p>
      <p className="m-0">The empty source will no longer be offered for new counts once the recovery is applied and published. Old sessions and reports are kept.</p>
      <p className="m-0">This check does not replace the write test, which runs only in the disposable CI database.</p>
    </div>
    <RecoverySearch items={items} sourceId={source} targetId={target} />
  </div>
}
