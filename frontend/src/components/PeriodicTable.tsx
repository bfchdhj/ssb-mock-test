import { useState } from 'react'
import raw from '../elements.json'

/** Made by tools/elements/build.py. */
type Element = {
  z: number; sym: string; name: string; mass: string; cat: string; group: number | null; period: number; block: string
  row: number; col: number; conf: string; shells: number[]; state: string; en: number | null; fact: string
}
const ALL = raw as Element[]
const INK = '#14143a'
const MUTED = '#4d5078'
const CATS: [string, string][] = [
  ['Alkali metal', '#ffc4bd'], ['Alkaline earth metal', '#ffdba6'], ['Transition metal', '#fff0a8'], ['Other metal', '#cfe0ea'], ['Metalloid', '#bfe8d8'],
  ['Other non-metal', '#c5ecae'], ['Halogen', '#aee3f5'], ['Noble gas', '#cbd3ff'], ['Lanthanide', '#f7cdea'], ['Actinide', '#e3cdf7'], ['Not well known', '#e9ebf3'],
]
const TINT = Object.fromEntries(CATS)

export default function PeriodicTable() {
  const [z, setZ] = useState(1)
  const [over, setOver] = useState<number | null>(null)
  const [cat, setCat] = useState('')
  const [find, setFind] = useState('')
  const words = find.trim().toLowerCase()
  const match = (e: Element) => (!cat || e.cat === cat) && (!words || e.name.toLowerCase().startsWith(words) || e.sym.toLowerCase() === words || String(e.z) === words)
  const shown = ALL[(over ?? z) - 1]

  function search(v: string) {
    setFind(v); setOver(null)
    const w = v.trim().toLowerCase()
    const hit = w && (ALL.find((e) => e.sym.toLowerCase() === w || String(e.z) === w || e.name.toLowerCase() === w) ?? ALL.find((e) => e.name.toLowerCase().startsWith(w)))
    if (hit) setZ(hit.z)
  }

  return (
    <section aria-labelledby="pt" className="flex flex-col gap-5">
      <h2 id="pt" className="m-0 text-2xl">Periodic table of the elements</h2>
      <p className="m-0 max-w-3xl">Move the mouse over an element, or tap it, to see its details. Columns are groups (1 to 18) and rows are periods (1 to 7).</p>

      <div className="no-print max-w-xs">
        <label className="label" htmlFor="el">Find an element</label>
        <input id="el" className="input" type="search" placeholder="Iron, Fe or 26" value={find} onChange={(e) => search(e.target.value)} />
        {words && !ALL.some(match) && <p className="mb-0 mt-1 text-sm">No element matches. Type a name, symbol or atomic number.</p>}
      </div>

      <div className="no-print flex flex-wrap gap-2" role="group" aria-label="Show one kind of element">
        {CATS.map(([name, tint]) => (
          <button key={name} type="button" aria-pressed={cat === name} onClick={() => setCat(cat === name ? '' : name)} className="px-3 py-1.5 text-sm font-semibold"
            style={{ borderRadius: 12, background: tint, color: INK, border: `2px solid ${cat === name ? INK : 'transparent'}` }}>{name}</button>
        ))}
        {cat && <button type="button" className="px-3 py-1.5 text-sm font-semibold underline" style={{ color: INK }} onClick={() => setCat('')}>Show all</button>}
      </div>

      <Details e={shown} className="pt-mobile" />

      <div className="pt-scroll" tabIndex={0} role="region" aria-label="Periodic table">
        <div className="pt-grid" onPointerLeave={() => setOver(null)}>
          {Array.from({ length: 18 }, (_, i) => <span key={'g' + i} className="pt-axis" style={{ gridColumn: i + 2, gridRow: 1 }}>{i + 1}</span>)}
          {Array.from({ length: 7 }, (_, i) => <span key={'p' + i} className="pt-axis" style={{ gridColumn: 1, gridRow: i + 2 }}>{i + 1}</span>)}
          <Details e={shown} className="pt-inside" />
          {ALL.map((e) => (
            <button
              key={e.z} type="button" aria-pressed={z === e.z} aria-label={`${e.z}, ${e.name}, ${e.sym}`} className="pt-cell"
              onClick={() => setZ(e.z)} onFocus={() => setZ(e.z)} onPointerEnter={(ev) => { if (ev.pointerType === 'mouse') setOver(e.z) }}
              style={{ gridColumn: e.col + 1, gridRow: e.row + (e.row > 7 ? 2 : 1), background: TINT[e.cat], opacity: match(e) ? 1 : 0.22, outline: shown.z === e.z ? `3px solid ${INK}` : undefined, zIndex: shown.z === e.z ? 2 : undefined }}
            >
              <span className="pt-z">{e.z}</span><b>{e.sym}</b><span className="pt-name" style={{ fontSize: e.name.length > 10 ? 7.8 : e.name.length > 8 ? 9 : 10 }}>{e.name}</span>
            </button>
          ))}
          <span className="pt-cell pt-range" style={{ gridColumn: 4, gridRow: 7, background: TINT.Lanthanide }}>57–71</span>
          <span className="pt-cell pt-range" style={{ gridColumn: 4, gridRow: 8, background: TINT.Actinide }}>89–103</span>
          <span className="pt-side" style={{ gridColumn: '1 / 5', gridRow: 11 }}>Lanthanides</span>
          <span className="pt-side" style={{ gridColumn: '1 / 5', gridRow: 12 }}>Actinides</span>
        </div>
      </div>

      <div className="grid gap-4 md:grid-cols-2">
        <div className="card px-5 py-4">
          <h3 className="m-0 text-base font-bold">Trends to remember</h3>
          <ul className="mb-0 mt-2 list-disc space-y-1 pl-5">
            <li><b>Left to right in a period:</b> atoms become smaller. Ionization energy and electronegativity rise.</li>
            <li><b>Top to bottom in a group:</b> atoms become larger. Ionization energy and electronegativity fall.</li>
            <li><b>Metals</b> are on the left and in the middle, <b>non-metals</b> on the right.</li>
            <li>Elements of one group have the same number of outer electrons, so they behave alike.</li>
          </ul>
        </div>
        <div className="card px-5 py-4">
          <h3 className="m-0 text-base font-bold">Facts often asked</h3>
          <ul className="mb-0 mt-2 list-disc space-y-1 pl-5">
            <li>Mendeleev (1869) arranged elements by atomic mass. Moseley (1913) used atomic number, the modern law.</li>
            <li>Blocks: s = groups 1 and 2, p = groups 13 to 18, d = groups 3 to 12, f = the two rows below.</li>
            <li>Liquid at room temperature: mercury (metal) and bromine (non-metal).</li>
            <li>Mass in square brackets, such as [98], belongs to a radioactive element: it is the mass number of a long-lived form.</li>
          </ul>
        </div>
      </div>
    </section>
  )
}

