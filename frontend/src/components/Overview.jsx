import { ArrowRight, ArrowUpRight, BriefcaseBusiness, ChevronDown, Globe2, LoaderCircle, ShieldCheck, Users } from 'lucide-react';
import { money } from '../lib/data.js';
import Topbar from './Topbar.jsx';

export default function Overview({ summary, loading, onBrowse }) {
  const activePct = summary?.total_employees ? Math.round(summary.active_employees / summary.total_employees * 100) : 0;
  const countriesData = summary?.by_country || [];
  const maxHeadcount = Math.max(...countriesData.map(row => row.headcount), 1);
  const currencyData = summary?.currencies || [];
  return <>
    <Topbar title="Compensation overview" subtitle="A clear view of how your organization pays people." action={<button className="button secondary" onClick={onBrowse}><Users size={16} /> Browse employees</button>} />
    {loading && <div className="loading-line"><LoaderCircle className="spin" size={16} /> Refreshing compensation data…</div>}
    <section className="metric-grid">
      <article className="metric-card"><div className="metric-top"><span className="metric-icon indigo"><Users size={17} /></span><span className="metric-kicker">WORKFORCE</span><span className="metric-menu">•••</span></div><p className="metric-value">{(summary?.total_employees || 0).toLocaleString()}</p><p className="metric-label">Total employees</p><div className="metric-foot"><span className="trend positive"><ArrowUpRight size={14} /> Live</span><span> across 8 countries</span></div></article>
      <article className="metric-card"><div className="metric-top"><span className="metric-icon green"><ShieldCheck size={17} /></span><span className="metric-kicker">ACTIVE STATUS</span><span className="metric-menu">•••</span></div><p className="metric-value">{(summary?.active_employees || 0).toLocaleString()}</p><p className="metric-label">Active employees</p><div className="metric-foot"><span className="trend positive"><ArrowUpRight size={14} /> {activePct}%</span><span> of total workforce</span></div><div className="mini-progress"><span style={{ width: `${activePct}%` }} /></div></article>
      <article className="metric-card"><div className="metric-top"><span className="metric-icon orange"><Globe2 size={17} /></span><span className="metric-kicker">PAY CURRENCIES</span><span className="metric-menu">•••</span></div><p className="metric-value">{currencyData.length.toString().padStart(2, '0')}</p><p className="metric-label">Currencies represented</p><div className="currency-chips">{currencyData.slice(0, 5).map(row => <span key={row.currency}>{row.currency}</span>)}{currencyData.length > 5 && <span>+{currencyData.length - 5}</span>}</div></article>
    </section>
    <section className="dashboard-grid">
      <article className="panel country-panel"><div className="panel-heading"><div><h2>Employees by country</h2><p>Workforce distribution across your locations</p></div><span className="quiet-button">All employees <ChevronDown size={14} /></span></div>
        <div className="country-list">{countriesData.map((row, index) => <div className="country-row" key={row.country}><div className={`country-flag flag-${index % 6}`}><Globe2 size={15} /></div><div className="country-info"><div><b>{row.country}</b><span>{row.headcount.toLocaleString()}</span></div><div className="bar-track"><span style={{ width: `${Math.max(4, row.headcount / maxHeadcount * 100)}%` }} /></div></div></div>)}</div>
        <button className="panel-link" onClick={onBrowse}>View all employees <ArrowRight size={15} /></button>
      </article>
      <article className="panel salary-panel"><div className="panel-heading"><div><h2>Salary by currency</h2><p>Annual base salary, grouped by currency</p></div><span className="badge-note"><ShieldCheck size={13} /> No conversion</span></div>
        <div className="salary-list">{currencyData.map((row, index) => <div className="salary-row" key={row.currency}><span className={`currency-avatar currency-${index % 5}`}>{row.currency.slice(0, 1)}</span><div className="salary-info"><div><b>{row.currency}</b><span>{row.headcount.toLocaleString()} employees</span></div><strong>{money(row.total_salary, row.currency)}</strong></div></div>)}</div>
        <div className="currency-note"><ShieldCheck size={15} /><span>Amounts stay in their original currency. No FX conversion is applied.</span></div>
      </article>
    </section>
    <section className="panel department-panel"><div className="panel-heading"><div><h2>Teams at a glance</h2><p>Headcount across departments</p></div><button className="panel-link inline" onClick={onBrowse}>View directory <ArrowRight size={15} /></button></div><div className="dept-grid">{(summary?.by_department || []).map((row, index) => <div className="dept-card" key={row.department}><span className={`dept-icon dept-${index % 6}`}><BriefcaseBusiness size={16} /></span><span className="dept-name">{row.department}</span><b>{row.headcount.toLocaleString()}</b><small>employees</small></div>)}</div></section>
    <footer className="page-footer"><span><ShieldCheck size={14} /> Salary data is private to your HR workspace</span><span>Last updated just now <i className="green-dot" /></span></footer>
  </>;
}
