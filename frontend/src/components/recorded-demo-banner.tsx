"use client"

import { useEffect, useState } from "react"
import { fetchDashboard } from "@/lib/mootrade"

export function RecordedDemoBanner() {
  const [recordedAt, setRecordedAt] = useState<string | null>(null)
  useEffect(() => {
    let active = true
    fetchDashboard<{ state: string; generated_at_utc: string }>("health")
      .then((health) => {
        if (active && health.state === "RECORDED_PAPER") setRecordedAt(health.generated_at_utc)
      })
      .catch(() => {})
    return () => { active = false }
  }, [])
  if (!recordedAt) return null
  return (
    <aside className="border-b border-amber-500/40 bg-amber-100 px-4 py-2 text-sm text-amber-950 dark:bg-amber-950 dark:text-amber-100">
      <strong>RECORDED PAPER DEMO</strong> · Snapshot {recordedAt} · No broker connection or order capability
    </aside>
  )
}
