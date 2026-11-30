'use client'

import { Button, Notice } from '@/components/ui'

export default function ErrorPage({ reset }: { reset: () => void }) {
  return <div className="flex flex-col items-start gap-3">
    <Notice>The recovery check could not be loaded. No data was changed.</Notice>
    <Button type="button" variant="outline" size="sm" onClick={reset}>Try again</Button>
  </div>
}
