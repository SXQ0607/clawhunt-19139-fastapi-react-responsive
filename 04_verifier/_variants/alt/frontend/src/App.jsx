import React, { useEffect, useState } from 'react'
import { listRequests, createRequest, updateStatus } from './api.js'

const STATUS_LABEL = { pending: '待审批', approved: '已通过', rejected: '已驳回' }

function useNarrow() {
  const [narrow, setNarrow] = useState(typeof window !== 'undefined' ? window.innerWidth <= 640 : false)
  useEffect(() => {
    const on = () => setNarrow(window.innerWidth <= 640)
    window.addEventListener('resize', on)
    return () => window.removeEventListener('resize', on)
  }, [])
  return narrow
}

export default function App() {
  const narrow = useNarrow()
  const [rows, setRows] = useState([])
  const [err, setErr] = useState('')
  const [filter, setFilter] = useState('')
  const [form, setForm] = useState({ applicant: '', from_city: '', to_city: '', purpose: '', amount: '' })
  const [loading, setLoading] = useState(true)

  async function refresh(f) {
    try {
      setLoading(true)
      const data = await listRequests(f === undefined ? filter : f)
      setRows(data)
      setErr('')
    } catch (e) {
      setErr(String(e))
    } finally {
      setLoading(false)
    }
  }

  useEffect(() => { refresh() }, [filter])

  async function onSubmit(ev) {
    ev.preventDefault()
    if (!form.applicant.trim() || !form.from_city.trim() || !form.to_city.trim() || !form.purpose.trim()) return
    try {
      await createRequest({ ...form, amount: Number(form.amount) || 0 })
      setForm({ applicant: '', from_city: '', to_city: '', purpose: '', amount: '' })
      await refresh()
    } catch (e) { setErr(String(e)) }
  }

  async function onStatus(id, status) {
    try { await updateStatus(id, status); await refresh() } catch (e) { setErr(String(e)) }
  }

  const row = (r) => (
    <li key={r.id} data-testid={'row-' + r.id} data-status={r.status} className="mcard">
      <div className="mline"><b>{r.applicant}</b><span className={'st ' + r.status}>{STATUS_LABEL[r.status] || r.status}</span></div>
      <div className="mline2">{r.from_city} → {r.to_city} · ¥{Number(r.amount).toFixed(0)}</div>
      <div className="mline2">{r.purpose}</div>
      {r.status === 'pending' && (
        <div className="actions">
          <button data-testid={'approve-' + r.id} onClick={() => onStatus(r.id, 'approved')}>通过</button>
          <button data-testid={'reject-' + r.id} onClick={() => onStatus(r.id, 'rejected')}>驳回</button>
        </div>
      )}
    </li>
  )

  return (
    <main className="wrap">
      <h1>TravelDesk · 出差申请</h1>
      {err && <p className="err" data-testid="error">加载失败：{err}</p>}

      <form onSubmit={onSubmit} className="bar">
        <input data-testid="f-applicant" placeholder="申请人" value={form.applicant} onChange={(e) => setForm({ ...form, applicant: e.target.value })} />
        <input data-testid="f-from" placeholder="出发城市" value={form.from_city} onChange={(e) => setForm({ ...form, from_city: e.target.value })} />
        <input data-testid="f-to" placeholder="到达城市" value={form.to_city} onChange={(e) => setForm({ ...form, to_city: e.target.value })} />
        <input data-testid="f-purpose" placeholder="出差事由" value={form.purpose} onChange={(e) => setForm({ ...form, purpose: e.target.value })} />
        <input data-testid="f-amount" placeholder="预算" type="number" value={form.amount} onChange={(e) => setForm({ ...form, amount: e.target.value })} />
        <button data-testid="submit" type="submit">提交申请</button>
      </form>

      <div className="tabs" role="tablist">
        {[['', '全部'], ['pending', '待审批'], ['approved', '已通过'], ['rejected', '已驳回']].map(([k, label]) => (
          <button key={k} role="tab" data-testid={'tab-' + (k || 'all')} className={filter === k ? 'on' : ''} onClick={() => setFilter(k)}>{label}</button>
        ))}
      </div>

      {loading ? <p>加载中…</p> : narrow ? (
        <ul className="mlist" data-testid="list">{rows.map(row)}</ul>
      ) : (
        <table className="list" data-testid="list">
          <thead><tr><th>申请人</th><th>行程</th><th>事由</th><th>预算</th><th>状态</th><th>操作</th></tr></thead>
          <tbody>
            {rows.map((r) => (
              <tr key={r.id} data-testid={'row-' + r.id} data-status={r.status}>
                <td>{r.applicant}</td><td>{r.from_city} → {r.to_city}</td><td>{r.purpose}</td>
                <td>¥{Number(r.amount).toFixed(0)}</td>
                <td><span className={'st ' + r.status}>{STATUS_LABEL[r.status] || r.status}</span></td>
                <td className="actions">
                  {r.status === 'pending' && (<>
                    <button data-testid={'approve-' + r.id} onClick={() => onStatus(r.id, 'approved')}>通过</button>
                    <button data-testid={'reject-' + r.id} onClick={() => onStatus(r.id, 'rejected')}>驳回</button>
                  </>)}
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      )}
    </main>
  )
}
