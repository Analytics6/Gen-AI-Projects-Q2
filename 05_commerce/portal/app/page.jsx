'use client';

import { useState, useEffect } from 'react';
import { request as api } from './api';
export default function Home() {
  const [c, C] = useState(null),
    [u, U] = useState(null),
    [page, P] = useState('Assistant'),
    [msg, M] = useState(''),
    [busy, B] = useState(false),
    [q, Q] = useState(''),
    [a, A] = useState(0),
    [ops, O] = useState(null);
  async function run(fn) {
    B(true);
    M('');
    try {
      await fn();
    } catch (e) {
      M(e.message);
    } finally {
      B(false);
    }
  }
  async function refresh() {
    let me = await api('me');
    U(me);
    if (me.role === 'staff') O(await api('ops'));
  }
  useEffect(() => {
    run(async () => {
      let x = await api('config');
      C(x);
      document.title = x.brand + ' / ' + x.title;
      try {
        await refresh();
      } catch (e) {
        if (e.status !== 401) throw e;
      }
    });
  }, []);
  if (!c) return <main>{msg || 'Opening workspace…'}</main>;
  const brand = <strong className="brand">✳ {c.brand}</strong>;
  const notice = <p role="status">{busy ? 'Working…' : msg}</p>;
  function submit(fn) {
    return e => {
      e.preventDefault();
      let f = e.currentTarget;
      let data = Object.fromEntries(new FormData(f));
      run(() => fn(data, f));
    };
  }
  return <div style={{
    '--ink': c.color
  }}>{!u ? <main className="login"><section>{brand}<small>TRAINING WORKSPACE / 0{c.number}</small><h1>{c.title}</h1><p>{c.notice}</p><p>Seven specialists · 50 reference PDFs · Human review</p></section><form onSubmit={submit(async d => {
        await api('login', d);
        await refresh();
      })}><h2>Sign in</h2><label>Username<input name="name" defaultValue="maya" required /></label><label>Password<input name="password" type="password" defaultValue="fieldday123" required /></label><button disabled={busy}>Sign in</button>{notice}<p>Use maya or arjun for personal records. Use ops for reviews. The demo password is fieldday123.</p></form></main> : <><header>{brand}<span>{u.name} / {u.role}</span><button onClick={() => run(async () => {
          await api('logout', {});
          location.reload();
        })}>Sign out</button></header><main><nav>{['Assistant', 'Records', 'Requests', 'Library', ...(ops ? ['Operations'] : [])].map(x => <button key={x} aria-pressed={page === x} onClick={() => {
            P(x);
            run(refresh);
          }}>{x}</button>)}</nav><small>{c.title}</small><h1>{page}</h1><p>{c.notice}</p>{notice}
 {page === 'Assistant' && <div className="grid"><section><form onSubmit={submit(async () => {
              await api('chat', {
                question: q
              });
              Q('');
              await refresh();
            })}><label>Ask a question<textarea value={q} onChange={e => Q(e.target.value)} maxLength={1200} required placeholder={c.agents[0].example} /></label><button disabled={busy}>Ask {c.brand} →</button></form>{u.history.map(h => <article key={h.trace}><small>{h.routes.join(' / ')}</small><h2>{h.question}</h2><p className="answer">{h.answer}</p>{h.sources.map(s => <a key={s.id} href={'/api/pdf/' + s.id} target="_blank">{s.id} · {s.title}</a>)}<details><summary>Trace and execution time</summary><code>{h.trace}</code>{h.spans.map(s => <p key={s.span}>{s.name} · {s.ms} ms · {s.status}</p>)}</details>Helpful? {[true, false].map(b => <button className="minor" key={String(b)} onClick={() => run(async () => {
                await api('feedback', {
                  trace: h.trace,
                  helpful: b
                });
                M('Feedback saved.');
              })}>{b ? 'Yes' : 'No'}</button>)}</article>)}</section><aside><h2>Try a specialist</h2>{c.agents.map(x => <button className="prompt" key={x.id} onClick={() => Q(x.example)}><b>{x.title}</b><br />{x.example}</button>)}<p>{c.hint}</p></aside></div>}
 {page === 'Records' && <section><h2>My sample data</h2>{Object.entries(u.record).map(([k, v]) => <article key={k}><small>{k}</small><pre>{JSON.stringify(v, null, 2)}</pre></article>)}</section>}
 {page === 'Requests' && <section>{!ops && <form onSubmit={submit(async (d, f) => {
            if (!confirm('Send this simulation for human review?')) return;
            await api('requests', {
              ...d,
              action: a,
              nonce: crypto.randomUUID()
            });
            f.reset();
            await refresh();
            M('Submitted for review.');
          })}><h2>New request</h2><select value={a} onChange={e => A(Number(e.target.value))}>{c.actions.map((x, i) => <option key={x} value={i}>{x}</option>)}</select><label>{c.inputs[a]}<input name="detail" required maxLength={300} /></label><button disabled={busy}>Submit for review</button></form>}<h2>{ops ? 'Review queue' : 'Request history'}</h2>{!u.cases.length && <p>No requests yet.</p>}{u.cases.map(x => <article key={x.id}><small>{x.owner} / {x.status}</small><h2>{c.actions[x.action]}</h2><p>{x.detail}</p><code>{x.id}</code><p>{x.outcome}</p>{ops && x.status === 'Pending' && ['Approve', 'Decline'].map(v => <button key={v} disabled={busy} onClick={() => run(async () => {
              if (confirm(v + ' this simulated request?')) {
                await api('review', {
                  id: x.id,
                  approve: v === 'Approve'
                });
                await refresh();
              }
            })}>{v}</button>)}</article>)}</section>}
 {page === 'Library' && <section><a href="/learn/explorer" target="_blank">Play the architecture walkthrough →</a><a href="/learn/guide" target="_blank">Engineering handbook →</a>{c.agents.map(x => <article key={x.id}><h2>{x.title}</h2>{c.docs.filter(d => d.kind === x.id).map(d => <a key={d.id} href={'/api/pdf/' + d.id} target="_blank">{d.id} · {d.title}</a>)}</article>)}</section>}
 {page === 'Operations' && ops && <section><h2>{ops.requests} requests · {ops.errors} errors · p95 {ops.p95} ms</h2><pre>{JSON.stringify(ops.metrics, null, 2)}</pre><h2>Recent spans</h2>{ops.recent.map(s => <article key={s.span}><b>{s.name} · {s.ms} ms · {s.status}</b><pre>{JSON.stringify(s, null, 2)}</pre></article>)}</section>}</main></>}</div>;
}