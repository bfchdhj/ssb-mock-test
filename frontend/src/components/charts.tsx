import { Bar, BarChart, CartesianGrid, Legend, Line, LineChart, ResponsiveContainer, Tooltip, XAxis, YAxis } from 'recharts'
import type { SubjectStat } from '../api'
import { COLORS } from './colors'

const tick = { fill: COLORS.ink2, fontSize: 12 }

function TooltipBox({ title, rows }: { title: string; rows: { label: string; value: string; color?: string }[] }) {
  return (
    <div className="rounded-lg border border-slate-200 bg-white px-3 py-2 text-xs shadow-md">
      <div className="mb-1 font-semibold text-slate-900">{title}</div>
      {rows.map((r) => (
        <div key={r.label} className="flex items-center gap-2 text-slate-700">
          {r.color && <span className="h-2.5 w-2.5 rounded-sm" style={{ background: r.color }} />}
          <span className="flex-1">{r.label}</span>
          <span className="font-semibold tabular-nums">{r.value}</span>
        </div>
      ))}
    </div>
  )
}

/** Horizontal stacked bar: correct / wrong / unanswered per subject. */
export function SubjectBreakdownChart({ subjects }: { subjects: SubjectStat[] }) {
  const height = Math.max(160, subjects.length * 44 + 70)
  return (
    <ResponsiveContainer width="100%" height={height}>
      <BarChart data={subjects} layout="vertical" margin={{ top: 4, right: 16, bottom: 4, left: 8 }} barCategoryGap={10}>
        <CartesianGrid horizontal={false} stroke={COLORS.grid} />
        <XAxis type="number" allowDecimals={false} tick={tick} axisLine={{ stroke: COLORS.axis }} tickLine={false} />
        <YAxis type="category" dataKey="subject" width={140} tick={tick} axisLine={false} tickLine={false} />
        <Tooltip
          cursor={{ fill: 'rgba(11,11,11,0.04)' }}
          content={({ active, payload }) => {
            if (!active || !payload?.length) return null
            const s = payload[0].payload as SubjectStat
            return (
              <TooltipBox title={s.subject} rows={[
                { label: 'Correct', value: String(s.correct), color: COLORS.correct },
                { label: 'Wrong', value: String(s.wrong), color: COLORS.wrong },
                { label: 'Unanswered', value: String(s.unanswered), color: COLORS.unanswered },
                { label: 'Score', value: String(s.score) },
                { label: 'Mastery', value: `${s.mastery}%` },
              ]} />
            )
          }}
        />
        <Legend verticalAlign="top" align="left" iconType="square" itemSorter={null}
          formatter={(value) => <span style={{ color: COLORS.ink2 }}>{value}</span>}
          wrapperStyle={{ fontSize: 12, paddingBottom: 8 }} />
        <Bar isAnimationActive={false} dataKey="correct" name="Correct" stackId="s" fill={COLORS.correct} stroke="#fff" strokeWidth={2} />
        <Bar isAnimationActive={false} dataKey="wrong" name="Wrong" stackId="s" fill={COLORS.wrong} stroke="#fff" strokeWidth={2} />
        <Bar isAnimationActive={false} dataKey="unanswered" name="Unanswered" stackId="s" fill={COLORS.unanswered} stroke="#fff" strokeWidth={2} radius={[0, 4, 4, 0]} />
      </BarChart>
    </ResponsiveContainer>
  )
}

export interface TrendPoint { label: string; percentage: number; score: number; max: number; title: string; date: string }

/** Single-series line: percentage of maximum marks over successive attempts. */
export function ScoreTrendChart({ data }: { data: TrendPoint[] }) {
  return (
    <ResponsiveContainer width="100%" height={260}>
      <LineChart data={data} margin={{ top: 12, right: 20, bottom: 4, left: 0 }}>
        <CartesianGrid vertical={false} stroke={COLORS.grid} />
        <XAxis dataKey="label" tick={tick} axisLine={{ stroke: COLORS.axis }} tickLine={false} />
        <YAxis domain={[(min: number) => Math.min(0, Math.floor(min / 10) * 10), 100]} tick={tick} axisLine={false} tickLine={false} unit="%" width={48} />
        <Tooltip
          cursor={{ stroke: COLORS.axis, strokeWidth: 1 }}
          content={({ active, payload }) => {
            if (!active || !payload?.length) return null
            const p = payload[0].payload as TrendPoint
            return <TooltipBox title={`${p.label}: ${p.title}`} rows={[
              { label: 'Score', value: `${p.score} / ${p.max}` },
              { label: 'Percentage', value: `${p.percentage}%` },
              { label: 'Date', value: p.date },
            ]} />
          }}
        />
        <Line type="monotone" dataKey="percentage" stroke={COLORS.series} strokeWidth={2}
          dot={{ r: 4, fill: COLORS.series, stroke: '#fff', strokeWidth: 2 }} activeDot={{ r: 6, stroke: '#fff', strokeWidth: 2 }} />
      </LineChart>
    </ResponsiveContainer>
  )
}