const SUP = '⁰¹²³⁴⁵⁶⁷⁸⁹'
const sup = (conf: string) => conf.replace(/([spdf])(\d+)/g, (_, l: string, n: string) => l + [...n].map((d) => SUP[+d]).join(''))

function Details({ e, className }: { e: Element; className: string }) {
  const rows: [string, string][] = [
    ['Group, period', `${e.group ?? (e.cat === 'Lanthanide' || e.cat === 'Actinide' ? 'f-block' : '')}, ${e.period}`], ['Block', e.block], ['State at 25°C', e.state],
    ['Electrons in shells', e.shells.join(', ')], ['Electronegativity', e.en === null ? 'No value' : String(e.en)],
  ]
  return (
    <div className={`pt-details ${className}`} aria-live={className === 'pt-mobile' ? 'polite' : undefined}>
      <div className="flex flex-col items-center justify-center px-2" style={{ background: TINT[e.cat], borderRadius: 14, color: INK }}>
        <span className="text-sm font-bold">{e.z}</span><b style={{ fontSize: 34, lineHeight: 1.05 }}>{e.sym}</b><span className="text-sm tabular-nums">{e.mass}</span>
      </div>
      <div style={{ minWidth: 0 }}>
        <div className="font-bold" style={{ fontSize: 18, lineHeight: 1.2 }}>{e.name} <span className="text-sm font-semibold" style={{ color: MUTED }}>{e.cat}</span></div>
        <div className="text-sm" style={{ lineHeight: 1.35 }}>{e.fact}</div>
        <dl className="m-0 mt-1 flex flex-wrap gap-x-4 text-sm" style={{ lineHeight: 1.4 }}>
          {rows.map(([k, v]) => <div key={k} className="flex gap-1"><dt style={{ color: MUTED }}>{k}:</dt><dd className="m-0 font-semibold">{v}</dd></div>)}
          <div className="flex gap-1"><dt style={{ color: MUTED }}>Configuration:</dt><dd className="m-0 font-semibold">{sup(e.conf)}</dd></div>
        </dl>
      </div>
    </div>
  )
}
